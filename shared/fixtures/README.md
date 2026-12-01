# Golden test vectors

JSON files here hold inputs and expected outputs for the model math. Both the
TypeScript suite (`extension/`) and the Python suite (`priors/`) load the same
files and must reproduce the same outputs, so the two implementations cannot drift.

Any change to model equations must update these fixtures and pass both suites.

`inference.json`: 21 queries (7 courses × 3 actions) with the answers pgmpy gives for `priors/tables/cpts.json`.
Regenerate with `python eval/make_fixtures.py`. Read by `extension/src/model/infer.test.ts` and `eval/tests/test_fixtures.py`.

`decision-v3.json`: 74 cases for the v3 decision layer (1 to 5 courses, H 0 to 12, the three lambda presets, non-monotone and threshold-shaped `p`, rising and falling stress, exact ties, `fixed` courses). Each records `p`, `s`, `lam`, `H`, `fixed`, and the DP and greedy plans (`hours`, `total`, `eu`) that `eval/bsp_eval/decision.py` gives. Plans must match exactly, EUs within 1e-9.
Regenerate with `python eval/make_fixtures_decision_v3.py` (seeded, byte-for-byte reproducible). Read by `extension/src/planner/dp.test.ts` and `eval/tests/test_fixtures_decision_v3.py`, which fails if the committed file is not what the generator writes now.
