# NASA SE profile

`process-map.json` is the requirement set: 17 processes, 47 work products. Each product names its `model_path`, `fields`
and the clause it came from (SE Handbook SP-2016-6105 Rev2, NASA-HDBK-1009A). `../nasa-se.SHA256SUMS` pins the two PDFs.
`guardgen/nasa_se.py` has one check per product id; `tests/test_nasa_se.py` fails if the map and the checks disagree.

Run it: `python guard.py nasa-check <model.json> [--root <repo dir>] [--out <dir>]`.

## The `nasa_se` section

Add it to the model with `"profile": "NPR7123.1+SP-2016-6105r2+HDBK-1009A"`. Without that key the model is not governed.
`tests/nasa_fixture.py` is a complete example; the keys are:

| Key | Processes | Holds |
|---|---|---|
| `stakeholders`, `expectations`, `conops`, `enabling_strategies`, `moe` | 1 | needs/goals/objectives per stakeholder, nominal and off-nominal scenarios, measures of effectiveness traced to expectations |
| `requirement_metadata{<requirement id>}`, `mop`, `tpm` | 2, 3, 11, 16 | rationale, `traced_from`, owner, verification method/lead/level (Table 4.2-2); measures of performance; technical performance measures |
| `design_solution`, `implementation`, `integration`, `transition` | 4, 5, 6, 9 | specifications, per-part implementation, integration sequence, delivery record |
| `vv_plan{verification,validation}`, `vv_results{verification,validation}` | 7, 8 | one row per requirement (Table D-1) and per validated expectation/MOE (Table E-1), with results, evidence and closed discrepancies |
| `semp`, `plans`, `work_directives` | 10 | the nine SEMP sections, modeling plan, review schedule, plans for V&V, CM, risk, data |
| `change_requests`, `baselines`, `interface_control{<interface>}` | 11, 12, 14 | dispositions with named approvers; baselines with file hashes; one control document per interface |
| `risks` | 13 | likelihood and consequence 1-5, status, mitigation or named acceptance |
| `technical_data` | 15 | data register with locations |
| `reviews` | 16 | review records with a named approver and closed actions |
| `decisions` | 17 | alternatives, criteria, decision, named decider |

## What it proves, and what it does not

Enforced: every product is present, traced to what it must trace to, backed by files that exist under `--root`
(baselined files are hash-checked), and signed by a person in `tools/people.json`. Not enforced: that the content is good
engineering, that a review met the entrance and success criteria of NPR 7123.1 Appendix G (not read), or that a review
took place. The required review set (`required_reviews` and `review_tailoring` in the map) was decided on 2026-12-10 by the
agent under the founder's delegation: SRR, PDR, CDR, SIR, TRR, SAR and one of MDR/SDR, with the reasons for dropping the
rest. A recorded person should accept it in SEMP section 9 before any external claim of NASA compliance.

Delivery pipelines are outside this gate. The autonomous pipelines on the build machines do not call `nasa-check`
(read-only audit, 2026-12-10), so their pass or fail output is not NASA evidence; a person must run
`python guard.py nasa-check <model.json>` and get 0 gaps before a release counts. `python guard.py deliver --model <model.json>`
is the single call a pipeline must make; see CONTRIBUTING.md.
