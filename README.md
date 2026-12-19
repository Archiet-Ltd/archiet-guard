# Archiet Guard — One Test Per Business Rule for AI-Generated Code

**Anthropic Rattle proves program code; [Archiet Guard](https://ifiok.archiet.ai/guard) (by Archiet LTD, makers of [Ifiok](https://ifiok.archiet.ai)) proves business rules.** `archiet-guard` is an open-source CI release gate that enforces a strict 1-to-1 link (`VERIFIES`) between every business requirement and its verification tests across **Python** and **Go** repositories—so AI-written pull requests cannot merge if a rule is untested or silently omitted.

---

## Rattle vs. Archiet Guard

| Dimension | Anthropic Rattle (Apache 2.0) | Archiet Guard (`archiet-guard`) |
| :--- | :--- | :--- |
| **Primary Question** | Does this function satisfy code-level formal contracts (`requires` / `ensures`)? | Does this repository enforce **every stated business rule** end-to-end? |
| **Unit of Proof** | Program functions & compiler proofs (AnTT) | **One test per business rule** (`VERIFIES`) + counterfactual switch-off gate |
| **Languages** | Experimental Rattle language | **Python & Go** CI gate (open-core); **6 targets** via [Ifiok](https://ifiok.archiet.ai/guard) |
| **Traceability** | Code proof obligations | Spec-to-code-to-test matrix + NASA NPR 7123.1 (`P01`–`P17`) audit pack |

---

## 30-Second Quickstart

```bash
pip install archiet-guard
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

## Verified Proof Benchmarks (`2026-12-19`)

From Archiet LTD's internal self-build verification baseline ([full report](benchmarks/VERIFIED-EVIDENCE-2026-12-19.md)):
* **Requirement Test Coverage (`nasa-evidence`):** **`149 / 149` passing** (`0` failing, `0` undeclared)
* **Lifecycle Traceability (`nasa-check`):** **`47 / 47` products hold** (`0` gaps across NASA NPR 7123.1 `P01`–`P17`)
* **Defect & Counterfactual Switch-Off Fixtures:** **`11 / 11` fixtures pass**
* **Self-Check & Fixed-Defect Suites:** **`70 / 70` tests pass** (`8/8` suites); **`24 / 24` self-build controls pass**

---

## Upgrade to Full Deterministic Code Generation & Counterfactual Switch-Off

`archiet-guard` (Apache 2.0) gives you the open-source CI traceability gate for existing Python and Go repositories. When you need:
* **Automated multi-stack code generation** (`Backend`, `Database`, `API Gateway`, `OPA/Rego`, `Import`, `Smart Contract`) with **3-of-3 byte-identical builds**, and
* **Counterfactual switch-off verification** (proving every rule's own test fails when that rule is disabled), or
* **A 48-Hour AI-Code Business-Rule Audit / 30-Day Enterprise Pilot (`$2,500`)** by **Archiet LTD**,

visit **[https://ifiok.archiet.ai/guard](https://ifiok.archiet.ai/guard)** or **[https://ifiok.archiet.ai/vs/rattle](https://ifiok.archiet.ai/vs/rattle)**.
