# P(final >= t) against Study hours on the committed tables (issue #273, #218 Q24)

- **11 of 729 cases** have P(final >= t) fall somewhere between 0 and 5 hours (some h with P(h + 1) < P(h) - 1e-12) on the committed `course_relative` tables.
- **Largest single drop on the committed tables: 0.000371**, from 0.084565 at 0 h to 0.084194 at 1 h (module difficulty hard, Study so far low, mastery high on all 3 modules, Days left gt7, coursework 72-75 (near), t = 85).
- On the previous default tables (`within_assessment`, built in memory and never committed): **252 of 729 cases** fall, **largest drop 0.006398**, from 0.330081 at 0 h to 0.323683 at 1 h (module difficulty easy, Study so far low, mastery med on all 3 modules, Days left gt7, coursework 85-89 (above), t = 85).
- The tables are as committed in `priors/tables/cpts-v3.json` (`variant` = `course_relative`, `model_version` = `3.0.0`); nothing was altered or tuned. Regenerate with `python -m bsp_eval.monotonicity_v3`; `eval/tests/test_monotonicity_v3.py` checks that this file is that output.

## By module difficulty

| Module difficulty | Committed: cases with a fall | Committed: largest drop | Previous: cases with a fall | Previous: largest drop |
| --- | --- | --- | --- | --- |
| easy | 8 of 243 | 0.000240 | 84 of 243 | 0.006398 |
| med | 0 of 243 | 0.000000 | 84 of 243 | 0.006398 |
| hard | 3 of 243 | 0.000371 | 84 of 243 | 0.006398 |

## The grid

K = 3 modules, exam weight w = 0.5. A different grid gives a different count (the one-off grids quoted on #218 gave 96 and 84 of 243; the first version of this grid held module difficulty at med, 243 cases).

- Module difficulty, uniform across the 3 modules: easy, med, hard (3); Exam difficulty takes that level
- Study so far: low, med, high (3)
- Uniform mastery on all 3 modules: low, med, high (3); Overall mastery takes that level
- Days left: le2, d3_7, gt7 (3)
- Coursework bin, against the middle target of 72: 60-63 (below), 72-75 (near), 85-89 (above) (3)
- Target t: 60, 72, 85 (3)

Cases: 3 x 3 x 3 x 3 x 3 x 3 = 729. P is computed for hours 0 to 5 by pgmpy variable elimination (`bsp_eval.network_v3.query_final`, `bsp_priors.hand_built_v3.p_at_least`).

## Where a fall would come from: table #10 (Exam standing)

Overall mastery equals the uniform mastery, and Exam difficulty equals the uniform module difficulty. Preparation rises with hours in the hand-built table #7 (checked: P(Preparation >= med) and P(Preparation = high) are non-decreasing in hours for every Study so far and Days left), so whether P(final >= t) rises with hours depends on how #10 changes with Preparation. Preparation in the counts is a VLE-click proxy from OULAD and the data are observational.

### Committed tables (`course_relative`)

#### Exam difficulty easy

| Overall mastery | Preparation | Mean decile | P(decile >= 6) | P(decile >= 9) | P(decile 10) |
| --- | --- | --- | --- | --- | --- |
| low | low | 4.8298 | 0.3787 | 0.1873 | 0.0262 |
| low | med | 5.6170 | 0.4800 | 0.2625 | 0.0492 |
| low | high | 5.7122 | 0.4870 | 0.2618 | 0.0447 |
| med | low | 6.7070 | 0.6739 | 0.3764 | 0.1014 |
| med | med | 7.2375 | 0.7551 | 0.4398 | 0.1280 |
| med | high | 7.3017 | 0.7598 | 0.4581 | 0.1156 |
| high | low | 8.0082 | 0.8536 | 0.6194 | 0.2272 |
| high | med | 8.3906 | 0.9087 | 0.6819 | 0.2764 |
| high | high | 8.5233 | 0.9241 | 0.7078 | 0.2854 |

- Overall mastery low: not non-decreasing in Preparation: P(decile >= 8), P(decile >= 9), P(decile >= 10).
- Overall mastery med: not non-decreasing in Preparation: P(decile >= 10).
- Overall mastery high: non-decreasing in Preparation in the mean and every tail.

#### Exam difficulty med

| Overall mastery | Preparation | Mean decile | P(decile >= 6) | P(decile >= 9) | P(decile 10) |
| --- | --- | --- | --- | --- | --- |
| low | low | 2.8266 | 0.1280 | 0.0421 | 0.0050 |
| low | med | 3.2652 | 0.1641 | 0.0602 | 0.0050 |
| low | high | 3.6382 | 0.2051 | 0.0762 | 0.0090 |
| med | low | 4.6137 | 0.3633 | 0.1349 | 0.0169 |
| med | med | 5.1243 | 0.4336 | 0.1743 | 0.0223 |
| med | high | 5.4900 | 0.4864 | 0.1962 | 0.0270 |
| high | low | 6.3254 | 0.6268 | 0.2744 | 0.1003 |
| high | med | 6.9070 | 0.7215 | 0.3309 | 0.1184 |
| high | high | 7.2399 | 0.7753 | 0.3781 | 0.1394 |

- Overall mastery low: not non-decreasing in Preparation: P(decile >= 10).
- Overall mastery med: non-decreasing in Preparation in the mean and every tail.
- Overall mastery high: non-decreasing in Preparation in the mean and every tail.

#### Exam difficulty hard

| Overall mastery | Preparation | Mean decile | P(decile >= 6) | P(decile >= 9) | P(decile 10) |
| --- | --- | --- | --- | --- | --- |
| low | low | 1.9228 | 0.0470 | 0.0268 | 0.0034 |
| low | med | 2.4456 | 0.0659 | 0.0516 | 0.0014 |
| low | high | 2.8684 | 0.0940 | 0.0733 | 0.0038 |
| med | low | 3.3842 | 0.1766 | 0.0668 | 0.0072 |
| med | med | 3.9209 | 0.2207 | 0.0834 | 0.0086 |
| med | high | 4.5437 | 0.2981 | 0.1001 | 0.0119 |
| high | low | 5.5688 | 0.5138 | 0.2339 | 0.0642 |
| high | med | 6.2235 | 0.6035 | 0.2329 | 0.0600 |
| high | high | 6.8903 | 0.7185 | 0.3175 | 0.1211 |

- Overall mastery low: not non-decreasing in Preparation: P(decile >= 10).
- Overall mastery med: non-decreasing in Preparation in the mean and every tail.
- Overall mastery high: not non-decreasing in Preparation: P(decile >= 9), P(decile >= 10).

### Previous default tables (`within_assessment`, in memory, never committed)

#### Exam difficulty easy

| Overall mastery | Preparation | Mean decile | P(decile >= 6) | P(decile >= 9) | P(decile 10) |
| --- | --- | --- | --- | --- | --- |
| low | low | 2.7527 | 0.0852 | 0.0165 | 0.0027 |
| low | med | 2.9269 | 0.1077 | 0.0192 | 0.0038 |
| low | high | 2.9078 | 0.0993 | 0.0177 | 0.0035 |
| med | low | 4.9900 | 0.4236 | 0.0814 | 0.0332 |
| med | med | 4.9764 | 0.4249 | 0.0858 | 0.0215 |
| med | high | 5.3030 | 0.4769 | 0.1046 | 0.0326 |
| high | low | 7.6382 | 0.8353 | 0.4412 | 0.2000 |
| high | med | 7.6796 | 0.8310 | 0.4683 | 0.2394 |
| high | high | 8.0646 | 0.8780 | 0.5280 | 0.2798 |

- Overall mastery low: not non-decreasing in Preparation: mean decile, P(decile >= 2), P(decile >= 3), P(decile >= 6), P(decile >= 8), P(decile >= 9), P(decile >= 10).
- Overall mastery med: not non-decreasing in Preparation: mean decile, P(decile >= 5), P(decile >= 7), P(decile >= 8), P(decile >= 10).
- Overall mastery high: not non-decreasing in Preparation: P(decile >= 2), P(decile >= 4), P(decile >= 6), P(decile >= 7), P(decile >= 8).

#### Exam difficulty med

| Overall mastery | Preparation | Mean decile | P(decile >= 6) | P(decile >= 9) | P(decile 10) |
| --- | --- | --- | --- | --- | --- |
| low | low | 2.7527 | 0.0852 | 0.0165 | 0.0027 |
| low | med | 2.9269 | 0.1077 | 0.0192 | 0.0038 |
| low | high | 2.9078 | 0.0993 | 0.0177 | 0.0035 |
| med | low | 4.9900 | 0.4236 | 0.0814 | 0.0332 |
| med | med | 4.9764 | 0.4249 | 0.0858 | 0.0215 |
| med | high | 5.3030 | 0.4769 | 0.1046 | 0.0326 |
| high | low | 7.6382 | 0.8353 | 0.4412 | 0.2000 |
| high | med | 7.6796 | 0.8310 | 0.4683 | 0.2394 |
| high | high | 8.0646 | 0.8780 | 0.5280 | 0.2798 |

- Overall mastery low: not non-decreasing in Preparation: mean decile, P(decile >= 2), P(decile >= 3), P(decile >= 6), P(decile >= 8), P(decile >= 9), P(decile >= 10).
- Overall mastery med: not non-decreasing in Preparation: mean decile, P(decile >= 5), P(decile >= 7), P(decile >= 8), P(decile >= 10).
- Overall mastery high: not non-decreasing in Preparation: P(decile >= 2), P(decile >= 4), P(decile >= 6), P(decile >= 7), P(decile >= 8).

#### Exam difficulty hard

| Overall mastery | Preparation | Mean decile | P(decile >= 6) | P(decile >= 9) | P(decile 10) |
| --- | --- | --- | --- | --- | --- |
| low | low | 2.7527 | 0.0852 | 0.0165 | 0.0027 |
| low | med | 2.9269 | 0.1077 | 0.0192 | 0.0038 |
| low | high | 2.9078 | 0.0993 | 0.0177 | 0.0035 |
| med | low | 4.9900 | 0.4236 | 0.0814 | 0.0332 |
| med | med | 4.9764 | 0.4249 | 0.0858 | 0.0215 |
| med | high | 5.3030 | 0.4769 | 0.1046 | 0.0326 |
| high | low | 7.6382 | 0.8353 | 0.4412 | 0.2000 |
| high | med | 7.6796 | 0.8310 | 0.4683 | 0.2394 |
| high | high | 8.0646 | 0.8780 | 0.5280 | 0.2798 |

- Overall mastery low: not non-decreasing in Preparation: mean decile, P(decile >= 2), P(decile >= 3), P(decile >= 6), P(decile >= 8), P(decile >= 9), P(decile >= 10).
- Overall mastery med: not non-decreasing in Preparation: mean decile, P(decile >= 5), P(decile >= 7), P(decile >= 8), P(decile >= 10).
- Overall mastery high: not non-decreasing in Preparation: P(decile >= 2), P(decile >= 4), P(decile >= 6), P(decile >= 7), P(decile >= 8).

## Cases where P(final >= t) falls, committed tables (11 of 729)

P at hours 0 to 5, the largest drop and the hour step where it starts, one row per case.

| Module difficulty | Study so far | Mastery | Days left | Coursework | t | P at 0 h | 1 h | 2 h | 3 h | 4 h | 5 h | Largest drop | At step |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| easy | low | low | d3_7 | 72-75 (near) | 85 | 0.0664 | 0.0811 | 0.0915 | 0.0936 | 0.0935 | 0.0934 | 0.000089 | 3 to 4 h |
| easy | low | low | gt7 | 72-75 (near) | 85 | 0.0664 | 0.0841 | 0.0936 | 0.0935 | 0.0934 | 0.0933 | 0.000152 | 2 to 3 h |
| easy | med | low | le2 | 72-75 (near) | 85 | 0.0868 | 0.0936 | 0.0935 | 0.0934 | 0.0934 | 0.0934 | 0.000109 | 1 to 2 h |
| easy | med | low | d3_7 | 72-75 (near) | 85 | 0.0868 | 0.0935 | 0.0933 | 0.0932 | 0.0932 | 0.0932 | 0.000181 | 1 to 2 h |
| easy | med | low | gt7 | 72-75 (near) | 85 | 0.0868 | 0.0935 | 0.0933 | 0.0932 | 0.0932 | 0.0932 | 0.000218 | 1 to 2 h |
| easy | high | low | le2 | 72-75 (near) | 85 | 0.0934 | 0.0933 | 0.0932 | 0.0932 | 0.0932 | 0.0932 | 0.000155 | 0 to 1 h |
| easy | high | low | d3_7 | 72-75 (near) | 85 | 0.0934 | 0.0932 | 0.0932 | 0.0932 | 0.0932 | 0.0932 | 0.000240 | 0 to 1 h |
| easy | high | low | gt7 | 72-75 (near) | 85 | 0.0934 | 0.0932 | 0.0932 | 0.0932 | 0.0932 | 0.0932 | 0.000240 | 0 to 1 h |
| hard | low | high | le2 | 72-75 (near) | 85 | 0.0846 | 0.0844 | 0.0842 | 0.0842 | 0.0841 | 0.0841 | 0.000186 | 0 to 1 h |
| hard | low | high | d3_7 | 72-75 (near) | 85 | 0.0846 | 0.0843 | 0.0840 | 0.0900 | 0.0961 | 0.1003 | 0.000309 | 0 to 1 h |
| hard | low | high | gt7 | 72-75 (near) | 85 | 0.0846 | 0.0842 | 0.0874 | 0.0977 | 0.1050 | 0.1101 | 0.000371 | 0 to 1 h |

## Cases where P(final >= t) falls, previous default tables (252 of 729)

Same columns. These tables are not shipped; the rows show the size of the effect that Q24 described.

| Module difficulty | Study so far | Mastery | Days left | Coursework | t | P at 0 h | 1 h | 2 h | 3 h | 4 h | 5 h | Largest drop | At step |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| easy | low | low | d3_7 | 60-63 (below) | 60 | 0.6990 | 0.7163 | 0.7284 | 0.7298 | 0.7287 | 0.7279 | 0.001138 | 3 to 4 h |
| easy | low | low | d3_7 | 60-63 (below) | 72 | 0.0673 | 0.0771 | 0.0839 | 0.0844 | 0.0833 | 0.0826 | 0.001028 | 3 to 4 h |
| easy | low | low | d3_7 | 72-75 (near) | 60 | 0.8477 | 0.8573 | 0.8640 | 0.8648 | 0.8642 | 0.8637 | 0.000610 | 3 to 4 h |
| easy | low | low | d3_7 | 72-75 (near) | 85 | 0.0059 | 0.0064 | 0.0068 | 0.0068 | 0.0067 | 0.0066 | 0.000100 | 3 to 4 h |
| easy | low | low | d3_7 | 85-89 (above) | 60 | 0.8924 | 0.8992 | 0.9039 | 0.9045 | 0.9040 | 0.9037 | 0.000431 | 3 to 4 h |
| easy | low | low | d3_7 | 85-89 (above) | 72 | 0.7277 | 0.7439 | 0.7553 | 0.7566 | 0.7556 | 0.7548 | 0.001055 | 3 to 4 h |
| easy | low | low | d3_7 | 85-89 (above) | 85 | 0.0614 | 0.0707 | 0.0772 | 0.0776 | 0.0767 | 0.0761 | 0.000927 | 3 to 4 h |
| easy | low | low | gt7 | 60-63 (below) | 60 | 0.6990 | 0.7197 | 0.7303 | 0.7284 | 0.7270 | 0.7261 | 0.001951 | 2 to 3 h |
| easy | low | low | gt7 | 60-63 (below) | 72 | 0.0673 | 0.0790 | 0.0848 | 0.0830 | 0.0818 | 0.0809 | 0.001763 | 2 to 3 h |
| easy | low | low | gt7 | 72-75 (near) | 60 | 0.8477 | 0.8592 | 0.8650 | 0.8640 | 0.8633 | 0.8627 | 0.001046 | 2 to 3 h |
| easy | low | low | gt7 | 72-75 (near) | 85 | 0.0059 | 0.0065 | 0.0068 | 0.0067 | 0.0065 | 0.0065 | 0.000171 | 2 to 3 h |
| easy | low | low | gt7 | 85-89 (above) | 60 | 0.8924 | 0.9005 | 0.9046 | 0.9039 | 0.9034 | 0.9030 | 0.000739 | 2 to 3 h |
| easy | low | low | gt7 | 85-89 (above) | 72 | 0.7277 | 0.7472 | 0.7571 | 0.7553 | 0.7540 | 0.7531 | 0.001808 | 2 to 3 h |
| easy | low | low | gt7 | 85-89 (above) | 85 | 0.0614 | 0.0726 | 0.0781 | 0.0765 | 0.0754 | 0.0746 | 0.001589 | 2 to 3 h |
| easy | low | med | le2 | 60-63 (below) | 72 | 0.3508 | 0.3483 | 0.3465 | 0.3453 | 0.3444 | 0.3438 | 0.002537 | 0 to 1 h |
| easy | low | med | le2 | 85-89 (above) | 85 | 0.3301 | 0.3269 | 0.3246 | 0.3231 | 0.3220 | 0.3212 | 0.003199 | 0 to 1 h |
| easy | low | med | d3_7 | 60-63 (below) | 72 | 0.3508 | 0.3466 | 0.3437 | 0.3524 | 0.3618 | 0.3684 | 0.004228 | 0 to 1 h |
| easy | low | med | d3_7 | 85-89 (above) | 85 | 0.3301 | 0.3247 | 0.3210 | 0.3295 | 0.3389 | 0.3454 | 0.005332 | 0 to 1 h |
| easy | low | med | gt7 | 60-63 (below) | 72 | 0.3508 | 0.3458 | 0.3483 | 0.3644 | 0.3757 | 0.3836 | 0.005074 | 0 to 1 h |
| easy | low | med | gt7 | 85-89 (above) | 85 | 0.3301 | 0.3237 | 0.3254 | 0.3415 | 0.3527 | 0.3605 | 0.006398 | 0 to 1 h |
| easy | low | high | le2 | 60-63 (below) | 60 | 0.9926 | 0.9906 | 0.9892 | 0.9882 | 0.9875 | 0.9870 | 0.002042 | 0 to 1 h |
| easy | low | high | le2 | 60-63 (below) | 72 | 0.7753 | 0.7726 | 0.7707 | 0.7693 | 0.7684 | 0.7677 | 0.002743 | 0 to 1 h |
| easy | low | high | le2 | 72-75 (near) | 60 | 0.9971 | 0.9958 | 0.9949 | 0.9943 | 0.9938 | 0.9935 | 0.001294 | 0 to 1 h |
| easy | low | high | le2 | 85-89 (above) | 60 | 0.9980 | 0.9970 | 0.9964 | 0.9960 | 0.9956 | 0.9954 | 0.000914 | 0 to 1 h |
| easy | low | high | le2 | 85-89 (above) | 72 | 0.9939 | 0.9919 | 0.9905 | 0.9895 | 0.9888 | 0.9883 | 0.002039 | 0 to 1 h |
| easy | low | high | le2 | 85-89 (above) | 85 | 0.7595 | 0.7563 | 0.7541 | 0.7525 | 0.7514 | 0.7507 | 0.003199 | 0 to 1 h |
| easy | low | high | d3_7 | 60-63 (below) | 60 | 0.9926 | 0.9892 | 0.9868 | 0.9882 | 0.9901 | 0.9915 | 0.003403 | 0 to 1 h |
| easy | low | high | d3_7 | 60-63 (below) | 72 | 0.7753 | 0.7708 | 0.7676 | 0.7775 | 0.7883 | 0.7958 | 0.004571 | 0 to 1 h |
| easy | low | high | d3_7 | 72-75 (near) | 60 | 0.9971 | 0.9950 | 0.9934 | 0.9941 | 0.9951 | 0.9959 | 0.002156 | 0 to 1 h |
| easy | low | high | d3_7 | 85-89 (above) | 60 | 0.9980 | 0.9964 | 0.9954 | 0.9959 | 0.9966 | 0.9971 | 0.001524 | 0 to 1 h |
| easy | low | high | d3_7 | 85-89 (above) | 72 | 0.9939 | 0.9905 | 0.9882 | 0.9894 | 0.9912 | 0.9924 | 0.003398 | 0 to 1 h |
| easy | low | high | d3_7 | 85-89 (above) | 85 | 0.7595 | 0.7542 | 0.7505 | 0.7608 | 0.7721 | 0.7799 | 0.005331 | 0 to 1 h |
| easy | low | high | gt7 | 60-63 (below) | 60 | 0.9926 | 0.9885 | 0.9874 | 0.9907 | 0.9929 | 0.9945 | 0.004084 | 0 to 1 h |
| easy | low | high | gt7 | 60-63 (below) | 72 | 0.7753 | 0.7699 | 0.7729 | 0.7912 | 0.8041 | 0.8131 | 0.005486 | 0 to 1 h |
| easy | low | high | gt7 | 72-75 (near) | 60 | 0.9971 | 0.9945 | 0.9937 | 0.9954 | 0.9966 | 0.9975 | 0.002588 | 0 to 1 h |
| easy | low | high | gt7 | 85-89 (above) | 60 | 0.9980 | 0.9961 | 0.9955 | 0.9968 | 0.9976 | 0.9982 | 0.001828 | 0 to 1 h |
| easy | low | high | gt7 | 85-89 (above) | 72 | 0.9939 | 0.9899 | 0.9886 | 0.9916 | 0.9938 | 0.9952 | 0.004078 | 0 to 1 h |
| easy | low | high | gt7 | 85-89 (above) | 85 | 0.7595 | 0.7531 | 0.7559 | 0.7752 | 0.7886 | 0.7981 | 0.006397 | 0 to 1 h |
| easy | med | low | le2 | 60-63 (below) | 60 | 0.7230 | 0.7305 | 0.7291 | 0.7281 | 0.7275 | 0.7270 | 0.001394 | 1 to 2 h |
| easy | med | low | le2 | 60-63 (below) | 72 | 0.0809 | 0.0850 | 0.0837 | 0.0828 | 0.0822 | 0.0818 | 0.001259 | 1 to 2 h |
| easy | med | low | le2 | 72-75 (near) | 60 | 0.8610 | 0.8651 | 0.8644 | 0.8639 | 0.8635 | 0.8632 | 0.000747 | 1 to 2 h |
| easy | med | low | le2 | 72-75 (near) | 85 | 0.0066 | 0.0068 | 0.0067 | 0.0066 | 0.0066 | 0.0065 | 0.000122 | 1 to 2 h |
| easy | med | low | le2 | 85-89 (above) | 60 | 0.9018 | 0.9047 | 0.9042 | 0.9038 | 0.9036 | 0.9034 | 0.000528 | 1 to 2 h |
| easy | med | low | le2 | 85-89 (above) | 72 | 0.7502 | 0.7573 | 0.7560 | 0.7551 | 0.7544 | 0.7540 | 0.001292 | 1 to 2 h |
| easy | med | low | le2 | 85-89 (above) | 85 | 0.0743 | 0.0782 | 0.0771 | 0.0763 | 0.0757 | 0.0753 | 0.001135 | 1 to 2 h |
| easy | med | low | d3_7 | 60-63 (below) | 60 | 0.7230 | 0.7292 | 0.7269 | 0.7252 | 0.7248 | 0.7248 | 0.002323 | 1 to 2 h |
| easy | med | low | d3_7 | 60-63 (below) | 72 | 0.0809 | 0.0838 | 0.0817 | 0.0802 | 0.0798 | 0.0798 | 0.002099 | 1 to 2 h |
| easy | med | low | d3_7 | 72-75 (near) | 60 | 0.8610 | 0.8644 | 0.8632 | 0.8623 | 0.8621 | 0.8621 | 0.001245 | 1 to 2 h |
| easy | med | low | d3_7 | 72-75 (near) | 85 | 0.0066 | 0.0067 | 0.0065 | 0.0064 | 0.0063 | 0.0063 | 0.000203 | 1 to 2 h |
| easy | med | low | d3_7 | 85-89 (above) | 60 | 0.9018 | 0.9042 | 0.9033 | 0.9027 | 0.9026 | 0.9026 | 0.000880 | 1 to 2 h |
| easy | med | low | d3_7 | 85-89 (above) | 72 | 0.7502 | 0.7560 | 0.7539 | 0.7524 | 0.7520 | 0.7520 | 0.002153 | 1 to 2 h |
| easy | med | low | d3_7 | 85-89 (above) | 85 | 0.0743 | 0.0771 | 0.0752 | 0.0739 | 0.0736 | 0.0736 | 0.001892 | 1 to 2 h |
| easy | med | low | gt7 | 60-63 (below) | 60 | 0.7230 | 0.7285 | 0.7257 | 0.7248 | 0.7248 | 0.7248 | 0.002788 | 1 to 2 h |
| easy | med | low | gt7 | 60-63 (below) | 72 | 0.0809 | 0.0832 | 0.0806 | 0.0798 | 0.0798 | 0.0798 | 0.002518 | 1 to 2 h |
| easy | med | low | gt7 | 72-75 (near) | 60 | 0.8610 | 0.8641 | 0.8626 | 0.8621 | 0.8621 | 0.8621 | 0.001494 | 1 to 2 h |
| easy | med | low | gt7 | 72-75 (near) | 85 | 0.0066 | 0.0067 | 0.0064 | 0.0063 | 0.0063 | 0.0063 | 0.000244 | 1 to 2 h |
| easy | med | low | gt7 | 85-89 (above) | 60 | 0.9018 | 0.9040 | 0.9029 | 0.9026 | 0.9026 | 0.9026 | 0.001056 | 1 to 2 h |
| easy | med | low | gt7 | 85-89 (above) | 72 | 0.7502 | 0.7554 | 0.7528 | 0.7520 | 0.7520 | 0.7520 | 0.002583 | 1 to 2 h |
| easy | med | low | gt7 | 85-89 (above) | 85 | 0.0743 | 0.0766 | 0.0743 | 0.0736 | 0.0736 | 0.0736 | 0.002271 | 1 to 2 h |
| easy | med | high | le2 | 60-63 (below) | 60 | 0.9879 | 0.9871 | 0.9894 | 0.9911 | 0.9922 | 0.9930 | 0.000809 | 0 to 1 h |
| easy | med | high | le2 | 72-75 (near) | 60 | 0.9941 | 0.9935 | 0.9948 | 0.9956 | 0.9962 | 0.9967 | 0.000590 | 0 to 1 h |
| easy | med | high | le2 | 85-89 (above) | 60 | 0.9958 | 0.9954 | 0.9963 | 0.9969 | 0.9973 | 0.9976 | 0.000417 | 0 to 1 h |
| easy | med | high | le2 | 85-89 (above) | 72 | 0.9892 | 0.9884 | 0.9905 | 0.9920 | 0.9931 | 0.9938 | 0.000865 | 0 to 1 h |
| easy | high | low | le2 | 60-63 (below) | 60 | 0.7279 | 0.7259 | 0.7248 | 0.7248 | 0.7248 | 0.7248 | 0.001991 | 0 to 1 h |
| easy | high | low | le2 | 60-63 (below) | 72 | 0.0826 | 0.0808 | 0.0798 | 0.0798 | 0.0798 | 0.0798 | 0.001799 | 0 to 1 h |
| easy | high | low | le2 | 72-75 (near) | 60 | 0.8637 | 0.8627 | 0.8621 | 0.8621 | 0.8621 | 0.8621 | 0.001067 | 0 to 1 h |
| easy | high | low | le2 | 72-75 (near) | 85 | 0.0066 | 0.0064 | 0.0063 | 0.0063 | 0.0063 | 0.0063 | 0.000174 | 0 to 1 h |
| easy | high | low | le2 | 85-89 (above) | 60 | 0.9037 | 0.9030 | 0.9026 | 0.9026 | 0.9026 | 0.9026 | 0.000754 | 0 to 1 h |
| easy | high | low | le2 | 85-89 (above) | 72 | 0.7548 | 0.7530 | 0.7520 | 0.7520 | 0.7520 | 0.7520 | 0.001845 | 0 to 1 h |
| easy | high | low | le2 | 85-89 (above) | 85 | 0.0761 | 0.0744 | 0.0736 | 0.0736 | 0.0736 | 0.0736 | 0.001622 | 0 to 1 h |
| easy | high | low | d3_7 | 60-63 (below) | 60 | 0.7279 | 0.7248 | 0.7248 | 0.7248 | 0.7248 | 0.7248 | 0.003068 | 0 to 1 h |
| easy | high | low | d3_7 | 60-63 (below) | 72 | 0.0826 | 0.0798 | 0.0798 | 0.0798 | 0.0798 | 0.0798 | 0.002771 | 0 to 1 h |
| easy | high | low | d3_7 | 72-75 (near) | 60 | 0.8637 | 0.8621 | 0.8621 | 0.8621 | 0.8621 | 0.8621 | 0.001644 | 0 to 1 h |
| easy | high | low | d3_7 | 72-75 (near) | 85 | 0.0066 | 0.0063 | 0.0063 | 0.0063 | 0.0063 | 0.0063 | 0.000268 | 0 to 1 h |
| easy | high | low | d3_7 | 85-89 (above) | 60 | 0.9037 | 0.9026 | 0.9026 | 0.9026 | 0.9026 | 0.9026 | 0.001162 | 0 to 1 h |
| easy | high | low | d3_7 | 85-89 (above) | 72 | 0.7548 | 0.7520 | 0.7520 | 0.7520 | 0.7520 | 0.7520 | 0.002843 | 0 to 1 h |
| easy | high | low | d3_7 | 85-89 (above) | 85 | 0.0761 | 0.0736 | 0.0736 | 0.0736 | 0.0736 | 0.0736 | 0.002499 | 0 to 1 h |
| easy | high | low | gt7 | 60-63 (below) | 60 | 0.7279 | 0.7248 | 0.7248 | 0.7248 | 0.7248 | 0.7248 | 0.003068 | 0 to 1 h |
| easy | high | low | gt7 | 60-63 (below) | 72 | 0.0826 | 0.0798 | 0.0798 | 0.0798 | 0.0798 | 0.0798 | 0.002771 | 0 to 1 h |
| easy | high | low | gt7 | 72-75 (near) | 60 | 0.8637 | 0.8621 | 0.8621 | 0.8621 | 0.8621 | 0.8621 | 0.001644 | 0 to 1 h |
| easy | high | low | gt7 | 72-75 (near) | 85 | 0.0066 | 0.0063 | 0.0063 | 0.0063 | 0.0063 | 0.0063 | 0.000268 | 0 to 1 h |
| easy | high | low | gt7 | 85-89 (above) | 60 | 0.9037 | 0.9026 | 0.9026 | 0.9026 | 0.9026 | 0.9026 | 0.001162 | 0 to 1 h |
| easy | high | low | gt7 | 85-89 (above) | 72 | 0.7548 | 0.7520 | 0.7520 | 0.7520 | 0.7520 | 0.7520 | 0.002843 | 0 to 1 h |
| easy | high | low | gt7 | 85-89 (above) | 85 | 0.0761 | 0.0736 | 0.0736 | 0.0736 | 0.0736 | 0.0736 | 0.002499 | 0 to 1 h |
| med | low | low | d3_7 | 60-63 (below) | 60 | 0.6990 | 0.7163 | 0.7284 | 0.7298 | 0.7287 | 0.7279 | 0.001138 | 3 to 4 h |
| med | low | low | d3_7 | 60-63 (below) | 72 | 0.0673 | 0.0771 | 0.0839 | 0.0844 | 0.0833 | 0.0826 | 0.001028 | 3 to 4 h |
| med | low | low | d3_7 | 72-75 (near) | 60 | 0.8477 | 0.8573 | 0.8640 | 0.8648 | 0.8642 | 0.8637 | 0.000610 | 3 to 4 h |
| med | low | low | d3_7 | 72-75 (near) | 85 | 0.0059 | 0.0064 | 0.0068 | 0.0068 | 0.0067 | 0.0066 | 0.000100 | 3 to 4 h |
| med | low | low | d3_7 | 85-89 (above) | 60 | 0.8924 | 0.8992 | 0.9039 | 0.9045 | 0.9040 | 0.9037 | 0.000431 | 3 to 4 h |
| med | low | low | d3_7 | 85-89 (above) | 72 | 0.7277 | 0.7439 | 0.7553 | 0.7566 | 0.7556 | 0.7548 | 0.001055 | 3 to 4 h |
| med | low | low | d3_7 | 85-89 (above) | 85 | 0.0614 | 0.0707 | 0.0772 | 0.0776 | 0.0767 | 0.0761 | 0.000927 | 3 to 4 h |
| med | low | low | gt7 | 60-63 (below) | 60 | 0.6990 | 0.7197 | 0.7303 | 0.7284 | 0.7270 | 0.7261 | 0.001951 | 2 to 3 h |
| med | low | low | gt7 | 60-63 (below) | 72 | 0.0673 | 0.0790 | 0.0848 | 0.0830 | 0.0818 | 0.0809 | 0.001763 | 2 to 3 h |
| med | low | low | gt7 | 72-75 (near) | 60 | 0.8477 | 0.8592 | 0.8650 | 0.8640 | 0.8633 | 0.8627 | 0.001046 | 2 to 3 h |
| med | low | low | gt7 | 72-75 (near) | 85 | 0.0059 | 0.0065 | 0.0068 | 0.0067 | 0.0065 | 0.0065 | 0.000171 | 2 to 3 h |
| med | low | low | gt7 | 85-89 (above) | 60 | 0.8924 | 0.9005 | 0.9046 | 0.9039 | 0.9034 | 0.9030 | 0.000739 | 2 to 3 h |
| med | low | low | gt7 | 85-89 (above) | 72 | 0.7277 | 0.7472 | 0.7571 | 0.7553 | 0.7540 | 0.7531 | 0.001808 | 2 to 3 h |
| med | low | low | gt7 | 85-89 (above) | 85 | 0.0614 | 0.0726 | 0.0781 | 0.0765 | 0.0754 | 0.0746 | 0.001589 | 2 to 3 h |
| med | low | med | le2 | 60-63 (below) | 72 | 0.3508 | 0.3483 | 0.3465 | 0.3453 | 0.3444 | 0.3438 | 0.002537 | 0 to 1 h |
| med | low | med | le2 | 85-89 (above) | 85 | 0.3301 | 0.3269 | 0.3246 | 0.3231 | 0.3220 | 0.3212 | 0.003199 | 0 to 1 h |
| med | low | med | d3_7 | 60-63 (below) | 72 | 0.3508 | 0.3466 | 0.3437 | 0.3524 | 0.3618 | 0.3684 | 0.004228 | 0 to 1 h |
| med | low | med | d3_7 | 85-89 (above) | 85 | 0.3301 | 0.3247 | 0.3210 | 0.3295 | 0.3389 | 0.3454 | 0.005332 | 0 to 1 h |
| med | low | med | gt7 | 60-63 (below) | 72 | 0.3508 | 0.3458 | 0.3483 | 0.3644 | 0.3757 | 0.3836 | 0.005074 | 0 to 1 h |
| med | low | med | gt7 | 85-89 (above) | 85 | 0.3301 | 0.3237 | 0.3254 | 0.3415 | 0.3527 | 0.3605 | 0.006398 | 0 to 1 h |
| med | low | high | le2 | 60-63 (below) | 60 | 0.9926 | 0.9906 | 0.9892 | 0.9882 | 0.9875 | 0.9870 | 0.002042 | 0 to 1 h |
| med | low | high | le2 | 60-63 (below) | 72 | 0.7753 | 0.7726 | 0.7707 | 0.7693 | 0.7684 | 0.7677 | 0.002743 | 0 to 1 h |
| med | low | high | le2 | 72-75 (near) | 60 | 0.9971 | 0.9958 | 0.9949 | 0.9943 | 0.9938 | 0.9935 | 0.001294 | 0 to 1 h |
| med | low | high | le2 | 85-89 (above) | 60 | 0.9980 | 0.9970 | 0.9964 | 0.9960 | 0.9956 | 0.9954 | 0.000914 | 0 to 1 h |
| med | low | high | le2 | 85-89 (above) | 72 | 0.9939 | 0.9919 | 0.9905 | 0.9895 | 0.9888 | 0.9883 | 0.002039 | 0 to 1 h |
| med | low | high | le2 | 85-89 (above) | 85 | 0.7595 | 0.7563 | 0.7541 | 0.7525 | 0.7514 | 0.7507 | 0.003199 | 0 to 1 h |
| med | low | high | d3_7 | 60-63 (below) | 60 | 0.9926 | 0.9892 | 0.9868 | 0.9882 | 0.9901 | 0.9915 | 0.003403 | 0 to 1 h |
| med | low | high | d3_7 | 60-63 (below) | 72 | 0.7753 | 0.7708 | 0.7676 | 0.7775 | 0.7883 | 0.7958 | 0.004571 | 0 to 1 h |
| med | low | high | d3_7 | 72-75 (near) | 60 | 0.9971 | 0.9950 | 0.9934 | 0.9941 | 0.9951 | 0.9959 | 0.002156 | 0 to 1 h |
| med | low | high | d3_7 | 85-89 (above) | 60 | 0.9980 | 0.9964 | 0.9954 | 0.9959 | 0.9966 | 0.9971 | 0.001524 | 0 to 1 h |
| med | low | high | d3_7 | 85-89 (above) | 72 | 0.9939 | 0.9905 | 0.9882 | 0.9894 | 0.9912 | 0.9924 | 0.003398 | 0 to 1 h |
| med | low | high | d3_7 | 85-89 (above) | 85 | 0.7595 | 0.7542 | 0.7505 | 0.7608 | 0.7721 | 0.7799 | 0.005331 | 0 to 1 h |
| med | low | high | gt7 | 60-63 (below) | 60 | 0.9926 | 0.9885 | 0.9874 | 0.9907 | 0.9929 | 0.9945 | 0.004084 | 0 to 1 h |
| med | low | high | gt7 | 60-63 (below) | 72 | 0.7753 | 0.7699 | 0.7729 | 0.7912 | 0.8041 | 0.8131 | 0.005486 | 0 to 1 h |
| med | low | high | gt7 | 72-75 (near) | 60 | 0.9971 | 0.9945 | 0.9937 | 0.9954 | 0.9966 | 0.9975 | 0.002588 | 0 to 1 h |
| med | low | high | gt7 | 85-89 (above) | 60 | 0.9980 | 0.9961 | 0.9955 | 0.9968 | 0.9976 | 0.9982 | 0.001828 | 0 to 1 h |
| med | low | high | gt7 | 85-89 (above) | 72 | 0.9939 | 0.9899 | 0.9886 | 0.9916 | 0.9938 | 0.9952 | 0.004078 | 0 to 1 h |
| med | low | high | gt7 | 85-89 (above) | 85 | 0.7595 | 0.7531 | 0.7559 | 0.7752 | 0.7886 | 0.7981 | 0.006397 | 0 to 1 h |
| med | med | low | le2 | 60-63 (below) | 60 | 0.7230 | 0.7305 | 0.7291 | 0.7281 | 0.7275 | 0.7270 | 0.001394 | 1 to 2 h |
| med | med | low | le2 | 60-63 (below) | 72 | 0.0809 | 0.0850 | 0.0837 | 0.0828 | 0.0822 | 0.0818 | 0.001259 | 1 to 2 h |
| med | med | low | le2 | 72-75 (near) | 60 | 0.8610 | 0.8651 | 0.8644 | 0.8639 | 0.8635 | 0.8632 | 0.000747 | 1 to 2 h |
| med | med | low | le2 | 72-75 (near) | 85 | 0.0066 | 0.0068 | 0.0067 | 0.0066 | 0.0066 | 0.0065 | 0.000122 | 1 to 2 h |
| med | med | low | le2 | 85-89 (above) | 60 | 0.9018 | 0.9047 | 0.9042 | 0.9038 | 0.9036 | 0.9034 | 0.000528 | 1 to 2 h |
| med | med | low | le2 | 85-89 (above) | 72 | 0.7502 | 0.7573 | 0.7560 | 0.7551 | 0.7544 | 0.7540 | 0.001292 | 1 to 2 h |
| med | med | low | le2 | 85-89 (above) | 85 | 0.0743 | 0.0782 | 0.0771 | 0.0763 | 0.0757 | 0.0753 | 0.001135 | 1 to 2 h |
| med | med | low | d3_7 | 60-63 (below) | 60 | 0.7230 | 0.7292 | 0.7269 | 0.7252 | 0.7248 | 0.7248 | 0.002323 | 1 to 2 h |
| med | med | low | d3_7 | 60-63 (below) | 72 | 0.0809 | 0.0838 | 0.0817 | 0.0802 | 0.0798 | 0.0798 | 0.002099 | 1 to 2 h |
| med | med | low | d3_7 | 72-75 (near) | 60 | 0.8610 | 0.8644 | 0.8632 | 0.8623 | 0.8621 | 0.8621 | 0.001245 | 1 to 2 h |
| med | med | low | d3_7 | 72-75 (near) | 85 | 0.0066 | 0.0067 | 0.0065 | 0.0064 | 0.0063 | 0.0063 | 0.000203 | 1 to 2 h |
| med | med | low | d3_7 | 85-89 (above) | 60 | 0.9018 | 0.9042 | 0.9033 | 0.9027 | 0.9026 | 0.9026 | 0.000880 | 1 to 2 h |
| med | med | low | d3_7 | 85-89 (above) | 72 | 0.7502 | 0.7560 | 0.7539 | 0.7524 | 0.7520 | 0.7520 | 0.002153 | 1 to 2 h |
| med | med | low | d3_7 | 85-89 (above) | 85 | 0.0743 | 0.0771 | 0.0752 | 0.0739 | 0.0736 | 0.0736 | 0.001892 | 1 to 2 h |
| med | med | low | gt7 | 60-63 (below) | 60 | 0.7230 | 0.7285 | 0.7257 | 0.7248 | 0.7248 | 0.7248 | 0.002788 | 1 to 2 h |
| med | med | low | gt7 | 60-63 (below) | 72 | 0.0809 | 0.0832 | 0.0806 | 0.0798 | 0.0798 | 0.0798 | 0.002518 | 1 to 2 h |
| med | med | low | gt7 | 72-75 (near) | 60 | 0.8610 | 0.8641 | 0.8626 | 0.8621 | 0.8621 | 0.8621 | 0.001494 | 1 to 2 h |
| med | med | low | gt7 | 72-75 (near) | 85 | 0.0066 | 0.0067 | 0.0064 | 0.0063 | 0.0063 | 0.0063 | 0.000244 | 1 to 2 h |
| med | med | low | gt7 | 85-89 (above) | 60 | 0.9018 | 0.9040 | 0.9029 | 0.9026 | 0.9026 | 0.9026 | 0.001056 | 1 to 2 h |
| med | med | low | gt7 | 85-89 (above) | 72 | 0.7502 | 0.7554 | 0.7528 | 0.7520 | 0.7520 | 0.7520 | 0.002583 | 1 to 2 h |
| med | med | low | gt7 | 85-89 (above) | 85 | 0.0743 | 0.0766 | 0.0743 | 0.0736 | 0.0736 | 0.0736 | 0.002271 | 1 to 2 h |
| med | med | high | le2 | 60-63 (below) | 60 | 0.9879 | 0.9871 | 0.9894 | 0.9911 | 0.9922 | 0.9930 | 0.000809 | 0 to 1 h |
| med | med | high | le2 | 72-75 (near) | 60 | 0.9941 | 0.9935 | 0.9948 | 0.9956 | 0.9962 | 0.9967 | 0.000590 | 0 to 1 h |
| med | med | high | le2 | 85-89 (above) | 60 | 0.9958 | 0.9954 | 0.9963 | 0.9969 | 0.9973 | 0.9976 | 0.000417 | 0 to 1 h |
| med | med | high | le2 | 85-89 (above) | 72 | 0.9892 | 0.9884 | 0.9905 | 0.9920 | 0.9931 | 0.9938 | 0.000865 | 0 to 1 h |
| med | high | low | le2 | 60-63 (below) | 60 | 0.7279 | 0.7259 | 0.7248 | 0.7248 | 0.7248 | 0.7248 | 0.001991 | 0 to 1 h |
| med | high | low | le2 | 60-63 (below) | 72 | 0.0826 | 0.0808 | 0.0798 | 0.0798 | 0.0798 | 0.0798 | 0.001799 | 0 to 1 h |
| med | high | low | le2 | 72-75 (near) | 60 | 0.8637 | 0.8627 | 0.8621 | 0.8621 | 0.8621 | 0.8621 | 0.001067 | 0 to 1 h |
| med | high | low | le2 | 72-75 (near) | 85 | 0.0066 | 0.0064 | 0.0063 | 0.0063 | 0.0063 | 0.0063 | 0.000174 | 0 to 1 h |
| med | high | low | le2 | 85-89 (above) | 60 | 0.9037 | 0.9030 | 0.9026 | 0.9026 | 0.9026 | 0.9026 | 0.000754 | 0 to 1 h |
| med | high | low | le2 | 85-89 (above) | 72 | 0.7548 | 0.7530 | 0.7520 | 0.7520 | 0.7520 | 0.7520 | 0.001845 | 0 to 1 h |
| med | high | low | le2 | 85-89 (above) | 85 | 0.0761 | 0.0744 | 0.0736 | 0.0736 | 0.0736 | 0.0736 | 0.001622 | 0 to 1 h |
| med | high | low | d3_7 | 60-63 (below) | 60 | 0.7279 | 0.7248 | 0.7248 | 0.7248 | 0.7248 | 0.7248 | 0.003068 | 0 to 1 h |
| med | high | low | d3_7 | 60-63 (below) | 72 | 0.0826 | 0.0798 | 0.0798 | 0.0798 | 0.0798 | 0.0798 | 0.002771 | 0 to 1 h |
| med | high | low | d3_7 | 72-75 (near) | 60 | 0.8637 | 0.8621 | 0.8621 | 0.8621 | 0.8621 | 0.8621 | 0.001644 | 0 to 1 h |
| med | high | low | d3_7 | 72-75 (near) | 85 | 0.0066 | 0.0063 | 0.0063 | 0.0063 | 0.0063 | 0.0063 | 0.000268 | 0 to 1 h |
| med | high | low | d3_7 | 85-89 (above) | 60 | 0.9037 | 0.9026 | 0.9026 | 0.9026 | 0.9026 | 0.9026 | 0.001162 | 0 to 1 h |
| med | high | low | d3_7 | 85-89 (above) | 72 | 0.7548 | 0.7520 | 0.7520 | 0.7520 | 0.7520 | 0.7520 | 0.002843 | 0 to 1 h |
| med | high | low | d3_7 | 85-89 (above) | 85 | 0.0761 | 0.0736 | 0.0736 | 0.0736 | 0.0736 | 0.0736 | 0.002499 | 0 to 1 h |
| med | high | low | gt7 | 60-63 (below) | 60 | 0.7279 | 0.7248 | 0.7248 | 0.7248 | 0.7248 | 0.7248 | 0.003068 | 0 to 1 h |
| med | high | low | gt7 | 60-63 (below) | 72 | 0.0826 | 0.0798 | 0.0798 | 0.0798 | 0.0798 | 0.0798 | 0.002771 | 0 to 1 h |
| med | high | low | gt7 | 72-75 (near) | 60 | 0.8637 | 0.8621 | 0.8621 | 0.8621 | 0.8621 | 0.8621 | 0.001644 | 0 to 1 h |
| med | high | low | gt7 | 72-75 (near) | 85 | 0.0066 | 0.0063 | 0.0063 | 0.0063 | 0.0063 | 0.0063 | 0.000268 | 0 to 1 h |
| med | high | low | gt7 | 85-89 (above) | 60 | 0.9037 | 0.9026 | 0.9026 | 0.9026 | 0.9026 | 0.9026 | 0.001162 | 0 to 1 h |
| med | high | low | gt7 | 85-89 (above) | 72 | 0.7548 | 0.7520 | 0.7520 | 0.7520 | 0.7520 | 0.7520 | 0.002843 | 0 to 1 h |
| med | high | low | gt7 | 85-89 (above) | 85 | 0.0761 | 0.0736 | 0.0736 | 0.0736 | 0.0736 | 0.0736 | 0.002499 | 0 to 1 h |
| hard | low | low | d3_7 | 60-63 (below) | 60 | 0.6990 | 0.7163 | 0.7284 | 0.7298 | 0.7287 | 0.7279 | 0.001138 | 3 to 4 h |
| hard | low | low | d3_7 | 60-63 (below) | 72 | 0.0673 | 0.0771 | 0.0839 | 0.0844 | 0.0833 | 0.0826 | 0.001028 | 3 to 4 h |
| hard | low | low | d3_7 | 72-75 (near) | 60 | 0.8477 | 0.8573 | 0.8640 | 0.8648 | 0.8642 | 0.8637 | 0.000610 | 3 to 4 h |
| hard | low | low | d3_7 | 72-75 (near) | 85 | 0.0059 | 0.0064 | 0.0068 | 0.0068 | 0.0067 | 0.0066 | 0.000100 | 3 to 4 h |
| hard | low | low | d3_7 | 85-89 (above) | 60 | 0.8924 | 0.8992 | 0.9039 | 0.9045 | 0.9040 | 0.9037 | 0.000431 | 3 to 4 h |
| hard | low | low | d3_7 | 85-89 (above) | 72 | 0.7277 | 0.7439 | 0.7553 | 0.7566 | 0.7556 | 0.7548 | 0.001055 | 3 to 4 h |
| hard | low | low | d3_7 | 85-89 (above) | 85 | 0.0614 | 0.0707 | 0.0772 | 0.0776 | 0.0767 | 0.0761 | 0.000927 | 3 to 4 h |
| hard | low | low | gt7 | 60-63 (below) | 60 | 0.6990 | 0.7197 | 0.7303 | 0.7284 | 0.7270 | 0.7261 | 0.001951 | 2 to 3 h |
| hard | low | low | gt7 | 60-63 (below) | 72 | 0.0673 | 0.0790 | 0.0848 | 0.0830 | 0.0818 | 0.0809 | 0.001763 | 2 to 3 h |
| hard | low | low | gt7 | 72-75 (near) | 60 | 0.8477 | 0.8592 | 0.8650 | 0.8640 | 0.8633 | 0.8627 | 0.001046 | 2 to 3 h |
| hard | low | low | gt7 | 72-75 (near) | 85 | 0.0059 | 0.0065 | 0.0068 | 0.0067 | 0.0065 | 0.0065 | 0.000171 | 2 to 3 h |
| hard | low | low | gt7 | 85-89 (above) | 60 | 0.8924 | 0.9005 | 0.9046 | 0.9039 | 0.9034 | 0.9030 | 0.000739 | 2 to 3 h |
| hard | low | low | gt7 | 85-89 (above) | 72 | 0.7277 | 0.7472 | 0.7571 | 0.7553 | 0.7540 | 0.7531 | 0.001808 | 2 to 3 h |
| hard | low | low | gt7 | 85-89 (above) | 85 | 0.0614 | 0.0726 | 0.0781 | 0.0765 | 0.0754 | 0.0746 | 0.001589 | 2 to 3 h |
| hard | low | med | le2 | 60-63 (below) | 72 | 0.3508 | 0.3483 | 0.3465 | 0.3453 | 0.3444 | 0.3438 | 0.002537 | 0 to 1 h |
| hard | low | med | le2 | 85-89 (above) | 85 | 0.3301 | 0.3269 | 0.3246 | 0.3231 | 0.3220 | 0.3212 | 0.003199 | 0 to 1 h |
| hard | low | med | d3_7 | 60-63 (below) | 72 | 0.3508 | 0.3466 | 0.3437 | 0.3524 | 0.3618 | 0.3684 | 0.004228 | 0 to 1 h |
| hard | low | med | d3_7 | 85-89 (above) | 85 | 0.3301 | 0.3247 | 0.3210 | 0.3295 | 0.3389 | 0.3454 | 0.005332 | 0 to 1 h |
| hard | low | med | gt7 | 60-63 (below) | 72 | 0.3508 | 0.3458 | 0.3483 | 0.3644 | 0.3757 | 0.3836 | 0.005074 | 0 to 1 h |
| hard | low | med | gt7 | 85-89 (above) | 85 | 0.3301 | 0.3237 | 0.3254 | 0.3415 | 0.3527 | 0.3605 | 0.006398 | 0 to 1 h |
| hard | low | high | le2 | 60-63 (below) | 60 | 0.9926 | 0.9906 | 0.9892 | 0.9882 | 0.9875 | 0.9870 | 0.002042 | 0 to 1 h |
| hard | low | high | le2 | 60-63 (below) | 72 | 0.7753 | 0.7726 | 0.7707 | 0.7693 | 0.7684 | 0.7677 | 0.002743 | 0 to 1 h |
| hard | low | high | le2 | 72-75 (near) | 60 | 0.9971 | 0.9958 | 0.9949 | 0.9943 | 0.9938 | 0.9935 | 0.001294 | 0 to 1 h |
| hard | low | high | le2 | 85-89 (above) | 60 | 0.9980 | 0.9970 | 0.9964 | 0.9960 | 0.9956 | 0.9954 | 0.000914 | 0 to 1 h |
| hard | low | high | le2 | 85-89 (above) | 72 | 0.9939 | 0.9919 | 0.9905 | 0.9895 | 0.9888 | 0.9883 | 0.002039 | 0 to 1 h |
| hard | low | high | le2 | 85-89 (above) | 85 | 0.7595 | 0.7563 | 0.7541 | 0.7525 | 0.7514 | 0.7507 | 0.003199 | 0 to 1 h |
| hard | low | high | d3_7 | 60-63 (below) | 60 | 0.9926 | 0.9892 | 0.9868 | 0.9882 | 0.9901 | 0.9915 | 0.003403 | 0 to 1 h |
| hard | low | high | d3_7 | 60-63 (below) | 72 | 0.7753 | 0.7708 | 0.7676 | 0.7775 | 0.7883 | 0.7958 | 0.004571 | 0 to 1 h |
| hard | low | high | d3_7 | 72-75 (near) | 60 | 0.9971 | 0.9950 | 0.9934 | 0.9941 | 0.9951 | 0.9959 | 0.002156 | 0 to 1 h |
| hard | low | high | d3_7 | 85-89 (above) | 60 | 0.9980 | 0.9964 | 0.9954 | 0.9959 | 0.9966 | 0.9971 | 0.001524 | 0 to 1 h |
| hard | low | high | d3_7 | 85-89 (above) | 72 | 0.9939 | 0.9905 | 0.9882 | 0.9894 | 0.9912 | 0.9924 | 0.003398 | 0 to 1 h |
| hard | low | high | d3_7 | 85-89 (above) | 85 | 0.7595 | 0.7542 | 0.7505 | 0.7608 | 0.7721 | 0.7799 | 0.005331 | 0 to 1 h |
| hard | low | high | gt7 | 60-63 (below) | 60 | 0.9926 | 0.9885 | 0.9874 | 0.9907 | 0.9929 | 0.9945 | 0.004084 | 0 to 1 h |
| hard | low | high | gt7 | 60-63 (below) | 72 | 0.7753 | 0.7699 | 0.7729 | 0.7912 | 0.8041 | 0.8131 | 0.005486 | 0 to 1 h |
| hard | low | high | gt7 | 72-75 (near) | 60 | 0.9971 | 0.9945 | 0.9937 | 0.9954 | 0.9966 | 0.9975 | 0.002588 | 0 to 1 h |
| hard | low | high | gt7 | 85-89 (above) | 60 | 0.9980 | 0.9961 | 0.9955 | 0.9968 | 0.9976 | 0.9982 | 0.001828 | 0 to 1 h |
| hard | low | high | gt7 | 85-89 (above) | 72 | 0.9939 | 0.9899 | 0.9886 | 0.9916 | 0.9938 | 0.9952 | 0.004078 | 0 to 1 h |
| hard | low | high | gt7 | 85-89 (above) | 85 | 0.7595 | 0.7531 | 0.7559 | 0.7752 | 0.7886 | 0.7981 | 0.006397 | 0 to 1 h |
| hard | med | low | le2 | 60-63 (below) | 60 | 0.7230 | 0.7305 | 0.7291 | 0.7281 | 0.7275 | 0.7270 | 0.001394 | 1 to 2 h |
| hard | med | low | le2 | 60-63 (below) | 72 | 0.0809 | 0.0850 | 0.0837 | 0.0828 | 0.0822 | 0.0818 | 0.001259 | 1 to 2 h |
| hard | med | low | le2 | 72-75 (near) | 60 | 0.8610 | 0.8651 | 0.8644 | 0.8639 | 0.8635 | 0.8632 | 0.000747 | 1 to 2 h |
| hard | med | low | le2 | 72-75 (near) | 85 | 0.0066 | 0.0068 | 0.0067 | 0.0066 | 0.0066 | 0.0065 | 0.000122 | 1 to 2 h |
| hard | med | low | le2 | 85-89 (above) | 60 | 0.9018 | 0.9047 | 0.9042 | 0.9038 | 0.9036 | 0.9034 | 0.000528 | 1 to 2 h |
| hard | med | low | le2 | 85-89 (above) | 72 | 0.7502 | 0.7573 | 0.7560 | 0.7551 | 0.7544 | 0.7540 | 0.001292 | 1 to 2 h |
| hard | med | low | le2 | 85-89 (above) | 85 | 0.0743 | 0.0782 | 0.0771 | 0.0763 | 0.0757 | 0.0753 | 0.001135 | 1 to 2 h |
| hard | med | low | d3_7 | 60-63 (below) | 60 | 0.7230 | 0.7292 | 0.7269 | 0.7252 | 0.7248 | 0.7248 | 0.002323 | 1 to 2 h |
| hard | med | low | d3_7 | 60-63 (below) | 72 | 0.0809 | 0.0838 | 0.0817 | 0.0802 | 0.0798 | 0.0798 | 0.002099 | 1 to 2 h |
| hard | med | low | d3_7 | 72-75 (near) | 60 | 0.8610 | 0.8644 | 0.8632 | 0.8623 | 0.8621 | 0.8621 | 0.001245 | 1 to 2 h |
| hard | med | low | d3_7 | 72-75 (near) | 85 | 0.0066 | 0.0067 | 0.0065 | 0.0064 | 0.0063 | 0.0063 | 0.000203 | 1 to 2 h |
| hard | med | low | d3_7 | 85-89 (above) | 60 | 0.9018 | 0.9042 | 0.9033 | 0.9027 | 0.9026 | 0.9026 | 0.000880 | 1 to 2 h |
| hard | med | low | d3_7 | 85-89 (above) | 72 | 0.7502 | 0.7560 | 0.7539 | 0.7524 | 0.7520 | 0.7520 | 0.002153 | 1 to 2 h |
| hard | med | low | d3_7 | 85-89 (above) | 85 | 0.0743 | 0.0771 | 0.0752 | 0.0739 | 0.0736 | 0.0736 | 0.001892 | 1 to 2 h |
| hard | med | low | gt7 | 60-63 (below) | 60 | 0.7230 | 0.7285 | 0.7257 | 0.7248 | 0.7248 | 0.7248 | 0.002788 | 1 to 2 h |
| hard | med | low | gt7 | 60-63 (below) | 72 | 0.0809 | 0.0832 | 0.0806 | 0.0798 | 0.0798 | 0.0798 | 0.002518 | 1 to 2 h |
| hard | med | low | gt7 | 72-75 (near) | 60 | 0.8610 | 0.8641 | 0.8626 | 0.8621 | 0.8621 | 0.8621 | 0.001494 | 1 to 2 h |
| hard | med | low | gt7 | 72-75 (near) | 85 | 0.0066 | 0.0067 | 0.0064 | 0.0063 | 0.0063 | 0.0063 | 0.000244 | 1 to 2 h |
| hard | med | low | gt7 | 85-89 (above) | 60 | 0.9018 | 0.9040 | 0.9029 | 0.9026 | 0.9026 | 0.9026 | 0.001056 | 1 to 2 h |
| hard | med | low | gt7 | 85-89 (above) | 72 | 0.7502 | 0.7554 | 0.7528 | 0.7520 | 0.7520 | 0.7520 | 0.002583 | 1 to 2 h |
| hard | med | low | gt7 | 85-89 (above) | 85 | 0.0743 | 0.0766 | 0.0743 | 0.0736 | 0.0736 | 0.0736 | 0.002271 | 1 to 2 h |
| hard | med | high | le2 | 60-63 (below) | 60 | 0.9879 | 0.9871 | 0.9894 | 0.9911 | 0.9922 | 0.9930 | 0.000809 | 0 to 1 h |
| hard | med | high | le2 | 72-75 (near) | 60 | 0.9941 | 0.9935 | 0.9948 | 0.9956 | 0.9962 | 0.9967 | 0.000590 | 0 to 1 h |
| hard | med | high | le2 | 85-89 (above) | 60 | 0.9958 | 0.9954 | 0.9963 | 0.9969 | 0.9973 | 0.9976 | 0.000417 | 0 to 1 h |
| hard | med | high | le2 | 85-89 (above) | 72 | 0.9892 | 0.9884 | 0.9905 | 0.9920 | 0.9931 | 0.9938 | 0.000865 | 0 to 1 h |
| hard | high | low | le2 | 60-63 (below) | 60 | 0.7279 | 0.7259 | 0.7248 | 0.7248 | 0.7248 | 0.7248 | 0.001991 | 0 to 1 h |
| hard | high | low | le2 | 60-63 (below) | 72 | 0.0826 | 0.0808 | 0.0798 | 0.0798 | 0.0798 | 0.0798 | 0.001799 | 0 to 1 h |
| hard | high | low | le2 | 72-75 (near) | 60 | 0.8637 | 0.8627 | 0.8621 | 0.8621 | 0.8621 | 0.8621 | 0.001067 | 0 to 1 h |
| hard | high | low | le2 | 72-75 (near) | 85 | 0.0066 | 0.0064 | 0.0063 | 0.0063 | 0.0063 | 0.0063 | 0.000174 | 0 to 1 h |
| hard | high | low | le2 | 85-89 (above) | 60 | 0.9037 | 0.9030 | 0.9026 | 0.9026 | 0.9026 | 0.9026 | 0.000754 | 0 to 1 h |
| hard | high | low | le2 | 85-89 (above) | 72 | 0.7548 | 0.7530 | 0.7520 | 0.7520 | 0.7520 | 0.7520 | 0.001845 | 0 to 1 h |
| hard | high | low | le2 | 85-89 (above) | 85 | 0.0761 | 0.0744 | 0.0736 | 0.0736 | 0.0736 | 0.0736 | 0.001622 | 0 to 1 h |
| hard | high | low | d3_7 | 60-63 (below) | 60 | 0.7279 | 0.7248 | 0.7248 | 0.7248 | 0.7248 | 0.7248 | 0.003068 | 0 to 1 h |
| hard | high | low | d3_7 | 60-63 (below) | 72 | 0.0826 | 0.0798 | 0.0798 | 0.0798 | 0.0798 | 0.0798 | 0.002771 | 0 to 1 h |
| hard | high | low | d3_7 | 72-75 (near) | 60 | 0.8637 | 0.8621 | 0.8621 | 0.8621 | 0.8621 | 0.8621 | 0.001644 | 0 to 1 h |
| hard | high | low | d3_7 | 72-75 (near) | 85 | 0.0066 | 0.0063 | 0.0063 | 0.0063 | 0.0063 | 0.0063 | 0.000268 | 0 to 1 h |
| hard | high | low | d3_7 | 85-89 (above) | 60 | 0.9037 | 0.9026 | 0.9026 | 0.9026 | 0.9026 | 0.9026 | 0.001162 | 0 to 1 h |
| hard | high | low | d3_7 | 85-89 (above) | 72 | 0.7548 | 0.7520 | 0.7520 | 0.7520 | 0.7520 | 0.7520 | 0.002843 | 0 to 1 h |
| hard | high | low | d3_7 | 85-89 (above) | 85 | 0.0761 | 0.0736 | 0.0736 | 0.0736 | 0.0736 | 0.0736 | 0.002499 | 0 to 1 h |
| hard | high | low | gt7 | 60-63 (below) | 60 | 0.7279 | 0.7248 | 0.7248 | 0.7248 | 0.7248 | 0.7248 | 0.003068 | 0 to 1 h |
| hard | high | low | gt7 | 60-63 (below) | 72 | 0.0826 | 0.0798 | 0.0798 | 0.0798 | 0.0798 | 0.0798 | 0.002771 | 0 to 1 h |
| hard | high | low | gt7 | 72-75 (near) | 60 | 0.8637 | 0.8621 | 0.8621 | 0.8621 | 0.8621 | 0.8621 | 0.001644 | 0 to 1 h |
| hard | high | low | gt7 | 72-75 (near) | 85 | 0.0066 | 0.0063 | 0.0063 | 0.0063 | 0.0063 | 0.0063 | 0.000268 | 0 to 1 h |
| hard | high | low | gt7 | 85-89 (above) | 60 | 0.9037 | 0.9026 | 0.9026 | 0.9026 | 0.9026 | 0.9026 | 0.001162 | 0 to 1 h |
| hard | high | low | gt7 | 85-89 (above) | 72 | 0.7548 | 0.7520 | 0.7520 | 0.7520 | 0.7520 | 0.7520 | 0.002843 | 0 to 1 h |
| hard | high | low | gt7 | 85-89 (above) | 85 | 0.0761 | 0.0736 | 0.0736 | 0.0736 | 0.0736 | 0.0736 | 0.002499 | 0 to 1 h |
