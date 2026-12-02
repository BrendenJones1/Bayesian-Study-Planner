# Held-out calibration on OULAD (issues #209 and #270)

**Summary.** On 1,013 held-out real exam rows, the published Exam standing table (learned on every assessment as an exam proxy, with Preparation, a click-activity proxy, and Exam difficulty) is clearly worse than a coursework-only predictor learned on the real exams, in every Brier and log-loss comparison (#10 and both end-to-end outcomes; beyond 2 se unless it says no clear difference).

**Verdict, in plain words.** Tables learned on train students, scored on test students:

- mastery (#6): the model is clearly better than the marginal baseline (beyond 2 se) on both metrics: Brier -0.0346 (se 0.0011), log-loss -0.0528 (se 0.0017). Rows of one student are correlated; clustered by student, Brier se 0.0016 (1.4 times the per-row se), log-loss se 0.0024 (1.4 times the per-row se), so the difference stays beyond 2 se.
- mastery (#6): the model is clearly better than the study-so-far-only baseline (beyond 2 se) on both metrics: Brier -0.0181 (se 0.0008), log-loss -0.0282 (se 0.0012). Rows of one student are correlated; clustered by student, Brier se 0.0007 (0.9 times the per-row se), log-loss se 0.0011 (0.9 times the per-row se), so the difference stays beyond 2 se.
- exam_standing (#10): the model is clearly better than the marginal baseline (beyond 2 se) on both metrics: Brier -0.0343 (se 0.0008), log-loss -0.1726 (se 0.0033).
- exam_standing (#10): the model is clearly better than the coursework-only baseline (beyond 2 se) on both metrics: Brier -0.0144 (se 0.0006), log-loss -0.0610 (se 0.0020).
- exam_standing_real_exams (#10): the model is clearly better than the marginal baseline (beyond 2 se) on both metrics: Brier -0.0352 (se 0.0032), log-loss -0.1877 (se 0.0147).
- exam_standing_real_exams (#10): the model is clearly worse than the coursework-only baseline (beyond 2 se) on both metrics: Brier +0.0163 (se 0.0029), log-loss +0.0648 (se 0.0125).
- P(exam standing in deciles 6 to 10): the model is clearly worse than the coursework-only baseline (beyond 2 se) on both metrics: Brier +0.0066 (se 0.0025), log-loss +0.0198 (se 0.0074).
- P(exam standing in deciles 6 to 10): the model is clearly better than the marginal baseline (beyond 2 se) on both metrics: Brier -0.0683 (se 0.0047), log-loss -0.1498 (se 0.0105).
- P(exam standing in deciles 8 to 10): the model is clearly worse than the coursework-only baseline (beyond 2 se) on both metrics: Brier +0.0091 (se 0.0033), log-loss +0.0279 (se 0.0080).
- P(exam standing in deciles 8 to 10): the model is clearly better than the marginal baseline (beyond 2 se) on both metrics: Brier -0.0495 (se 0.0040), log-loss -0.1208 (se 0.0090).

**Reading the numbers.** Brier score = the mean over rows of the sum over classes of (p_c - 1[y = c])^2, so for the 3-class and 10-class tables it runs from 0 (perfect) to 2; for the binary end-to-end outcomes it is the mean of (p - y)^2, 0 to 1. Log-loss is the mean of -ln p(y), natural log. Lower is better for both. `se` is the standard error of the mean per-row difference between the model and the baseline. Thirds, deciles and difficulty labels are ranks within a class computed over all its students, test students included, by design (invariant 5c); the model and every baseline share those labels, and no test row is counted into any table.

## What was run

```
python -m bsp_eval.heldout_v3 --raw <OULAD csv dir> --tables priors/tables/v3 --out eval/results/heldout_v3
```

Without `--raw` the same numbers come from the committed CSVs alone (this is what the test regenerates, and what CI can run): `python -m bsp_eval.heldout_v3 --tables priors/tables/v3 --out eval/results/heldout_v3`.

Tables: the published variant, `course_relative` (`publish_v3`'s default since issue #270, Brenden's decision on #218, Dec 2). #6 is counted on the `mastery_course` column of `priors/tables/v3/oulad_mastery.csv` (the third of the score's rank among all the presentation's non-exam scores) and #10 on `oulad_exam_standing_proxy.csv` (every non-exam assessment as an exam, all three parents), both on `split == train` with the published counting (Laplace alpha = 1). #6 and #10 are scored on the `split == test` rows of their own CSVs; #10 is also scored on the test rows of the real final exams (`oulad_exam_standing.csv`, Overall mastery from `overall_mastery_course`), and so is the end-to-end outcome. `metrics.json` holds every number below.

`priors/tables/cpts-v3.json` counts equal the train-row counts of these CSVs: **True** (its #6 and #10 were counted on train rows only).

## Run against the raw OULAD files (once)

The in-memory frames of `bsp_priors.oulad_v3.build_tables` (which carry student ids) were rebuilt from the raw files: 15,941 train students, 3,986 test students, **0 in both**, and the rebuilt frames equal the committed CSVs, so the numbers here are the same whether computed from the CSVs or from the frames. Nothing per student is written.

## Before and after issue #270 (`within_assessment` against `course_relative`)

The model's scores under the previous default tables and under the published ones, each learned on its own train rows and scored on the test rows named. Lower is better. Nothing was tuned.

| scored on | Brier before | Brier after | log-loss before | log-loss after |
| --- | --- | --- | --- | --- |
| #6 Mastery, test rows of `oulad_mastery.csv` (outcome: `mastery` before, `mastery_course` after) | 0.6446 | 0.6321 | 1.0659 | 1.0458 |
| #10 Exam standing, test rows of the real final exams | 0.8487 | 0.8651 | 2.0422 | 2.1166 |
| End to end: P(exam standing in deciles 6 to 10), real final exams | 0.1686 | 0.1817 | 0.5086 | 0.5433 |
| End to end: P(exam standing in deciles 8 to 10), real final exams | 0.1483 | 0.1579 | 0.4520 | 0.4845 |

## Mastery (#6) and Exam standing (#10), multi-class

`exam_standing` is scored on the exam-proxy test rows it is counted from; `exam_standing_real_exams` is the same published table scored on the real final exams' test rows, with the baselines counted on the real exams' train rows.

| table | predictor | parents | Brier | log-loss |
| --- | --- | --- | --- | --- |
| mastery (n test = 31,029, n train = 124,729) | model | study_so_far, module_difficulty | 0.6321 | 1.0458 |
| mastery (n test = 31,029, n train = 124,729) | marginal | none | 0.6666 | 1.0986 |
| mastery (n test = 31,029, n train = 124,729) | study_so_far_only | study_so_far | 0.6502 | 1.0740 |
| exam_standing (n test = 26,808, n train = 107,775) | model | overall_mastery, preparation, exam_difficulty | 0.8587 | 2.0993 |
| exam_standing (n test = 26,808, n train = 107,775) | marginal | none | 0.8930 | 2.2719 |
| exam_standing (n test = 26,808, n train = 107,775) | coursework_only | overall_mastery | 0.8732 | 2.1603 |
| exam_standing_real_exams (n test = 1,013, n train = 107,775 exam-proxy rows for the model, 3,941 for the baselines) | model | overall_mastery, preparation, exam_difficulty | 0.8651 | 2.1166 |
| exam_standing_real_exams (n test = 1,013, n train = 3,941) | marginal | none | 0.9003 | 2.3043 |
| exam_standing_real_exams (n test = 1,013, n train = 3,941) | coursework_only | overall_mastery | 0.8489 | 2.0518 |

Model minus baseline (negative = model better):

| table | baseline | Brier diff (se) | log-loss diff (se) |
| --- | --- | --- | --- |
| mastery | marginal | -0.0346 (0.0011) | -0.0528 (0.0017) |
| mastery | study_so_far_only | -0.0181 (0.0008) | -0.0282 (0.0012) |
| exam_standing | marginal | -0.0343 (0.0008) | -0.1726 (0.0033) |
| exam_standing | coursework_only | -0.0144 (0.0006) | -0.0610 (0.0020) |
| exam_standing_real_exams | marginal | -0.0352 (0.0032) | -0.1877 (0.0147) |
| exam_standing_real_exams | coursework_only | +0.0163 (0.0029) | +0.0648 (0.0125) |

## End to end: P(exam standing in the top k deciles)

**Deviation from the issue's wording, P(final >= t) at two targets.** A percent target cannot be scored on OULAD: the network maps Exam standing to a UBC percent through the linking table #11, OULAD has no UBC percent, and the two datasets connect only through class standing (CLAUDE.md invariant 5c). No mapping from OULAD scores to UBC percents is invented. The outcome is in standing terms instead, at two cut points: top half (deciles 6 to 10) and top three deciles (8 to 10), on the real final exams' test rows. The model is the published Exam standing node, counted on the exam-proxy train rows, given Overall mastery (from earlier coursework), Preparation (the OULAD proxy: VLE clicks in the 14 days before the exam) and Exam difficulty, so the hand-built #7 plays no part. Every real exam has difficulty `med`. **coursework_only** predicts from Overall mastery alone and **marginal** is the base rate, both learned on the real exams' train rows. The model also uses Preparation, which coursework_only does not.

### top_half: exam standing in deciles 6 to 10 (n test = 1,013; base rate train 0.502, test 0.518)

| predictor | Brier | log-loss | ECE |
| --- | --- | --- | --- |
| model | 0.1817 | 0.5433 | 0.0715 |
| coursework_only | 0.1751 | 0.5234 | 0.0111 |
| marginal | 0.2499 | 0.6930 | 0.0164 |

| baseline | Brier diff (se) | log-loss diff (se) |
| --- | --- | --- |
| coursework_only | +0.0066 (0.0025) | +0.0198 (0.0074) |
| marginal | -0.0683 (0.0047) | -0.1498 (0.0105) |

ECE (expected calibration error) is the n-weighted mean over the 10 bins of |observed frequency - mean predicted probability|, 0 being perfectly calibrated. The model's ECE (0.0715) is higher than coursework_only's (0.0111) and higher than marginal's (0.0164). ECE has no standard error here and is not comparable across predictors with different numbers of distinct predictions: the marginal makes one prediction for every student, so its ECE is only the gap between the train and test base rates.

In the model's populated bins it over-predicts in [0.1, 0.2) (n = 115, predicted 0.1729, observed 0.0783, by 0.0947); [0.2, 0.3) (n = 79, predicted 0.2326, observed 0.1266, by 0.1060); [0.4, 0.5) (n = 130, predicted 0.4493, observed 0.4308, by 0.0185); [0.5, 0.6) (n = 200, predicted 0.5054, observed 0.4950, by 0.0104), and under-predicts in [0.3, 0.4) (n = 171, predicted 0.3768, observed 0.4327, by 0.0559); [0.6, 0.7) (n = 84, predicted 0.6357, observed 0.8214, by 0.1857); [0.7, 0.8) (n = 69, predicted 0.7492, observed 0.8551, by 0.1059); [0.8, 0.9) (n = 165, predicted 0.8051, observed 0.9030, by 0.0980).

Calibration, model (10 equal-width bins of the predicted probability):

| predicted bin | n | mean predicted | observed |
| --- | --- | --- | --- |
| [0.0, 0.1) | 0 | n/a | n/a |
| [0.1, 0.2) | 115 | 0.1729 | 0.0783 |
| [0.2, 0.3) | 79 | 0.2326 | 0.1266 |
| [0.3, 0.4) | 171 | 0.3768 | 0.4327 |
| [0.4, 0.5) | 130 | 0.4493 | 0.4308 |
| [0.5, 0.6) | 200 | 0.5054 | 0.4950 |
| [0.6, 0.7) | 84 | 0.6357 | 0.8214 |
| [0.7, 0.8) | 69 | 0.7492 | 0.8551 |
| [0.8, 0.9) | 165 | 0.8051 | 0.9030 |
| [0.9, 1.0] | 0 | n/a | n/a |

Calibration, coursework_only (10 equal-width bins of the predicted probability):

| predicted bin | n | mean predicted | observed |
| --- | --- | --- | --- |
| [0.0, 0.1) | 194 | 0.0890 | 0.0979 |
| [0.1, 0.2) | 0 | n/a | n/a |
| [0.2, 0.3) | 0 | n/a | n/a |
| [0.3, 0.4) | 0 | n/a | n/a |
| [0.4, 0.5) | 501 | 0.4398 | 0.4571 |
| [0.5, 0.6) | 0 | n/a | n/a |
| [0.6, 0.7) | 0 | n/a | n/a |
| [0.7, 0.8) | 0 | n/a | n/a |
| [0.8, 0.9) | 318 | 0.8737 | 0.8711 |
| [0.9, 1.0] | 0 | n/a | n/a |

### top_three_deciles: exam standing in deciles 8 to 10 (n test = 1,013; base rate train 0.305, test 0.293)

| predictor | Brier | log-loss | ECE |
| --- | --- | --- | --- |
| model | 0.1579 | 0.4845 | 0.0873 |
| coursework_only | 0.1488 | 0.4566 | 0.0168 |
| marginal | 0.2074 | 0.6053 | 0.0119 |

| baseline | Brier diff (se) | log-loss diff (se) |
| --- | --- | --- |
| coursework_only | +0.0091 (0.0033) | +0.0279 (0.0080) |
| marginal | -0.0495 (0.0040) | -0.1208 (0.0090) |

ECE (expected calibration error) is the n-weighted mean over the 10 bins of |observed frequency - mean predicted probability|, 0 being perfectly calibrated. The model's ECE (0.0873) is higher than coursework_only's (0.0168) and higher than marginal's (0.0119). ECE has no standard error here and is not comparable across predictors with different numbers of distinct predictions: the marginal makes one prediction for every student, so its ECE is only the gap between the train and test base rates.

In the model's populated bins it over-predicts in [0.0, 0.1) (n = 64, predicted 0.0829, observed 0.0156, by 0.0672); [0.1, 0.2) (n = 301, predicted 0.1629, observed 0.0997, by 0.0632); [0.2, 0.3) (n = 330, predicted 0.2556, observed 0.1879, by 0.0677), and under-predicts in [0.4, 0.5) (n = 84, predicted 0.4116, observed 0.6190, by 0.2075); [0.5, 0.6) (n = 234, predicted 0.5414, observed 0.6496, by 0.1081).

Calibration, model (10 equal-width bins of the predicted probability):

| predicted bin | n | mean predicted | observed |
| --- | --- | --- | --- |
| [0.0, 0.1) | 64 | 0.0829 | 0.0156 |
| [0.1, 0.2) | 301 | 0.1629 | 0.0997 |
| [0.2, 0.3) | 330 | 0.2556 | 0.1879 |
| [0.3, 0.4) | 0 | n/a | n/a |
| [0.4, 0.5) | 84 | 0.4116 | 0.6190 |
| [0.5, 0.6) | 234 | 0.5414 | 0.6496 |
| [0.6, 0.7) | 0 | n/a | n/a |
| [0.7, 0.8) | 0 | n/a | n/a |
| [0.8, 0.9) | 0 | n/a | n/a |
| [0.9, 1.0] | 0 | n/a | n/a |

Calibration, coursework_only (10 equal-width bins of the predicted probability):

| predicted bin | n | mean predicted | observed |
| --- | --- | --- | --- |
| [0.0, 0.1) | 194 | 0.0210 | 0.0206 |
| [0.1, 0.2) | 501 | 0.1876 | 0.1776 |
| [0.2, 0.3) | 0 | n/a | n/a |
| [0.3, 0.4) | 0 | n/a | n/a |
| [0.4, 0.5) | 0 | n/a | n/a |
| [0.5, 0.6) | 0 | n/a | n/a |
| [0.6, 0.7) | 318 | 0.6792 | 0.6415 |
| [0.7, 0.8) | 0 | n/a | n/a |
| [0.8, 0.9) | 0 | n/a | n/a |
| [0.9, 1.0] | 0 | n/a | n/a |

![Reliability plot](calibration.png)

`calibration.png`: predicted vs observed, model and coursework_only; one point per populated bin, area proportional to the bin's n, n written beside it.

## Limits

- The labels of train rows depend on class ranks that include test scores (see the top): this cannot favour the model over a baseline, but it can move the absolute numbers.
- #10 is learned from every non-exam assessment treated as an exam, because only 6 presentations of 2 modules have exam scores; the real-exam test is about a thousand rows. Exam behaviour is approximated by assessment behaviour. Preparation is a click proxy, not study hours. Exam difficulty is `med` for every real exam.
- Held-out here means other OULAD students of the same presentations, not other presentations, and not UBC students.
- On the real exams the model's inputs are three-level (Overall mastery, Preparation; Exam difficulty is always `med`), so it predicts at most 9 distinct probabilities and coursework_only at most 3: most of the 10 calibration bins are empty, and the table checks calibration at those few points only.
- Nothing was tuned: no table, CSV or constant was changed to produce these numbers.
