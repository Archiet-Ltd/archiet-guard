# The general rule form

A rule is `{id, at, when}`: at entry point `at`, refuse when condition `when` holds, naming rule `id`.

Entry points: `create:<Record>`, `move_core` (any status change), `step_move:<step>`, `step_create:<step>`,
`step_read:<step>`, `read:<Record>`, `sweep:<Record>` (a scheduled watchdog: raises an alarm instead of refusing).

Vocabulary:
- actor: `['actor','role']`, `['actor','id']`
- action: `['entity']`, `['to']`
- record: `['new', field]` (the record being written), `['rec', field]` (the record as stored)
- linked records: `link_status`, `exists`, `sum`
- history: `['who_did', action]`, `['when_did', action]`, `['sum_created', Record, field, person, day]`
- time: `['now']`, `['days', from, to]`
- operators: `and or not == != < > + in not_in empty is_none lit num`

Example: whoever raised an invoice may not mark it paid.
```
{"at": "move_core",
 "when": ["and", ["==", ["entity"], "Invoice"], ["==", ["to"], "paid"],
                 ["==", ["who_did", "create"], ["actor", "id"]]]}
```
Read rules may carry `hide: [fields]`: the read is answered without those fields instead of refused.
