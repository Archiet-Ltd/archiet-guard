"""Tests for Archiet Guard open-core traceability gate."""
import json
import tempfile
import unittest
from pathlib import Path

from archiet_guard.cli import cmd_init, evaluate_gate, format_markdown_matrix, format_sarif, validate_model

# Requirements in specs/requirements.md that this file verifies.
VERIFIES = ["AG-001", "AG-002", "AG-003", "AG-004", "AG-005", "AG-006", "AG-007", "AG-008", "AG-009"]


def _verifies_line(rid: str) -> str:
    """Python test marker text for a fixture file. Built at runtime so the tool's own gate
    does not read the fixture's ID as a requirement of this repository."""
    return f'VERIFIES = ["{rid}"]\n'


class TestArchietGuardCLI(unittest.TestCase):
    def test_init_and_pass(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.assertEqual(cmd_init(root), 0)
            rc, report = evaluate_gate(root)
            self.assertEqual(rc, 0)
            self.assertEqual(report["status"], "PASS")
            self.assertEqual(report["declared"], 1)
            self.assertEqual(report["covered"], 1)

    def test_missing_test_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "specs").mkdir()
            (root / "specs" / "rules.md").write_text("## REQ-PAY-001\n## REQ-PAY-002\n", encoding="utf-8")
            (root / "tests").mkdir()
            (root / "tests" / "test_pay.py").write_text(_verifies_line("REQ-PAY-001"), encoding="utf-8")
            rc, report = evaluate_gate(root)
            self.assertEqual(rc, 1)
            self.assertEqual(report["missing"], ["REQ-PAY-002"])

    def test_go_python_and_typescript_traceability_pass(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "specs").mkdir()
            (root / "specs" / "rules.md").write_text("REQ-GO-001\nREQ-PY-002\nREQ-TS-003\n", encoding="utf-8")
            (root / "pkg").mkdir()
            (root / "pkg" / "auth_test.go").write_text("// REQ-GO-001\nfunc TestAuth(t *testing.T) {}\n", encoding="utf-8")
            (root / "tests").mkdir()
            (root / "tests" / "test_py.py").write_text(_verifies_line("REQ-PY-002"), encoding="utf-8")
            (root / "web").mkdir()
            (root / "web" / "checkout.test.ts").write_text("// Req: REQ-TS-003\ntest('ok', () => {})\n", encoding="utf-8")
            rc, report = evaluate_gate(root)
            self.assertEqual(rc, 0)
            self.assertEqual(report["covered"], 3)

    def test_json_model_acceptance_criteria_supported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            model = root / "model.json"
            model.write_text(json.dumps({"acceptance_criteria": [{"id": "CAPMAP-AC-01"}]}), encoding="utf-8")
            (root / "tests").mkdir()
            (root / "tests" / "test_capmap.py").write_text(_verifies_line("CAPMAP-AC-01"), encoding="utf-8")
            rc, report = evaluate_gate(root, ["model.json"])
            self.assertEqual(rc, 0)
            self.assertEqual(report["covered"], 1)

    def test_waivers_markdown_and_sarif_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "specs").mkdir()
            (root / "specs" / "rules.md").write_text("REQ-W-001\nREQ-W-002\n", encoding="utf-8")
            (root / "tests").mkdir()
            (root / "tests" / "test_w.py").write_text(_verifies_line("REQ-W-001"), encoding="utf-8")
            (root / "archiet-guard-waivers.json").write_text(
                json.dumps({"waivers": [{"id": "REQ-W-002", "approved_by": "CTO", "expires": "2099-12-31"}]}),
                encoding="utf-8",
            )
            rc, report = evaluate_gate(root)
            self.assertEqual(rc, 0)
            self.assertEqual(report["waived"], ["REQ-W-002"])
            md = format_markdown_matrix(report)
            self.assertIn("| `REQ-W-002` | **WAIVED** |", md)
            sarif = format_sarif(report)
            self.assertEqual(sarif["version"], "2.1.0")

    def test_validate_catches_missing_precedence_and_passes_with_precedence(self):
        ex = Path(__file__).resolve().parent.parent / "examples"
        rc_base, res_base = validate_model(ex / "business-base.json")
        self.assertEqual(rc_base, 1)
        self.assertTrue(any("refusal_precedence" in e for e in res_base["errors"]))
        rc_prec, res_prec = validate_model(ex / "business-with-precedence.json")
        self.assertEqual(rc_prec, 0)
        self.assertEqual(res_prec["status"], "PASS")


if __name__ == "__main__":
    unittest.main()
