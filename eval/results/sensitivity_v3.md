# Sensitivity sweeps of the assumed numbers (v3): findings first, then the tables

- Of the 14 assumed numbers swept here over the design's stated ranges, 11 change at least one student's plan. Ordered by how many (student, value) cells differ from the committed plan: PREP_BASE 5 (typical, advanced, mixed); STUDY_SPACING_CUTS 4 (advanced, mixed, typical) [a whole level for every observed course at once, an upper bound for a +/- 1 shift of a cut]; THETA 3 (far-below); PREP_DIMINISH 3 (far-below, advanced); DAILY_CAP_HOURS 3 (struggling, typical, mixed); STRESS_WEIGHTS 3 (far-below, advanced); MASTERY_RANK_SCOPE 3 (struggling, far-below, mixed) [the variant also swaps the exam-standing table to the real exams, so this is not Mastery ranking alone]; CRAM 2 (far-below); PREP_GAIN 2 (advanced, far-below); LAMBDA_PRESETS 2 (far-below); LOAD_WINDOW_DAYS 2 (far-below) [persona-side load counting only: the StudentLife tables #16 and #18 stay as learned at W = 3, and there is no command to rebuild them for another W yet, because issue #185 needs the raw StudentLife download]. No plan changes for any of the five students under: PREP_SPACING (real null: the variants do change the table, and no plan changed); LOAD_CUTS (sweep could not move the evidence for 4 of 5 students; the load evidence changed only for advanced, and that plan did not change); LINKING_MIN_STUDENTS (sweep could not move the evidence: all 7 persona courses keep their own table at 100, 300 and 1,000, so no table a persona uses changed; not informative for these students). PREP_WINDOW_DAYS and MODULE_DIFFICULTY_POINTS are not swept here: they need the raw OULAD rebuild.
- The three lambda presets (0.5, 1, 2) give the same plan for 3 of the 3 main personas. The students among the five that they do move: far-below (5 h / 5 h / 3 h at Grades first / Balanced / Well-being first). Smallest lambda in the wider sweep at which the plan differs from the plan at 0.1 / at which every course gets 0 h: struggling 20 / 20; typical never in 0.1 to 50 / never in 0.1 to 50; advanced 10 / 20. Lambda 0.1, 0.4, 5, 10, 20, 50 are outside the design's range (the design's range is the three presets 0.5, 1, 2), so a threshold at one of them is outside it too. Why the presets are small: E[stress next] rises with study mainly when tomorrow's load is light. Over every stress-evidence cell, the rise from 0 h to 5 h (committed weights 0 / 0.5 / 1) has median / max low 0.0397 / 0.0648; med 0.0095 / 0.0487; high 0.0000 / 0.0000 by Base load tomorrow (table below). For the five students here, whose Base load tomorrow is high, med, it rises by only 0.0000 to 0.0134 (about 0.0027 per hour at most): the previous presets 1 / 5 / 20 (#269) were set on these students, where the stress curve is nearly flat. P(final >= t) changes by +0.0168 to +0.0991 for the courses the bounds do not settle, and is lower at some hour than at the hour before for 0 of the 12 planned courses of these five students. At lambda 1 (Balanced) the stress cost of 5 h is at most 0.0134, and at lambda 2 (Well-being first) 0.0268.
- Stress-side assumptions, each over its own range, change the plan of: THETA (far-below); CRAM (far-below); STRESS_WEIGHTS (far-below, advanced); LOAD_WINDOW_DAYS (far-below); LOAD_CUTS (no student). Main personas whose plan any of them changes: advanced. STRESS_WEIGHTS, direction of the hours effect: at 0 / 0.5 / 1 (committed) from 0 h to 5 h E[stress next] rises for struggling, advanced, far-below, is flat for typical, mixed; at 0 / 0.25 / 1 from 0 h to 5 h E[stress next] rises for struggling, advanced, far-below, is flat for typical, mixed; at 0 / 0.75 / 1 from 0 h to 5 h E[stress next] falls for struggling, advanced, far-below, is flat for typical, mixed. At 0 / 0.25 / 1 the plan changes for far-below; the direction of the hours effect differs from the committed weights for none of them. The plan changes without a flip for far-below.At 0 / 0.75 / 1 the plan changes for advanced, far-below; the direction of the hours effect differs from the committed weights for advanced, far-below (advanced 0.5068 to 0.5163 at the committed weights, 0.6254 to 0.6053 here; far-below 0.7000 to 0.7134 at the committed weights, 0.7767 to 0.7591 here). So the plan changes because the direction of the stress effect flips, not because the stress cost is larger.
- Joint lambda x theta (three personas; lambda 0.5, 1, 2, 5, 20 by theta 0.2, 0.3, 0.5, 1). Lambda within the presets (0.5, 1 and 2) changes the plan in 0 of 12 (persona, theta) cells (none); including lambda 5 and 20, outside the design's range, in 8 of 12. Theta within 0.2 to 0.3 changes the plan in 0 of 15 (persona, lambda) rows (none); including theta 0.5 and 1.0, outside the design's range, in 1 of 15 (advanced at 5). Within both ranges (lambda 0.5, 1 and 2, theta 0.2 and 0.3) 0 of 18 cells differ from the persona's committed plan.
- These are reports for the project owner's decisions on the lambda presets and the stress model's assumed strength. Nothing in this file was tuned: no constant, table, persona or scenario was changed, and no range was widened to make a sweep show a change. A sweep that shows none is the result.

Simulated students only (`eval/bsp_eval/personas.py`, `eval/bsp_eval/scenarios.py`). Regenerate with `python -m bsp_eval.sensitivity_v3 --out eval/results/sensitivity_v3.md`; `eval/tests/test_sensitivity_v3.py` regenerates it and compares. Planned day 2026-12-07, tables `priors/tables/cpts-v3.json`. One assumed number is varied at a time (ranges: docs/design-v3.md, Decision layer, Assumed numbers) and everything else stays at its committed value; each student keeps the lambda preset it is written with. A cell is the hours per course, in the order of the header, then the total hours; **[differs]** marks a plan that differs from the same student's plan at the committed value. The students are the three personas, the far-below-target student and the mixed three-course day.

## Summary

| Constant | Range tried | Changes a plan? (yes/no, which student, at which value) |
| --- | --- | --- |
| THETA | 0, 0.1, 0.2, 0.3 | yes: far-below at 0, 0.1, 0.3 |
| CRAM | all 1.0; each of le2 / d3_7 / gt7 +/- 0.5 | yes: far-below at 1.5 / 0.5 / 0.5 (d3_7 -0.5), 1.5 / 1.5 / 0.5 (d3_7 +0.5) |
| PREP_BASE | 0.5, 1 | yes: typical at 0.5; advanced at 0.5, 1; mixed at 0.5, 1 |
| PREP_GAIN | 1, 2 | yes: advanced at 1; far-below at 1 |
| PREP_DIMINISH | 0.5, 0.9 | yes: far-below at 0.5, 0.9; advanced at 0.9 |
| PREP_SPACING | all 1.0 (no spacing effect) | no (real null: the variants do change the table, and no plan changed) |
| PREP_WINDOW_DAYS | 7 and 28 days | not swept here: needs the raw OULAD rebuild |
| LAMBDA_PRESETS | Grades first 0.5, Balanced 1, Well-being first 2 | yes: far-below at Grades first (0.5), Balanced (1) |
| LAMBDA_PRESETS, wider sweep | lambda 0.5, 1, 2 (the three presets) and 0.1, 0.4, 5, 10, 20, 50 (outside the design's range) | yes: far-below at 0.1 (outside the design's range), 0.4 (outside the design's range), 0.5, 1, 5 (outside the design's range), 10 (outside the design's range), 20 (outside the design's range), 50 (outside the design's range); advanced at 10 (outside the design's range), 20 (outside the design's range), 50 (outside the design's range); struggling at 20 (outside the design's range), 50 (outside the design's range) |
| DAILY_CAP_HOURS | 4, 6, 8 hours | yes: struggling at 4; typical at 4; mixed at 4 |
| LOAD_WINDOW_DAYS (W) | W in 1, 2, 3, 5, 7 | yes: far-below at 5, 7 (persona-side load counting only: the StudentLife tables #16 and #18 stay as learned at W = 3, and there is no command to rebuild them for another W yet, because issue #185 needs the raw StudentLife download) |
| LOAD_CUTS (how deadlines are counted) | exams counted as 2 deadlines; deadlines counted by grade weight | no (sweep could not move the evidence for 4 of 5 students; the load evidence changed only for advanced, and that plan did not change) |
| STRESS_WEIGHTS | 0 / 0.25 / 1 and 0 / 0.75 / 1 | yes: far-below at 0 / 0.25 / 1, 0 / 0.75 / 1; advanced at 0 / 0.75 / 1 |
| MODULE_DIFFICULTY_POINTS | 3 and 8 points | not swept here: needs the raw OULAD rebuild |
| STUDY_SPACING_CUTS | each cut +/- 1 | yes: advanced at one level lower; mixed at one level lower, one level higher; typical at one level higher (a whole level for every observed course at once, an upper bound for a +/- 1 shift of a cut) |
| LINKING_MIN_STUDENTS | 100 and 1,000 students | no (sweep could not move the evidence: all 7 persona courses keep their own table at 100, 300 and 1,000, so no table a persona uses changed; not informative for these students) |
| MASTERY_RANK_SCOPE | "course_relative" and "within_assessment" | yes: struggling at "within_assessment"; far-below at "within_assessment"; mixed at "within_assessment" (the variant also swaps the exam-standing table to the real exams, so this is not Mastery ranking alone) |
| joint lambda x theta | lambda 0.5, 1 and 2 (presets) and 5 and 20 (outside the design's range) by theta 0.2, 0.3 and 0.5, 1.0 (outside the design's range) | lambda: 0 of 12 cells within the presets, 8 of 12 including 5 and 20; theta: 0 of 15 rows within 0.2 to 0.3, 1 of 15 including 0.5 and 1.0 |

Constants covered: 16 of 16 in `ASSUMED_CONSTANTS` (CRAM, DAILY_CAP_HOURS, LAMBDA_PRESETS, LINKING_MIN_STUDENTS, LOAD_CUTS, LOAD_WINDOW_DAYS, MASTERY_RANK_SCOPE, MODULE_DIFFICULTY_POINTS, PREP_BASE, PREP_DIMINISH, PREP_GAIN, PREP_SPACING, PREP_WINDOW_DAYS, STRESS_WEIGHTS, STUDY_SPACING_CUTS, THETA).

## Context: what the utility is made of (committed tables, each student at its own lambda)

P(final >= t) at 0 h and 5 h for each planned course, and E[stress next] at 0 h and 5 h total (the student's stress curve is flat above 5 h). A course settled by bounds shows 0 or 1 at both.

| Student | Course | P at 0 h | P at 5 h | E[stress next] at 0 h | at 5 h | P falls at some hour? |
| --- | --- | --- | --- | --- | --- | --- |
| struggling | MATH 100 | 0.3281 | 0.4261 | 0.7000 | 0.7134 | no |
| struggling | CHEM 121 | 0.6645 | 0.7636 | 0.7000 | 0.7134 | no |
| struggling | ECON 101 | 0.5950 | 0.6883 | 0.7000 | 0.7134 | no |
| typical | MATH 200 | 0.6411 | 0.7075 | 0.5384 | 0.5384 | no |
| typical | COSC 111 | 0.4335 | 0.5032 | 0.5384 | 0.5384 | no |
| typical | MATH 221 | 0.7228 | 0.7817 | 0.5384 | 0.5384 | no |
| advanced | MATH 101 | 0.5767 | 0.6067 | 0.5068 | 0.5163 | no |
| advanced | ECON 101 | 0.8701 | 0.8869 | 0.5068 | 0.5163 | no |
| far-below | MATH 100 | 0.0647 | 0.0963 | 0.7000 | 0.7134 | no |
| mixed | MATH 101 | 0.5767 | 0.6067 | 0.5384 | 0.5384 | no |
| mixed | MATH 200 | 0.6411 | 0.7075 | 0.5384 | 0.5384 | no |
| mixed | CHEM 121 | 0.6645 | 0.7636 | 0.5384 | 0.5384 | no |

## Rise in E[stress next] from 0 h to 5 h, by Base load tomorrow (every stress-evidence cell)

E[stress next] at 5 h minus at 0 h (committed weights 0 / 0.5 / 1), on the committed tables, in every combination of Days left x Load now x Base load tomorrow x Stress now (low, med, high or unobserved): 108 cells, grouped by Base load tomorrow. Issue #286.

| Base load tomorrow | Cells | Min | Median | Max |
| --- | --- | --- | --- | --- |
| low | 36 | 0.0159 | 0.0397 | 0.0648 |
| med | 36 | -0.0179 | 0.0095 | 0.0487 |
| high | 36 | 0.0000 | 0.0000 | 0.0000 |

## One number at a time

### THETA

What was varied: #17 regenerated with `load_tomorrow_table(theta=...)`; CRAM and everything else committed.

| Value tried | struggling (MATH 100 / CHEM 121 / ECON 101) | typical (MATH 200 / COSC 111 / MATH 221) | advanced (MATH 101 / ECON 101) | far-below (MATH 100) | mixed (MATH 101 / MATH 200 / CHEM 121) |
| --- | --- | --- | --- | --- | --- |
| 0 | 2/2/2 = 6 h | 2/2/1 = 5 h | 1/1 = 2 h | 5 = 5 h **[differs]** | 1/2/3 = 6 h |
| 0.1 | 2/2/2 = 6 h | 2/2/1 = 5 h | 1/1 = 2 h | 5 = 5 h **[differs]** | 1/2/3 = 6 h |
| 0.2 (committed) | 2/2/2 = 6 h | 2/2/1 = 5 h | 1/1 = 2 h | 3 = 3 h | 1/2/3 = 6 h |
| 0.3 | 2/2/2 = 6 h | 2/2/1 = 5 h | 1/1 = 2 h | 5 = 5 h **[differs]** | 1/2/3 = 6 h |

Result: the plan differs from the committed one for far-below at 0, 0.1, 0.3.

### CRAM

What was varied: #17 regenerated with `load_tomorrow_table(cram=...)`; THETA committed. The value is the cram factor for le2 / d3_7 / gt7.

| Value tried | struggling (MATH 100 / CHEM 121 / ECON 101) | typical (MATH 200 / COSC 111 / MATH 221) | advanced (MATH 101 / ECON 101) | far-below (MATH 100) | mixed (MATH 101 / MATH 200 / CHEM 121) |
| --- | --- | --- | --- | --- | --- |
| 1.5 / 1 / 0.5 (committed) | 2/2/2 = 6 h | 2/2/1 = 5 h | 1/1 = 2 h | 3 = 3 h | 1/2/3 = 6 h |
| 1 / 1 / 1 (all 1.0) | 2/2/2 = 6 h | 2/2/1 = 5 h | 1/1 = 2 h | 3 = 3 h | 1/2/3 = 6 h |
| 1 / 1 / 0.5 (le2 -0.5) | 2/2/2 = 6 h | 2/2/1 = 5 h | 1/1 = 2 h | 3 = 3 h | 1/2/3 = 6 h |
| 2 / 1 / 0.5 (le2 +0.5) | 2/2/2 = 6 h | 2/2/1 = 5 h | 1/1 = 2 h | 3 = 3 h | 1/2/3 = 6 h |
| 1.5 / 0.5 / 0.5 (d3_7 -0.5) | 2/2/2 = 6 h | 2/2/1 = 5 h | 1/1 = 2 h | 5 = 5 h **[differs]** | 1/2/3 = 6 h |
| 1.5 / 1.5 / 0.5 (d3_7 +0.5) | 2/2/2 = 6 h | 2/2/1 = 5 h | 1/1 = 2 h | 5 = 5 h **[differs]** | 1/2/3 = 6 h |
| 1.5 / 1 / 0 (gt7 -0.5) | 2/2/2 = 6 h | 2/2/1 = 5 h | 1/1 = 2 h | 3 = 3 h | 1/2/3 = 6 h |
| 1.5 / 1 / 1 (gt7 +0.5) | 2/2/2 = 6 h | 2/2/1 = 5 h | 1/1 = 2 h | 3 = 3 h | 1/2/3 = 6 h |

Result: the plan differs from the committed one for far-below at 1.5 / 0.5 / 0.5 (d3_7 -0.5), 1.5 / 1.5 / 0.5 (d3_7 +0.5).

### PREP_BASE

What was varied: #7 regenerated with `preparation_table(base=...)`; the other three preparation constants committed.

| Value tried | struggling (MATH 100 / CHEM 121 / ECON 101) | typical (MATH 200 / COSC 111 / MATH 221) | advanced (MATH 101 / ECON 101) | far-below (MATH 100) | mixed (MATH 101 / MATH 200 / CHEM 121) |
| --- | --- | --- | --- | --- | --- |
| 0.5 | 2/2/2 = 6 h | 1/2/2 = 5 h **[differs]** | 3/2 = 5 h **[differs]** | 3 = 3 h | 2/2/2 = 6 h **[differs]** |
| 0.75 (committed) | 2/2/2 = 6 h | 2/2/1 = 5 h | 1/1 = 2 h | 3 = 3 h | 1/2/3 = 6 h |
| 1 | 2/2/2 = 6 h | 2/2/1 = 5 h | 0/0 = 0 h **[differs]** | 3 = 3 h | 0/2/4 = 6 h **[differs]** |

Result: the plan differs from the committed one for typical at 0.5; advanced at 0.5, 1; mixed at 0.5, 1.

### PREP_GAIN

What was varied: #7 regenerated with `preparation_table(gain=...)`; the other three preparation constants committed.

| Value tried | struggling (MATH 100 / CHEM 121 / ECON 101) | typical (MATH 200 / COSC 111 / MATH 221) | advanced (MATH 101 / ECON 101) | far-below (MATH 100) | mixed (MATH 101 / MATH 200 / CHEM 121) |
| --- | --- | --- | --- | --- | --- |
| 1 | 2/2/2 = 6 h | 2/2/1 = 5 h | 2/2 = 4 h **[differs]** | 1 = 1 h **[differs]** | 1/2/3 = 6 h |
| 1.5 (committed) | 2/2/2 = 6 h | 2/2/1 = 5 h | 1/1 = 2 h | 3 = 3 h | 1/2/3 = 6 h |
| 2 | 2/2/2 = 6 h | 2/2/1 = 5 h | 1/1 = 2 h | 3 = 3 h | 1/2/3 = 6 h |

Result: the plan differs from the committed one for advanced at 1; far-below at 1.

### PREP_DIMINISH

What was varied: #7 regenerated with `preparation_table(diminish=...)`; the other three preparation constants committed.

| Value tried | struggling (MATH 100 / CHEM 121 / ECON 101) | typical (MATH 200 / COSC 111 / MATH 221) | advanced (MATH 101 / ECON 101) | far-below (MATH 100) | mixed (MATH 101 / MATH 200 / CHEM 121) |
| --- | --- | --- | --- | --- | --- |
| 0.5 | 2/2/2 = 6 h | 2/2/1 = 5 h | 1/1 = 2 h | 2 = 2 h **[differs]** | 1/2/3 = 6 h |
| 0.7 (committed) | 2/2/2 = 6 h | 2/2/1 = 5 h | 1/1 = 2 h | 3 = 3 h | 1/2/3 = 6 h |
| 0.9 | 2/2/2 = 6 h | 2/2/1 = 5 h | 2/2 = 4 h **[differs]** | 4 = 4 h **[differs]** | 1/2/3 = 6 h |

Result: the plan differs from the committed one for far-below at 0.5, 0.9; advanced at 0.9.

### PREP_SPACING

What was varied: #7 regenerated with `preparation_table(spacing=...)`; value is m for le2 / d3_7 / gt7.

| Value tried | struggling (MATH 100 / CHEM 121 / ECON 101) | typical (MATH 200 / COSC 111 / MATH 221) | advanced (MATH 101 / ECON 101) | far-below (MATH 100) | mixed (MATH 101 / MATH 200 / CHEM 121) |
| --- | --- | --- | --- | --- | --- |
| 0.6 / 1 / 1.2 (committed) | 2/2/2 = 6 h | 2/2/1 = 5 h | 1/1 = 2 h | 3 = 3 h | 1/2/3 = 6 h |
| 1 / 1 / 1 (all 1.0) | 2/2/2 = 6 h | 2/2/1 = 5 h | 1/1 = 2 h | 3 = 3 h | 1/2/3 = 6 h |

Result: no plan changes anywhere in the range.

### PREP_WINDOW_DAYS

**not swept here: needs the raw OULAD rebuild. It sets the days of VLE activity that stand in for Preparation in the counted OULAD table #10, so a different window needs the raw OULAD files, which are not available here. To run it: in a scratch checkout set `PREP_WINDOW_DAYS` in `priors/bsp_priors/constants_v3.py` to each of 7 and 28; run `python -m bsp_priors.oulad_v3 --raw <OULAD csv dir> --out <scratch dir>`, then `python -m bsp_priors.publish_v3 --tables <scratch dir> --out <scratch dir>/cpts-v3.json`, then plan each student with `bsp_eval.scenarios.plan_day(persona, load_cpts(<scratch dir>/cpts-v3.json))`. The raw OULAD files are not in the repository, so CI cannot run it**

### LAMBDA_PRESETS

What was varied: Each student's `lam` set to each preset and planned through the full pipeline. Each student's committed plan is the one under the preset written in `personas.py` and `scenarios.py`: Balanced for every student except far-below, which is Well-being first.

| Value tried | struggling (MATH 100 / CHEM 121 / ECON 101) | typical (MATH 200 / COSC 111 / MATH 221) | advanced (MATH 101 / ECON 101) | far-below (MATH 100) | mixed (MATH 101 / MATH 200 / CHEM 121) |
| --- | --- | --- | --- | --- | --- |
| Grades first (0.5) | 2/2/2 = 6 h | 2/2/1 = 5 h | 1/1 = 2 h | 5 = 5 h **[differs]** | 1/2/3 = 6 h |
| Balanced (1) | 2/2/2 = 6 h | 2/2/1 = 5 h | 1/1 = 2 h | 5 = 5 h **[differs]** | 1/2/3 = 6 h |
| Well-being first (2) | 2/2/2 = 6 h | 2/2/1 = 5 h | 1/1 = 2 h | 3 = 3 h | 1/2/3 = 6 h |

Result: the plan differs from the committed one for far-below at Grades first (0.5), Balanced (1).

- Committed: struggling Balanced; typical Balanced; advanced Balanced; far-below Well-being first; mixed Balanced.

### LAMBDA_PRESETS, wider sweep

What was varied: lambda as a number, the day's own P and S queries reused and the DP run again (the sweep of `bsp_eval.scenarios.lambda_sweep`, which `eval/results/personas_v3.md` also reports, on the five students). Lambda 0.1, 0.4, 5, 10, 20, 50 are outside the design's range (the design's range is the three presets).

| Value tried | struggling (MATH 100 / CHEM 121 / ECON 101) | typical (MATH 200 / COSC 111 / MATH 221) | advanced (MATH 101 / ECON 101) | far-below (MATH 100) | mixed (MATH 101 / MATH 200 / CHEM 121) |
| --- | --- | --- | --- | --- | --- |
| 0.1 (outside the design's range) | 2/2/2 = 6 h | 2/2/1 = 5 h | 1/1 = 2 h | 5 = 5 h **[differs]** | 1/2/3 = 6 h |
| 0.4 (outside the design's range) | 2/2/2 = 6 h | 2/2/1 = 5 h | 1/1 = 2 h | 5 = 5 h **[differs]** | 1/2/3 = 6 h |
| 0.5 | 2/2/2 = 6 h | 2/2/1 = 5 h | 1/1 = 2 h | 5 = 5 h **[differs]** | 1/2/3 = 6 h |
| 1 | 2/2/2 = 6 h | 2/2/1 = 5 h | 1/1 = 2 h | 5 = 5 h **[differs]** | 1/2/3 = 6 h |
| 2 | 2/2/2 = 6 h | 2/2/1 = 5 h | 1/1 = 2 h | 3 = 3 h | 1/2/3 = 6 h |
| 5 (outside the design's range) | 2/2/2 = 6 h | 2/2/1 = 5 h | 1/1 = 2 h | 0 = 0 h **[differs]** | 1/2/3 = 6 h |
| 10 (outside the design's range) | 2/2/2 = 6 h | 2/2/1 = 5 h | 1/0 = 1 h **[differs]** | 0 = 0 h **[differs]** | 1/2/3 = 6 h |
| 20 (outside the design's range) | 0/0/0 = 0 h **[differs]** | 2/2/1 = 5 h | 0/0 = 0 h **[differs]** | 0 = 0 h **[differs]** | 1/2/3 = 6 h |
| 50 (outside the design's range) | 0/0/0 = 0 h **[differs]** | 2/2/1 = 5 h | 0/0 = 0 h **[differs]** | 0 = 0 h **[differs]** | 1/2/3 = 6 h |

Result: the plan differs from the committed one for far-below at 0.1 (outside the design's range), 0.4 (outside the design's range), 0.5, 1, 5 (outside the design's range), 10 (outside the design's range), 20 (outside the design's range), 50 (outside the design's range); advanced at 10 (outside the design's range), 20 (outside the design's range), 50 (outside the design's range); struggling at 20 (outside the design's range), 50 (outside the design's range). (A table beyond the three presets: outside the design's range.)

- struggling: plan first differs from the plan at lambda 0.1 at lambda 20 (outside the design's range); every course at 0 h from lambda 20 (outside the design's range).
- typical: plan first differs from the plan at lambda 0.1 at never in this range; every course at 0 h from never in this range.
- advanced: plan first differs from the plan at lambda 0.1 at lambda 10 (outside the design's range); every course at 0 h from lambda 20 (outside the design's range).
- far-below: plan first differs from the plan at lambda 0.1 at lambda 2; every course at 0 h from lambda 5 (outside the design's range).
- mixed: plan first differs from the plan at lambda 0.1 at never in this range; every course at 0 h from never in this range.

### DAILY_CAP_HOURS

What was varied: The cap in H = min(free time, cap); the persona's free or manual hours are unchanged, so a cap above a student's own hours changes nothing by construction (H is shown).

| Value tried | struggling (MATH 100 / CHEM 121 / ECON 101) | typical (MATH 200 / COSC 111 / MATH 221) | advanced (MATH 101 / ECON 101) | far-below (MATH 100) | mixed (MATH 101 / MATH 200 / CHEM 121) |
| --- | --- | --- | --- | --- | --- |
| 4 | 1/2/1 = 4 h (H 4) **[differs]** | 1/2/1 = 4 h (H 4) **[differs]** | 1/1 = 2 h (H 4) | 3 = 3 h (H 4) | 1/1/2 = 4 h (H 4) **[differs]** |
| 6 (committed) | 2/2/2 = 6 h (H 6) | 2/2/1 = 5 h (H 5) | 1/1 = 2 h (H 6) | 3 = 3 h (H 6) | 1/2/3 = 6 h (H 6) |
| 8 | 2/2/2 = 6 h (H 6) | 2/2/1 = 5 h (H 5) | 1/1 = 2 h (H 6) | 3 = 3 h (H 6) | 1/2/3 = 6 h (H 6) |

Result: the plan differs from the committed one for struggling at 4; typical at 4; mixed at 4.

### LOAD_WINDOW_DAYS (W)

What was varied: Only the persona-side load counting: Load now counts the student's deadlines and exams in [day, day + W - 1] and Base load tomorrow in [day + 1, day + W]. The StudentLife tables #16 and #18 stay as learned at W = 3: they cannot be rebuilt for another W without the raw StudentLife files (`validate_window` has not been run on real data), so this shows the effect of the evidence only.

| Value tried | struggling (MATH 100 / CHEM 121 / ECON 101) | typical (MATH 200 / COSC 111 / MATH 221) | advanced (MATH 101 / ECON 101) | far-below (MATH 100) | mixed (MATH 101 / MATH 200 / CHEM 121) |
| --- | --- | --- | --- | --- | --- |
| 1 | 2/2/2 = 6 h (load med / med) | 2/2/1 = 5 h (load low / med) | 1/1 = 2 h (load low / low) | 3 = 3 h (load med / med) | 1/2/3 = 6 h (load low / med) |
| 2 | 2/2/2 = 6 h (load high / med) | 2/2/1 = 5 h (load med / med) | 1/1 = 2 h (load low / low) | 3 = 3 h (load high / med) | 1/2/3 = 6 h (load med / med) |
| 3 (committed) | 2/2/2 = 6 h (load high / med) | 2/2/1 = 5 h (load med / high) | 1/1 = 2 h (load low / med) | 3 = 3 h (load high / med) | 1/2/3 = 6 h (load med / high) |
| 5 | 2/2/2 = 6 h (load high / high) | 2/2/1 = 5 h (load high / high) | 1/1 = 2 h (load med / med) | 5 = 5 h (load high / high) **[differs]** | 1/2/3 = 6 h (load high / high) |
| 7 | 2/2/2 = 6 h (load high / high) | 2/2/1 = 5 h (load high / high) | 1/1 = 2 h (load med / med) | 5 = 5 h (load high / high) **[differs]** | 1/2/3 = 6 h (load high / high) |

Result: the plan differs from the committed one for far-below at 5, 7.

### LOAD_CUTS (how deadlines are counted)

What was varied: The cut points (0 / 1 / 2+) and W = 3 stay committed; the persona's deadline counts change, through the pipeline's own `load_level`. Exams as 2: every exam is counted twice. By grade weight: an exam worth w of the final grade counts round(w / reference) deadlines (at least 1), with a reference of 10% or 25% of the final grade; every other dated item counts 1, because the personas give no weight for them. The reference is this sweep's own assumption, not a design number.

| Value tried | struggling (MATH 100 / CHEM 121 / ECON 101) | typical (MATH 200 / COSC 111 / MATH 221) | advanced (MATH 101 / ECON 101) | far-below (MATH 100) | mixed (MATH 101 / MATH 200 / CHEM 121) |
| --- | --- | --- | --- | --- | --- |
| unweighted count (committed) | 2/2/2 = 6 h (load high / med) | 2/2/1 = 5 h (load med / high) | 1/1 = 2 h (load low / med) | 3 = 3 h (load high / med) | 1/2/3 = 6 h (load med / high) |
| exams counted as 2 deadlines | 2/2/2 = 6 h (load high / med) | 2/2/1 = 5 h (load med / high) | 1/1 = 2 h (load low / high) | 3 = 3 h (load high / med) | 1/2/3 = 6 h (load med / high) |
| by grade weight, reference 10% | 2/2/2 = 6 h (load high / med) | 2/2/1 = 5 h (load med / high) | 1/1 = 2 h (load low / high) | 3 = 3 h (load high / med) | 1/2/3 = 6 h (load med / high) |
| by grade weight, reference 25% | 2/2/2 = 6 h (load high / med) | 2/2/1 = 5 h (load med / high) | 1/1 = 2 h (load low / high) | 3 = 3 h (load high / med) | 1/2/3 = 6 h (load med / high) |

Result: no plan changes anywhere in the range.

- The load evidence itself changed for 1 of 5 students (advanced); for struggling, typical, far-below, mixed the load levels are identical in every row, so this sweep could not change their plan.

### STRESS_WEIGHTS

What was varied: The weights on Stress next = low / med / high in E[stress next]; the stress network and every probability are the committed ones, and the DP is run again. Each cell also gives the change in E[stress next] from 0 h to 5 h with its sign: a plus sign means more study raises E[stress next], a minus sign means it lowers it.

| Value tried | struggling (MATH 100 / CHEM 121 / ECON 101) | typical (MATH 200 / COSC 111 / MATH 221) | advanced (MATH 101 / ECON 101) | far-below (MATH 100) | mixed (MATH 101 / MATH 200 / CHEM 121) |
| --- | --- | --- | --- | --- | --- |
| 0 / 0.5 / 1 (committed) | 2/2/2 = 6 h (E[stress] 0 to 5 h +0.0134) | 2/2/1 = 5 h (E[stress] 0 to 5 h +0.0000) | 1/1 = 2 h (E[stress] 0 to 5 h +0.0095) | 3 = 3 h (E[stress] 0 to 5 h +0.0134) | 1/2/3 = 6 h (E[stress] 0 to 5 h +0.0000) |
| 0 / 0.25 / 1 | 2/2/2 = 6 h (E[stress] 0 to 5 h +0.0443) | 2/2/1 = 5 h (E[stress] 0 to 5 h +0.0000) | 1/1 = 2 h (E[stress] 0 to 5 h +0.0392) | 0 = 0 h (E[stress] 0 to 5 h +0.0443) **[differs]** | 1/2/3 = 6 h (E[stress] 0 to 5 h +0.0000) |
| 0 / 0.75 / 1 | 2/2/2 = 6 h (E[stress] 0 to 5 h -0.0175) | 2/2/1 = 5 h (E[stress] 0 to 5 h +0.0000) | 4/1 = 5 h (E[stress] 0 to 5 h -0.0201) **[differs]** | 5 = 5 h (E[stress] 0 to 5 h -0.0175) **[differs]** | 1/2/3 = 6 h (E[stress] 0 to 5 h +0.0000) |

Result: the plan differs from the committed one for far-below at 0 / 0.25 / 1, 0 / 0.75 / 1; advanced at 0 / 0.75 / 1.

Why the sign depends on the weights: the learned table #18, P(Stress next | Stress now = high, Load tomorrow), as Load tomorrow goes low, med, high (more study moves load tomorrow up, #17), and E[stress next] under each weights setting (high is the tap of the far-below and struggling students).

| Load tomorrow | P(low) | P(med) | P(high) | E at 0 / 0.5 / 1 | E at 0 / 0.25 / 1 | E at 0 / 0.75 / 1 |
| --- | --- | --- | --- | --- | --- | --- |
| low | 0.1455 | 0.3727 | 0.4818 | 0.6682 | 0.5750 | 0.7614 |
| med | 0.1467 | 0.3067 | 0.5467 | 0.7000 | 0.6233 | 0.7767 |
| high | 0.1951 | 0.1829 | 0.6220 | 0.7134 | 0.6677 | 0.7591 |

E[stress next] as Load tomorrow goes low to med to high is non-decreasing at 0 / 0.5 / 1; non-decreasing at 0 / 0.25 / 1; not monotone at 0 / 0.75 / 1.

### MODULE_DIFFICULTY_POINTS

**not swept here: needs the raw OULAD rebuild. It cuts class means into easy / med / hard when the OULAD module-difficulty table #5 is counted and for the extension's evidence; the personas carry difficulty levels directly. To run it: in a scratch checkout set `MODULE_DIFFICULTY_POINTS` in `priors/bsp_priors/constants_v3.py` to each of 3 and 8; run `python -m bsp_priors.oulad_v3 --raw <OULAD csv dir> --out <scratch dir>`, then `python -m bsp_priors.publish_v3 --tables <scratch dir> --out <scratch dir>/cpts-v3.json`, then plan each student with `bsp_eval.scenarios.plan_day(persona, load_cpts(<scratch dir>/cpts-v3.json))`. The raw OULAD files are not in the repository, so CI cannot run it**

### STUDY_SPACING_CUTS

What was varied: The personas carry Study so far as a level, not as a spacing count, so a cut cannot be moved here. What moving a cut does is put a student who sits next to it in the neighbouring level, so every observed Study so far is moved one level (low stays low, high stays high). That is the largest effect a +/- 1 shift can have on a persona, not the effect for one particular count.

| Value tried | struggling (MATH 100 / CHEM 121 / ECON 101) | typical (MATH 200 / COSC 111 / MATH 221) | advanced (MATH 101 / ECON 101) | far-below (MATH 100) | mixed (MATH 101 / MATH 200 / CHEM 121) |
| --- | --- | --- | --- | --- | --- |
| one level lower | 2/2/2 = 6 h | 2/2/1 = 5 h | 3/3 = 6 h **[differs]** | 3 = 3 h | 2/2/2 = 6 h **[differs]** |
| committed levels | 2/2/2 = 6 h | 2/2/1 = 5 h | 1/1 = 2 h | 3 = 3 h | 1/2/3 = 6 h |
| one level higher | 2/2/2 = 6 h | 1/1/3 = 5 h **[differs]** | 1/1 = 2 h | 3 = 3 h | 1/1/4 = 6 h **[differs]** |

Result: the plan differs from the committed one for advanced at one level lower; mixed at one level lower, one level higher; typical at one level higher.

### LINKING_MIN_STUDENTS

What was varied: Table #11 rebuilt in memory by `linking_v3.build_linking_counts` and `publish_v3.build` from the committed UBC bins in a scratch copy of the CSVs; everything else committed.

| Value tried | struggling (MATH 100 / CHEM 121 / ECON 101) | typical (MATH 200 / COSC 111 / MATH 221) | advanced (MATH 101 / ECON 101) | far-below (MATH 100) | mixed (MATH 101 / MATH 200 / CHEM 121) |
| --- | --- | --- | --- | --- | --- |
| 100 | 2/2/2 = 6 h | 2/2/1 = 5 h | 1/1 = 2 h | 3 = 3 h | 1/2/3 = 6 h |
| 300 (committed) | 2/2/2 = 6 h | 2/2/1 = 5 h | 1/1 = 2 h | 3 = 3 h | 1/2/3 = 6 h |
| 1000 | 2/2/2 = 6 h | 2/2/1 = 5 h | 1/1 = 2 h | 3 = 3 h | 1/2/3 = 6 h |

Result: no plan changes anywhere in the range.

- Courses of the five students with their own table: min 100: 7 of 7; min 300: 7 of 7; min 1,000: 7 of 7. Courses in the whole file with their own table: min 100: 652; min 300: 305; min 1,000: 80.

### MASTERY_RANK_SCOPE

What was varied: `publish_v3.build(variant="within_assessment")` in memory, the default before issue #270: Mastery ranked within each assessment, and Exam standing counted from the six real exams, tied across Exam difficulty (the variant changes both, as in `eval/results/personas_v3.md`).

| Value tried | struggling (MATH 100 / CHEM 121 / ECON 101) | typical (MATH 200 / COSC 111 / MATH 221) | advanced (MATH 101 / ECON 101) | far-below (MATH 100) | mixed (MATH 101 / MATH 200 / CHEM 121) |
| --- | --- | --- | --- | --- | --- |
| "course_relative" (committed) | 2/2/2 = 6 h | 2/2/1 = 5 h | 1/1 = 2 h | 3 = 3 h | 1/2/3 = 6 h |
| "within_assessment" | 0/3/3 = 6 h **[differs]** | 2/2/1 = 5 h | 1/1 = 2 h | 0 = 0 h **[differs]** | 1/3/2 = 6 h **[differs]** |

Result: the plan differs from the committed one for struggling at "within_assessment"; far-below at "within_assessment"; mixed at "within_assessment".

## Joint table: lambda x theta (for the lambda decision)

The single-constant sweeps cannot show how the two interact, so this varies both at once for the three personas: the plan (hours per course, in exam order) and total hours, with every other number committed. theta 0.2 is committed and 0.3 is the top of the design's range; theta 0.5 and 1.0 are outside the design's range, shown for the lambda decision. Lambda 0.5, 1 and 2 are the presets; lambda 5 and 20 is outside the design's range (the design's range is the three presets). A plan that differs from the persona's committed plan (Balanced, lambda 1, theta 0.2) is marked. This reports; it does not recommend a setting.

### struggling (MATH 100 / CHEM 121 / ECON 101)

| lambda | theta 0.2 (committed) | theta 0.3 | theta 0.5 (outside the design's range, shown for the lambda decision) | theta 1 (outside the design's range, shown for the lambda decision) |
| --- | --- | --- | --- | --- |
| 0.5 | 2/2/2 = 6 h | 2/2/2 = 6 h | 2/2/2 = 6 h | 2/2/2 = 6 h |
| 1 (committed Balanced) | 2/2/2 = 6 h | 2/2/2 = 6 h | 2/2/2 = 6 h | 2/2/2 = 6 h |
| 2 | 2/2/2 = 6 h | 2/2/2 = 6 h | 2/2/2 = 6 h | 2/2/2 = 6 h |
| 5 (outside the design's range) | 2/2/2 = 6 h | 2/2/2 = 6 h | 2/2/2 = 6 h | 2/2/2 = 6 h |
| 20 (outside the design's range) | 0/0/0 = 0 h **[differs]** | 0/0/0 = 0 h **[differs]** | 0/0/0 = 0 h **[differs]** | 0/0/0 = 0 h **[differs]** |

### typical (MATH 200 / COSC 111 / MATH 221)

| lambda | theta 0.2 (committed) | theta 0.3 | theta 0.5 (outside the design's range, shown for the lambda decision) | theta 1 (outside the design's range, shown for the lambda decision) |
| --- | --- | --- | --- | --- |
| 0.5 | 2/2/1 = 5 h | 2/2/1 = 5 h | 2/2/1 = 5 h | 2/2/1 = 5 h |
| 1 (committed Balanced) | 2/2/1 = 5 h | 2/2/1 = 5 h | 2/2/1 = 5 h | 2/2/1 = 5 h |
| 2 | 2/2/1 = 5 h | 2/2/1 = 5 h | 2/2/1 = 5 h | 2/2/1 = 5 h |
| 5 (outside the design's range) | 2/2/1 = 5 h | 2/2/1 = 5 h | 2/2/1 = 5 h | 2/2/1 = 5 h |
| 20 (outside the design's range) | 2/2/1 = 5 h | 2/2/1 = 5 h | 2/2/1 = 5 h | 2/2/1 = 5 h |

### advanced (MATH 101 / ECON 101)

| lambda | theta 0.2 (committed) | theta 0.3 | theta 0.5 (outside the design's range, shown for the lambda decision) | theta 1 (outside the design's range, shown for the lambda decision) |
| --- | --- | --- | --- | --- |
| 0.5 | 1/1 = 2 h | 1/1 = 2 h | 1/1 = 2 h | 1/1 = 2 h |
| 1 (committed Balanced) | 1/1 = 2 h | 1/1 = 2 h | 1/1 = 2 h | 1/1 = 2 h |
| 2 | 1/1 = 2 h | 1/1 = 2 h | 1/1 = 2 h | 1/1 = 2 h |
| 5 (outside the design's range) | 1/1 = 2 h | 1/1 = 2 h | 1/0 = 1 h **[differs]** | 0/0 = 0 h **[differs]** |
| 20 (outside the design's range) | 0/0 = 0 h **[differs]** | 0/0 = 0 h **[differs]** | 0/0 = 0 h **[differs]** | 0/0 = 0 h **[differs]** |
