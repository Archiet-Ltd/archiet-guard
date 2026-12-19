# Archiet Guard Specification Schema & Rule Form

Archiet Guard models express business, security, and compliance policies as declarative rules (`acceptance_criteria`) so every requirement can be traced 1-to-1 to an automated verification test and runtime enforcement gate.

---

## 1. Rule Structure (`{id, at, when}`)

Every rule declares an entry point `at`, a refusal condition `when`, and a unique requirement identifier `id`:

| Field | Required | Meaning |
| :--- | :--- | :--- |
| **`id`** | Yes | Stable requirement key (e.g. `REQ-AUTH-001`, `CAPMAP-AC-01`). Referenced in test `VERIFIES = [...]` declarations and CI audit outputs. |
| **`at`** | Yes | Entry point where the rule is enforced: `create:<Record>`, `move_core`, `step_move:<step>`, `step_create:<step>`, `step_read:<step>`, `read:<Record>`, or `sweep:<Record>` (scheduled watchdog alert). |
| **`when`** | Yes | Boolean predicate expression; when it evaluates to true, the action is refused (or redacted for `read:` rules) citing `id`. |
| **`hide`** | Optional | For `read:` rules, a list of sensitive fields redacted from the response instead of refusing the read. |
| **`refusal_precedence`** | Recommended | Model-level ordered list of rule kinds resolving multi-rule violations deterministically (e.g., authorization checks before field validation). |

---

## 2. Predicate Vocabulary

* **Actor:** `["actor", "role"]`, `["actor", "id"]`
* **Action:** `["entity"]`, `["to"]`
* **Record state:** `["new", "<field>"]` (incoming write), `["rec", "<field>"]` (stored record)
* **Linked records:** `link_status`, `exists`, `sum`
* **Audit history:** `["who_did", "<action>"]`, `["when_did", "<action>"]`, `["sum_created", "<Record>", "<field>", "<person>", "<day>"]`
* **Time & Operators:** `["now"]`, `["days", from, to]`, `and`, `or`, `not`, `==`, `!=`, `<`, `>`, `+`, `in`, `not_in`, `empty`, `is_none`, `lit`, `num`

---

## 3. Worked Example: Separation of Duties

**Policy:** *"Whoever raised an invoice may not mark it paid."*

```json
{
  "id": "CAPMAP-AC-04",
  "at": "move_core",
  "when": [
    "and",
    ["==", ["entity"], "Invoice"],
    ["==", ["to"], "paid"],
    ["==", ["who_did", "create"], ["actor", "id"]]
  ]
}
```

### Binding to Python & Go Tests

* **Python (`tests/test_invoice_sod.py`):**
  ```python
  VERIFIES = ["CAPMAP-AC-04"]
  ```
* **Go (`pkg/invoice_test.go`):**
  ```go
  // CAPMAP-AC-04 verifies that invoice creator cannot mark invoice paid.
  ```

Run `archiet-guard check --root . --json` in CI to fail closed if any declared rule lacks a verification test.
