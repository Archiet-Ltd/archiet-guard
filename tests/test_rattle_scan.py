"""Rattle (.rt) scanning cases T1-T5 for B-AG-RATTLE-1."""
import tempfile
import unittest
from pathlib import Path

from archiet_guard.cli import evaluate_gate

# IDs are assembled from parts so the tool's own gate does not read them in this file.
PAY1 = "-".join(["REQ", "PAY", "001"])
PAY2 = "-".join(["REQ", "PAY", "002"])
PAY9 = "-".join(["REQ", "PAY", "009"])

# Requirements in specs/requirements.md that this file verifies.
VERIFIES = ["AG-002", "AG-010", "AG-011", "AG-012", "AG-013", "AG-014", "AG-015", "AG-016", "AG-017"]


def _repo(specs: list[str], rt: str | None, extra: dict[str, str] | None = None):
    tmp = tempfile.TemporaryDirectory()
    root = Path(tmp.name)
    (root / "specs").mkdir()
    (root / "specs" / "rules.md").write_text("\n".join(f"## {s}" for s in specs) + "\n", encoding="utf-8")
    if rt is not None:
        (root / "src").mkdir()
        (root / "src" / "pay.rt").write_text(rt, encoding="utf-8")
    for rel, body in (extra or {}).items():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text(body, encoding="utf-8")
    return root, tmp


def _rt(comment_id: str, in_comment: bool = True) -> str:
    if in_comment:
        head = f"// {comment_id}: amount must be positive\n"
        body_note = ""
    else:
        head = ""
        body_note = f'    let label = "{comment_id}"\n'
    return (
        head
        + "fn pay(amount: Int) -> Int\n"
        + "requires { amount > 0 }\n"
        + "ensures { result >= amount }\n"
        + "{\n"
        + body_note
        + "    amount\n"
        + "}\n"
    )


class RattleScanTests(unittest.TestCase):
    def _gate(self, specs, rt, extra=None):
        root, tmp = _repo(specs, rt, extra)
        self.addCleanup(tmp.cleanup)
        return evaluate_gate(root)

    def test_t1_tagged_contract_passes(self):
        rc, rep = self._gate([PAY1], _rt(PAY1))
        self.assertEqual(rc, 0)
        self.assertEqual(rep["status"], "PASS")
        self.assertEqual(rep["covered"], 1)

    def test_t1_comment_between_signature_and_contract(self):
        rt = f"fn pay(a: Int) -> Int\n// {PAY1}\nrequires {{ a > 0 }}\n{{\n    a\n}}\n"
        rc, rep = self._gate([PAY1], rt)
        self.assertEqual(rep["status"], "PASS")
        self.assertEqual(rep["covered"], 1)

    def test_t2_untagged_requirement_missing(self):
        rc, rep = self._gate([PAY1, PAY2], _rt(PAY1))
        self.assertEqual(rc, 1)
        self.assertEqual(rep["status"], "FAIL")
        self.assertEqual(rep["missing"], [PAY2])

    def test_t3_unknown_id_fails(self):
        rt = f"// {PAY9}\n" + _rt(PAY1)
        rc, rep = self._gate([PAY1], rt)
        self.assertEqual(rc, 1)
        self.assertEqual(rep["unknown_in_tests"], [PAY9])

    def test_t4_id_only_in_string_fails(self):
        rc, rep = self._gate([PAY1], _rt(PAY1, in_comment=False))
        self.assertEqual(rc, 1)
        self.assertEqual(rep["missing"], [PAY1])
        self.assertEqual(rep["covered"], 0)

    def test_t4_comment_marker_inside_string_is_not_a_comment(self):
        rt = f'fn f(a: Int) -> Int\nrequires {{ a > 0 }}\n{{\n    let s = "// {PAY1}"\n    a\n}}\n'
        rc, rep = self._gate([PAY1], rt)
        self.assertEqual(rep["missing"], [PAY1])

    def test_tag_on_uncontracted_fn_does_not_borrow_next_fn_contract(self):
        rt = (
            f"// {PAY1}\n"
            "fn plain(a: Int) -> Int\n"
            "{\n    a\n}\n"
            "fn pay(a: Int) -> Int\n"
            "requires { a > 0 }\n"
            "{\n    a\n}\n"
        )
        rc, rep = self._gate([PAY1], rt)
        self.assertEqual(rc, 1)
        self.assertEqual(rep["missing"], [PAY1])

    def test_comment_inside_contracted_body_does_not_count(self):
        rt = (
            "fn pay(a: Int) -> Int\n"
            "requires { a > 0 }\n"
            "{\n"
            f"    // {PAY1}\n"
            "    a\n}\n"
        )
        rc, rep = self._gate([PAY1], rt)
        self.assertEqual(rc, 1)
        self.assertEqual(rep["missing"], [PAY1])

    def test_attribute_and_blank_line_between_comment_and_fn_allowed(self):
        rt = f"// {PAY1}\n\n#[inline]\nfn pay(a: Int) -> Int\nrequires {{ a > 0 }}\n{{\n    a\n}}\n"
        rc, rep = self._gate([PAY1], rt)
        self.assertEqual(rep["status"], "PASS")

    def test_t5_no_rt_files_unchanged(self):
        py = f'VERIFIES = ["{PAY1}"]\n'
        rc, rep = self._gate([PAY1], None, {"tests/test_pay.py": py})
        self.assertEqual(rc, 0)
        self.assertEqual(rep["covered"], 1)
        self.assertEqual(rep["tests_by_req"], {PAY1: ["tests/test_pay.py"]})
        rc2, rep2 = self._gate([PAY1], None)
        self.assertEqual(rc2, 1)
        self.assertEqual(rep2["missing"], [PAY1])

    def test_py_test_still_covers_alongside_rt(self):
        py = f'VERIFIES = ["{PAY2}"]\n'
        rc, rep = self._gate([PAY1, PAY2], _rt(PAY1), {"tests/test_pay.py": py})
        self.assertEqual(rep["status"], "PASS")
        self.assertEqual(rep["covered"], 2)


if __name__ == "__main__":
    unittest.main()
