"""Verification tests for the archiet-guard ears command."""
import tempfile
import unittest
from pathlib import Path

from archiet_guard.cli import check_ears_file, main

VERIFIES = ["AG-019"]

CASES = [
    ("REQ-A-001", "When a user submits an order, the system shall record it.", True),
    ("REQ-A-002", "If an order has no address, then the system shall refuse it.", True),
    ("REQ-A-003", "The system shall respond quickly.", False),
    ("REQ-A-004", "Orders must be fast.", False),
    ("REQ-A-005", "While an order is draft, the system shall refuse shipment.", True),
    ("REQ-A-006", "The system shall respond within 2 seconds.", True),
]


class TestEars(unittest.TestCase):
    def _run(self, text: str):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "reqs.txt"
            p.write_text(text, encoding="utf-8")
            return check_ears_file(p), main(["ears", str(p)])

    def test_each_line(self):
        for rid, sentence, ok in CASES:
            with self.subTest(rid=rid):
                failures, rc = self._run(f"{rid}: {sentence}\n")
                self.assertEqual(failures == [], ok)
                self.assertEqual(rc, 0 if ok else 1)
                if not ok:
                    self.assertEqual(failures[0][0], rid)

    def test_all_lines_together(self):
        text = "# comment\n\n" + "\n".join(f"{r}: {s}" for r, s, _ in CASES) + "\n"
        failures, rc = self._run(text)
        self.assertEqual([f[0] for f in failures], ["REQ-A-003", "REQ-A-004"])
        self.assertEqual(rc, 1)


if __name__ == "__main__":
    unittest.main()
