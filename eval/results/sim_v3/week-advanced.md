# Week simulation: advanced (simulated data, seed 0)

Two exams in 3 and 8 days, high mastery, high study so far, coursework well above the target, nothing else due.

Lambda: balanced (5.0). Each night plans tomorrow from events dated before it; on a day with new morning evidence the day is re-planned on demand and that plan is followed. The `.ics` holds the week's final blocks.

| Day | Date | Days left | Study so far | Load now / base tomorrow | H (source) | Hours per course | Total | P(final>=t) at chosen hours | E[stress next] | Re-plan | Evidence revealed | Why the hours changed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2026-12-07 Mon | MATH 101 7 (d3_7), ECON 101 12 (gt7) | MATH 101 high, ECON 101 high | low / med | 6 (manual hours) | MATH 101 1, ECON 101 1 | 2 | MATH 101 0.607, ECON 101 0.887 | 0.511 | night + on demand, hours changed | new deadline due day 4; timer: MATH 101 1 h | - |
| 2 | 2026-12-08 Tue | MATH 101 6 (d3_7), ECON 101 11 (gt7) | MATH 101 high, ECON 101 high | med / med | 6 (manual hours) | MATH 101 1, ECON 101 1 | 2 | MATH 101 0.607, ECON 101 0.887 | 0.533 | night only | timer: MATH 101 1 h | - |
| 3 | 2026-12-09 Wed | MATH 101 5 (d3_7), ECON 101 10 (gt7) | MATH 101 high, ECON 101 med | high / high, tap low | 6 (manual hours) | MATH 101 1, ECON 101 3 | 4 | MATH 101 0.607, ECON 101 0.872 | 0.405 | night + on demand, hours changed | stress tap: low; new deadline due day 4; timer: MATH 101 1 h; timer: ECON 101 3 h | ECON 101 1 to 3; evidence that differs from the day before: ECON 101 study_so_far high to med; load_now med to high; base_load_tomorrow med to high; stress_now none to low |
| 4 | 2026-12-10 Thu | MATH 101 4 (d3_7), ECON 101 9 (gt7) | MATH 101 high, ECON 101 high | high / low | 6 (manual hours) | MATH 101 0, ECON 101 0 | 0 | MATH 101 0.643, ECON 101 0.870 | 0.480 | night + on demand, hours unchanged | MATH 101 module 6 graded: high | MATH 101 1 to 0, ECON 101 3 to 0; evidence that differs from the day before: MATH 101 mastery_6 unobserved to high; ECON 101 study_so_far med to high; base_load_tomorrow high to low |
| 5 | 2026-12-11 Fri | MATH 101 3 (d3_7), ECON 101 8 (gt7) | MATH 101 high, ECON 101 med | low / med | 6 (manual hours) | MATH 101 1, ECON 101 2 | 3 | MATH 101 0.675, ECON 101 0.867 | 0.513 | night only | timer: MATH 101 1 h | MATH 101 0 to 1, ECON 101 0 to 2; evidence that differs from the day before: ECON 101 study_so_far high to med; load_now high to low; base_load_tomorrow low to med |
| 6 | 2026-12-12 Sat | MATH 101 2 (le2), ECON 101 7 (d3_7) | MATH 101 high, ECON 101 med | med / med | 6 (manual hours) | MATH 101 2, ECON 101 4 | 6 | MATH 101 0.675, ECON 101 0.872 | 0.538 | night only | timer: MATH 101 2 h; timer: ECON 101 4 h | MATH 101 1 to 2, ECON 101 2 to 4; evidence that differs from the day before: load_now low to med |
| 7 | 2026-12-13 Sun | MATH 101 1 (le2), ECON 101 6 (d3_7) | MATH 101 high, ECON 101 med | med / med | 6 (manual hours) | MATH 101 2, ECON 101 4 | 6 | MATH 101 0.675, ECON 101 0.926 | 0.538 | night + on demand, hours unchanged | MATH 101 module 5 graded: high; ECON 101 module 4 graded: high; timer: ECON 101 4 h | - |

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
MATH 101      0       0.5767          0.5068  -1.9572
MATH 101      1       0.6067          0.5087  -1.9368  <- chosen
MATH 101      2       0.6067          0.5106  -1.9464
MATH 101      3       0.6067          0.5125  -1.9559
MATH 101      4       0.6067          0.5144  -1.9654
MATH 101      5       0.6067          0.5163  -1.9750
ECON 101      0       0.8701          0.5068  -1.6639
ECON 101      1       0.8869          0.5087  -1.6566  <- chosen
ECON 101      2       0.8869          0.5106  -1.6662
ECON 101      3       0.8869          0.5125  -1.6757
ECON 101      4       0.8869          0.5144  -1.6853
ECON 101      5       0.8869          0.5163  -1.6948
plan: 2 h in total, E[stress next] 0.5106, EU -1.0595
```

Day 2 (2026-12-08), lambda 5.0
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 101      0       0.5767          0.5295  -2.0710
MATH 101      1       0.6067          0.5313  -2.0499  <- chosen
MATH 101      2       0.6067          0.5331  -2.0588
MATH 101      3       0.6067          0.5349  -2.0676
MATH 101      4       0.6067          0.5366  -2.0765
MATH 101      5       0.6067          0.5384  -2.0853
ECON 101      0       0.8701          0.5295  -1.7777
ECON 101      1       0.8869          0.5313  -1.7697  <- chosen
ECON 101      2       0.8869          0.5331  -1.7786
ECON 101      3       0.8869          0.5349  -1.7874
ECON 101      4       0.8869          0.5366  -1.7963
ECON 101      5       0.8869          0.5384  -1.8052
plan: 2 h in total, E[stress next] 0.5331, EU -1.1719
```

Day 3 (2026-12-09), lambda 5.0
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 101      0       0.5767          0.4048  -1.4471
MATH 101      1       0.6067          0.4048  -1.4171  <- chosen
MATH 101      2       0.6067          0.4048  -1.4171
MATH 101      3       0.6067          0.4048  -1.4171
MATH 101      4       0.6067          0.4048  -1.4171
MATH 101      5       0.6067          0.4048  -1.4171
ECON 101      0       0.8191          0.4048  -1.2047
ECON 101      1       0.8504          0.4048  -1.1734
ECON 101      2       0.8668          0.4048  -1.1570
ECON 101      3       0.8721          0.4048  -1.1517  <- chosen
ECON 101      4       0.8721          0.4048  -1.1517
ECON 101      5       0.8721          0.4048  -1.1517
plan: 4 h in total, E[stress next] 0.4048, EU -0.5450
```

Day 4 (2026-12-10), lambda 5.0
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 101      0       0.6433          0.4799  -1.7560  <- chosen
MATH 101      1       0.6746          0.4898  -1.7741
MATH 101      2       0.6746          0.4996  -1.8236
MATH 101      3       0.6746          0.5095  -1.8731
MATH 101      4       0.6746          0.5194  -1.9226
MATH 101      5       0.6746          0.5293  -1.9721
ECON 101      0       0.8701          0.4799  -1.5292  <- chosen
ECON 101      1       0.8869          0.4898  -1.5619
ECON 101      2       0.8869          0.4996  -1.6114
ECON 101      3       0.8869          0.5095  -1.6609
ECON 101      4       0.8869          0.5194  -1.7103
ECON 101      5       0.8869          0.5293  -1.7598
plan: 0 h in total, E[stress next] 0.4799, EU -0.8859
```

Day 5 (2026-12-11), lambda 5.0
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 101      0       0.6433          0.5068  -1.8906
MATH 101      1       0.6746          0.5087  -1.8689  <- chosen
MATH 101      2       0.6746          0.5106  -1.8784
MATH 101      3       0.6746          0.5125  -1.8879
MATH 101      4       0.6746          0.5144  -1.8975
MATH 101      5       0.6746          0.5163  -1.9070
ECON 101      0       0.8191          0.5068  -1.7148
ECON 101      1       0.8504          0.5087  -1.6930
ECON 101      2       0.8668          0.5106  -1.6862  <- chosen
ECON 101      3       0.8721          0.5125  -1.6905
ECON 101      4       0.8721          0.5144  -1.7000
ECON 101      5       0.8721          0.5163  -1.7096
plan: 3 h in total, E[stress next] 0.5125, EU -1.0211
```

Day 6 (2026-12-12), lambda 5.0
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 101      0       0.6433          0.5295  -2.0044
MATH 101      1       0.6636          0.5322  -1.9974
MATH 101      2       0.6746          0.5349  -1.9997  <- chosen
MATH 101      3       0.6746          0.5375  -2.0130
MATH 101      4       0.6746          0.5384  -2.0174
MATH 101      5       0.6746          0.5384  -2.0174
ECON 101      0       0.8191          0.5295  -1.8286
ECON 101      1       0.8466          0.5322  -1.8145
ECON 101      2       0.8602          0.5349  -1.8141
ECON 101      3       0.8697          0.5375  -1.8179
ECON 101      4       0.8721          0.5384  -1.8199  <- chosen
ECON 101      5       0.8721          0.5384  -1.8199
plan: 6 h in total, E[stress next] 0.5384, EU -1.1453
```

Day 7 (2026-12-13), lambda 5.0
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 101      0       0.6445          0.5295  -2.0032
MATH 101      1       0.6646          0.5322  -1.9964
MATH 101      2       0.6755          0.5349  -1.9988  <- chosen
MATH 101      3       0.6755          0.5375  -2.0121
MATH 101      4       0.6755          0.5384  -2.0166
MATH 101      5       0.6755          0.5384  -2.0166
ECON 101      0       0.8857          0.5295  -1.7620
ECON 101      1       0.9086          0.5322  -1.7524
ECON 101      2       0.9181          0.5349  -1.7562
ECON 101      3       0.9248          0.5375  -1.7628
ECON 101      4       0.9264          0.5384  -1.7656  <- chosen
ECON 101      5       0.9264          0.5384  -1.7656
plan: 6 h in total, E[stress next] 0.5384, EU -1.0902
```

