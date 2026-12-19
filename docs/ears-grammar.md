# E18 stage 1: sentence grammar (EARS-style controlled language)

Every line is `<RULE-ID> (step <step-name>): <sentence>`. Blank lines and lines starting with `#` are skipped.
`<Record>`, `<status>`, `<role>`, `<field>`, `<action>` and `<step-name>` must exist in the vocabulary (the model without its rules).
Lists read `x`, `x or y`, or `x, y or z`. `a` and `an` are interchangeable.

| Rule kind | Sentence |
|---|---|
| initial_state | When a `<Record>` is created, the system shall set its status to `<first status>`. |
| transition | The system shall allow a `<Record>` to move from `<status>` to `<status>`. |
| step_precondition | When `<action>` is performed on a `<Record>`, the system shall require its status to be `<status list>`. |
| precondition | When a `<Record>` is created, the system shall require the `<Record>` named by its `<field>` to be `<status list>`, and shall set its status to `<status>`. |
| role_create | Only `<role list>` shall create a `<Record>`. |
| role_transition | Only `<role list>` shall move a `<Record>` from `<status>` to `<status>`. |
| role_action | Only `<role list>` shall perform `<action>` on a `<Record>`. |
| state_api_create | When a `<Record>` is created through the API, the system shall refuse any status other than its initial state. |
| state_api_move | When a `<Record>` is changed through the API, the system shall refuse any status change that is not an allowed move. |
| state_api_precondition | When a `<Record>` is created through the API, the system shall apply its creation precondition. |
| identifier | The system shall refuse a `<Record>` whose `<field>` is already used. |
| field_rules | The system shall refuse a `<Record>` whose fields break their declared types or required values. |
| settlement | When a `<Record>` moves from `<status>` to `<status>`, the system shall require `<Record>` records linked by `<field>` whose `<field>` total at least its `<field>`. |
| input_refusal | When `<action>` is performed, the system shall refuse it when `<condition>`. |

### input_refusal conditions (SH-01b, downloads-61 ruling 29 Nov): a closed set
`<x>` is an input of the action (`step_actions[].inputs`); `<check>` is one of its checks (`step_actions[].checks`).
A condition is one part, or parts joined all by `or` or all by `and`; mixing the two is refused.

| Part | Reads |
|---|---|
| given | its `<x>` is not given |
| check | its `<x>` fails `<check>` / its `<x>` passes `<check>`: "fails" means `<check>(<x>)` gives a false value (no, empty, none or nothing found, as `if not f(x)` reads it); "passes" means it gives a true one |
| member | its `<x>` is in `<check>` / its `<x>` is not in `<check>` |
| compare | its `<x>` is below / above / at most / at least `<whole number>` |
| length | the length of its `<x>` is below / above / at most / at least `<whole number>` |
| equal | its `<x>` is "`<text>`" / its `<x>` is not "`<text>`" (no `"` or `.` in the text) |
| none | its `<x>` gets nothing from `<check>`: `check(x) is None` (not the same as "fails", which is any falsy result) |
| entries | its `<k>` of `<x>` has an entry that is not an object: `not all(isinstance(r, dict) for r in x['k'])` |
| key | its `<k>` of `<x>` is not an object / a list / text, optionally `when given`: `not isinstance(x.get('k'), T)`; with `when given`, a missing key is fine (`x.get('k', {})` or `'k' in x and ...`) |
| type | its `<x>` is not an object / a list / text: "not an object" means `not isinstance(x, dict)`, "a list" is `list`, "text" is `str` |

Drafted from code (guardgen/refusals_return.py), only where it is exact: the action word is `module_function` (its
`module.function` pair is kept in SOURCES.tsv, and a word two pairs share is a gap); a check counts only when its one
argument is the input itself, and a member check only when it takes no argument; a refusal inside another condition, a
condition on a local derived from an input, or any other shape is a gap that names why.

Limits: a check is named by its function only. No guard or test is generated from input_refusal yet (row SH-03a), so
these rules are model text until then.

## Refusals (nothing is guessed)
A line is refused, with a reason naming the offending word, when:
- a name is not in the vocabulary (record, field, role, status, step, action);
- a move is not in the record's lifecycle, or an initial status is not the lifecycle's first;
- a field named as a link points at a different record;
- a rule id is used twice;
- the sentence matches no pattern (the reason names the first unknown word, or says every word is known but the order is wrong).

## Limits
- Covers the 13 rule kinds in order-to-cash only. Not yet: range, limit-by-link, the E14 general conditions
  (history, daily totals, deadlines, read rules). Those are the next grammar additions.
- `rules` keep the input order; each rule's `description` is its sentence.

# E18 stage 2: SysML v2 mapping (to_sysml.py / from_sysml.py)
- Modules are packages; records are `part def` with typed attributes; lifecycles are `state def` (entry, states, transitions);
  rules are `requirement def`, or `constraint def` for general-condition rules, with `subject` = the record.
- Rule bodies, screens, workflows and step actions are attribute JSON literals: exact, but not native SysML expressions that a
  SysML tool would understand (stage 2b).
- `json_format` (indent, line ending) and `key_order` (only where a record's keys were not sorted) exist only to give back the
  identical file bytes, which the generators hash into every file they write.
- from_sysml refuses (exit 3, `REFUSED: <reason>`) unknown keywords, duplicate definitions, undefined records, undeclared
  states, bad literals and unclosed blocks.
