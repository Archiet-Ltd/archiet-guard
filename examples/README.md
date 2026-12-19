# Enterprise Business-Rule Example Models

Each JSON model in this directory defines a machine-checkable set of business rules (`acceptance_criteria`) that can be gated 1-to-1 against Python or Go verification tests using `archiet-guard`.

| Model File | Domain | Key Governance & Business-Rule Patterns |
| :--- | :--- | :--- |
| **`business-with-precedence.json`** | Order-to-Cash | Separation of duties (creator cannot approve/mark paid), daily payment limits, read-field hiding, cross-field checks, and explicit `refusal_precedence`. |
| **`business-base.json`** | Order-to-Cash (Baseline) | Core order-to-cash rules without `refusal_precedence`, used to test precedence-gap detection. |
| **`procurement-model.json`** | Enterprise Procurement | `56` rules across purchase requisitions, vendor approvals, budget thresholds, and `refusal_precedence`. |
| **`claims-model.json`** | Insurance Claims | Multi-stage claim adjudication, eligibility preconditions, payout limits, and role separation. |
| **`dq-model.json`** | Data Quality Governance | Schema, completeness, referential integrity, and period-bound validation rules. |
| **`platform-model.json`** | Cloud Platform Security | `64` rules covering network handshakes, signed container releases, schema migrations, secrets, and watchdog rules. |
| **`device-model.json`** | Regulated Hardware / Systems | `19` rules with parts, ports, interfaces, allocations, and systems-engineering traceability. |
| **`browser-model.json`** | AI Browser Agent Safety | `74` rules governing autonomous browser actions (credential-field protection, gateway checks, page-element classification). |

## Running Traceability Checks Against an Example Model

```bash
archiet-guard check --root . --spec examples/business-with-precedence.json --json
```

For full deterministic multi-stack code generation (`Python`, `Go`, `SQL`, `OPA/Rego`, `Solidity`) and counterfactual switch-off synthesis from these models, see **[https://ifiok.archiet.ai/guard](https://ifiok.archiet.ai/guard)**.
