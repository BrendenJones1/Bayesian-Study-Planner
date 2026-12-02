# Week simulation: advanced (simulated data, seed 0)

Two exams in 3 and 8 days, high mastery, high study so far, coursework well above the target, nothing else due.

Lambda: balanced (5.0). Each night plans tomorrow from events dated before it; on a day with new morning evidence the day is re-planned on demand and that plan is followed. The `.ics` holds the week's final blocks.

| Day | Date | Days left | Study so far | Load now / base tomorrow | H (source) | Hours per course | Total | P(final>=t) at chosen hours | E[stress next] | Re-plan | Evidence revealed | Why the hours changed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2026-12-07 Mon | MATH 101 7 (d3_7), ECON 101 12 (gt7) | MATH 101 high, ECON 101 high | low / med | 6 (manual hours) | MATH 101 1, ECON 101 1 | 2 | MATH 101 0.701, ECON 101 0.921 | 0.511 | night + on demand, hours changed | new deadline due day 4; timer: MATH 101 1 h | - |
| 2 | 2026-12-08 Tue | MATH 101 6 (d3_7), ECON 101 11 (gt7) | MATH 101 high, ECON 101 high | med / med | 6 (manual hours) | MATH 101 1, ECON 101 1 | 2 | MATH 101 0.701, ECON 101 0.921 | 0.533 | night only | timer: MATH 101 1 h | - |
| 3 | 2026-12-09 Wed | MATH 101 5 (d3_7), ECON 101 10 (gt7) | MATH 101 high, ECON 101 med | high / high, tap low | 6 (manual hours) | MATH 101 1, ECON 101 3 | 4 | MATH 101 0.701, ECON 101 0.902 | 0.405 | night + on demand, hours changed | stress tap: low; new deadline due day 4; timer: MATH 101 1 h; timer: ECON 101 3 h | ECON 101 1 to 3; evidence that differs from the day before: ECON 101 study_so_far high to med; load_now med to high; base_load_tomorrow med to high; stress_now none to low |
| 4 | 2026-12-10 Thu | MATH 101 4 (d3_7), ECON 101 9 (gt7) | MATH 101 high, ECON 101 high | high / low | 6 (manual hours) | MATH 101 0, ECON 101 0 | 0 | MATH 101 0.760, ECON 101 0.909 | 0.480 | night + on demand, hours unchanged | MATH 101 module 6 graded: high | MATH 101 1 to 0, ECON 101 3 to 0; evidence that differs from the day before: MATH 101 mastery_6 unobserved to high; ECON 101 study_so_far med to high; base_load_tomorrow high to low |
| 5 | 2026-12-11 Fri | MATH 101 3 (d3_7), ECON 101 8 (gt7) | MATH 101 high, ECON 101 med | low / med | 6 (manual hours) | MATH 101 1, ECON 101 2 | 3 | MATH 101 0.791, ECON 101 0.898 | 0.513 | night only | timer: MATH 101 1 h | MATH 101 0 to 1, ECON 101 0 to 2; evidence that differs from the day before: ECON 101 study_so_far high to med; load_now high to low; base_load_tomorrow low to med |
| 6 | 2026-12-12 Sat | MATH 101 2 (le2), ECON 101 7 (d3_7) | MATH 101 high, ECON 101 med | med / med | 6 (manual hours) | MATH 101 2, ECON 101 4 | 6 | MATH 101 0.791, ECON 101 0.902 | 0.538 | night only | timer: MATH 101 2 h; timer: ECON 101 4 h | MATH 101 1 to 2, ECON 101 2 to 4; evidence that differs from the day before: load_now low to med |
| 7 | 2026-12-13 Sun | MATH 101 1 (le2), ECON 101 6 (d3_7) | MATH 101 high, ECON 101 med | med / med | 6 (manual hours) | MATH 101 2, ECON 101 4 | 6 | MATH 101 0.791, ECON 101 0.964 | 0.538 | night + on demand, hours unchanged | MATH 101 module 5 graded: high; ECON 101 module 4 graded: high; timer: ECON 101 4 h | - |

## Calendar requests

**Day 1 (2026-12-07)**
- night plan: MATH 101 0, ECON 101 0; requests: no requests
- on-demand plan: MATH 101 1, ECON 101 1; requests: POST 2
  - POST sim-advanced-001 MATH 101: 1 h review 08:00-09:00
  - POST sim-advanced-002 ECON 101: 1 h review 09:00-10:00

**Day 2 (2026-12-08)**
- night plan: MATH 101 1, ECON 101 1; requests: POST 2
  - POST sim-advanced-003 MATH 101: 1 h review 08:00-09:00
  - POST sim-advanced-004 ECON 101: 1 h review 09:00-10:00

**Day 3 (2026-12-09)**
- night plan: MATH 101 1, ECON 101 2; requests: POST 2
  - POST sim-advanced-005 MATH 101: 1 h review 08:00-09:00
  - POST sim-advanced-006 ECON 101: 2 h study 09:00-11:00
- on-demand plan: MATH 101 1, ECON 101 3; requests: PATCH 1
  - PATCH sim-advanced-006 ECON 101: 3 h study 09:00-12:00

**Day 4 (2026-12-10)**
- night plan: MATH 101 0, ECON 101 0; requests: no requests
- on-demand plan: MATH 101 0, ECON 101 0; requests: no requests

**Day 5 (2026-12-11)**
- night plan: MATH 101 1, ECON 101 2; requests: POST 2
  - POST sim-advanced-007 MATH 101: 1 h review 08:00-09:00
  - POST sim-advanced-008 ECON 101: 2 h study 09:00-11:00

**Day 6 (2026-12-12)**
- night plan: MATH 101 2, ECON 101 4; requests: POST 2
  - POST sim-advanced-009 MATH 101: 2 h study 08:00-10:00
  - POST sim-advanced-010 ECON 101: 4 h study 10:00-14:00

**Day 7 (2026-12-13)**
- night plan: MATH 101 2, ECON 101 4; requests: POST 2
  - POST sim-advanced-011 MATH 101: 2 h study 08:00-10:00
  - POST sim-advanced-012 ECON 101: 4 h study 10:00-14:00
- on-demand plan: MATH 101 2, ECON 101 4; requests: no requests

## EU tables of the plan followed each day

Day 1 (2026-12-07), lambda 5.0
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 101      0       0.6714          0.5068  -1.8626
MATH 101      1       0.7009          0.5087  -1.8425  <- chosen
MATH 101      2       0.7009          0.5106  -1.8521
MATH 101      3       0.7009          0.5125  -1.8616
MATH 101      4       0.7009          0.5144  -1.8712
MATH 101      5       0.7009          0.5163  -1.8807
ECON 101      0       0.9089          0.5068  -1.6250
ECON 101      1       0.9214          0.5087  -1.6221  <- chosen
ECON 101      2       0.9214          0.5106  -1.6317
ECON 101      3       0.9214          0.5125  -1.6412
ECON 101      4       0.9214          0.5144  -1.6507
ECON 101      5       0.9214          0.5163  -1.6603
plan: 2 h in total, E[stress next] 0.5106, EU -0.9307
```

Day 2 (2026-12-08), lambda 5.0
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 101      0       0.6714          0.5295  -1.9763
MATH 101      1       0.7009          0.5313  -1.9556  <- chosen
MATH 101      2       0.7009          0.5331  -1.9645
MATH 101      3       0.7009          0.5349  -1.9734
MATH 101      4       0.7009          0.5366  -1.9822
MATH 101      5       0.7009          0.5384  -1.9911
ECON 101      0       0.9089          0.5295  -1.7388
ECON 101      1       0.9214          0.5313  -1.7352  <- chosen
ECON 101      2       0.9214          0.5331  -1.7441
ECON 101      3       0.9214          0.5349  -1.7529
ECON 101      4       0.9214          0.5366  -1.7618
ECON 101      5       0.9214          0.5384  -1.7706
plan: 2 h in total, E[stress next] 0.5331, EU -1.0431
```

Day 3 (2026-12-09), lambda 5.0
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 101      0       0.6714          0.4048  -1.3524
MATH 101      1       0.7009          0.4048  -1.3229  <- chosen
MATH 101      2       0.7009          0.4048  -1.3229
MATH 101      3       0.7009          0.4048  -1.3229
MATH 101      4       0.7009          0.4048  -1.3229
MATH 101      5       0.7009          0.4048  -1.3229
ECON 101      0       0.8741          0.4048  -1.1497
ECON 101      1       0.8862          0.4048  -1.1376
ECON 101      2       0.8983          0.4048  -1.1255
ECON 101      3       0.9022          0.4048  -1.1216  <- chosen
ECON 101      4       0.9022          0.4048  -1.1216
ECON 101      5       0.9022          0.4048  -1.1216
plan: 4 h in total, E[stress next] 0.4048, EU -0.4207
```

Day 4 (2026-12-10), lambda 5.0
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 101      0       0.7596          0.4799  -1.6397  <- chosen
MATH 101      1       0.7907          0.4898  -1.6581
MATH 101      2       0.7907          0.4996  -1.7076
MATH 101      3       0.7907          0.5095  -1.7571
MATH 101      4       0.7907          0.5194  -1.8066
MATH 101      5       0.7907          0.5293  -1.8560
ECON 101      0       0.9089          0.4799  -1.4904  <- chosen
ECON 101      1       0.9214          0.4898  -1.5274
ECON 101      2       0.9214          0.4996  -1.5769
ECON 101      3       0.9214          0.5095  -1.6263
ECON 101      4       0.9214          0.5194  -1.6758
ECON 101      5       0.9214          0.5293  -1.7253
plan: 0 h in total, E[stress next] 0.4799, EU -0.7308
```

Day 5 (2026-12-11), lambda 5.0
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 101      0       0.7596          0.5068  -1.7743
MATH 101      1       0.7907          0.5087  -1.7528  <- chosen
MATH 101      2       0.7907          0.5106  -1.7624
MATH 101      3       0.7907          0.5125  -1.7719
MATH 101      4       0.7907          0.5144  -1.7815
MATH 101      5       0.7907          0.5163  -1.7910
ECON 101      0       0.8741          0.5068  -1.6598
ECON 101      1       0.8862          0.5087  -1.6573
ECON 101      2       0.8983          0.5106  -1.6548  <- chosen
ECON 101      3       0.9022          0.5125  -1.6604
ECON 101      4       0.9022          0.5144  -1.6699
ECON 101      5       0.9022          0.5163  -1.6795
plan: 3 h in total, E[stress next] 0.5125, EU -0.8736
```

Day 6 (2026-12-12), lambda 5.0
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 101      0       0.7596          0.5295  -1.8881
MATH 101      1       0.7798          0.5322  -1.8813
MATH 101      2       0.7907          0.5349  -1.8837  <- chosen
MATH 101      3       0.7907          0.5375  -1.8969
MATH 101      4       0.7907          0.5384  -1.9014
MATH 101      5       0.7907          0.5384  -1.9014
ECON 101      0       0.8741          0.5295  -1.7736
ECON 101      1       0.8833          0.5322  -1.7777
ECON 101      2       0.8934          0.5349  -1.7809
ECON 101      3       0.9004          0.5375  -1.7872
ECON 101      4       0.9022          0.5384  -1.7898  <- chosen
ECON 101      5       0.9022          0.5384  -1.7898
plan: 6 h in total, E[stress next] 0.5384, EU -0.9992
```

Day 7 (2026-12-13), lambda 5.0
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 101      0       0.7596          0.5295  -1.8881
MATH 101      1       0.7798          0.5322  -1.8813
MATH 101      2       0.7907          0.5349  -1.8837  <- chosen
MATH 101      3       0.7907          0.5375  -1.8969
MATH 101      4       0.7907          0.5384  -1.9014
MATH 101      5       0.7907          0.5384  -1.9014
ECON 101      0       0.9419          0.5295  -1.7058
ECON 101      1       0.9492          0.5322  -1.7119
ECON 101      2       0.9572          0.5349  -1.7171
ECON 101      3       0.9628          0.5375  -1.7248
ECON 101      4       0.9642          0.5384  -1.7278  <- chosen
ECON 101      5       0.9642          0.5384  -1.7278
plan: 6 h in total, E[stress next] 0.5384, EU -0.9372
```

