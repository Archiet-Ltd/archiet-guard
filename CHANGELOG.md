# Changelog — Archiet Guard

All notable changes to the open-core `archiet-guard` repository are documented in this file.

## [0.1.2]

### Added
- A requirement ID declared more than once now fails the gate (`duplicate_ids` in the report, `DUPLICATE REQ IDS:` in text output, and in markdown and SARIF output).

## [0.1.1]

### Added
- Reads Rattle `.rt` files and links requirement IDs to functions with `requires`/`ensures`.

### Changed
- Package description and project URLs (Homepage, Documentation) now point to the GitHub repository.

## [0.1.0] - 2026-12-19

### Added
- **Open-Core CLI (`archiet-guard`):** `init`, `check`, and `trace` commands enforcing 1-to-1 business-rule to test traceability (`VERIFIES = [...]`, `@pytest.mark.traceability`, Go `// REQ-...`) with deterministic `--json` CI audit output.
- **CI & Git Hooks:** `.github/workflows/archiet-guard.yml`, `hooks/pre-commit`, and `hooks/pre-push`.
- **Enterprise Domain Examples (`8` models):** Order-to-Cash (`business-with-precedence.json`, `business-base.json`), Procurement (`procurement-model.json`), Insurance Claims (`claims-model.json`), Data Quality (`dq-model.json`), Cloud Platform Security (`platform-model.json`), Regulated Systems (`device-model.json`), and AI Browser Agent Safety (`browser-model.json`).
- **Standards & Specification Docs:** `docs/rule-form.md`, `docs/ears-grammar.md` (+ EARS examples), and `standards/` checksums (`NASA NPR 7123.1`, `ArchiMate`, `BPMN`, `DMN`, `IFML`).
- **Governance & Security:** Apache-2.0 `LICENSE`, `SECURITY.md` (zero-telemetry / offline CI guarantee, `support@archiet.ai`), `CONTRIBUTING.md`, `llms.txt`, and `benchmarks/VERIFIED-EVIDENCE-2026-12-19.md`.
