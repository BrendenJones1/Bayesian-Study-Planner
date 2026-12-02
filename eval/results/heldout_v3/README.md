# Held-out calibration on OULAD (issue #209)

**Summary.** On 1,013 held-out exam rows, adding Preparation (a click-activity proxy) to earlier coursework gives no measurable gain in Brier score or log-loss.

**Verdict, in plain words.** Tables learned on train students, scored on test students:

- mastery (#6): the model is clearly better than the marginal baseline (beyond 2 se) on both metrics: Brier -0.0217 (se 0.0010), log-loss -0.0322 (se 0.0014). Rows of one student are correlated; clustered by student, Brier se 0.0017 (1.8 times the per-row se), log-loss se 0.0025 (1.8 times the per-row se), so the difference stays beyond 2 se.
- mastery (#6): the model is clearly better than the study-so-far-only baseline (beyond 2 se) on both metrics: Brier -0.0027 (se 0.0004), log-loss -0.0039 (se 0.0005). Rows of one student are correlated; clustered by student, Brier se 0.0004 (1.0 times the per-row se), log-loss se 0.0005 (1.0 times the per-row se), so the difference stays beyond 2 se.
- exam_standing (#10): the model is clearly better than the marginal baseline (beyond 2 se) on both metrics: Brier -0.0516 (se 0.0043), log-loss -0.2621 (se 0.0196).
- exam_standing (#10): the model shows no clear difference from the coursework-only baseline (within 2 se) on both metrics: Brier -0.0001 (se 0.0008), log-loss -0.0036 (se 0.0040).
- P(exam standing in deciles 6 to 10): the model shows no clear difference from the coursework-only baseline (within 2 se) on both metrics: Brier -0.0008 (se 0.0006), log-loss -0.0024 (se 0.0018).
- P(exam standing in deciles 6 to 10): the model is clearly better than the marginal baseline (beyond 2 se) on both metrics: Brier -0.0813 (se 0.0061), log-loss -0.1844 (se 0.0154).
- P(exam standing in deciles 8 to 10): the model shows no clear difference from the coursework-only baseline (within 2 se) on both metrics: Brier -0.0003 (se 0.0007), log-loss -0.0006 (se 0.0019).
- P(exam standing in deciles 8 to 10): the model is clearly better than the marginal baseline (beyond 2 se) on both metrics: Brier -0.0590 (se 0.0068), log-loss -0.1533 (se 0.0155).

**Reading the numbers.** Brier score = the mean over rows of the sum over classes of (p_c - 1[y = c])^2, so for the 3-class and 10-class tables it runs from 0 (perfect) to 2; for the binary end-to-end outcomes it is the mean of (p - y)^2, 0 to 1. Log-loss is the mean of -ln p(y), natural log. Lower is better for both. `se` is the standard error of the mean per-row difference between the model and the baseline. Thirds, deciles and difficulty labels are ranks within a class computed over all its students, test students included, by design (invariant 5c); the model and every baseline share those labels, and no test row is counted into any table.

## What was run

```
python -m bsp_eval.heldout_v3 --raw <OULAD csv dir> --tables priors/tables/v3 --out eval/results/heldout_v3
```

Without `--raw` the same numbers come from the committed CSVs alone (this is what the test regenerates, and what CI can run): `python -m bsp_eval.heldout_v3 --tables priors/tables/v3 --out eval/results/heldout_v3`.

Tables: `priors/tables/v3/oulad_mastery.csv` and `oulad_exam_standing.csv`, counted on `split == train` with the published counting (Laplace alpha = 1) and scored on `split == test`. `metrics.json` holds every number below.

`priors/tables/cpts-v3.json` counts equal the train-row counts of these CSVs: **True** (its #6 and #10 were counted on train rows only).

## Run against the raw OULAD files (once)

The in-memory frames of `bsp_priors.oulad_v3.build_tables` (which carry student ids) were rebuilt from the raw files: 15,941 train students, 3,986 test students, **0 in both**, and the rebuilt frames equal the committed CSVs, so the numbers here are the same whether computed from the CSVs or from the frames. Nothing per student is written.

## Mastery (#6) and Exam standing (#10), multi-class

| table | predictor | parents | Brier | log-loss |
| --- | --- | --- | --- | --- |
| mastery (n test = 31,029, n train = 124,729) | model | study_so_far, module_difficulty | 0.6446 | 1.0659 |
| mastery (n test = 31,029, n train = 124,729) | marginal | none | 0.6663 | 1.0981 |
| mastery (n test = 31,029, n train = 124,729) | study_so_far_only | study_so_far | 0.6473 | 1.0698 |
| exam_standing (n test = 1,013, n train = 3,941) | model | overall_mastery, preparation | 0.8487 | 2.0422 |
| exam_standing (n test = 1,013, n train = 3,941) | marginal | none | 0.9003 | 2.3043 |
| exam_standing (n test = 1,013, n train = 3,941) | coursework_only | overall_mastery | 0.8489 | 2.0458 |

Model minus baseline (negative = model better):

| table | baseline | Brier diff (se) | log-loss diff (se) |
| --- | --- | --- | --- |
| mastery | marginal | -0.0217 (0.0010) | -0.0322 (0.0014) |
| mastery | study_so_far_only | -0.0027 (0.0004) | -0.0039 (0.0005) |
| exam_standing | marginal | -0.0516 (0.0043) | -0.2621 (0.0196) |
| exam_standing | coursework_only | -0.0001 (0.0008) | -0.0036 (0.0040) |

## End to end: P(exam standing in the top k deciles)

**Deviation from the issue's wording, P(final >= t) at two targets.** A percent target cannot be scored on OULAD: the network maps Exam standing to a UBC percent through the linking table #11, OULAD has no UBC percent, and the two datasets connect only through class standing (CLAUDE.md invariant 5c). No mapping from OULAD scores to UBC percents is invented. The outcome is in standing terms instead, at two cut points: top half (deciles 6 to 10) and top three deciles (8 to 10). The model is the Exam standing node given Overall mastery (from earlier coursework) and Preparation (the OULAD proxy: VLE clicks in the 14 days before the exam), so the hand-built #7 plays no part. Every real exam has difficulty `med`, so Exam difficulty is inert. **coursework_only** predicts from Overall mastery alone (learned on train); **marginal** is the train base rate. The model also uses Preparation, which coursework_only does not.

### top_half: exam standing in deciles 6 to 10 (n test = 1,013; base rate train 0.502, test 0.518)

| predictor | Brier | log-loss | ECE |
| --- | --- | --- | --- |
| model | 0.1686 | 0.5086 | 0.0081 |
| coursework_only | 0.1694 | 0.5109 | 0.0072 |
| marginal | 0.2499 | 0.6930 | 0.0164 |

| baseline | Brier diff (se) | log-loss diff (se) |
| --- | --- | --- |
| coursework_only | -0.0008 (0.0006) | -0.0024 (0.0018) |
| marginal | -0.0813 (0.0061) | -0.1844 (0.0154) |

ECE (expected calibration error) is the n-weighted mean over the 10 bins of |observed frequency - mean predicted probability|, 0 being perfectly calibrated. The model's ECE (0.0081) is higher than coursework_only's (0.0072) and lower than marginal's (0.0164). ECE has no standard error here and is not comparable across predictors with different numbers of distinct predictions: the marginal makes one prediction for every student, so its ECE is only the gap between the train and test base rates.

In the model's populated bins it over-predicts in [0.1, 0.2) (n = 50, predicted 0.1077, observed 0.1000, by 0.0077); [0.4, 0.5) (n = 467, predicted 0.4449, observed 0.4411, by 0.0038), and under-predicts in [0.0, 0.1) (n = 153, predicted 0.0927, observed 0.0980, by 0.0053); [0.8, 0.9) (n = 343, predicted 0.8565, observed 0.8717, by 0.0152).

Calibration, model (10 equal-width bins of the predicted probability):

| predicted bin | n | mean predicted | observed |
| --- | --- | --- | --- |
| [0.0, 0.1) | 153 | 0.0927 | 0.0980 |
| [0.1, 0.2) | 50 | 0.1077 | 0.1000 |
| [0.2, 0.3) | 0 | n/a | n/a |
| [0.3, 0.4) | 0 | n/a | n/a |
| [0.4, 0.5) | 467 | 0.4449 | 0.4411 |
| [0.5, 0.6) | 0 | n/a | n/a |
| [0.6, 0.7) | 0 | n/a | n/a |
| [0.7, 0.8) | 0 | n/a | n/a |
| [0.8, 0.9) | 343 | 0.8565 | 0.8717 |
| [0.9, 1.0] | 0 | n/a | n/a |

Calibration, coursework_only (10 equal-width bins of the predicted probability):

| predicted bin | n | mean predicted | observed |
| --- | --- | --- | --- |
| [0.0, 0.1) | 203 | 0.0831 | 0.0985 |
| [0.1, 0.2) | 0 | n/a | n/a |
| [0.2, 0.3) | 0 | n/a | n/a |
| [0.3, 0.4) | 0 | n/a | n/a |
| [0.4, 0.5) | 467 | 0.4448 | 0.4411 |
| [0.5, 0.6) | 0 | n/a | n/a |
| [0.6, 0.7) | 0 | n/a | n/a |
| [0.7, 0.8) | 0 | n/a | n/a |
| [0.8, 0.9) | 343 | 0.8647 | 0.8717 |
| [0.9, 1.0] | 0 | n/a | n/a |

### top_three_deciles: exam standing in deciles 8 to 10 (n test = 1,013; base rate train 0.305, test 0.293)

| predictor | Brier | log-loss | ECE |
| --- | --- | --- | --- |
| model | 0.1483 | 0.4520 | 0.0217 |
| coursework_only | 0.1486 | 0.4526 | 0.0211 |
| marginal | 0.2074 | 0.6053 | 0.0119 |

| baseline | Brier diff (se) | log-loss diff (se) |
| --- | --- | --- |
| coursework_only | -0.0003 (0.0007) | -0.0006 (0.0019) |
| marginal | -0.0590 (0.0068) | -0.1533 (0.0155) |

ECE (expected calibration error) is the n-weighted mean over the 10 bins of |observed frequency - mean predicted probability|, 0 being perfectly calibrated. The model's ECE (0.0217) is higher than coursework_only's (0.0211) and higher than marginal's (0.0119). ECE has no standard error here and is not comparable across predictors with different numbers of distinct predictions: the marginal makes one prediction for every student, so its ECE is only the gap between the train and test base rates.

In the model's populated bins it over-predicts in [0.0, 0.1) (n = 203, predicted 0.0263, observed 0.0148, by 0.0115); [0.1, 0.2) (n = 283, predicted 0.1693, observed 0.1484, by 0.0209); [0.6, 0.7) (n = 343, predicted 0.6618, observed 0.6239, by 0.0379), and under-predicts in [0.2, 0.3) (n = 184, predicted 0.2024, observed 0.2065, by 0.0041).

Calibration, model (10 equal-width bins of the predicted probability):

| predicted bin | n | mean predicted | observed |
| --- | --- | --- | --- |
| [0.0, 0.1) | 203 | 0.0263 | 0.0148 |
| [0.1, 0.2) | 283 | 0.1693 | 0.1484 |
| [0.2, 0.3) | 184 | 0.2024 | 0.2065 |
| [0.3, 0.4) | 0 | n/a | n/a |
| [0.4, 0.5) | 0 | n/a | n/a |
| [0.5, 0.6) | 0 | n/a | n/a |
| [0.6, 0.7) | 343 | 0.6618 | 0.6239 |
| [0.7, 0.8) | 0 | n/a | n/a |
| [0.8, 0.9) | 0 | n/a | n/a |
| [0.9, 1.0] | 0 | n/a | n/a |

Calibration, coursework_only (10 equal-width bins of the predicted probability):

| predicted bin | n | mean predicted | observed |
| --- | --- | --- | --- |
| [0.0, 0.1) | 203 | 0.0182 | 0.0148 |
| [0.1, 0.2) | 467 | 0.1813 | 0.1713 |
| [0.2, 0.3) | 0 | n/a | n/a |
| [0.3, 0.4) | 0 | n/a | n/a |
| [0.4, 0.5) | 0 | n/a | n/a |
| [0.5, 0.6) | 0 | n/a | n/a |
| [0.6, 0.7) | 343 | 0.6705 | 0.6239 |
| [0.7, 0.8) | 0 | n/a | n/a |
| [0.8, 0.9) | 0 | n/a | n/a |
| [0.9, 1.0] | 0 | n/a | n/a |

![Reliability plot](calibration.png)

`calibration.png`: predicted vs observed, model and coursework_only; one point per populated bin, area proportional to the bin's n, n written beside it.

## Limits

- The labels of train rows depend on class ranks that include test scores (see the top): this cannot favour the model over a baseline, but it can move the absolute numbers.
- #10 is learned from 6 presentations of 2 modules (the only ones with exam scores); n test is about a thousand. Preparation is a click proxy, not study hours. Exam difficulty is `med` for every real exam.
- Held-out here means other OULAD students of the same presentations, not other presentations, and not UBC students.
- The model's inputs are three-level (Overall mastery, Preparation), so it predicts at most 9 distinct probabilities and coursework_only at most 3: most of the 10 calibration bins are empty, and the table checks calibration at those few points only.
- Nothing was tuned: no table, CSV or constant was changed to produce these numbers.
