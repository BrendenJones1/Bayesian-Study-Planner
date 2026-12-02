# Golden test vectors

JSON files here hold inputs and expected outputs for the model math. Both the
TypeScript suite (`extension/`) and the Python suite (`priors/`) load the same
files and must reproduce the same outputs, so the two implementations cannot drift.

Any change to model equations must update these fixtures and pass both suites.

`inference.json`: 21 queries (7 courses × 3 actions) with the answers pgmpy gives for `priors/tables/cpts.json`.
Regenerate with `python eval/make_fixtures.py`. Read by `extension/src/model/infer.test.ts` and `eval/tests/test_fixtures.py`.

`decision-v3.json`: 74 cases for the v3 decision layer (1 to 5 courses, H 0 to 12, the three lambda presets, non-monotone and threshold-shaped `p`, rising and falling stress, exact ties, `fixed` courses). Each records `p`, `s`, `lam`, `H`, `fixed`, and the DP and greedy plans (`hours`, `total`, `eu`) that `eval/bsp_eval/decision.py` gives. Plans must match exactly, EUs within 1e-9.
Regenerate with `python eval/make_fixtures_decision_v3.py` (seeded, byte-for-byte reproducible). Read by `extension/src/planner/dp.test.ts` and `eval/tests/test_fixtures_decision_v3.py`, which fails if the committed file is not what the generator writes now.

`inference-v3.json`: the v3 grade and stress networks, every number from pgmpy `VariableElimination` through `eval/bsp_eval/network_v3.py` on `priors/tables/cpts-v3.json`. The TypeScript port (`extension/src/model/v3/`) must match within 1e-9; regenerating must agree with the committed file within 1e-12.
Regenerate with `python eval/make_fixtures_v3.py` (seeded; one vector per line). `eval/tests/test_fixtures_v3.py` fails, with the reason, if `cpts-v3.json` changed and the file was not regenerated, or if any vector differs.
Top level: `model_version` and `cpts_sha256` (sha256 of the tables' canonical JSON: `json.dumps(cpts, sort_keys=True, separators=(",", ":"))`, so a stale copy is detectable), `tolerance` (1e-9), `hours` (0 to 5, the Study hours states), `total_hours` (0 to 6, the stress curve's axis), `pct_bins` (the 11 Final % bins, in order), `stress_states` and `stress_weights` (low, med, high with weights 0, 0.5, 1), then `grade` and `stress`.
- `grade` (58 vectors, K = 3, 4 and 6; every scenario at each of the three Days left states): `name`; `K` modules; `w` the exam's weight in the final grade; `coverage` the K whole-number coverage weights for Overall mastery, or `null` for equal weights; `course`, the course whose own `exam_pct.by_course` linking table is used, or `null` for the pooled table; `t` the grade target in percent (74 lies inside a bin); `evidence`, node name to state name, using `course_difficulty`, `study_so_far`, `days_left`, `coursework_pct`, `module_difficulty_i` and `mastery_i` (i = 1..K), where an absent key is unobserved and Study hours is never in it; `final_pct`, six 11-bin Final % distributions indexed by hours 0 to 5 in `pct_bins` order; `p_at_least`, six values of P(final >= t) by hours, from `bsp_priors.hand_built_v3.p_at_least` (the bin containing t spread uniformly).
- `stress` (108 vectors: 3 Days left x 3 Load now x 3 Base load tomorrow x no tap or Stress now low, med, high): `name`; `evidence` with `days_left`, `load_now`, `base_load_tomorrow` and, when tapped, `stress_now`; `stress_next`, seven 3-state Stress next distributions in `stress_states` order, indexed by total hours 0 to 6 (total 6 is evaluated at 5, so index 6 equals index 5); `expected_stress`, seven values of E[stress next] = 0 P(low) + 0.5 P(med) + 1 P(high).

`pct-bin-edges.json`: the current-grade-to-percent-bin edge cases (every interior edge exactly, minus 1e-12 and minus 0.01; 0, 49.999, 100). Each case is a `score` fraction and the `bin` it must land in. Read by `eval/tests/test_demo_pipeline.py` (`pct_bin`) and `extension/src/model/v3/evidence.test.ts` (`pctBin`). Hand-written; change it only if `PCT_EDGES` changes.
