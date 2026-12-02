# Sensitivity sweeps of the assumed numbers (v3): findings first, then the tables

- Of the 14 assumed numbers swept here over the design's stated ranges, 12 change at least one student's plan. Ordered by how many (student, value) cells differ from the committed plan: LOAD_WINDOW_DAYS 6 (advanced, struggling, far-below) [persona-side load counting only: the StudentLife tables #16 and #18 stay as learned at W = 3, and there is no command to rebuild them for another W yet, because issue #185 needs the raw StudentLife download]; STUDY_SPACING_CUTS 6 (typical, advanced, mixed, struggling) [a whole level for every observed course at once, an upper bound for a +/- 1 shift of a cut]; THETA 5 (struggling, far-below, advanced); PREP_BASE 5 (typical, advanced, mixed); PREP_DIMINISH 5 (struggling, mixed, typical); STRESS_WEIGHTS 5 (struggling, advanced, far-below); PREP_GAIN 4 (struggling, mixed); CRAM 3 (struggling, advanced); LAMBDA_PRESETS 3 (struggling, advanced); DAILY_CAP_HOURS 2 (typical, mixed); MASTERY_RANK_SCOPE 2 (struggling, mixed) [the variant also swaps the exam-standing table to the proxy CSV, so this is not Mastery ranking alone]; PREP_SPACING 1 (struggling). No plan changes for any of the five students under: LOAD_CUTS (sweep could not move the evidence for 4 of 5 students; the load evidence changed only for advanced, and that plan did not change); LINKING_MIN_STUDENTS (sweep could not move the evidence: all 7 persona courses keep their own table at 100, 300 and 1,000, so no table a persona uses changed; not informative for these students). PREP_WINDOW_DAYS and MODULE_DIFFICULTY_POINTS are not swept here: they need the raw OULAD rebuild.
- The three lambda presets (1, 5, 20) give the same plan for 1 of the 3 main personas. The students among the five that they do move: struggling (6 h / 1 h / 0 h at Grades first / Balanced / Well-being first); advanced (2 h / 2 h / 0 h at Grades first / Balanced / Well-being first). Smallest lambda in the wider sweep at which the plan differs from the plan at 0.1 / at which every course gets 0 h: struggling 5 / 10; typical never in 0.1 to 50 / never in 0.1 to 50; advanced 10 / 20. Lambda 0.1, 0.4, 2, 10, 50 are outside the design's range (the design's range is the three presets 1, 5, 20), so a threshold at one of them is outside it too. Why lambda has to be large: StudentLife shows only a weak link between deadline load and stress, so from 0 h to 5 h E[stress next] (committed weights 0 / 0.5 / 1) rises by 0.0000 to 0.0134 across the five students (about 0.0027 per hour at most; flat when tomorrow's load is already high), while P(final >= t) changes by +0.0046 to +0.0445 for the courses the bounds do not settle, and is lower at some hour than at the hour before for 0 of the 12 planned courses of these five students. At lambda 5 (Balanced) the stress cost of 5 h is at most 0.0671, and at lambda 20 (Well-being first) 0.2683.
- Stress-side assumptions, each over its own range, change the plan of: THETA (struggling, far-below, advanced); CRAM (struggling, advanced); STRESS_WEIGHTS (struggling, advanced, far-below); LOAD_WINDOW_DAYS (advanced, struggling, far-below); LOAD_CUTS (no student). Main personas whose plan any of them changes: struggling, advanced. STRESS_WEIGHTS, direction of the hours effect: at 0 / 0.5 / 1 (committed) from 0 h to 5 h E[stress next] rises for struggling, advanced, far-below, is flat for typical, mixed; at 0 / 0.25 / 1 from 0 h to 5 h E[stress next] rises for struggling, advanced, far-below, is flat for typical, mixed; at 0 / 0.75 / 1 from 0 h to 5 h E[stress next] falls for struggling, advanced, far-below, is flat for typical, mixed. At 0 / 0.25 / 1 the plan changes for struggling, advanced; the direction of the hours effect differs from the committed weights for none of them. The plan changes without a flip for struggling, advanced.At 0 / 0.75 / 1 the plan changes for struggling, advanced, far-below; the direction of the hours effect differs from the committed weights for struggling, advanced, far-below (struggling 0.7000 to 0.7134 at the committed weights, 0.7767 to 0.7591 here; advanced 0.5068 to 0.5163 at the committed weights, 0.6254 to 0.6053 here; far-below 0.7000 to 0.7134 at the committed weights, 0.7767 to 0.7591 here). So the plan changes because the direction of the stress effect flips, not because the stress cost is larger.
- Joint lambda x theta (three personas; lambda 0.4, 1, 5, 20 by theta 0.2, 0.3, 0.5, 1). Lambda within the presets (1, 5 and 20) changes the plan in 8 of 12 (persona, theta) cells (struggling at 0.2; struggling at 0.3; struggling at 0.5; struggling at 1; advanced at 0.2; advanced at 0.3; advanced at 0.5; advanced at 1); including lambda 0.4, outside the design's range, in 8 of 12. Theta within 0.2 to 0.3 changes the plan in 2 of 12 (persona, lambda) rows (struggling at 5; advanced at 5); including theta 0.5 and 1.0, outside the design's range, in 2 of 12 (struggling at 5; advanced at 5). Within both ranges (lambda 1, 5 and 20, theta 0.2 and 0.3) 8 of 18 cells differ from the persona's committed plan.
- These are reports for the project owner's decisions on the lambda presets and the stress model's assumed strength. Nothing in this file was tuned: no constant, table, persona or scenario was changed, and no range was widened to make a sweep show a change. A sweep that shows none is the result.

Simulated students only (`eval/bsp_eval/personas.py`, `eval/bsp_eval/scenarios.py`). Regenerate with `python -m bsp_eval.sensitivity_v3 --out eval/results/sensitivity_v3.md`; `eval/tests/test_sensitivity_v3.py` regenerates it and compares. Planned day 2026-12-07, tables `priors/tables/cpts-v3.json`. One assumed number is varied at a time (ranges: docs/design-v3.md, Decision layer, Assumed numbers) and everything else stays at its committed value; each student keeps the lambda preset it is written with. A cell is the hours per course, in the order of the header, then the total hours; **[differs]** marks a plan that differs from the same student's plan at the committed value. The students are the three personas, the far-below-target student and the mixed three-course day.

## Summary

| Constant | Range tried | Changes a plan? (yes/no, which student, at which value) |
| --- | --- | --- |
| THETA | 0, 0.1, 0.2, 0.3 | yes: struggling at 0, 0.1, 0.3; far-below at 0; advanced at 0.3 |
| CRAM | all 1.0; each of le2 / d3_7 / gt7 +/- 0.5 | yes: struggling at 1.5 / 0.5 / 0.5 (d3_7 -0.5), 1.5 / 1.5 / 0.5 (d3_7 +0.5); advanced at 1.5 / 1.5 / 0.5 (d3_7 +0.5) |
| PREP_BASE | 0.5, 1 | yes: typical at 0.5; advanced at 0.5, 1; mixed at 0.5, 1 |
| PREP_GAIN | 1, 2 | yes: struggling at 1, 2; mixed at 1, 2 |
| PREP_DIMINISH | 0.5, 0.9 | yes: struggling at 0.5, 0.9; mixed at 0.5, 0.9; typical at 0.9 |
| PREP_SPACING | all 1.0 (no spacing effect) | yes: struggling at 1 / 1 / 1 (all 1.0) |
| PREP_WINDOW_DAYS | 7 and 28 days | not swept here: needs the raw OULAD rebuild |
| LAMBDA_PRESETS | Grades first 1, Balanced 5, Well-being first 20 | yes: struggling at Grades first (1), Well-being first (20); advanced at Well-being first (20) |
| LAMBDA_PRESETS, wider sweep | lambda 1, 5, 20 (the three presets) and 0.1, 0.4, 2, 10, 50 (outside the design's range) | yes: struggling at 0.1 (outside the design's range), 0.4 (outside the design's range), 1, 2 (outside the design's range), 10 (outside the design's range), 20, 50 (outside the design's range); far-below at 0.1 (outside the design's range), 0.4 (outside the design's range); advanced at 10 (outside the design's range), 20, 50 (outside the design's range) |
| DAILY_CAP_HOURS | 4, 6, 8 hours | yes: typical at 4; mixed at 4 |
| LOAD_WINDOW_DAYS (W) | W in 1, 2, 3, 5, 7 | yes: advanced at 1, 2; struggling at 5, 7; far-below at 5, 7 (persona-side load counting only: the StudentLife tables #16 and #18 stay as learned at W = 3, and there is no command to rebuild them for another W yet, because issue #185 needs the raw StudentLife download) |
| LOAD_CUTS (how deadlines are counted) | exams counted as 2 deadlines; deadlines counted by grade weight | no (sweep could not move the evidence for 4 of 5 students; the load evidence changed only for advanced, and that plan did not change) |
| STRESS_WEIGHTS | 0 / 0.25 / 1 and 0 / 0.75 / 1 | yes: struggling at 0 / 0.25 / 1, 0 / 0.75 / 1; advanced at 0 / 0.25 / 1, 0 / 0.75 / 1; far-below at 0 / 0.75 / 1 |
| MODULE_DIFFICULTY_POINTS | 3 and 8 points | not swept here: needs the raw OULAD rebuild |
| STUDY_SPACING_CUTS | each cut +/- 1 | yes: typical at one level lower, one level higher; advanced at one level lower; mixed at one level lower, one level higher; struggling at one level higher (a whole level for every observed course at once, an upper bound for a +/- 1 shift of a cut) |
| LINKING_MIN_STUDENTS | 100 and 1,000 students | no (sweep could not move the evidence: all 7 persona courses keep their own table at 100, 300 and 1,000, so no table a persona uses changed; not informative for these students) |
| MASTERY_RANK_SCOPE | "assessment" and "course_relative" | yes: struggling at "course_relative"; mixed at "course_relative" (the variant also swaps the exam-standing table to the proxy CSV, so this is not Mastery ranking alone) |
| joint lambda x theta | lambda 1, 5 and 20 (presets) and 0.4 (outside the design's range) by theta 0.2, 0.3 and 0.5, 1.0 (outside the design's range) | lambda: 8 of 12 cells within the presets, 8 of 12 including 0.4; theta: 2 of 12 rows within 0.2 to 0.3, 2 of 12 including 0.5 and 1.0 |

Constants covered: 16 of 16 in `ASSUMED_CONSTANTS` (CRAM, DAILY_CAP_HOURS, LAMBDA_PRESETS, LINKING_MIN_STUDENTS, LOAD_CUTS, LOAD_WINDOW_DAYS, MASTERY_RANK_SCOPE, MODULE_DIFFICULTY_POINTS, PREP_BASE, PREP_DIMINISH, PREP_GAIN, PREP_SPACING, PREP_WINDOW_DAYS, STRESS_WEIGHTS, STUDY_SPACING_CUTS, THETA).

## Context: what the utility is made of (committed tables, each student at its own lambda)

P(final >= t) at 0 h and 5 h for each planned course, and E[stress next] at 0 h and 5 h total (the student's stress curve is flat above 5 h). A course settled by bounds shows 0 or 1 at both.

| Student | Course | P at 0 h | P at 5 h | E[stress next] at 0 h | at 5 h | P falls at some hour? |
| --- | --- | --- | --- | --- | --- | --- |
| struggling | MATH 100 | 0.3644 | 0.3854 | 0.7000 | 0.7134 | no |
| struggling | CHEM 121 | 0.7300 | 0.7609 | 0.7000 | 0.7134 | no |
| struggling | ECON 101 | 0.6595 | 0.6939 | 0.7000 | 0.7134 | no |
| typical | MATH 200 | 0.6840 | 0.7261 | 0.5384 | 0.5384 | no |
| typical | COSC 111 | 0.4419 | 0.4864 | 0.5384 | 0.5384 | no |
| typical | MATH 221 | 0.7601 | 0.7894 | 0.5384 | 0.5384 | no |
| advanced | MATH 101 | 0.6714 | 0.7009 | 0.5068 | 0.5163 | no |
| advanced | ECON 101 | 0.9089 | 0.9214 | 0.5068 | 0.5163 | no |
| far-below | MATH 100 | 0.0403 | 0.0448 | 0.7000 | 0.7134 | no |
| mixed | MATH 101 | 0.6714 | 0.7009 | 0.5384 | 0.5384 | no |
| mixed | MATH 200 | 0.6840 | 0.7261 | 0.5384 | 0.5384 | no |
| mixed | CHEM 121 | 0.7300 | 0.7609 | 0.5384 | 0.5384 | no |

## One number at a time

### THETA

What was varied: #17 regenerated with `load_tomorrow_table(theta=...)`; CRAM and everything else committed.

| Value tried | struggling (MATH 100 / CHEM 121 / ECON 101) | typical (MATH 200 / COSC 111 / MATH 221) | advanced (MATH 101 / ECON 101) | far-below (MATH 100) | mixed (MATH 101 / MATH 200 / CHEM 121) |
| --- | --- | --- | --- | --- | --- |
| 0 | 0/3/3 = 6 h **[differs]** | 2/2/1 = 5 h | 1/1 = 2 h | 5 = 5 h **[differs]** | 1/3/2 = 6 h |
| 0.1 | 0/3/3 = 6 h **[differs]** | 2/2/1 = 5 h | 1/1 = 2 h | 0 = 0 h | 1/3/2 = 6 h |
| 0.2 (committed) | 0/0/1 = 1 h | 2/2/1 = 5 h | 1/1 = 2 h | 0 = 0 h | 1/3/2 = 6 h |
| 0.3 | 0/0/0 = 0 h **[differs]** | 2/2/1 = 5 h | 1/0 = 1 h **[differs]** | 0 = 0 h | 1/3/2 = 6 h |

Result: the plan differs from the committed one for struggling at 0, 0.1, 0.3; far-below at 0; advanced at 0.3.

### CRAM

What was varied: #17 regenerated with `load_tomorrow_table(cram=...)`; THETA committed. The value is the cram factor for le2 / d3_7 / gt7.

| Value tried | struggling (MATH 100 / CHEM 121 / ECON 101) | typical (MATH 200 / COSC 111 / MATH 221) | advanced (MATH 101 / ECON 101) | far-below (MATH 100) | mixed (MATH 101 / MATH 200 / CHEM 121) |
| --- | --- | --- | --- | --- | --- |
| 1.5 / 1 / 0.5 (committed) | 0/0/1 = 1 h | 2/2/1 = 5 h | 1/1 = 2 h | 0 = 0 h | 1/3/2 = 6 h |
| 1 / 1 / 1 (all 1.0) | 0/0/1 = 1 h | 2/2/1 = 5 h | 1/1 = 2 h | 0 = 0 h | 1/3/2 = 6 h |
| 1 / 1 / 0.5 (le2 -0.5) | 0/0/1 = 1 h | 2/2/1 = 5 h | 1/1 = 2 h | 0 = 0 h | 1/3/2 = 6 h |
| 2 / 1 / 0.5 (le2 +0.5) | 0/0/1 = 1 h | 2/2/1 = 5 h | 1/1 = 2 h | 0 = 0 h | 1/3/2 = 6 h |
| 1.5 / 0.5 / 0.5 (d3_7 -0.5) | 0/3/3 = 6 h **[differs]** | 2/2/1 = 5 h | 1/1 = 2 h | 0 = 0 h | 1/3/2 = 6 h |
| 1.5 / 1.5 / 0.5 (d3_7 +0.5) | 0/0/0 = 0 h **[differs]** | 2/2/1 = 5 h | 1/0 = 1 h **[differs]** | 0 = 0 h | 1/3/2 = 6 h |
| 1.5 / 1 / 0 (gt7 -0.5) | 0/0/1 = 1 h | 2/2/1 = 5 h | 1/1 = 2 h | 0 = 0 h | 1/3/2 = 6 h |
| 1.5 / 1 / 1 (gt7 +0.5) | 0/0/1 = 1 h | 2/2/1 = 5 h | 1/1 = 2 h | 0 = 0 h | 1/3/2 = 6 h |

Result: the plan differs from the committed one for struggling at 1.5 / 0.5 / 0.5 (d3_7 -0.5), 1.5 / 1.5 / 0.5 (d3_7 +0.5); advanced at 1.5 / 1.5 / 0.5 (d3_7 +0.5).

### PREP_BASE

What was varied: #7 regenerated with `preparation_table(base=...)`; the other three preparation constants committed.

| Value tried | struggling (MATH 100 / CHEM 121 / ECON 101) | typical (MATH 200 / COSC 111 / MATH 221) | advanced (MATH 101 / ECON 101) | far-below (MATH 100) | mixed (MATH 101 / MATH 200 / CHEM 121) |
| --- | --- | --- | --- | --- | --- |
| 0.5 | 0/0/1 = 1 h | 0/3/2 = 5 h **[differs]** | 2/1 = 3 h **[differs]** | 0 = 0 h | 2/3/1 = 6 h **[differs]** |
| 0.75 (committed) | 0/0/1 = 1 h | 2/2/1 = 5 h | 1/1 = 2 h | 0 = 0 h | 1/3/2 = 6 h |
| 1 | 0/0/1 = 1 h | 2/2/1 = 5 h | 0/0 = 0 h **[differs]** | 0 = 0 h | 0/2/4 = 6 h **[differs]** |

Result: the plan differs from the committed one for typical at 0.5; advanced at 0.5, 1; mixed at 0.5, 1.

### PREP_GAIN

What was varied: #7 regenerated with `preparation_table(gain=...)`; the other three preparation constants committed.

| Value tried | struggling (MATH 100 / CHEM 121 / ECON 101) | typical (MATH 200 / COSC 111 / MATH 221) | advanced (MATH 101 / ECON 101) | far-below (MATH 100) | mixed (MATH 101 / MATH 200 / CHEM 121) |
| --- | --- | --- | --- | --- | --- |
| 1 | 0/0/0 = 0 h **[differs]** | 2/2/1 = 5 h | 1/1 = 2 h | 0 = 0 h | 2/3/1 = 6 h **[differs]** |
| 1.5 (committed) | 0/0/1 = 1 h | 2/2/1 = 5 h | 1/1 = 2 h | 0 = 0 h | 1/3/2 = 6 h |
| 2 | 0/1/1 = 2 h **[differs]** | 2/2/1 = 5 h | 1/1 = 2 h | 0 = 0 h | 1/2/3 = 6 h **[differs]** |

Result: the plan differs from the committed one for struggling at 1, 2; mixed at 1, 2.

### PREP_DIMINISH

What was varied: #7 regenerated with `preparation_table(diminish=...)`; the other three preparation constants committed.

| Value tried | struggling (MATH 100 / CHEM 121 / ECON 101) | typical (MATH 200 / COSC 111 / MATH 221) | advanced (MATH 101 / ECON 101) | far-below (MATH 100) | mixed (MATH 101 / MATH 200 / CHEM 121) |
| --- | --- | --- | --- | --- | --- |
| 0.5 | 0/1/1 = 2 h **[differs]** | 2/2/1 = 5 h | 1/1 = 2 h | 0 = 0 h | 1/2/3 = 6 h **[differs]** |
| 0.7 (committed) | 0/0/1 = 1 h | 2/2/1 = 5 h | 1/1 = 2 h | 0 = 0 h | 1/3/2 = 6 h |
| 0.9 | 0/0/0 = 0 h **[differs]** | 0/4/1 = 5 h **[differs]** | 1/1 = 2 h | 0 = 0 h | 2/4/0 = 6 h **[differs]** |

Result: the plan differs from the committed one for struggling at 0.5, 0.9; mixed at 0.5, 0.9; typical at 0.9.

### PREP_SPACING

What was varied: #7 regenerated with `preparation_table(spacing=...)`; value is m for le2 / d3_7 / gt7.

| Value tried | struggling (MATH 100 / CHEM 121 / ECON 101) | typical (MATH 200 / COSC 111 / MATH 221) | advanced (MATH 101 / ECON 101) | far-below (MATH 100) | mixed (MATH 101 / MATH 200 / CHEM 121) |
| --- | --- | --- | --- | --- | --- |
| 0.6 / 1 / 1.2 (committed) | 0/0/1 = 1 h | 2/2/1 = 5 h | 1/1 = 2 h | 0 = 0 h | 1/3/2 = 6 h |
| 1 / 1 / 1 (all 1.0) | 0/0/0 = 0 h **[differs]** | 2/2/1 = 5 h | 1/1 = 2 h | 0 = 0 h | 1/3/2 = 6 h |

Result: the plan differs from the committed one for struggling at 1 / 1 / 1 (all 1.0).

### PREP_WINDOW_DAYS

**not swept here: needs the raw OULAD rebuild. It sets the days of VLE activity that stand in for Preparation in the counted OULAD table #10, so a different window needs the raw OULAD files, which are not available here. To run it: in a scratch checkout set `PREP_WINDOW_DAYS` in `priors/bsp_priors/constants_v3.py` to each of 7 and 28; run `python -m bsp_priors.oulad_v3 --raw <OULAD csv dir> --out <scratch dir>`, then `python -m bsp_priors.publish_v3 --tables <scratch dir> --out <scratch dir>/cpts-v3.json`, then plan each student with `bsp_eval.scenarios.plan_day(persona, load_cpts(<scratch dir>/cpts-v3.json))`. The raw OULAD files are not in the repository, so CI cannot run it**

### LAMBDA_PRESETS

What was varied: Each student's `lam` set to each preset and planned through the full pipeline. Each student's committed plan is the one under the preset written in `personas.py` and `scenarios.py`: Balanced for every student except far-below, which is Well-being first.

| Value tried | struggling (MATH 100 / CHEM 121 / ECON 101) | typical (MATH 200 / COSC 111 / MATH 221) | advanced (MATH 101 / ECON 101) | far-below (MATH 100) | mixed (MATH 101 / MATH 200 / CHEM 121) |
| --- | --- | --- | --- | --- | --- |
| Grades first (1) | 0/3/3 = 6 h **[differs]** | 2/2/1 = 5 h | 1/1 = 2 h | 0 = 0 h | 1/3/2 = 6 h |
| Balanced (5) | 0/0/1 = 1 h | 2/2/1 = 5 h | 1/1 = 2 h | 0 = 0 h | 1/3/2 = 6 h |
| Well-being first (20) | 0/0/0 = 0 h **[differs]** | 2/2/1 = 5 h | 0/0 = 0 h **[differs]** | 0 = 0 h | 1/3/2 = 6 h |

Result: the plan differs from the committed one for struggling at Grades first (1), Well-being first (20); advanced at Well-being first (20).

- Committed: struggling Balanced; typical Balanced; advanced Balanced; far-below Well-being first; mixed Balanced.

### LAMBDA_PRESETS, wider sweep

What was varied: lambda as a number, the day's own P and S queries reused and the DP run again (the sweep of `bsp_eval.scenarios.lambda_sweep`, which `eval/results/personas_v3.md` also reports, on the five students). Lambda 0.1, 0.4, 2, 10, 50 are outside the design's range (the design's range is the three presets).

| Value tried | struggling (MATH 100 / CHEM 121 / ECON 101) | typical (MATH 200 / COSC 111 / MATH 221) | advanced (MATH 101 / ECON 101) | far-below (MATH 100) | mixed (MATH 101 / MATH 200 / CHEM 121) |
| --- | --- | --- | --- | --- | --- |
| 0.1 (outside the design's range) | 0/3/3 = 6 h **[differs]** | 2/2/1 = 5 h | 1/1 = 2 h | 5 = 5 h **[differs]** | 1/3/2 = 6 h |
| 0.4 (outside the design's range) | 0/3/3 = 6 h **[differs]** | 2/2/1 = 5 h | 1/1 = 2 h | 2 = 2 h **[differs]** | 1/3/2 = 6 h |
| 1 | 0/3/3 = 6 h **[differs]** | 2/2/1 = 5 h | 1/1 = 2 h | 0 = 0 h | 1/3/2 = 6 h |
| 2 (outside the design's range) | 0/3/3 = 6 h **[differs]** | 2/2/1 = 5 h | 1/1 = 2 h | 0 = 0 h | 1/3/2 = 6 h |
| 5 | 0/0/1 = 1 h | 2/2/1 = 5 h | 1/1 = 2 h | 0 = 0 h | 1/3/2 = 6 h |
| 10 (outside the design's range) | 0/0/0 = 0 h **[differs]** | 2/2/1 = 5 h | 1/0 = 1 h **[differs]** | 0 = 0 h | 1/3/2 = 6 h |
| 20 | 0/0/0 = 0 h **[differs]** | 2/2/1 = 5 h | 0/0 = 0 h **[differs]** | 0 = 0 h | 1/3/2 = 6 h |
| 50 (outside the design's range) | 0/0/0 = 0 h **[differs]** | 2/2/1 = 5 h | 0/0 = 0 h **[differs]** | 0 = 0 h | 1/3/2 = 6 h |

Result: the plan differs from the committed one for struggling at 0.1 (outside the design's range), 0.4 (outside the design's range), 1, 2 (outside the design's range), 10 (outside the design's range), 20, 50 (outside the design's range); far-below at 0.1 (outside the design's range), 0.4 (outside the design's range); advanced at 10 (outside the design's range), 20, 50 (outside the design's range). (A table beyond the three presets: outside the design's range.)

- struggling: plan first differs from the plan at lambda 0.1 at lambda 5; every course at 0 h from lambda 10 (outside the design's range).
- typical: plan first differs from the plan at lambda 0.1 at never in this range; every course at 0 h from never in this range.
- advanced: plan first differs from the plan at lambda 0.1 at lambda 10 (outside the design's range); every course at 0 h from lambda 20.
- far-below: plan first differs from the plan at lambda 0.1 at lambda 0.4 (outside the design's range); every course at 0 h from lambda 1.
- mixed: plan first differs from the plan at lambda 0.1 at never in this range; every course at 0 h from never in this range.

### DAILY_CAP_HOURS

What was varied: The cap in H = min(free time, cap); the persona's free or manual hours are unchanged, so a cap above a student's own hours changes nothing by construction (H is shown).

| Value tried | struggling (MATH 100 / CHEM 121 / ECON 101) | typical (MATH 200 / COSC 111 / MATH 221) | advanced (MATH 101 / ECON 101) | far-below (MATH 100) | mixed (MATH 101 / MATH 200 / CHEM 121) |
| --- | --- | --- | --- | --- | --- |
| 4 | 0/0/1 = 1 h (H 4) | 2/2/0 = 4 h (H 4) **[differs]** | 1/1 = 2 h (H 4) | 0 = 0 h (H 4) | 1/2/1 = 4 h (H 4) **[differs]** |
| 6 (committed) | 0/0/1 = 1 h (H 6) | 2/2/1 = 5 h (H 5) | 1/1 = 2 h (H 6) | 0 = 0 h (H 6) | 1/3/2 = 6 h (H 6) |
| 8 | 0/0/1 = 1 h (H 6) | 2/2/1 = 5 h (H 5) | 1/1 = 2 h (H 6) | 0 = 0 h (H 6) | 1/3/2 = 6 h (H 6) |

Result: the plan differs from the committed one for typical at 4; mixed at 4.

### LOAD_WINDOW_DAYS (W)

What was varied: Only the persona-side load counting: Load now counts the student's deadlines and exams in [day, day + W - 1] and Base load tomorrow in [day + 1, day + W]. The StudentLife tables #16 and #18 stay as learned at W = 3: they cannot be rebuilt for another W without the raw StudentLife files (`validate_window` has not been run on real data), so this shows the effect of the evidence only.

| Value tried | struggling (MATH 100 / CHEM 121 / ECON 101) | typical (MATH 200 / COSC 111 / MATH 221) | advanced (MATH 101 / ECON 101) | far-below (MATH 100) | mixed (MATH 101 / MATH 200 / CHEM 121) |
| --- | --- | --- | --- | --- | --- |
| 1 | 0/0/1 = 1 h (load med / med) | 2/2/1 = 5 h (load low / med) | 0/0 = 0 h (load low / low) **[differs]** | 0 = 0 h (load med / med) | 1/3/2 = 6 h (load low / med) |
| 2 | 0/0/1 = 1 h (load high / med) | 2/2/1 = 5 h (load med / med) | 0/0 = 0 h (load low / low) **[differs]** | 0 = 0 h (load high / med) | 1/3/2 = 6 h (load med / med) |
| 3 (committed) | 0/0/1 = 1 h (load high / med) | 2/2/1 = 5 h (load med / high) | 1/1 = 2 h (load low / med) | 0 = 0 h (load high / med) | 1/3/2 = 6 h (load med / high) |
| 5 | 0/3/3 = 6 h (load high / high) **[differs]** | 2/2/1 = 5 h (load high / high) | 1/1 = 2 h (load med / med) | 5 = 5 h (load high / high) **[differs]** | 1/3/2 = 6 h (load high / high) |
| 7 | 0/3/3 = 6 h (load high / high) **[differs]** | 2/2/1 = 5 h (load high / high) | 1/1 = 2 h (load med / med) | 5 = 5 h (load high / high) **[differs]** | 1/3/2 = 6 h (load high / high) |

Result: the plan differs from the committed one for advanced at 1, 2; struggling at 5, 7; far-below at 5, 7.

### LOAD_CUTS (how deadlines are counted)

What was varied: The cut points (0 / 1 / 2+) and W = 3 stay committed; the persona's deadline counts change, through the pipeline's own `load_level`. Exams as 2: every exam is counted twice. By grade weight: an exam worth w of the final grade counts round(w / reference) deadlines (at least 1), with a reference of 10% or 25% of the final grade; every other dated item counts 1, because the personas give no weight for them. The reference is this sweep's own assumption, not a design number.

| Value tried | struggling (MATH 100 / CHEM 121 / ECON 101) | typical (MATH 200 / COSC 111 / MATH 221) | advanced (MATH 101 / ECON 101) | far-below (MATH 100) | mixed (MATH 101 / MATH 200 / CHEM 121) |
| --- | --- | --- | --- | --- | --- |
| unweighted count (committed) | 0/0/1 = 1 h (load high / med) | 2/2/1 = 5 h (load med / high) | 1/1 = 2 h (load low / med) | 0 = 0 h (load high / med) | 1/3/2 = 6 h (load med / high) |
| exams counted as 2 deadlines | 0/0/1 = 1 h (load high / med) | 2/2/1 = 5 h (load med / high) | 1/1 = 2 h (load low / high) | 0 = 0 h (load high / med) | 1/3/2 = 6 h (load med / high) |
| by grade weight, reference 10% | 0/0/1 = 1 h (load high / med) | 2/2/1 = 5 h (load med / high) | 1/1 = 2 h (load low / high) | 0 = 0 h (load high / med) | 1/3/2 = 6 h (load med / high) |
| by grade weight, reference 25% | 0/0/1 = 1 h (load high / med) | 2/2/1 = 5 h (load med / high) | 1/1 = 2 h (load low / high) | 0 = 0 h (load high / med) | 1/3/2 = 6 h (load med / high) |

Result: no plan changes anywhere in the range.

- The load evidence itself changed for 1 of 5 students (advanced); for struggling, typical, far-below, mixed the load levels are identical in every row, so this sweep could not change their plan.

### STRESS_WEIGHTS

What was varied: The weights on Stress next = low / med / high in E[stress next]; the stress network and every probability are the committed ones, and the DP is run again. Each cell also gives the change in E[stress next] from 0 h to 5 h with its sign: a plus sign means more study raises E[stress next], a minus sign means it lowers it.

| Value tried | struggling (MATH 100 / CHEM 121 / ECON 101) | typical (MATH 200 / COSC 111 / MATH 221) | advanced (MATH 101 / ECON 101) | far-below (MATH 100) | mixed (MATH 101 / MATH 200 / CHEM 121) |
| --- | --- | --- | --- | --- | --- |
| 0 / 0.5 / 1 (committed) | 0/0/1 = 1 h (E[stress] 0 to 5 h +0.0134) | 2/2/1 = 5 h (E[stress] 0 to 5 h +0.0000) | 1/1 = 2 h (E[stress] 0 to 5 h +0.0095) | 0 = 0 h (E[stress] 0 to 5 h +0.0134) | 1/3/2 = 6 h (E[stress] 0 to 5 h +0.0000) |
| 0 / 0.25 / 1 | 0/0/0 = 0 h (E[stress] 0 to 5 h +0.0443) **[differs]** | 2/2/1 = 5 h (E[stress] 0 to 5 h +0.0000) | 0/0 = 0 h (E[stress] 0 to 5 h +0.0392) **[differs]** | 0 = 0 h (E[stress] 0 to 5 h +0.0443) | 1/3/2 = 6 h (E[stress] 0 to 5 h +0.0000) |
| 0 / 0.75 / 1 | 0/3/3 = 6 h (E[stress] 0 to 5 h -0.0175) **[differs]** | 2/2/1 = 5 h (E[stress] 0 to 5 h +0.0000) | 4/1 = 5 h (E[stress] 0 to 5 h -0.0201) **[differs]** | 5 = 5 h (E[stress] 0 to 5 h -0.0175) **[differs]** | 1/3/2 = 6 h (E[stress] 0 to 5 h +0.0000) |

Result: the plan differs from the committed one for struggling at 0 / 0.25 / 1, 0 / 0.75 / 1; advanced at 0 / 0.25 / 1, 0 / 0.75 / 1; far-below at 0 / 0.75 / 1.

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
| one level lower | 0/0/1 = 1 h | 0/3/2 = 5 h **[differs]** | 3/3 = 6 h **[differs]** | 0 = 0 h | 3/0/3 = 6 h **[differs]** |
| committed levels | 0/0/1 = 1 h | 2/2/1 = 5 h | 1/1 = 2 h | 0 = 0 h | 1/3/2 = 6 h |
| one level higher | 2/2/2 = 6 h **[differs]** | 1/1/3 = 5 h **[differs]** | 1/1 = 2 h | 0 = 0 h | 1/1/4 = 6 h **[differs]** |

Result: the plan differs from the committed one for typical at one level lower, one level higher; advanced at one level lower; mixed at one level lower, one level higher; struggling at one level higher.

### LINKING_MIN_STUDENTS

What was varied: Table #11 rebuilt in memory by `linking_v3.build_linking_counts` and `publish_v3.build` from the committed UBC bins in a scratch copy of the CSVs; everything else committed.

| Value tried | struggling (MATH 100 / CHEM 121 / ECON 101) | typical (MATH 200 / COSC 111 / MATH 221) | advanced (MATH 101 / ECON 101) | far-below (MATH 100) | mixed (MATH 101 / MATH 200 / CHEM 121) |
| --- | --- | --- | --- | --- | --- |
| 100 | 0/0/1 = 1 h | 2/2/1 = 5 h | 1/1 = 2 h | 0 = 0 h | 1/3/2 = 6 h |
| 300 (committed) | 0/0/1 = 1 h | 2/2/1 = 5 h | 1/1 = 2 h | 0 = 0 h | 1/3/2 = 6 h |
| 1000 | 0/0/1 = 1 h | 2/2/1 = 5 h | 1/1 = 2 h | 0 = 0 h | 1/3/2 = 6 h |

Result: no plan changes anywhere in the range.

- Courses of the five students with their own table: min 100: 7 of 7; min 300: 7 of 7; min 1,000: 7 of 7. Courses in the whole file with their own table: min 100: 652; min 300: 305; min 1,000: 80.

### MASTERY_RANK_SCOPE

What was varied: `publish_v3.build(variant="course_relative")` in memory: Mastery ranked within the whole presentation, and Exam standing counted from the proxy CSV on all 27 parent combinations (the variant changes both, as in `eval/results/personas_v3.md`).

| Value tried | struggling (MATH 100 / CHEM 121 / ECON 101) | typical (MATH 200 / COSC 111 / MATH 221) | advanced (MATH 101 / ECON 101) | far-below (MATH 100) | mixed (MATH 101 / MATH 200 / CHEM 121) |
| --- | --- | --- | --- | --- | --- |
| "assessment" (committed) | 0/0/1 = 1 h | 2/2/1 = 5 h | 1/1 = 2 h | 0 = 0 h | 1/3/2 = 6 h |
| "course_relative" | 2/2/2 = 6 h **[differs]** | 2/2/1 = 5 h | 1/1 = 2 h | 0 = 0 h | 1/2/3 = 6 h **[differs]** |

Result: the plan differs from the committed one for struggling at "course_relative"; mixed at "course_relative".

## Joint table: lambda x theta (for the lambda decision)

The single-constant sweeps cannot show how the two interact, so this varies both at once for the three personas: the plan (hours per course, in exam order) and total hours, with every other number committed. theta 0.2 is committed and 0.3 is the top of the design's range; theta 0.5 and 1.0 are outside the design's range, shown for the lambda decision. Lambda 1, 5 and 20 are the presets; lambda 0.4 is outside the design's range (the design's range is the three presets). A plan that differs from the persona's committed plan (Balanced, lambda 5, theta 0.2) is marked. This reports; it does not recommend a setting.

### struggling (MATH 100 / CHEM 121 / ECON 101)

| lambda | theta 0.2 (committed) | theta 0.3 | theta 0.5 (outside the design's range, shown for the lambda decision) | theta 1 (outside the design's range, shown for the lambda decision) |
| --- | --- | --- | --- | --- |
| 0.4 (outside the design's range) | 0/3/3 = 6 h **[differs]** | 0/3/3 = 6 h **[differs]** | 0/3/3 = 6 h **[differs]** | 0/3/3 = 6 h **[differs]** |
| 1 | 0/3/3 = 6 h **[differs]** | 0/3/3 = 6 h **[differs]** | 0/3/3 = 6 h **[differs]** | 0/3/3 = 6 h **[differs]** |
| 5 (committed Balanced) | 0/0/1 = 1 h | 0/0/0 = 0 h **[differs]** | 0/0/0 = 0 h **[differs]** | 0/0/0 = 0 h **[differs]** |
| 20 | 0/0/0 = 0 h **[differs]** | 0/0/0 = 0 h **[differs]** | 0/0/0 = 0 h **[differs]** | 0/0/0 = 0 h **[differs]** |

### typical (MATH 200 / COSC 111 / MATH 221)

| lambda | theta 0.2 (committed) | theta 0.3 | theta 0.5 (outside the design's range, shown for the lambda decision) | theta 1 (outside the design's range, shown for the lambda decision) |
| --- | --- | --- | --- | --- |
| 0.4 (outside the design's range) | 2/2/1 = 5 h | 2/2/1 = 5 h | 2/2/1 = 5 h | 2/2/1 = 5 h |
| 1 | 2/2/1 = 5 h | 2/2/1 = 5 h | 2/2/1 = 5 h | 2/2/1 = 5 h |
| 5 (committed Balanced) | 2/2/1 = 5 h | 2/2/1 = 5 h | 2/2/1 = 5 h | 2/2/1 = 5 h |
| 20 | 2/2/1 = 5 h | 2/2/1 = 5 h | 2/2/1 = 5 h | 2/2/1 = 5 h |

### advanced (MATH 101 / ECON 101)

| lambda | theta 0.2 (committed) | theta 0.3 | theta 0.5 (outside the design's range, shown for the lambda decision) | theta 1 (outside the design's range, shown for the lambda decision) |
| --- | --- | --- | --- | --- |
| 0.4 (outside the design's range) | 1/1 = 2 h | 1/1 = 2 h | 1/1 = 2 h | 1/1 = 2 h |
| 1 | 1/1 = 2 h | 1/1 = 2 h | 1/1 = 2 h | 1/1 = 2 h |
| 5 (committed Balanced) | 1/1 = 2 h | 1/0 = 1 h **[differs]** | 1/0 = 1 h **[differs]** | 0/0 = 0 h **[differs]** |
| 20 | 0/0 = 0 h **[differs]** | 0/0 = 0 h **[differs]** | 0/0 = 0 h **[differs]** | 0/0 = 0 h **[differs]** |
