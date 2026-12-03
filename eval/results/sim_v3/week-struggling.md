# Week simulation: struggling (simulated data, seed 0)

Three exams in 4 to 9 days, mostly low mastery, little study so far, coursework near or below the target, two assignments due in the next two days.

Lambda: balanced (1.0). Each night plans tomorrow from events dated before it; on a day with new morning evidence the day is re-planned on demand and that plan is followed. The `.ics` holds the week's final blocks.

| Day | Date | Days left | Study so far | Load now / base tomorrow | H (source) | Hours per course | Total | P(final>=t) at chosen hours | E[stress next] | Re-plan | Evidence revealed | Why the hours changed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2026-12-07 Mon | MATH 100 7 (d3_7), CHEM 121 9 (gt7), ECON 101 12 (gt7) | MATH 100 low, CHEM 121 low, ECON 101 unobserved | high / med, tap high | 6 (manual hours) | MATH 100 2, CHEM 121 2, ECON 101 2 | 6 | MATH 100 0.391, CHEM 121 0.743, ECON 101 0.689 | 0.713 | night + on demand, hours unchanged | stress tap: high; ECON 101 module 4 graded: med; timer: CHEM 121 2 h | - |
| 2 | 2026-12-08 Tue | MATH 100 6 (d3_7), CHEM 121 8 (gt7), ECON 101 11 (gt7) | MATH 100 low, CHEM 121 low, ECON 101 unobserved | high / med, tap low | 6 (manual hours) | MATH 100 2, CHEM 121 2, ECON 101 2 | 6 | MATH 100 0.391, CHEM 121 0.743, ECON 101 0.689 | 0.405 | night + on demand, hours unchanged | stress tap: low; new deadline due day 3; timer: MATH 100 2 h; timer: CHEM 121 2 h | - |
| 3 | 2026-12-09 Wed | MATH 100 5 (d3_7), CHEM 121 7 (d3_7), ECON 101 10 (gt7) | MATH 100 low, CHEM 121 med, ECON 101 unobserved | med / low | 6 (manual hours) | MATH 100 2, CHEM 121 2, ECON 101 2 | 6 | MATH 100 0.391, CHEM 121 0.803, ECON 101 0.743 | 0.530 | night + on demand, hours unchanged | ECON 101 module 5 graded: high; timer: MATH 100 2 h; timer: CHEM 121 2 h | - |
| 4 | 2026-12-10 Thu | MATH 100 4 (d3_7), CHEM 121 6 (d3_7), ECON 101 9 (gt7) | MATH 100 med, CHEM 121 med, ECON 101 unobserved | low / low, tap med | 6 (manual hours) | MATH 100 2, CHEM 121 2, ECON 101 2 | 6 | MATH 100 0.493, CHEM 121 0.832, ECON 101 0.743 | 0.529 | night + on demand, hours unchanged | MATH 100 module 5 graded: med; CHEM 121 module 4 graded: med; stress tap: med; timer: ECON 101 2 h | - |
| 5 | 2026-12-11 Fri | MATH 100 3 (d3_7), CHEM 121 5 (d3_7), ECON 101 8 (gt7) | MATH 100 low, CHEM 121 med, ECON 101 low | low / med | 6 (manual hours) | MATH 100 2, CHEM 121 1, ECON 101 3 | 6 | MATH 100 0.406, CHEM 121 0.814, ECON 101 0.730 | 0.516 | night + on demand, hours unchanged | ECON 101 module 6 graded: high; timer: MATH 100 2 h; timer: CHEM 121 1 h; timer: ECON 101 3 h | CHEM 121 2 to 1, ECON 101 2 to 3; evidence that differs from the day before: MATH 100 study_so_far med to low; ECON 101 study_so_far unobserved to low; ECON 101 mastery_6 unobserved to high; base_load_tomorrow low to med |
| 6 | 2026-12-12 Sat | MATH 100 2 (le2), CHEM 121 4 (d3_7), ECON 101 7 (d3_7) | MATH 100 med, CHEM 121 med, ECON 101 low | med / med | 6 (manual hours) | MATH 100 1, CHEM 121 2, ECON 101 3 | 6 | MATH 100 0.457, CHEM 121 0.832, ECON 101 0.716 | 0.538 | night only | timer: MATH 100 1 h; timer: CHEM 121 2 h; timer: ECON 101 3 h | MATH 100 2 to 1, CHEM 121 1 to 2; evidence that differs from the day before: MATH 100 study_so_far low to med; load_now low to med |
| 7 | 2026-12-13 Sun | MATH 100 1 (le2), CHEM 121 3 (d3_7), ECON 101 6 (d3_7) | MATH 100 med, CHEM 121 med, ECON 101 med | med / high | 6 (manual hours) | MATH 100 1, CHEM 121 2, ECON 101 3 | 6 | MATH 100 0.563, CHEM 121 0.832, ECON 101 0.759 | 0.538 | night + on demand, hours unchanged | MATH 100 module 4 graded: high; CHEM 121 module 3 graded: low; timer: MATH 100 1 h; timer: CHEM 121 2 h; timer: ECON 101 3 h | - |

## Calendar requests

**Day 1 (2026-12-07)**
- night plan: MATH 100 2, CHEM 121 2, ECON 101 2; requests: POST 3
  - POST sim-struggling-001 MATH 100: 2 h study 08:00-10:00
  - POST sim-struggling-002 CHEM 121: 2 h study 10:00-12:00
  - POST sim-struggling-003 ECON 101: 2 h study 12:00-14:00
- on-demand plan: MATH 100 2, CHEM 121 2, ECON 101 2; requests: no requests

**Day 2 (2026-12-08)**
- night plan: MATH 100 2, CHEM 121 2, ECON 101 2; requests: POST 3
  - POST sim-struggling-004 MATH 100: 2 h study 08:00-10:00
  - POST sim-struggling-005 CHEM 121: 2 h study 10:00-12:00
  - POST sim-struggling-006 ECON 101: 2 h study 12:00-14:00
- on-demand plan: MATH 100 2, CHEM 121 2, ECON 101 2; requests: no requests

**Day 3 (2026-12-09)**
- night plan: MATH 100 2, CHEM 121 2, ECON 101 2; requests: POST 3
  - POST sim-struggling-007 MATH 100: 2 h study 08:00-10:00
  - POST sim-struggling-008 CHEM 121: 2 h study 10:00-12:00
  - POST sim-struggling-009 ECON 101: 2 h study 12:00-14:00
- on-demand plan: MATH 100 2, CHEM 121 2, ECON 101 2; requests: no requests

**Day 4 (2026-12-10)**
- night plan: MATH 100 2, CHEM 121 2, ECON 101 2; requests: POST 3
  - POST sim-struggling-010 MATH 100: 2 h study 08:00-10:00
  - POST sim-struggling-011 CHEM 121: 2 h study 10:00-12:00
  - POST sim-struggling-012 ECON 101: 2 h study 12:00-14:00
- on-demand plan: MATH 100 2, CHEM 121 2, ECON 101 2; requests: no requests

**Day 5 (2026-12-11)**
- night plan: MATH 100 2, CHEM 121 1, ECON 101 3; requests: POST 3
  - POST sim-struggling-013 MATH 100: 2 h study 08:00-10:00
  - POST sim-struggling-014 CHEM 121: 1 h review 10:00-11:00
  - POST sim-struggling-015 ECON 101: 3 h study 11:00-14:00
- on-demand plan: MATH 100 2, CHEM 121 1, ECON 101 3; requests: no requests

**Day 6 (2026-12-12)**
- night plan: MATH 100 1, CHEM 121 2, ECON 101 3; requests: POST 3
  - POST sim-struggling-016 MATH 100: 1 h review 08:00-09:00
  - POST sim-struggling-017 CHEM 121: 2 h study 09:00-11:00
  - POST sim-struggling-018 ECON 101: 3 h study 11:00-14:00

**Day 7 (2026-12-13)**
- night plan: MATH 100 1, CHEM 121 2, ECON 101 3; requests: POST 3
  - POST sim-struggling-019 MATH 100: 1 h review 08:00-09:00
  - POST sim-struggling-020 CHEM 121: 2 h study 09:00-11:00
  - POST sim-struggling-021 ECON 101: 3 h study 11:00-14:00
- on-demand plan: MATH 100 1, CHEM 121 2, ECON 101 3; requests: no requests

## EU tables of the plan followed each day

Day 1 (2026-12-07), lambda 1.0
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 100      0       0.3281          0.7000  -0.3719
MATH 100      1       0.3654          0.7027  -0.3373
MATH 100      2       0.3914          0.7054  -0.3139  <- chosen
MATH 100      3       0.4077          0.7080  -0.3003
MATH 100      4       0.4185          0.7107  -0.2922
MATH 100      5       0.4261          0.7134  -0.2873
CHEM 121      0       0.6645          0.7000  -0.0355
CHEM 121      1       0.7123          0.7027   0.0096
CHEM 121      2       0.7434          0.7054   0.0380  <- chosen
CHEM 121      3       0.7596          0.7080   0.0515
CHEM 121      4       0.7710          0.7107   0.0602
CHEM 121      5       0.7789          0.7134   0.0655
ECON 101      0       0.6174          0.7000  -0.0826
ECON 101      1       0.6637          0.7027  -0.0390
ECON 101      2       0.6888          0.7054  -0.0166  <- chosen
ECON 101      3       0.6998          0.7080  -0.0082
ECON 101      4       0.7047          0.7107  -0.0060
ECON 101      5       0.7082          0.7134  -0.0053
plan: 6 h in total, E[stress next] 0.7134, EU 1.1102
```

Day 2 (2026-12-08), lambda 1.0
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 100      0       0.3281          0.3561  -0.0280
MATH 100      1       0.3654          0.3658  -0.0004
MATH 100      2       0.3914          0.3755   0.0159  <- chosen
MATH 100      3       0.4077          0.3853   0.0224
MATH 100      4       0.4185          0.3950   0.0235
MATH 100      5       0.4261          0.4048   0.0213
CHEM 121      0       0.6645          0.3561   0.3085
CHEM 121      1       0.7123          0.3658   0.3465
CHEM 121      2       0.7434          0.3755   0.3678  <- chosen
CHEM 121      3       0.7596          0.3853   0.3743
CHEM 121      4       0.7710          0.3950   0.3759
CHEM 121      5       0.7789          0.4048   0.3742
ECON 101      0       0.6174          0.3561   0.2613
ECON 101      1       0.6637          0.3658   0.2979
ECON 101      2       0.6888          0.3755   0.3133  <- chosen
ECON 101      3       0.6998          0.3853   0.3146
ECON 101      4       0.7047          0.3950   0.3097
ECON 101      5       0.7082          0.4048   0.3034
plan: 6 h in total, E[stress next] 0.4048, EU 1.4188
```

Day 3 (2026-12-09), lambda 1.0
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 100      0       0.3281          0.4788  -0.1507
MATH 100      1       0.3654          0.4889  -0.1236
MATH 100      2       0.3914          0.4991  -0.1076  <- chosen
MATH 100      3       0.4077          0.5092  -0.1015
MATH 100      4       0.4185          0.5194  -0.1009
MATH 100      5       0.4261          0.5295  -0.1035
CHEM 121      0       0.7526          0.4788   0.2738
CHEM 121      1       0.7845          0.4889   0.2955
CHEM 121      2       0.8031          0.4991   0.3041  <- chosen
CHEM 121      3       0.8162          0.5092   0.3070
CHEM 121      4       0.8194          0.5194   0.3001
CHEM 121      5       0.8194          0.5295   0.2899
ECON 101      0       0.6779          0.4788   0.1992
ECON 101      1       0.7217          0.4889   0.2327
ECON 101      2       0.7431          0.4991   0.2440  <- chosen
ECON 101      3       0.7521          0.5092   0.2428
ECON 101      4       0.7554          0.5194   0.2360
ECON 101      5       0.7578          0.5295   0.2282
plan: 6 h in total, E[stress next] 0.5295, EU 1.4081
```

Day 4 (2026-12-10), lambda 1.0
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 100      0       0.4346          0.4639  -0.0293
MATH 100      1       0.4701          0.4768  -0.0067
MATH 100      2       0.4926          0.4898   0.0028  <- chosen
MATH 100      3       0.5082          0.5028   0.0055
MATH 100      4       0.5121          0.5157  -0.0036
MATH 100      5       0.5121          0.5287  -0.0166
CHEM 121      0       0.7834          0.4639   0.3195
CHEM 121      1       0.8139          0.4768   0.3371
CHEM 121      2       0.8320          0.4898   0.3421  <- chosen
CHEM 121      3       0.8446          0.5028   0.3418
CHEM 121      4       0.8477          0.5157   0.3320
CHEM 121      5       0.8477          0.5287   0.3190
ECON 101      0       0.6779          0.4639   0.2140
ECON 101      1       0.7217          0.4768   0.2448
ECON 101      2       0.7431          0.4898   0.2533  <- chosen
ECON 101      3       0.7521          0.5028   0.2493
ECON 101      4       0.7554          0.5157   0.2397
ECON 101      5       0.7578          0.5287   0.2291
plan: 6 h in total, E[stress next] 0.5287, EU 1.5389
```

Day 5 (2026-12-11), lambda 1.0
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 100      0       0.3424          0.5068  -0.1644
MATH 100      1       0.3801          0.5087  -0.1286
MATH 100      2       0.4064          0.5106  -0.1042  <- chosen
MATH 100      3       0.4228          0.5125  -0.0898
MATH 100      4       0.4335          0.5144  -0.0809
MATH 100      5       0.4410          0.5163  -0.0753
CHEM 121      0       0.7834          0.5068   0.2766
CHEM 121      1       0.8139          0.5087   0.3052  <- chosen
CHEM 121      2       0.8320          0.5106   0.3213
CHEM 121      3       0.8446          0.5125   0.3321
CHEM 121      4       0.8477          0.5144   0.3333
CHEM 121      5       0.8477          0.5163   0.3314
ECON 101      0       0.6231          0.5068   0.1163
ECON 101      1       0.6757          0.5087   0.1670
ECON 101      2       0.7105          0.5106   0.1999
ECON 101      3       0.7300          0.5125   0.2175  <- chosen
ECON 101      4       0.7437          0.5144   0.2292
ECON 101      5       0.7532          0.5163   0.2369
plan: 6 h in total, E[stress next] 0.5163, EU 1.4340
```

Day 6 (2026-12-12), lambda 1.0
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 100      0       0.4346          0.5295  -0.0950
MATH 100      1       0.4573          0.5322  -0.0749  <- chosen
MATH 100      2       0.4708          0.5349  -0.0641
MATH 100      3       0.4802          0.5375  -0.0573
MATH 100      4       0.4868          0.5384  -0.0516
MATH 100      5       0.4914          0.5384  -0.0470
CHEM 121      0       0.7834          0.5295   0.2538
CHEM 121      1       0.8139          0.5322   0.2817
CHEM 121      2       0.8320          0.5349   0.2971  <- chosen
CHEM 121      3       0.8446          0.5375   0.3071
CHEM 121      4       0.8477          0.5384   0.3093
CHEM 121      5       0.8477          0.5384   0.3093
ECON 101      0       0.6231          0.5295   0.0936
ECON 101      1       0.6670          0.5322   0.1348
ECON 101      2       0.6977          0.5349   0.1628
ECON 101      3       0.7155          0.5375   0.1780  <- chosen
ECON 101      4       0.7269          0.5384   0.1885
ECON 101      5       0.7348          0.5384   0.1964
plan: 6 h in total, E[stress next] 0.5384, EU 1.4664
```

Day 7 (2026-12-13), lambda 1.0
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 100      0       0.5378          0.5384  -0.0006
MATH 100      1       0.5628          0.5384   0.0244  <- chosen
MATH 100      2       0.5767          0.5384   0.0383
MATH 100      3       0.5863          0.5384   0.0479
MATH 100      4       0.5931          0.5384   0.0547
MATH 100      5       0.5978          0.5384   0.0594
CHEM 121      0       0.7829          0.5384   0.2445
CHEM 121      1       0.8135          0.5384   0.2751
CHEM 121      2       0.8316          0.5384   0.2932  <- chosen
CHEM 121      3       0.8443          0.5384   0.3059
CHEM 121      4       0.8474          0.5384   0.3090
CHEM 121      5       0.8474          0.5384   0.3090
ECON 101      0       0.6801          0.5384   0.1417
ECON 101      1       0.7188          0.5384   0.1804
ECON 101      2       0.7425          0.5384   0.2041
ECON 101      3       0.7591          0.5384   0.2207  <- chosen
ECON 101      4       0.7632          0.5384   0.2248
ECON 101      5       0.7632          0.5384   0.2248
plan: 6 h in total, E[stress next] 0.5384, EU 1.6152
```

