# Archiet Guard — Model-Based Systems Engineering (MBSE) Gate for AI Code

[![CI](https://github.com/Archiet-Ltd/archiet-guard/actions/workflows/ci.yml/badge.svg)](https://github.com/Archiet-Ltd/archiet-guard/actions/workflows/ci.yml)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-blue.svg)](LICENSE)

![Archiet Guard Demo](demos/archiet-guard-demo.gif)

**Anthropic Rattle proves program code; [Archiet Guard](https://ifiok.archiet.ai/guard) (by Archiet LTD, makers of [Ifiok](https://ifiok.archiet.ai)) proves business rules.** Going beyond prompt-based spec-driven development, `archiet-guard` brings **Model-Based Systems Engineering (MBSE)** to AI-built software—enforcing a strict 1-to-1 link (`VERIFIES`) between every business requirement and its verification tests across **Python**, **Go**, and **TypeScript/Jest** repositories so pull requests cannot merge if a rule is untested or silently omitted.

---

## Rattle vs. Archiet Guard

| Dimension | Anthropic Rattle (Apache 2.0) | Archiet Guard (`archiet-guard`) |
| :--- | :--- | :--- |
| **Primary Question** | Does this function satisfy code-level formal contracts (`requires` / `ensures`)? | Does this repository enforce **every stated business rule** end-to-end? |
| **Unit of Proof** | Program functions & compiler proofs (AnTT) | **One test per business rule** (`VERIFIES`) + CI release gate |
| **Languages** | Experimental Rattle language | **Python & Go** CI gate (open-core); **6 targets** via [Ifiok](https://ifiok.archiet.ai/guard) |
| **Traceability** | Code proof obligations | Spec-to-code-to-test matrix + deterministic CI JSON audit artifact |

---

## 30-Second Quickstart

```bash
pip install git+https://github.com/Archiet-Ltd/archiet-guard.git
archiet-guard init
archiet-guard check --root .
```

### Example: Enforcing One Test Per Business Rule in Python & Go

1. Declare rules in `specs/business_rules.md`:
   ```markdown
   ## REQ-AUTH-001: Minimum Password Length
   Passwords MUST be at least 12 characters long.
   ```
2. Link the dedicated test (`tests/test_req_auth_001.py` or `pkg/auth_test.go` with `// REQ-AUTH-001`):
   ```python
   VERIFIES = ["REQ-AUTH-001"]
   ```
3. Gate every PR in GitHub Actions (`.github/workflows/archiet-guard.yml`):
   ```yaml
   - run: archiet-guard check --root .
   ```
   If any rule in `specs/`, `requirements.csv`, or model JSON has no matching test—or a test cites an unknown ID—`archiet-guard check` exits `1` and blocks merge.

---

## Screenshots (Real Runs at 1440 px)

| Run Overview | Gate & Requirement Matrix |
| :---: | :---: |
| ![Run Overview](screenshots/overview.png) | ![Gate Matrix](screenshots/gate.png) |
| *Rule-by-rule check summary (`examples/business-base.json`)* | *Each rule located on its exact enforcement line and paired with its test* |

| Verification Proof | Blocked Release (Gap Caught) |
| :---: | :---: |
| ![Verification Proof](screenshots/switchoff.png) | ![Blocked Release](screenshots/blocked.png) |
| *Each rule verified independently against its own test* | *Release blocked automatically when a rule has an open gap* |

| Rules as Controlled Sentences | CLI Output |
| :---: | :---: |
| ![Sentences](screenshots/sentences.png) | ![CLI Output](screenshots/cli.png) |
| *EARS controlled-sentence view (`docs/ears-grammar.md`)* | *Command-line gate summary* |

| Assurance Case | AI Browser Agent Side Panel & Refusal |
| :---: | :---: |
| ![Assurance Case](screenshots/case.png) | ![Side Panel](screenshots/panel.png) ![Page Refusal](screenshots/page.png) |
| *Step-by-step assurance case linking goals to evidence and gaps* | *Every browser action checked before reaching the page; forbidden field refused* |

---

## Architecture & Zero-Exfiltration CI Gate

`archiet-guard` executes **100% locally** inside your own CI runner (`0` outbound network calls, `0` telemetry — see [SECURITY.md](SECURITY.md)):

```mermaid
flowchart LR
    S["Specs / Models<br/>(specs/*.md, requirements.csv, *.json)"] --> G["archiet-guard check"]
    T["Python & Go Tests<br/>(VERIFIES = [...] / // REQ-...)"] --> G
    G -->|100% 1:1 Covered| P["PASS + JSON Audit Artifact<br/>(--json)"]
    G -->|Missing or Unknown ID| F["FAIL (Exit 1)<br/>Block PR Merge"]
```

### CI Audit Artifact (`--json`)

```bash
archiet-guard check --root . --json
```

Emits a deterministic JSON compliance record (`declared`, `covered`, `missing`, `unknown_in_tests`, `tests_by_req`, `status`) suitable for PR evidence packs and internal audit trails. See [CONTRIBUTING.md](CONTRIBUTING.md) and [examples/](examples/README.md).

---

## Multi-Layer Enforcement Targets (Hosted Platform)

While the open-core `archiet-guard` CLI gates Python and Go pull requests in your own CI runner, the full **Ifiok / Archiet Guard** platform compiles declarative MBSE models across six enforcement layers—declaring explicitly what each layer can and cannot enforce:

| Target Layer | Enforces | Cannot Enforce (Declared with Reason) |
| :--- | :--- | :--- |
| **Backend (Python / Go)** | All rules, state transitions, roles, totals, and audit logs | — |
| **Database (SQL triggers)** | Record, link, and field-comparison rules | Actor identity, read-hiding rules |
| **AI-Agent Gateway / OPA** | Role rules and call-payload rules before execution | Cross-record history, running totals, linked records |
| **Import Pipeline** | Create-time rules and daily totals | Status transitions, workflow steps, reads |
| **Smart Contract (Solidity)** | Lifecycles, roles, history, deadlines, watchdog views | Read hiding (public ledger visibility) |
| **Browser Page Executor** | Classifies page elements against the model before any action | — |

---

## Controlled EARS Sentences (`docs/ears-grammar.md`)

Every rule in `examples/` maps cleanly to plain-English EARS sentences ([full grammar](docs/ears-grammar.md) and [domain examples](docs/ears-examples/)):
* `examples/business-with-precedence.json` ↔ `docs/ears-examples/order-to-cash.ears.txt`
* `examples/claims-model.json` ↔ `docs/ears-examples/claims.ears.txt`
* `examples/dq-model.json` ↔ `docs/ears-examples/dq.ears.txt`

---

## Known Limits & Trust Boundaries

* **Traceability vs. Execution:** The open-core `archiet-guard check` CLI verifies 1-to-1 requirement-to-test mapping (`VERIFIES`) and CI gating; run your language test suite (`unittest` / `pytest` / `go test`) alongside it in CI to verify runtime test pass/fail.
* **Unbounded Liveness & Timing:** Rules that something must *eventually* happen with no bound, timing races, and performance SLAs are not entry-point refusals; bounded versions (*"within N days, or raise an alarm"*) are supported.
* **Browser Execution Boundary:** In browser-agent deployments, guarantees hold from the guard executor inward; a modified browser or bypassed extension falls outside the guard boundary.

---

## More from Archiet LTD

`archiet-guard` (Apache 2.0) gives you the open-source CI traceability gate for existing Python and Go repositories.

For specification-driven multi-stack application generation with requirement-to-code traceability, see **[https://ifiok.archiet.ai/guard](https://ifiok.archiet.ai/guard)**, **[https://ifiok.archiet.ai/vs/rattle](https://ifiok.archiet.ai/vs/rattle)**, and **[https://ifiok.archiet.ai/pricing](https://ifiok.archiet.ai/pricing)**.
