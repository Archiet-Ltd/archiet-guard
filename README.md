# Archiet Guard

**Which of your requirements has no test or contract? Find out in CI.**

[![PyPI](https://img.shields.io/pypi/v/archiet-guard.svg)](https://pypi.org/project/archiet-guard/)
[![CI](https://github.com/Archiet-Ltd/archiet-guard/actions/workflows/ci.yml/badge.svg)](https://github.com/Archiet-Ltd/archiet-guard/actions/workflows/ci.yml)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-blue.svg)](LICENSE)

[Quick start](#quick-start) · [Screenshots](#screenshots) · [How it works](#how-it-works) · [Targets](#targets) · [Examples](#examples) · [Limits](#limits) · [Security](SECURITY.md) · [Changelog](CHANGELOG.md)

![Archiet Guard Demo](demos/archiet-guard-demo.gif)

Anthropic's Rattle proves that code meets its `requires`/`ensures` contracts. **Archiet Guard** (by Archiet LTD, makers of [Ifiok](https://ifiok.archiet.ai)) asks the question before that: **which of your requirements did nobody write a contract or test for?**

## Rattle requirements traceability

Archiet Guard is an independent open-source project, not affiliated with or endorsed by Anthropic.

![Five requirements, three Rattle contracts, two named as missing](demos/rattle-demo.gif)

List your requirements in `specs/`, then name the ID in a `//` comment directly above the function, or inside its signature:

```rust
// REQ-PAY-001
fn pay(amount: u64) -> u64
    requires { amount > 0 }
{
    amount
}
```

`archiet-guard check --root .` exits `1` for every listed requirement with no linked contract or test, and for every ID in a contract that you never listed.

```bash
pip install --upgrade archiet-guard
```

This is early support, tried only on small examples so far. It matches IDs only. It does not run the Rattle checker, and a linked contract is not evidence that the contract says what the requirement says.

## The wider method

In our full generator, separate from this CLI, each rule in a model becomes:
- **a guard** placed at the entry point where it can be decided, in every layer that can see what it needs;
- **one generated test** whose input just breaks the rule, next to one that just passes, found by a solver;
- **an entry in a gate** that blocks a release unless every rule has a located guard, exactly one passing test, and the code was generated from the current model.

In this public Apache-2.0 repository, the **`archiet-guard` CLI** gives you the **local 1-to-1 requirement-to-test CI gate** for Python, Go, and TypeScript repositories right now, alongside our domain models, EARS sentence grammar, and run screenshots.

- **Rules as sentences.** Every rule can be written and read as one controlled sentence (`docs/ears-grammar.md`), and the sentences give the model back byte for byte.
- **Proved before generation.** Every rule is checked first: none that can never fire, no contradictions, no overlapping rules without declared `refusal_precedence`.
- **Each layer enforces what it can see.** A database cannot see who is acting; a gateway sees the caller, the tool and the call's data; a public chain cannot hide data. What a layer cannot enforce is declared, with the reason.
- **Business and non-business systems.** Orders and invoices; procurement; insurance claims; data quality; network handshakes, signed releases and schema migrations; an AI agent driving a browser.

---

## Quick start

```bash
pip install archiet-guard
archiet-guard init
archiet-guard check --root .
```

Or run against the included polyglot example (Python, Go, and TypeScript/Jest):

```bash
archiet-guard check --root examples/quickstart-polyglot
archiet-guard matrix --root examples/quickstart-polyglot
archiet-guard validate examples/business-with-precedence.json
```

Requirements: Python 3.9+ (zero external runtime dependencies, zero outbound telemetry). See `.github/workflows/archiet-guard.yml` and `.pre-commit-config.yaml` for CI and pre-commit setup.

### Check requirement sentences

```bash
archiet-guard ears requirements.txt
```

Each line is `ID: sentence`; blank lines and `#` lines are skipped. A line fails if it has no ID, does not follow an EARS pattern with `shall`, or uses a vague word (such as `fast` or `secure`) without a number. Failing IDs are printed with the reason, and the exit code is `1` if any line fails.

---

## Screenshots

These are captures of runs of the full generator, not of the `archiet-guard` CLI in this repository.

| Run overview | Gate |
| :---: | :---: |
| ![Overview](screenshots/overview.png) | ![Gate](screenshots/gate.png) |
| *`examples/business-base.json`: 40 rules, 40 proved, 0 gaps, switch-off 40/40, PASS* | *Each rule with the line its guard is on and its one test* |

| Switch-off proof | A blocked release |
| :---: | :---: |
| ![Switch-off](screenshots/switchoff.png) | ![Blocked](screenshots/blocked.png) |
| *Each guard removed in turn; only its own test failed, 40 of 40* | *`examples/browser-model.json`: 1 gap, so the gate says BLOCKED (see Limits)* |

| Rules as sentences | The run in the terminal |
| :---: | :---: |
| ![Sentences](screenshots/sentences.png) | ![CLI](screenshots/cli.png) |
| *Controlled-sentence representation (`docs/ears-grammar.md`)* | *Command-line output as printed* |

| Assurance case | Browser side panel & refusal |
| :---: | :---: |
| ![Case](screenshots/case.png) | ![Panel](screenshots/panel.png) ![Page](screenshots/page.png) |
| *Every rule goal with its evidence, and the gaps* | *Every browser action checked before it reaches the page; forbidden field refused* |

---

## How it works

1. **Model.** Records and fields, lifecycles, steps and the role that performs each, and rules. Every rule has one general form, `{id, at, when}`: at an entry point, refuse when a condition holds (`docs/rule-form.md`).
2. **Sentences.** Each rule shape has one sentence pattern (`docs/ears-grammar.md` and `docs/ears-examples/`).
3. **Traceability & CI gate (`archiet-guard`).** Every declared requirement ID must map 1-to-1 (`VERIFIES = [...]`, `@pytest.mark.traceability`, or `// REQ-...`) to a verification test in Python, Go, or TypeScript/Jest. `archiet-guard check` exits `1` on any missing test or unknown ID, and `--format sarif` / `matrix` emit audit artifacts locally.
4. **Multi-target generation & switch-off ([Ifiok](https://ifiok.archiet.ai)).** In the full generator, which is not part of this CLI, the solver proves rules before generation, places guards across every layer that can observe the rule, generates boundary tests, and switches each guard off in turn to prove its own test fails.

---

## Targets

| Target | Enforces | Cannot enforce (declared, with reason) |
| :--- | :--- | :--- |
| **Backend (Python / Go)** | everything, with a history log | nothing |
| **Database (SQL triggers)** | record and link rules, field comparisons | who is acting, reads |
| **AI-agent gateway (`gateway`, `gateway-opa`)** | role rules; rules decided by the call's own data | history, totals, linked records |
| **Import pipeline** | create-time rules, including daily totals | status changes, steps, reads |
| **Smart contract (Solidity)** | lifecycles, roles, history, deadlines, watchdog views | reads and hiding (public chain) |
| **Page executor (browser)** | classifies page elements from the model before any action | — |

---

## Examples

| Model | What it is |
| :--- | :--- |
| `examples/quickstart-polyglot/` | runnable Python + Go + TypeScript/Jest repo (`archiet-guard check` passes 3/3) |
| `examples/business-base.json` | orders, invoices, payments, returns: lifecycles, steps, roles (40 rules) |
| `examples/business-with-precedence.json` | business model with explicit `refusal_precedence` |
| `examples/procurement-model.json` | procurement approvals, budgets, vendor rules (56 rules) |
| `examples/platform-model.json` | network handshake, signed container releases, schema migrations, secrets, watchdog (64 rules) |
| `examples/browser-model.json` | AI agent driving a browser: sessions, tabs, page actions, approved domains, purchases (74 rules) |
| `examples/claims-model.json`, `examples/dq-model.json` | insurance claims (26 rules); data quality (29 rules) |
| `examples/device-model.json` | regulated hardware / systems model with ports, interfaces, allocations (19 rules) |

All example models are test models, not confirmed by any person.

---

## Limits

* **Open-core CLI vs. full generator.** This public repository ships the zero-telemetry 1-to-1 requirement-to-test CI gate (`check`, `trace`, `matrix`, `validate`, `init`). Full deterministic code generation, Z3 boundary proofs, and switch-off runs live in the hosted [Ifiok](https://ifiok.archiet.ai) platform.
* **Traceability vs. test execution.** `archiet-guard check` verifies that every requirement has a linked test; run your language test suite (`unittest` / `pytest` / `go test` / `jest`) alongside it in CI.
* **Unbounded liveness & timing.** Rules that something must *eventually* happen, with no bound, timing races and performance limits are not refusals at an entry point and are not covered. Bounded versions (*"within N days, or an alarm"*) are.
* **Browser trust boundary.** In browser-agent deployments, guarantees hold from the guards inward; a modified extension or browser defeats it.

---

For full specification-to-code generation, plans and pricing, see **[https://ifiok.archiet.ai](https://ifiok.archiet.ai)** and **[https://ifiok.archiet.ai/pricing](https://ifiok.archiet.ai/pricing)**.
