"""Archiet Guard: open-core MBSE 'one test per business rule' and requirements-traceability gate."""
import argparse
import csv
import json
import os
import re
import sys
from pathlib import Path

try:
    import tomllib
except ModuleNotFoundError:  # Python < 3.11
    tomllib = None  # type: ignore[assignment]

DEFAULT_REQ_RX = r"\b([A-Z]{2,}(?:-[A-Z0-9]+)*-\d+[a-z]?)\b"
VERIFIES_RX = re.compile(r"VERIFIES\s*=\s*\[([^\]]*)\]", re.S)
STRING_RX = re.compile(r"['\"]([^'\"]+)['\"]")
PY_TEST_MARKER_RX = re.compile(r"@pytest\.mark\.traceability\(\s*['\"]([^'\"]+)['\"]\s*\)")

IGNORE_DIRS = {".git", ".venv", "venv", "node_modules", "__pycache__", ".pytest_cache", "dist", "build", ".next"}


def load_config(root: Path) -> dict:
    """Load optional archiet-guard.toml or [tool.archiet-guard] from pyproject.toml."""
    cfg: dict = {}
    if tomllib is None:
        return cfg
    toml_path = root / "archiet-guard.toml"
    py_path = root / "pyproject.toml"
    if toml_path.is_file():
        cfg = tomllib.loads(toml_path.read_text(encoding="utf-8", errors="replace"))
    elif py_path.is_file():
        data = tomllib.loads(py_path.read_text(encoding="utf-8", errors="replace"))
        cfg = data.get("tool", {}).get("archiet-guard", {})
    return cfg if isinstance(cfg, dict) else {}


def _compile_rx(cfg: dict) -> re.Pattern[str]:
    pat = cfg.get("requirement_pattern")
    return re.compile(pat) if isinstance(pat, str) and pat else re.compile(DEFAULT_REQ_RX)


def load_requirements(root: Path, spec_paths: list[str] | None = None, cfg: dict | None = None) -> set[str]:
    """Load declared requirement IDs from specs/*.md, requirements.csv, or model JSON."""
    cfg = cfg or load_config(root)
    req_rx = _compile_rx(cfg)
    reqs: set[str] = set()
    cfg_specs = cfg.get("specs") if isinstance(cfg.get("specs"), list) else None
    candidates = [root / p for p in (spec_paths or cfg_specs or ["specs", "requirements.csv", "requirements.md"])]
    for target in candidates:
        if not target.exists():
            continue
        files = [target] if target.is_file() else [
            p for p in target.rglob("*") if p.is_file() and p.suffix in {".md", ".csv", ".json", ".txt"}
        ]
        for fpath in files:
            if fpath.suffix == ".csv":
                with fpath.open(encoding="utf-8", errors="replace", newline="") as f:
                    for row in csv.DictReader(f):
                        for key in ("id", "req_id", "requirement_id", "ID"):
                            val = (row.get(key) or "").strip()
                            if val and req_rx.fullmatch(val):
                                reqs.add(val)
                                break
                        else:
                            for val in row.values():
                                if val and req_rx.fullmatch(val.strip()):
                                    reqs.add(val.strip())
                                    break
            elif fpath.suffix == ".json":
                try:
                    data = json.loads(fpath.read_text(encoding="utf-8", errors="replace"))
                except json.JSONDecodeError:
                    continue
                if isinstance(data, dict):
                    for key in ("acceptance_criteria", "requirements", "rules"):
                        items = data.get(key)
                        if isinstance(items, list):
                            for item in items:
                                if isinstance(item, dict) and isinstance(item.get("id"), str):
                                    reqs.add(item["id"].strip())
            else:
                text = fpath.read_text(encoding="utf-8", errors="replace")
                reqs.update(req_rx.findall(text))
    return reqs


MD_HEADING_RX = re.compile(r"^\s{0,3}#{1,6}\s+(.*)$")
MD_ID_LINE_RX = re.compile(r"^\s*(?:[-*]\s+)?(.*)$")


def _leading_id(text: str, req_rx: re.Pattern[str]) -> tuple[str, str] | None:
    """Return (id, rest) when text starts with a requirement ID, else None."""
    m = req_rx.match(text)
    if not m or m.end() == 0:
        return None
    return m.group(0).strip(), text[m.end():]


def find_duplicate_ids(root: Path, spec_paths: list[str] | None = None, cfg: dict | None = None) -> list[str]:
    """Return sorted IDs that are declared more than once in the spec files.

    A declaration is a Markdown/text heading that starts with the ID, a line that starts with
    'ID:' (optionally after a '-' or '*' list marker), a CSV row, or an item in the JSON
    acceptance_criteria / requirements / rules lists. An 'ID:' line directly under a heading of
    the same ID is the same declaration. Prose mentions and table rows are not declarations.
    """
    cfg = cfg or load_config(root)
    req_rx = _compile_rx(cfg)
    counts: dict[str, int] = {}

    def add(rid: str) -> None:
        counts[rid] = counts.get(rid, 0) + 1

    cfg_specs = cfg.get("specs") if isinstance(cfg.get("specs"), list) else None
    candidates = [root / p for p in (spec_paths or cfg_specs or ["specs", "requirements.csv", "requirements.md"])]
    seen_files: set[Path] = set()
    for target in candidates:
        if not target.exists():
            continue
        files = [target] if target.is_file() else [
            p for p in target.rglob("*") if p.is_file() and p.suffix in {".md", ".csv", ".json", ".txt"}
        ]
        for fpath in files:
            key = fpath.resolve()
            if key in seen_files:
                continue
            seen_files.add(key)
            if fpath.suffix == ".csv":
                with fpath.open(encoding="utf-8", errors="replace", newline="") as f:
                    for row in csv.DictReader(f):
                        for k in ("id", "req_id", "requirement_id", "ID"):
                            val = (row.get(k) or "").strip()
                            if val and req_rx.fullmatch(val):
                                add(val)
                                break
                        else:
                            for val in row.values():
                                if val and req_rx.fullmatch(val.strip()):
                                    add(val.strip())
                                    break
            elif fpath.suffix == ".json":
                try:
                    data = json.loads(fpath.read_text(encoding="utf-8", errors="replace"))
                except json.JSONDecodeError:
                    continue
                if isinstance(data, dict):
                    for k in ("acceptance_criteria", "requirements", "rules"):
                        items = data.get(k)
                        if isinstance(items, list):
                            for item in items:
                                if isinstance(item, dict) and isinstance(item.get("id"), str):
                                    add(item["id"].strip())
            else:
                heading_id = None
                for line in fpath.read_text(encoding="utf-8", errors="replace").splitlines():
                    if not line.strip():
                        continue
                    hm = MD_HEADING_RX.match(line)
                    if hm:
                        lead = _leading_id(hm.group(1), req_rx)
                        heading_id = None
                        if lead and (not lead[1] or lead[1][0].isspace() or lead[1][0] == ":"):
                            add(lead[0])
                            heading_id = lead[0]
                        continue
                    lead = _leading_id(MD_ID_LINE_RX.match(line).group(1), req_rx)
                    if lead and lead[1].startswith(":"):
                        if lead[0] != heading_id:
                            add(lead[0])
                    heading_id = None
    return sorted(rid for rid, n in counts.items() if n > 1)


RT_CONTRACT_RX = re.compile(r"\b(?:requires|ensures)\b")
RT_FN_RX = re.compile(r"\bfn\b")


def _split_rt_line(line: str) -> tuple[str, str]:
    """Split a Rattle line into (code, comment). Text in string literals is never a comment."""
    in_str = False
    i = 0
    code: list[str] = []
    while i < len(line):
        ch = line[i]
        if in_str:
            if ch == "\\":
                i += 2
                continue
            if ch == '"':
                in_str = False
        elif ch == '"':
            in_str = True
        elif line.startswith("//", i):
            return "".join(code), line[i + 2:]
        else:
            code.append(ch)
        i += 1
    return "".join(code), ""


def scan_rattle(text: str, req_rx: re.Pattern[str]) -> set[str]:
    """Return requirement IDs tied to a fn that has a requires/ensures contract.

    An ID counts only when it is in a // comment directly above the fn (blank lines and #[..]
    attributes allowed between), or in a comment inside the fn's signature before its body opens,
    and that same signature has requires or ensures. Comments in bodies and strings never count.
    """
    lines = [_split_rt_line(ln) for ln in text.splitlines()]
    found: set[str] = set()
    for n, (code, _c) in enumerate(lines):
        m = RT_FN_RX.search(code)
        if not m:
            continue
        sig_code: list[str] = []
        sig_comments: list[str] = []
        depth = 0
        clause_next = False
        done = False
        for k in range(n, len(lines)):
            seg, comment = lines[k]
            if k == n:
                seg = seg[m.start():]
            opened = False
            i = 0
            while i < len(seg):
                ch = seg[i]
                if ch.isalpha() or ch == "_":
                    j = i
                    while j < len(seg) and (seg[j].isalnum() or seg[j] == "_"):
                        j += 1
                    if seg[i:j] in ("requires", "ensures"):
                        clause_next = True
                    i = j
                    continue
                if ch == "{":
                    if depth == 0 and not clause_next:
                        opened = True
                        break
                    depth += 1
                    clause_next = False
                elif ch == "}":
                    depth = max(0, depth - 1)
                elif ch == ";" and depth == 0:
                    opened = True
                    break
                i += 1
            sig_code.append(seg[:i])
            if opened:
                done = True
            elif comment:
                sig_comments.append(comment)
            if done:
                break
        if not RT_CONTRACT_RX.search(" ".join(sig_code)):
            continue
        for comment in sig_comments:
            found.update(req_rx.findall(comment))
        k = n - 1
        while k >= 0:
            kcode, kcomment = lines[k]
            stripped = kcode.strip()
            if stripped == "" and kcomment:
                found.update(req_rx.findall(kcomment))
            elif stripped == "" or stripped.startswith("#["):
                pass
            else:
                break
            k -= 1
    return found


def scan_tests(root: Path, cfg: dict | None = None) -> dict[str, set[str]]:
    """Scan Python, Go, TypeScript/JavaScript test files and Rattle (.rt) files for VERIFIES declarations and Req tags."""
    cfg = cfg or load_config(root)
    req_rx = _compile_rx(cfg)
    ignore = IGNORE_DIRS | set(cfg.get("ignore_dirs", []))
    mapping: dict[str, set[str]] = {}
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in ignore]
        for name in filenames:
            is_py_test = name.startswith("test_") and name.endswith(".py")
            is_go_test = name.endswith("_test.go")
            is_ts_test = any(name.endswith(s) for s in (".test.ts", ".test.tsx", ".spec.ts", ".spec.tsx", ".test.js", ".spec.js"))
            is_rt = name.endswith(".rt")
            if not (is_py_test or is_go_test or is_ts_test or is_rt):
                continue
            fpath = Path(dirpath) / name
            rel = fpath.relative_to(root).as_posix()
            text = fpath.read_text(encoding="utf-8", errors="replace")
            if is_rt:
                for rid in scan_rattle(text, req_rx):
                    mapping.setdefault(rid, set()).add(rel)
                continue
            found: set[str] = set()
            for block in VERIFIES_RX.findall(text):
                found.update(s.strip() for s in STRING_RX.findall(block) if req_rx.fullmatch(s.strip()))
            found.update(s.strip() for s in PY_TEST_MARKER_RX.findall(text) if req_rx.fullmatch(s.strip()))
            if is_go_test or is_ts_test or not found:
                for line in text.splitlines():
                    if "//" in line or "REQ-" in line or "Req:" in line or "VERIFIES" in line:
                        found.update(req_rx.findall(line))
            for rid in found:
                mapping.setdefault(rid, set()).add(rel)
    return mapping


def load_waivers(root: Path, waivers_path: str | None = None) -> set[str]:
    """Load non-expired requirement waivers from archiet-guard-waivers.json (if present)."""
    import datetime as dt

    path = root / (waivers_path or "archiet-guard-waivers.json")
    if not path.is_file():
        return set()
    try:
        data = json.loads(path.read_text(encoding="utf-8", errors="replace"))
    except json.JSONDecodeError:
        return set()
    today = dt.date.today().isoformat()
    waived: set[str] = set()
    items = data.get("waivers", data) if isinstance(data, dict) else data
    if isinstance(items, list):
        for w in items:
            if not isinstance(w, dict):
                continue
            rid = (w.get("id") or "").strip()
            exp = (w.get("expires") or "").strip()
            if rid and w.get("approved_by") and (not exp or exp >= today):
                waived.add(rid)
    return waived


def evaluate_gate(root: Path, spec_paths: list[str] | None = None, waivers_path: str | None = None) -> tuple[int, dict]:
    """Fail-closed check: every declared requirement must have >=1 linked test (or valid waiver), and no unknown IDs."""
    cfg = load_config(root)
    declared = load_requirements(root, spec_paths, cfg)
    tested = scan_tests(root, cfg)
    waived = load_waivers(root, waivers_path)
    missing = sorted((declared - set(tested)) - waived)
    unknown = sorted(set(tested) - declared) if declared else []
    covered = sorted(declared & set(tested))
    waived_active = sorted(declared & waived)
    duplicates = find_duplicate_ids(root, spec_paths, cfg)
    ok = bool(declared) and not missing and not unknown and not duplicates
    report = {
        "declared": len(declared),
        "covered": len(covered),
        "waived": waived_active,
        "missing": missing,
        "unknown_in_tests": unknown,
        "duplicate_ids": duplicates,
        "tests_by_req": {k: sorted(v) for k, v in sorted(tested.items())},
        "status": "PASS" if ok else "FAIL",
    }
    return (0 if ok else 1), report


def validate_model(model_path: Path) -> tuple[int, dict]:
    """Validate an Archiet Guard JSON model for schema completeness, duplicate IDs, and refusal_precedence."""
    data = json.loads(model_path.read_text(encoding="utf-8", errors="replace"))
    errors: list[str] = []
    warnings: list[str] = []
    rules = data.get("acceptance_criteria", [])
    if not isinstance(rules, list) or not rules:
        errors.append("Model must define a non-empty acceptance_criteria list")
        rules = []
    seen: set[str] = set()
    by_entity_kind: dict[str, set[str]] = {}
    for idx, r in enumerate(rules):
        if not isinstance(r, dict):
            errors.append(f"Rule at index {idx} is not an object")
            continue
        rid = r.get("id")
        if not rid or not isinstance(rid, str):
            errors.append(f"Rule at index {idx} missing string 'id'")
        elif rid in seen:
            errors.append(f"Duplicate rule id: {rid}")
        else:
            seen.add(rid)
        if not r.get("at") and not r.get("kind"):
            errors.append(f"Rule {rid or idx} missing 'at' entry point or 'kind'")
        if r.get("at") and "when" not in r and "condition" not in r and "rule" not in r:
            warnings.append(f"Rule {rid or idx} has no structured 'when' predicate")
        ent = r.get("entity")
        kind = r.get("kind")
        if isinstance(ent, str) and isinstance(kind, str):
            by_entity_kind.setdefault(ent, set()).add(kind)
    if not data.get("refusal_precedence"):
        overlaps = [e for e, kinds in by_entity_kind.items() if len(kinds) > 1]
        if overlaps:
            errors.append(f"Missing refusal_precedence for entities with multiple rule kinds: {', '.join(sorted(overlaps))}")
        else:
            warnings.append("No refusal_precedence declared")
    ok = not errors
    return (0 if ok else 1), {
        "model": model_path.as_posix(),
        "rules": len(rules),
        "has_refusal_precedence": bool(data.get("refusal_precedence")),
        "errors": errors,
        "warnings": warnings,
        "status": "PASS" if ok else "FAIL",
    }


def format_markdown_matrix(report: dict) -> str:
    """Render a Requirements Traceability Matrix (RTM) in Markdown."""
    lines = [
        "# Archiet Guard — Requirements Traceability Matrix",
        "",
        f"- **Status:** `{report['status']}` (`{report['covered']}/{report['declared']}` covered, `{len(report['waived'])}` waived, `{len(report['missing'])}` missing, `{len(report.get('duplicate_ids', []))}` duplicate)",
        "",
        "| Requirement ID | Status | Linked Verification Tests |",
        "| :--- | :--- | :--- |",
    ]
    all_reqs = sorted(set(report["tests_by_req"]) | set(report["missing"]) | set(report["waived"]))
    for rid in all_reqs:
        if rid in report["missing"]:
            st, files = "MISSING TEST", "—"
        elif rid in report["waived"]:
            st, files = "WAIVED", ", ".join(report["tests_by_req"].get(rid, [])) or "waived"
        elif rid in report["unknown_in_tests"]:
            st, files = "UNKNOWN IN SPEC", ", ".join(report["tests_by_req"].get(rid, []))
        else:
            st, files = "COVERED", ", ".join(report["tests_by_req"].get(rid, []))
        lines.append(f"| `{rid}` | **{st}** | {files} |")
    if report.get("duplicate_ids"):
        lines += ["", "**DUPLICATE REQ IDS:** " + ", ".join(f"`{r}`" for r in report["duplicate_ids"])]
    return "\n".join(lines) + "\n"


def format_sarif(report: dict) -> dict:
    """Render check failures as SARIF 2.1.0 for GitHub Code Scanning."""
    results = []
    for rid in report["missing"]:
        results.append({
            "ruleId": "AG-001",
            "level": "error",
            "message": {"text": f"Requirement {rid} has no linked verification test (VERIFIES / Req tag)."},
        })
    for rid in report["unknown_in_tests"]:
        files = ", ".join(report["tests_by_req"].get(rid, []))
        results.append({
            "ruleId": "AG-002",
            "level": "error",
            "message": {"text": f"Test(s) ({files}) cite unknown requirement ID {rid}."},
        })
    for rid in report.get("duplicate_ids", []):
        results.append({
            "ruleId": "AG-018",
            "level": "error",
            "message": {"text": f"Requirement ID {rid} is declared more than once."},
        })
    return {
        "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
        "version": "2.1.0",
        "runs": [{
            "tool": {"driver": {"name": "Archiet Guard", "informationUri": "https://ifiok.archiet.ai/guard"}},
            "results": results,
        }],
    }


def cmd_init(root: Path) -> int:
    specs = root / "specs"
    tests = root / "tests"
    specs.mkdir(parents=True, exist_ok=True)
    tests.mkdir(parents=True, exist_ok=True)
    spec_file = specs / "business_rules.md"
    if not spec_file.exists():
        spec_file.write_text(
            "# Business Rules Specification\n\n"
            "## REQ-AUTH-001: Minimum Password Length\n"
            "- Passwords MUST be at least 12 characters long.\n",
            encoding="utf-8",
        )
    test_file = tests / "test_req_auth_001.py"
    if not test_file.exists():
        test_file.write_text(
            '"""Requirement verification test for REQ-AUTH-001."""\n'
            "import unittest\n\n"
            'VERIFIES = ["REQ-AUTH-001"]\n\n\n'
            "class TestAuth001(unittest.TestCase):\n"
            "    def test_min_length_enforced(self):\n"
            "        self.assertGreaterEqual(len('ValidPass123!'), 12)\n\n\n"
            "if __name__ == '__main__':\n"
            "    unittest.main()\n",
            encoding="utf-8",
        )
    print(f"Initialized Archiet Guard sample spec & test in {root}")
    return 0


EARS_LINE_RX = re.compile(r"^\s*([A-Za-z0-9][\w.\-]*)\s*:\s*(.*?)\s*$")
EARS_PATTERNS = (
    re.compile(r"^the\s+.+?\s+shall\b", re.I),
    re.compile(r"^when\s+.+,\s*the\s+.+?\s+shall\b", re.I),
    re.compile(r"^while\s+.+,\s*the\s+.+?\s+shall\b", re.I),
    re.compile(r"^if\s+.+,\s*then\s+the\s+.+?\s+shall\b", re.I),
    re.compile(r"^where\s+.+,\s*the\s+.+?\s+shall\b", re.I),
)
VAGUE_WORDS = ("quickly", "fast", "slow", "easy", "user-friendly", "efficient", "appropriate", "robust", "seamless", "secure")
VAGUE_RX = re.compile(r"(?<![\w-])(" + "|".join(re.escape(w) for w in VAGUE_WORDS) + r")(?![\w-])", re.I)


def check_ears_file(path: Path) -> list[tuple[str, str]]:
    """Return (id, reason) for each failing requirement line in an 'ID: sentence' file."""
    failures: list[tuple[str, str]] = []
    for n, raw in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        m = EARS_LINE_RX.match(line)
        if not m or not m.group(2):
            failures.append((f"line {n}", "missing 'ID: sentence'"))
            continue
        rid, sentence = m.group(1), m.group(2)
        if not any(p.match(sentence) for p in EARS_PATTERNS):
            failures.append((rid, "does not follow an EARS pattern with 'shall'"))
            continue
        vague = VAGUE_RX.search(sentence)
        if vague and not re.search(r"\d", sentence):
            failures.append((rid, f"vague word '{vague.group(1).lower()}' without a number"))
    return failures


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="archiet-guard",
        description="Archiet Guard: MBSE one-test-per-business-rule & requirements traceability gate.",
    )
    sub = parser.add_subparsers(dest="cmd", required=True)
    for name in ("check", "trace", "matrix"):
        p = sub.add_parser(name, help="Verify 1:1 business-rule to test traceability or emit RTM.")
        p.add_argument("--root", default=".", help="Repository root (default: .)")
        p.add_argument("--spec", action="append", help="Spec file or directory (repeatable)")
        p.add_argument("--waivers", default=None, help="Waivers JSON file (default: archiet-guard-waivers.json)")
        p.add_argument("--format", choices=("text", "json", "markdown", "sarif"), default="text", help="Output format")
        p.add_argument("--json", action="store_true", help="Alias for --format json")
    p_val = sub.add_parser("validate", help="Validate an Archiet Guard JSON model for schema & refusal_precedence.")
    p_val.add_argument("model", help="Path to model JSON file")
    p_val.add_argument("--json", action="store_true", help="Emit JSON output")
    p_ears = sub.add_parser("ears", help="Check 'ID: sentence' requirement lines against EARS patterns.")
    p_ears.add_argument("file", help="Text file with one 'ID: sentence' requirement per line")
    p_init = sub.add_parser("init", help="Create sample specs/business_rules.md and tests/test_req_auth_001.py.")
    p_init.add_argument("--root", default=".", help="Repository root (default: .)")

    args = parser.parse_args(argv)
    if args.cmd == "init":
        return cmd_init(Path(args.root).resolve())
    if args.cmd == "ears":
        failures = check_ears_file(Path(args.file))
        for rid, reason in failures:
            print(f"FAIL {rid}: {reason}")
        return 1 if failures else 0
    if args.cmd == "validate":
        rc, res = validate_model(Path(args.model).resolve())
        if args.json:
            print(json.dumps(res, indent=2))
        else:
            print(f"ARCHIET-GUARD VALIDATE: {res['model']} ({res['rules']} rules) -> {res['status']}")
            for e in res["errors"]:
                print("ERROR:", e)
            for w in res["warnings"]:
                print("WARN:", w)
        return rc

    root = Path(args.root).resolve()
    rc, report = evaluate_gate(root, args.spec, args.waivers)
    fmt = "json" if args.json else ("markdown" if args.cmd == "matrix" and args.format == "text" else args.format)
    if fmt == "json":
        print(json.dumps(report, indent=2))
    elif fmt == "markdown":
        print(format_markdown_matrix(report), end="")
    elif fmt == "sarif":
        print(json.dumps(format_sarif(report), indent=2))
    else:
        print(f"ARCHIET-GUARD: {report['covered']}/{report['declared']} requirements covered -> {report['status']}")
        if report["declared"] == 0:
            print("FAIL: no requirements found (expected specs/*.md, requirements.csv, or --spec)")
        if report["missing"]:
            print("MISSING TESTS FOR:", ", ".join(report["missing"]))
        if report["unknown_in_tests"]:
            print("UNKNOWN REQ IDS IN TESTS:", ", ".join(report["unknown_in_tests"]))
        if report["duplicate_ids"]:
            print("DUPLICATE REQ IDS:", ", ".join(report["duplicate_ids"]))
    return rc


if __name__ == "__main__":
    sys.exit(main())
