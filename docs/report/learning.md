# Variables of interest for learning

> Spec: "identify 4+ variables" to learn "empirically from data", "document your data source and/or simulation approach clearly", "The data should be processed into a CSV format", and "use a simple learning approach to develop the CPT parameters for the variables of interest. Remember to use a smoothing technique such as Laplace smoothing."

The variables of interest for learning are five tables: #5 Module difficulty, #6 Mastery and #10 Exam standing, learned from OULAD, and #16 Stress now and #18 Stress next, learned from StudentLife. The linking table #11 Exam % is also counted from data (UBC Grades) and smoothed the same way, but it is not one of the five. Each table is counted from its own CSV under `priors/tables/v3/` and smoothed with add-one (Laplace) smoothing. No data is simulated. Every learned table has at least 10 data points per free parameter; the per-course linking tables are flagged and stated below. #6 and #10 are the `course_relative` tables, the default of `publish_v3` since Brenden's decision on issue #218 (Q1 and Q2, Dec 2). Every table is printed in the [CPT appendix](cpt-appendix.md).

## Variables of interest

| # | Table | Data source | CSV in `priors/tables/v3/` | One row (one data point) |
| --- | --- | --- | --- | --- |
| 5 | P(Module difficulty Dᵢ \| Course difficulty) | OULAD | `oulad_module_difficulty.csv` | One scored non-exam assessment of one module presentation (a class, not a student) |
| 6 | P(Mastery Mᵢ \| Study so far, Dᵢ) | OULAD | `oulad_mastery.csv` | One student's score on one non-exam assessment |
| 10 | P(Exam standing \| Overall mastery, Preparation, Exam difficulty) | OULAD | `oulad_exam_standing_proxy.csv` | One student's score on one non-exam assessment, treated as an exam |
| 16 | P(Stress now \| Load now) | StudentLife | `studentlife_stress_now_counts.csv` | One stress response |
| 18 | P(Stress next \| Stress now, Load tomorrow) | StudentLife | `studentlife_stress_next_counts.csv` | One pair of consecutive response days of one student |
| 11 | P(Exam % \| Exam standing), linking | UBC Grades (PAIR) | `ubc_linking_counts.csv` | One student's final grade in a UBCO course |

**Why these five.** Each is a node whose cause the model names and for which a public dataset measures both the node and its parents. The other tables are root priors, hand-built rules with stated assumptions (#7 Preparation, #17 Load tomorrow) or deterministic arithmetic (#8, #9, #12); the CPT appendix explains each.

## Smoothing

Every learned table is a count of rows in one CSV, smoothed with add-one (Laplace) smoothing (Manning, Raghavan & Schütze 2008):

```latex
\hat P(X = x \mid \text{pa} = u) = \frac{N(x, u) + 1}{N(u) + |X|}
```

N(x, u) is the number of counted rows with child state x and parent combination u, N(u) = Σₓ N(x, u), and |X| is the number of child states. No learned or linking table has a zero entry. A free parameter is one probability that can vary: parent combinations × (|X| − 1). The counting code is `smooth` and `cpt` in `priors/bsp_priors/fit.py`; only `priors/` turns counts into probabilities.

**Rules common to the OULAD CSVs.** Withdrawn students appear in no CSV. Thirds and deciles are ranks within one module presentation, never pooled across presentations. A student-level parent uses only that student's data dated strictly before the row's assessment, and the outcome uses that assessment only. Students are split 80/20 into train and test with a fixed seed, by student and never by row; tables are counted on train rows, and test rows are kept for the held-out evaluation. No raw score, click count or student id is written to any CSV.

## The tables, one by one

### #5 Module difficulty

- **Source and command:** OULAD; `python -m bsp_priors.oulad_v3 --raw <OULAD csv dir> --out priors/tables/v3`.
- **Child `module_difficulty`:** the assessment's class mean minus the mean of the class means of the presentation's scored non-exam assessments of the same type (tutor-marked or computer-marked). More than +5 points is `easy`, less than −5 is `hard`, otherwise `med`.
- **Parent `course_difficulty`:** the presentation's mean class mean, ranked into thirds across the 22 presentations; the lowest-scoring third is `hard`.
- **Counted over:** all 182 (source: docs/v3-data-counts.md) rows, since a row is a class.
- **Data points per free parameter:** 30.3 (source: docs/v3-data-counts.md), over 6 free parameters.

### #6 Mastery

- **Child `mastery_course`:** the third of the student's score rank among all the non-exam assessment scores of that presentation, so a hard assessment lowers mastery.
- **Parents:** `study_so_far`, the third within the presentation of the student's VLE clicks dated before the assessment; `module_difficulty`, the assessment's label from #5.
- **Counted over:** 124,729 (source: docs/v3-data-counts.md) train rows.
- **Data points per free parameter:** 6,929.4 (source: docs/v3-data-counts.md), over 18 free parameters.
- **Why ranked within the presentation.** Ranked within one assessment, mastery cancels a difficulty the whole class shares, so P(M | D) is nearly flat and module difficulty barely reaches the plan. Brenden chose the presentation-wide rank on issue #218 (Q1, Dec 2). The previous default, the rank within the assessment, stays reproducible with `python -m bsp_priors.publish_v3 --variant within_assessment` and is not the committed table. The extension ranks the student's module score against the course's score distribution, approximated from each graded item's Canvas statistics (min, quartiles, max) as an equal-weight mixture of piecewise-linear CDFs, then cut into thirds.

### #10 Exam standing

- **Rows:** every scored non-exam assessment of an OULAD presentation, treated as an exam (an exam proxy). Only 6 presentations of 2 modules have real exam scores, and all 6 have Exam difficulty `med`, so real exams alone would fill 9 of the 27 parent combinations.
- **Child `exam_standing`:** the decile, 1 to 10, of the score's rank among all the non-exam assessment scores of the presentation.
- **Parents:** `overall_mastery`, the rounded mean of the student's earlier levels, each earlier score ranked into thirds among the presentation's non-exam scores dated before the row (so no later score, and not the row's own, can move it: invariant 5b); `preparation`, the third of the student's VLE clicks in the 14 days before the assessment (a proxy: OULAD has no study hours); `exam_difficulty`, the assessment's own module difficulty from #5.
- **Counted over:** 107,775 (source: docs/v3-data-counts.md) train rows, in all 27 parent combinations, so Exam difficulty changes Exam standing (the edge #8 → #10 is active).
- **Data points per free parameter:** 443.5 (source: docs/v3-data-counts.md), over 243 free parameters; the smallest parent combination has 208 (source: docs/v3-data-counts.md) rows.
- **Limitation:** exam behaviour is approximated by assessment behaviour. Brenden approved this on issue #218 (Q2, Dec 2). The previous default, counted on the six real exams and tied across Exam difficulty, stays reproducible with `--variant within_assessment`.

### #16 Stress now

- **Source and command:** StudentLife; `python -m bsp_priors.studentlife_v3 --out priors/tables/v3`, from a committed aggregate. Row-level StudentLife data may not be committed, so the CSV holds one row per (`load_now`, `stress_now`) with the train `count`.
- **Child `stress_now`:** the EMA stress answer recoded: Feeling great or Feeling good is `low`; A little stressed is `med`; Definitely stressed or Stressed out is `high`.
- **Parent `load_now`:** the unweighted count of that student's deadlines in [day, day + W − 1], cut at 0 / 1 / 2+, with W = 3 days. W = 3 is a default, not validated on real data; choosing it is pending (issue #185).
- **Counted over:** 1,611 (source: docs/v3-data-counts.md) train responses.
- **Data points per free parameter:** 268.5 (source: docs/v3-data-counts.md), over 6 free parameters.

### #18 Stress next

- **Rows:** responses are reduced to the last one per student per day; a data point is two consecutive response days of the same student. Two students are never paired. The CSV holds one row per (`stress_now`, `load_tomorrow`, `stress_next`) with the train `count`.
- **Parents:** `stress_now`, the earlier day's level; `load_tomorrow`, the load on the later day, with the same W.
- **Counted over:** 895 (source: docs/v3-data-counts.md) train pairs; the smallest parent combination has 63 (source: docs/v3-data-counts.md).
- **Data points per free parameter:** 49.7 (source: docs/v3-data-counts.md), over 18 free parameters.

### #11 Exam % (the linking table)

- **Source and command:** UBC Grades (PAIR), UBCO winter sections 2021 to 2025 in 11 percent bins; `python -m bsp_priors.linking_v3 --bins priors/tables/ubc_grade_bins.csv --out priors/tables/v3/ubc_linking_counts.csv`.
- **Construction:** equipercentile linking (Kolen & Brennan). Per course, students are ordered by bin and cut into ten equal-rank deciles of N/10 students, splitting a bin that straddles a decile boundary in proportion. This gives n(decile, bin). A class standing in OULAD is matched to the grade the same standing earns in this UBCO course; raw scores never cross datasets.
- **Smoothing:** P(bin | decile) = (n + 1) / (N/10 + 11), the same add-one rule with |X| = 11 bins.
- **Pooled or per course:** a course gets its own table only with at least 300 students over the years in the file; otherwise it uses the pooled table of all courses.
- **Data points per free parameter:** 3,499.9 (source: docs/v3-data-counts.md) for the pooled table; from 3.0 to 54.3, median 6.8 (source: docs/v3-data-counts.md), for the per-course tables, which are flagged below. Brenden kept this as built (issue #218, Q4, Dec 2).

## Data points per free parameter

From `docs/v3-data-counts.md`, generated by `python -m bsp_priors.counts_report` from the committed CSVs. A table passes with at least 10 data points per free parameter and no parent combination without data.

| Table | Rows counted | Free parameters | Data points per free parameter | Smallest parent-combination count | Result |
| --- | --- | --- | --- | --- | --- |
| #5 Module difficulty | 182 | 6 | 30.3 | 46 | pass |
| #6 Mastery (`mastery_course`) | 124,729 | 18 | 6,929.4 | 1,848 | pass |
| #10 Exam standing (exam proxies, all 27 parent combinations) | 107,775 | 243 | 443.5 | 208 | pass |
| #16 Stress now | 1,611 | 6 | 268.5 | 421 | pass |
| #18 Stress next | 895 | 18 | 49.7 | 63 | pass |
| #11 Exam %, pooled | 349,993 | 100 | 3,499.9 | 34,999 | pass |
| #11 Exam %, per-course tables | 300 to 5,434 per course | 100 per course | 3.0 to 54.3 (median 6.8) | 30.0 to 543.4 | FLAG |

Source: `docs/v3-data-counts.md`.

## Flagged items

- **#10, no longer flagged:** counted on the six real exams, 18 of the 27 parent combinations had no data, because every real OULAD exam has Exam difficulty `med`. Counted on the exam proxies (issue #218, Q2) every combination has data.
- **#11, per-course tables:** 225 of 305 (source: docs/v3-data-counts.md) courses with their own table are below 10 data points per free parameter. A per-course table needs 1,000 students for that; the cut for having one is 300. 80 (source: docs/v3-data-counts.md) courses are at or above it. The pooled table passes. The spec's requirement is argued on the five variables of interest, which all pass.

## Data sources and licences

| Source | What it is | Feeds | Licence and attribution |
| --- | --- | --- | --- |
| OULAD | Open University (UK) Learning Analytics Dataset: 22 presentations of 7 modules, assessment scores and dates, daily VLE clicks, final results | #5, #6, #10; priors of #1 and #2 | CC BY 4.0. Kuzilek, Hlosta & Zdrahal (2017), *Scientific Data* 4:170171; and the UCI dataset citation |
| StudentLife | 48 Dartmouth students, one 10-week term in 2013: stress self-reports and deadlines | #16, #18 | Described by its authors as publicly available for research. Only aggregate counts are committed. Wang et al. 2014, StudentLife (UbiComp) |
| UBC Grades (PAIR) | UBCO section grade distributions 2021 to 2025 in 11 percent bins, 1,418 courses | #11; Course difficulty evidence for #1 | Used by the project owner's decision; UBC's written consent is not on file. Compiled at github.com/DonneyF/ubc-pair-grade-data; attribution line as given in `docs/data-licences.md` |

Details and the exact wording of each source's terms: [`docs/data-licences.md`](../data-licences.md) and [`priors/tables/v3/README.md`](../../priors/tables/v3/README.md). Raw OULAD and PAIR files and all row-level StudentLife data stay out of the repository.

## Held-out evaluation

The tables were learned on train students and scored on the test students they never saw. Mastery (#6), on 31,029 (source: eval/results/heldout_v3/README.md) test rows, is clearly better (beyond 2 standard errors) than both the marginal baseline (Brier difference -0.0346 (source: eval/results/heldout_v3/README.md), se 0.0011) and a baseline that uses Study so far alone (Brier difference -0.0181 (source: eval/results/heldout_v3/README.md), se 0.0008). Exam standing (#10), on the 26,808 (source: eval/results/heldout_v3/README.md) exam-proxy test rows it is counted from, is clearly better than the marginal and than a coursework-only baseline that predicts from Overall mastery alone (Brier difference -0.0124 (source: eval/results/heldout_v3/README.md), se 0.0005).

On the real final exams the result reverses. On 1,013 (source: eval/results/heldout_v3/README.md) real exam test rows, the published #10 is clearly better than the marginal (Brier difference -0.0354 (source: eval/results/heldout_v3/README.md)) but clearly worse than a coursework-only predictor learned on the real exams: Brier difference +0.0161, se 0.0030 (source: eval/results/heldout_v3/README.md); log-loss difference +0.0670, se 0.0130 (source: eval/results/heldout_v3/README.md). That is the cost of approximating exam behaviour by assessment behaviour. Against the previous default tables on the same real exam rows, Brier goes from 0.8487 to 0.8649 (source: eval/results/heldout_v3/README.md) and log-loss from 2.0422 to 2.1188 (source: eval/results/heldout_v3/README.md).

The end-to-end check is in standing terms: P(exam standing in the top five deciles, deciles 6 to 10) and P(top three deciles, 8 to 10) on the real exams. A percent target cannot be scored on OULAD, because OULAD has no UBC percent and the datasets connect only through class standing. For the top half, the model is clearly worse than coursework only (Brier difference +0.0077, se 0.0025 (source: eval/results/heldout_v3/README.md)) and clearly better than the marginal (Brier difference -0.0671 (source: eval/results/heldout_v3/README.md)); its Brier score was 0.1686 under the previous default and is 0.1828 (source: eval/results/heldout_v3/README.md) now. On the real exams the model's inputs have three levels each and Exam difficulty is always `med`, so it makes at most 9 distinct predictions and most of the ten calibration bins are empty. Full tables and the calibration plot: [`eval/results/heldout_v3/README.md`](../../eval/results/heldout_v3/README.md). Brenden accepted this standing-terms check in place of P(final ≥ t) at two targets (issue #218, Q39, Dec 2). Both outcomes come from the same CSV as the Exam standing evaluation (`priors/tables/v3/oulad_exam_standing.csv`, the real exams' test rows), so they are not an independent check of the Exam standing result.
