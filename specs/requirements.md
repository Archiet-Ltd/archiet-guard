# Archiet Guard requirements

Behaviours of this tool that the tests in `tests/` already assert. Each requirement is one EARS
sentence. The test files name the IDs they verify in a `VERIFIES = [...]` list.

Note for editors: the gate reads every token in this file that looks like a requirement ID
(capital letters, a hyphen, digits). Write only the IDs below, and spell out anything else
that would look like one.

## AG-001: Init scaffolds a passing sample

When `archiet-guard init` runs on an empty folder, the tool shall create one sample requirement
and one Python test that verifies it, so that the gate then reports one declared, one covered and
status PASS with exit code 0.

Verified by: `tests/test_cli.py::test_init_and_pass`

## AG-002: Declared requirement without a test fails closed

If a declared requirement has no linked test, contract or valid waiver, then the gate shall exit
with code 1, report status FAIL, and list that requirement ID under `missing`.

Verified by: `tests/test_cli.py::test_missing_test_fails_closed`,
`tests/test_rattle_scan.py::test_t2_untagged_requirement_missing`

## AG-003: Go, Python and TypeScript test tags count as coverage

When a requirement ID appears in a `//` comment in a Go `_test.go` file, in a `VERIFIES` list in a
Python `test_*.py` file, or after `Req:` in a TypeScript `.test.ts` file, the gate shall count that
requirement as covered.

Verified by: `tests/test_cli.py::test_go_python_and_typescript_traceability_pass`

## AG-004: JSON model acceptance criteria are declared requirements

When a spec path given to the gate is a JSON model with an `acceptance_criteria` list, the gate
shall declare the `id` of each entry as a requirement.

Verified by: `tests/test_cli.py::test_json_model_acceptance_criteria_supported`

## AG-005: Approved, unexpired waivers excuse a missing test

When `archiet-guard-waivers.json` lists a declared requirement with an `approved_by` value and an
`expires` date not in the past, the gate shall not report that requirement as missing and shall
list it under `waived`.

Verified by: `tests/test_cli.py::test_waivers_markdown_and_sarif_output`

## AG-006: Markdown matrix marks waived requirements

When the gate report is rendered as a Markdown traceability matrix, the tool shall show each
waived requirement in a row with status **WAIVED**.

Verified by: `tests/test_cli.py::test_waivers_markdown_and_sarif_output`

## AG-007: SARIF output uses version 2.1.0

When the gate report is rendered as SARIF, the tool shall emit a document whose `version` is
`2.1.0`.

Verified by: `tests/test_cli.py::test_waivers_markdown_and_sarif_output`

## AG-008: Validate refuses overlapping rule kinds without precedence

If a JSON model has an entity with more than one rule kind and declares no `refusal_precedence`,
then `archiet-guard validate` shall exit with code 1 and report an error that names
`refusal_precedence`.

Verified by: `tests/test_cli.py::test_validate_catches_missing_precedence_and_passes_with_precedence`

## AG-009: Validate passes a model with precedence

When a JSON model declares `refusal_precedence` and has no other schema error,
`archiet-guard validate` shall exit with code 0 and report status PASS.

Verified by: `tests/test_cli.py::test_validate_catches_missing_precedence_and_passes_with_precedence`

## AG-010: Rattle contract tagged by a comment above the fn counts

When a requirement ID is in a `//` comment directly above a Rattle `fn` whose signature has a
`requires` or `ensures` clause, with only blank lines or `#[...]` attributes between them, the
gate shall count that requirement as covered.

Verified by: `tests/test_rattle_scan.py::test_t1_tagged_contract_passes`,
`tests/test_rattle_scan.py::test_attribute_and_blank_line_between_comment_and_fn_allowed`

## AG-011: Rattle comment inside the signature counts

When a requirement ID is in a `//` comment between a Rattle `fn` line and its contract clause,
before the body opens, the gate shall count that requirement as covered.

Verified by: `tests/test_rattle_scan.py::test_t1_comment_between_signature_and_contract`

## AG-012: Unknown IDs in tests fail the gate

If a test or contract cites a requirement ID that no spec declares, then the gate shall exit with
code 1 and list that ID under `unknown_in_tests`.

Verified by: `tests/test_rattle_scan.py::test_t3_unknown_id_fails`

## AG-013: IDs inside Rattle string literals never count

If a requirement ID appears in a Rattle file only inside a string literal, including after a `//`
inside the string, then the gate shall not count that requirement as covered.

Verified by: `tests/test_rattle_scan.py::test_t4_id_only_in_string_fails`,
`tests/test_rattle_scan.py::test_t4_comment_marker_inside_string_is_not_a_comment`

## AG-014: A tag on an uncontracted fn does not borrow a later contract

If a requirement ID is in a comment above a Rattle `fn` that has no `requires` or `ensures`
clause, then the gate shall not count that requirement as covered, even when a later `fn` in the
same file has a contract.

Verified by: `tests/test_rattle_scan.py::test_tag_on_uncontracted_fn_does_not_borrow_next_fn_contract`

## AG-015: Comments inside a Rattle body never count

If a requirement ID appears only in a comment inside the body of a contracted Rattle `fn`, then
the gate shall not count that requirement as covered.

Verified by: `tests/test_rattle_scan.py::test_comment_inside_contracted_body_does_not_count`

## AG-016: Python coverage is unchanged without Rattle files

When a repository has no `.rt` files, the gate shall cover a requirement from a Python `VERIFIES`
list, map that ID to the test file path in `tests_by_req`, and report the requirement as missing
when no test cites it.

Verified by: `tests/test_rattle_scan.py::test_t5_no_rt_files_unchanged`

## AG-017: Python tests and Rattle contracts cover together

When some requirements are covered by Python `VERIFIES` lists and others by Rattle contracts in
the same repository, the gate shall count both kinds of coverage and report status PASS.

Verified by: `tests/test_rattle_scan.py::test_py_test_still_covers_alongside_rt`

## AG-018: A requirement ID declared more than once fails the gate

If a requirement ID is declared more than once across the spec files, as a heading, an `ID:` line,
a CSV row or a JSON list item, then the gate shall exit with code 1, report status FAIL, and list
that ID under `duplicate_ids`, even when the ID is covered or waived.

Verified by: `tests/test_duplicate_ids.py::TestDuplicateIds`

## AG-019: The ears command checks requirement sentences

When `archiet-guard ears` reads a file of `ID: sentence` lines, the tool shall exit with code 1 and
print the ID and reason of each line that lacks an ID, does not follow an EARS pattern containing
`shall`, or has a vague word and no number, and shall otherwise exit with code 0.

Verified by: `tests/test_ears.py::TestEars`
