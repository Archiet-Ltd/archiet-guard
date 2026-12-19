# Archiet Guard — Verified Evidence Summary (`2026-12-19`)

Non-enabling summary of Archiet LTD's internal self-build verification baseline (`2026-12-19`):

| Check | Result | Scope |
| :--- | :--- | :--- |
| `guard.py nasa-evidence` | **149 / 149 PASS** (`0` fail, `0` undeclared) | Self-build requirement matrix |
| `guard.py nasa-check` | **47 / 47 products hold** (`0` gaps) | NASA NPR 7123.1 `P01`–`P17` |
| `tests/defects.sh` | **11 / 11 fixtures pass** | Defect generation + counterfactual switch-off |
| `self-check and fixed-defect tests` | **70 / 70 PASS** (`8/8` suites) | Guard & cockpit verification |
| `self-build controls` | **24 / 24 PASS** | Policy & release gates |

For enterprise audits and deterministic multi-stack generation (`Python`, `Go`, `SQL`, `OPA/Rego`), visit [https://ifiok.archiet.ai/guard](https://ifiok.archiet.ai/guard).
