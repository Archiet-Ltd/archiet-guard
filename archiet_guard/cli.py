"""Archiet Guard: open-core 'one test per business rule' and requirements-traceability gate for Python and Go."""
import argparse
import csv
import json
import os
import re
import sys
from pathlib import Path

REQ_ID_RX = re.compile(r"\b([A-Z]{2,}(?:-[A-Z0-9]+)*-\d+[a-z]?)\b")
VERIFIES_RX = re.compile(r"VERIFIES\s*=\s*\[([^\]]*)\]", re.S)
STRING_RX = re.compile(r"['\"]([^'\"]+)['\"]")
PY_TEST_MARKER_RX = re.compile(r"@pytest\.mark\.traceability\(\s*['\"]([^'\"]+)['\"]\s*\)")

IGNORE_DIRS = {".git", ".venv", "venv", "node_modules", "__pycache__", ".pytest_cache", "dist", "build"}


def load_requirements(root: Path, spec_paths: list[str] | None = None) -> set[str]:
    """Load declared requirement IDs from specs/*.md, requirements.csv, or model JSON."""
    reqs: set[str] = set()
    candidates = [root / p for p in spec_paths] if spec_paths else [
        root / "specs",
        root / "requirements.csv",
        root / "requirements.md",
    ]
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
                            if val and REQ_ID_RX.fullmatch(val):
                                reqs.add(val)
                                break
                        else:
                            for val in row.values():
                                if val and REQ_ID_RX.fullmatch(val.strip()):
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
                reqs.update(REQ_ID_RX.findall(text))
    return reqs


def scan_tests(root: Path) -> dict[str, set[str]]:
    """Scan Python and Go test files for VERIFIES declarations, pytest markers, and REQ tags."""
    mapping: dict[str, set[str]] = {}
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in IGNORE_DIRS]
        for name in filenames:
            is_py_test = name.startswith("test_") and name.endswith(".py")
            is_go_test = name.endswith("_test.go")
            if not (is_py_test or is_go_test):
                continue
            fpath = Path(dirpath) / name
            rel = fpath.relative_to(root).as_posix()
            text = fpath.read_text(encoding="utf-8", errors="replace")
            found: set[str] = set()
            for block in VERIFIES_RX.findall(text):
                found.update(s.strip() for s in STRING_RX.findall(block) if REQ_ID_RX.fullmatch(s.strip()))
            found.update(s.strip() for s in PY_TEST_MARKER_RX.findall(text) if REQ_ID_RX.fullmatch(s.strip()))
            if is_go_test or not found:
                for line in text.splitlines():
                    if "//" in line or "REQ-" in line or "VERIFIES" in line:
                        found.update(REQ_ID_RX.findall(line))
            for rid in found:
                mapping.setdefault(rid, set()).add(rel)
    return mapping


def evaluate_gate(root: Path, spec_paths: list[str] | None = None) -> tuple[int, dict]:
    """Fail-closed check: every declared requirement must have >=1 linked test, and no test may cite an unknown ID."""
    declared = load_requirements(root, spec_paths)
    tested = scan_tests(root)
    missing = sorted(declared - set(tested))
    unknown = sorted(set(tested) - declared) if declared else []
    covered = sorted(declared & set(tested))
    ok = bool(declared) and not missing and not unknown
    report = {
        "declared": len(declared),
        "covered": len(covered),
        "missing": missing,
        "unknown_in_tests": unknown,
        "tests_by_req": {k: sorted(v) for k, v in sorted(tested.items())},
        "status": "PASS" if ok else "FAIL",
    }
    return (0 if ok else 1), report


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


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="archiet-guard",
        description="Archiet Guard: one test per business rule & requirements traceability gate.",
    )
    sub = parser.add_subparsers(dest="cmd", required=True)
    for name in ("check", "trace"):
        p = sub.add_parser(name, help="Verify 1:1 business-rule to test traceability.")
        p.add_argument("--root", default=".", help="Repository root (default: .)")
        p.add_argument("--spec", action="append", help="Spec file or directory (repeatable)")
        p.add_argument("--json", action="store_true", help="Emit JSON report")
    p_init = sub.add_parser("init", help="Create sample specs/business_rules.md and tests/test_req_auth_001.py.")
    p_init.add_argument("--root", default=".", help="Repository root (default: .)")

    args = parser.parse_args(argv)
    root = Path(args.root).resolve()
    if args.cmd == "init":
        return cmd_init(root)

    rc, report = evaluate_gate(root, args.spec)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"ARCHIET-GUARD: {report['covered']}/{report['declared']} requirements covered -> {report['status']}")
        if report["declared"] == 0:
            print("FAIL: no requirements found (expected specs/*.md, requirements.csv, or --spec)")
        if report["missing"]:
            print("MISSING TESTS FOR:", ", ".join(report["missing"]))
        if report["unknown_in_tests"]:
            print("UNKNOWN REQ IDS IN TESTS:", ", ".join(report["unknown_in_tests"]))
    return rc


if __name__ == "__main__":
    sys.exit(main())
