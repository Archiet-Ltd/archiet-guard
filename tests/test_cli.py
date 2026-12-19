"""Tests for Archiet Guard open-core traceability gate."""
import json
import tempfile
import unittest
from pathlib import Path

from archiet_guard.cli import cmd_init, evaluate_gate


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
            (root / "tests" / "test_pay.py").write_text('VERIFIES = ["REQ-PAY-001"]\n', encoding="utf-8")
            rc, report = evaluate_gate(root)
            self.assertEqual(rc, 1)
            self.assertEqual(report["missing"], ["REQ-PAY-002"])

    def test_go_and_python_traceability_pass(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "specs").mkdir()
            (root / "specs" / "rules.md").write_text("REQ-GO-001\nREQ-PY-002\n", encoding="utf-8")
            (root / "pkg").mkdir()
            (root / "pkg" / "auth_test.go").write_text("// REQ-GO-001\nfunc TestAuth(t *testing.T) {}\n", encoding="utf-8")
            (root / "tests").mkdir()
            (root / "tests" / "test_py.py").write_text('VERIFIES = ["REQ-PY-002"]\n', encoding="utf-8")
            rc, report = evaluate_gate(root)
            self.assertEqual(rc, 0)
            self.assertEqual(report["covered"], 2)

    def test_json_model_acceptance_criteria_supported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            model = root / "model.json"
            model.write_text(json.dumps({"acceptance_criteria": [{"id": "CAPMAP-AC-01"}]}), encoding="utf-8")
            (root / "tests").mkdir()
            (root / "tests" / "test_capmap.py").write_text('VERIFIES = ["CAPMAP-AC-01"]\n', encoding="utf-8")
            rc, report = evaluate_gate(root, ["model.json"])
            self.assertEqual(rc, 0)
            self.assertEqual(report["covered"], 1)


if __name__ == "__main__":
    unittest.main()
