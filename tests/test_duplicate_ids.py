"""Tests that one ID declared more than once fails the gate (duplicate_ids)."""
import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from archiet_guard.cli import evaluate_gate, main

# Requirements in specs/requirements.md that this file verifies.
VERIFIES = ["AG-018"]


def _rid(n: int, stem: str = "DUP") -> str:
    """Fixture requirement ID, built at runtime so the tool's own gate does not read it
    as a requirement of this repository."""
    return "-".join(["REQ", stem, "%03d" % n])


def _verifies_line(*rids: str) -> str:
    """Python test marker text for a fixture file, built at runtime."""
    return "VERIFIES = [%s]\n" % ", ".join('"%s"' % r for r in rids)


class _Repo:
    """Temporary repository with spec files and one test file that covers the given IDs."""

    def __init__(self, files: dict, covers: list):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        for rel, text in files.items():
            p = self.root / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text, encoding="utf-8")
        if covers:
            (self.root / "tests").mkdir(exist_ok=True)
            (self.root / "tests" / "test_cover.py").write_text(_verifies_line(*covers), encoding="utf-8")

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self._tmp.cleanup()


class TestDuplicateIds(unittest.TestCase):
    def assert_duplicate(self, files: dict, ids: list, covers: list | None = None):
        covers = ids if covers is None else covers
        with _Repo(files, covers) as repo:
            rc, report = evaluate_gate(repo.root)
        self.assertEqual(rc, 1, report)
        self.assertEqual(report["status"], "FAIL")
        self.assertEqual(report["duplicate_ids"], sorted(ids))

    def assert_clean(self, files: dict, covers: list):
        with _Repo(files, covers) as repo:
            rc, report = evaluate_gate(repo.root)
        self.assertEqual(report["duplicate_ids"], [], report)
        self.assertEqual(rc, 0, report)
        self.assertEqual(report["status"], "PASS")

    def test_heading_twice_same_file(self):
        a = _rid(1)
        self.assert_duplicate({"specs/r.md": f"## {a}\nfirst\n\n## {a}\nsecond\n"}, [a])

    def test_heading_with_colon_and_levels_twice(self):
        a = _rid(1)
        self.assert_duplicate({"specs/r.md": f"# {a}: First\n\n### {a}: Second\n"}, [a])

    def test_heading_in_two_files(self):
        a = _rid(1)
        self.assert_duplicate({"specs/one.md": f"## {a}\n", "specs/two.md": f"## {a}: again\n"}, [a])

    def test_txt_heading_twice(self):
        a = _rid(1)
        self.assert_duplicate({"specs/one.txt": f"## {a}\n", "specs/two.md": f"## {a}\n"}, [a])

    def test_id_colon_line_twice(self):
        a = _rid(1)
        self.assert_duplicate({"specs/r.md": f"{a}: first rule\n{a}: second rule\n"}, [a])

    def test_list_marker_lines_twice(self):
        a, b = _rid(1), _rid(2)
        self.assert_duplicate(
            {"specs/r.md": f"- {a}: first\n- {a}: second\n* {b}: first\n* {b}: second\n"}, [a, b]
        )

    def test_dash_and_star_markers_count_together(self):
        a = _rid(1)
        self.assert_duplicate({"specs/r.md": f"- {a}: first\n* {a}: second\n"}, [a])

    def test_id_colon_line_in_two_files(self):
        a = _rid(1)
        self.assert_duplicate({"specs/one.md": f"{a}: x\n", "specs/two.md": f"- {a}: y\n"}, [a])

    def test_csv_row_twice_same_file(self):
        a = _rid(1)
        csv_text = f"id,title\n{a},first\n{a},second\n"
        self.assert_duplicate({"requirements.csv": csv_text}, [a])

    def test_csv_row_in_two_files(self):
        a = _rid(1)
        self.assert_duplicate(
            {"specs/one.csv": f"id,title\n{a},first\n", "specs/two.csv": f"req_id,title\n{a},second\n"}, [a]
        )

    def test_json_item_twice_same_list(self):
        a = _rid(1)
        data = {"acceptance_criteria": [{"id": a}, {"id": a}]}
        self.assert_duplicate({"specs/model.json": json.dumps(data)}, [a])

    def test_json_item_in_requirements_and_rules_lists(self):
        a, b = _rid(1), _rid(2)
        data = {"requirements": [{"id": a}, {"id": b}], "rules": [{"id": a}]}
        self.assert_duplicate({"specs/model.json": json.dumps(data)}, [a])
        data2 = {"requirements": [{"id": b}], "acceptance_criteria": [{"id": b}]}
        self.assert_duplicate({"specs/model.json": json.dumps(data2)}, [b])

    def test_json_item_in_two_files(self):
        a = _rid(1)
        one = json.dumps({"rules": [{"id": a}]})
        two = json.dumps({"requirements": [{"id": a}]})
        self.assert_duplicate({"specs/one.json": one, "specs/two.json": two}, [a])

    def test_duplicate_ids_sorted_and_listed_once(self):
        a, b, c = _rid(1), _rid(2), _rid(3)
        text = f"## {c}\n## {c}\n## {c}\n## {a}\n## {a}\n## {b}\n"
        self.assert_duplicate({"specs/r.md": text}, [a, c], covers=[a, b, c])

    def test_duplicate_fails_even_when_every_id_is_covered(self):
        a = _rid(1)
        with _Repo({"specs/r.md": f"## {a}\n## {a}\n"}, [a]) as repo:
            rc, report = evaluate_gate(repo.root)
        self.assertEqual(report["missing"], [])
        self.assertEqual(report["unknown_in_tests"], [])
        self.assertEqual(rc, 1)
        self.assertEqual(report["status"], "FAIL")

    def test_waiver_does_not_excuse_duplicate(self):
        a = _rid(1)
        files = {
            "specs/r.md": f"## {a}\n## {a}\n",
            "archiet-guard-waivers.json": json.dumps(
                {"waivers": [{"id": a, "approved_by": "CTO", "expires": "2099-12-31"}]}
            ),
        }
        with _Repo(files, []) as repo:
            rc, report = evaluate_gate(repo.root)
        self.assertEqual(report["missing"], [])
        self.assertEqual(report["waived"], [a])
        self.assertEqual(rc, 1)
        self.assertEqual(report["status"], "FAIL")
        self.assertEqual(report["duplicate_ids"], [a])

    def test_no_duplicates_key_present_and_empty(self):
        a, b = _rid(1), _rid(2)
        self.assert_clean({"specs/r.md": f"## {a}\ntext\n\n## {b}\ntext\n"}, [a, b])

    def test_key_present_when_gate_fails_for_other_reason(self):
        a = _rid(1)
        with _Repo({"specs/r.md": f"## {a}\n"}, []) as repo:
            rc, report = evaluate_gate(repo.root)
        self.assertEqual(rc, 1)
        self.assertIn("duplicate_ids", report)
        self.assertEqual(report["duplicate_ids"], [])

    def test_prose_mentions_are_not_duplicates(self):
        a = _rid(1)
        text = f"## {a}\nThe rule {a} applies here, and {a} applies there.\nSee {a} again.\n"
        self.assert_clean({"specs/r.md": text}, [a])

    def test_cross_reference_mid_line_is_not_a_duplicate(self):
        a, b = _rid(1), _rid(2)
        text = f"## {a}\n## {b}\nThis refines {a} and depends on {b}: see above.\nNote {a}: mid-line.\n"
        self.assert_clean({"specs/r.md": text}, [a, b])

    def test_table_rows_are_not_duplicates(self):
        a = _rid(1)
        text = f"## {a}\n\n| ID | Note |\n| --- | --- |\n| {a} | one |\n| {a} | two |\n"
        self.assert_clean({"specs/r.md": text}, [a])

    def test_heading_followed_by_id_line_is_one_requirement(self):
        a = _rid(1)
        text = f"## {a}\n{a}: The system shall do the thing.\n"
        self.assert_clean({"specs/r.md": text}, [a])

    def test_heading_then_list_item_id_line_is_one_requirement(self):
        a = _rid(1)
        text = f"## {a}: Title\n- {a}: The system shall do the thing.\n"
        self.assert_clean({"specs/r.md": text}, [a])

    def test_csv_and_json_distinct_ids_are_clean(self):
        a, b = _rid(1), _rid(2)
        files = {
            "specs/r.csv": f"id,title\n{a},one\n",
            "specs/m.json": json.dumps({"rules": [{"id": b}]}),
        }
        self.assert_clean(files, [a, b])

    def test_cli_text_output_names_duplicate_id(self):
        a = _rid(7)
        with _Repo({"specs/r.md": f"## {a}\n## {a}\n"}, [a]) as repo:
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = main(["check", "--root", str(repo.root)])
        self.assertEqual(rc, 1)
        out = buf.getvalue()
        self.assertIn("FAIL", out)
        self.assertIn(a, out)
        self.assertTrue(
            any(a in line and "DUPLICATE" in line.upper() for line in out.splitlines()), out
        )


if __name__ == "__main__":
    unittest.main()
