# Week simulation: advanced (simulated data, seed 0)

Two exams in 3 and 8 days, high mastery, high study so far, coursework well above the target, nothing else due.

Lambda: balanced (0.4). Each night plans tomorrow from events dated before it; on a day with new morning evidence the day is re-planned on demand and that plan is followed. The `.ics` holds the week's final blocks.

| Day | Date | Days left | Study so far | Load now / base tomorrow | H (source) | Hours per course | Total | P(final>=t) at chosen hours | E[stress next] | Re-plan | Evidence revealed | Why the hours changed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2026-12-07 Mon | MATH 101 7 (d3_7), ECON 101 12 (gt7) | MATH 101 high, ECON 101 high | low / med | 6 (manual hours) | MATH 101 1, ECON 101 1 | 2 | MATH 101 0.701, ECON 101 0.921 | 0.511 | night + on demand, hours unchanged | new deadline due day 4; timer: MATH 101 1 h | - |
| 2 | 2026-12-08 Tue | MATH 101 6 (d3_7), ECON 101 11 (gt7) | MATH 101 high, ECON 101 high | med / med | 6 (manual hours) | MATH 101 1, ECON 101 1 | 2 | MATH 101 0.701, ECON 101 0.921 | 0.533 | night only | timer: MATH 101 1 h | - |
| 3 | 2026-12-09 Wed | MATH 101 5 (d3_7), ECON 101 10 (gt7) | MATH 101 high, ECON 101 med | high / high, tap low | 6 (manual hours) | MATH 101 1, ECON 101 3 | 4 | MATH 101 0.701, ECON 101 0.902 | 0.405 | night + on demand, hours unchanged | stress tap: low; new deadline due day 4; timer: MATH 101 1 h; timer: ECON 101 3 h | ECON 101 1 to 3; evidence that differs from the day before: ECON 101 study_so_far high to med; load_now med to high; base_load_tomorrow med to high; stress_now none to low |
| 4 | 2026-12-10 Thu | MATH 101 4 (d3_7), ECON 101 9 (gt7) | MATH 101 high, ECON 101 high | high / low | 6 (manual hours) | MATH 101 1, ECON 101 1 | 2 | MATH 101 0.791, ECON 101 0.921 | 0.500 | night + on demand, hours unchanged | MATH 101 module 6 graded: high; timer: ECON 101 1 h | ECON 101 3 to 1; evidence that differs from the day before: MATH 101 mastery_6 unobserved to high; ECON 101 study_so_far med to high; base_load_tomorrow high to low |
| 5 | 2026-12-11 Fri | MATH 101 3 (d3_7), ECON 101 8 (gt7) | MATH 101 high, ECON 101 high | low / med | 6 (manual hours) | MATH 101 1, ECON 101 1 | 2 | MATH 101 0.791, ECON 101 0.921 | 0.511 | night only | timer: MATH 101 1 h; timer: ECON 101 1 h | - |
| 6 | 2026-12-12 Sat | MATH 101 2 (le2), ECON 101 7 (d3_7) | MATH 101 high, ECON 101 high | med / med, tap med | 6 (manual hours) | MATH 101 3, ECON 101 1 | 4 | MATH 101 0.791, ECON 101 0.921 | 0.511 | night + on demand, hours changed | stress tap: med | MATH 101 1 to 3; evidence that differs from the day before: load_now low to med; stress_now none to med |
| 7 | 2026-12-13 Sun | MATH 101 1 (le2), ECON 101 6 (d3_7) | MATH 101 high, ECON 101 high | med / med | 6 (manual hours) | MATH 101 2, ECON 101 1 | 3 | MATH 101 0.791, ECON 101 0.964 | 0.538 | night + on demand, hours unchanged | MATH 101 module 5 graded: med; ECON 101 module 4 graded: high; timer: MATH 101 2 h; timer: ECON 101 1 h | MATH 101 3 to 2; evidence that differs from the day before: MATH 101 mastery_5 unobserved to med; ECON 101 mastery_4 unobserved to high |

## Calendar requests

**Day 1 (2026-12-07)**
- night plan: MATH 101 1, ECON 101 1; requests: POST 2
  - POST sim-advanced-001 MATH 101: 1 h review 08:00-09:00
  - POST sim-advanced-002 ECON 101: 1 h review 09:00-10:00
- on-demand plan: MATH 101 1, ECON 101 1; requests: no requests

**Day 2 (2026-12-08)**
- night plan: MATH 101 1, ECON 101 1; requests: POST 2
  - POST sim-advanced-003 MATH 101: 1 h review 08:00-09:00
  - POST sim-advanced-004 ECON 101: 1 h review 09:00-10:00

**Day 3 (2026-12-09)**
- night plan: MATH 101 1, ECON 101 3; requests: POST 2
  - POST sim-advanced-005 MATH 101: 1 h review 08:00-09:00
  - POST sim-advanced-006 ECON 101: 3 h study 09:00-12:00
- on-demand plan: MATH 101 1, ECON 101 3; requests: no requests

**Day 4 (2026-12-10)**
- night plan: MATH 101 1, ECON 101 1; requests: POST 2
  - POST sim-advanced-007 MATH 101: 1 h review 08:00-09:00
  - POST sim-advanced-008 ECON 101: 1 h review 09:00-10:00
- on-demand plan: MATH 101 1, ECON 101 1; requests: no requests

**Day 5 (2026-12-11)**
- night plan: MATH 101 1, ECON 101 1; requests: POST 2
  - POST sim-advanced-009 MATH 101: 1 h review 08:00-09:00
  - POST sim-advanced-010 ECON 101: 1 h review 09:00-10:00

**Day 6 (2026-12-12)**
- night plan: MATH 101 2, ECON 101 1; requests: POST 2
  - POST sim-advanced-011 MATH 101: 2 h study 08:00-10:00
  - POST sim-advanced-012 ECON 101: 1 h review 10:00-11:00
- on-demand plan: MATH 101 3, ECON 101 1; requests: PATCH 2
  - PATCH sim-advanced-011 MATH 101: 3 h study 08:00-11:00
  - PATCH sim-advanced-012 ECON 101: 1 h review 11:00-12:00

**Day 7 (2026-12-13)**
- night plan: MATH 101 2, ECON 101 1; requests: POST 2
  - POST sim-advanced-013 MATH 101: 2 h study 08:00-10:00
  - POST sim-advanced-014 ECON 101: 1 h review 10:00-11:00
- on-demand plan: MATH 101 2, ECON 101 1; requests: no requests

## EU tables of the plan followed each day

Day 1 (2026-12-07), lambda 0.4
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 101      0       0.6714          0.5068   0.4687
MATH 101      1       0.7009          0.5087   0.4975  <- chosen
MATH 101      2       0.7009          0.5106   0.4967
MATH 101      3       0.7009          0.5125   0.4959
MATH 101      4       0.7009          0.5144   0.4952
MATH 101      5       0.7009          0.5163   0.4944
ECON 101      0       0.9089          0.5068   0.7062
ECON 101      1       0.9214          0.5087   0.7179  <- chosen
ECON 101      2       0.9214          0.5106   0.7171
ECON 101      3       0.9214          0.5125   0.7164
ECON 101      4       0.9214          0.5144   0.7156
ECON 101      5       0.9214          0.5163   0.7149
plan: 2 h in total, E[stress next] 0.5106, EU 1.4181
```

Day 2 (2026-12-08), lambda 0.4
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 101      0       0.6714          0.5295   0.4596
MATH 101      1       0.7009          0.5313   0.4884  <- chosen
MATH 101      2       0.7009          0.5331   0.4877
MATH 101      3       0.7009          0.5349   0.4870
MATH 101      4       0.7009          0.5366   0.4863
MATH 101      5       0.7009          0.5384   0.4856
ECON 101      0       0.9089          0.5295   0.6971
ECON 101      1       0.9214          0.5313   0.7089  <- chosen
ECON 101      2       0.9214          0.5331   0.7081
ECON 101      3       0.9214          0.5349   0.7074
ECON 101      4       0.9214          0.5366   0.7067
ECON 101      5       0.9214          0.5384   0.7060
plan: 2 h in total, E[stress next] 0.5331, EU 1.4091
```

Day 3 (2026-12-09), lambda 0.4
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 101      0       0.6714          0.4048   0.5095
MATH 101      1       0.7009          0.4048   0.5390  <- chosen
MATH 101      2       0.7009          0.4048   0.5390
MATH 101      3       0.7009          0.4048   0.5390
MATH 101      4       0.7009          0.4048   0.5390
MATH 101      5       0.7009          0.4048   0.5390
ECON 101      0       0.8741          0.4048   0.7122
ECON 101      1       0.8862          0.4048   0.7243
ECON 101      2       0.8983          0.4048   0.7364
ECON 101      3       0.9022          0.4048   0.7403  <- chosen
ECON 101      4       0.9022          0.4048   0.7403
ECON 101      5       0.9022          0.4048   0.7403
plan: 4 h in total, E[stress next] 0.4048, EU 1.4412
```

Day 4 (2026-12-10), lambda 0.4
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 101      0       0.7596          0.4799   0.5677
MATH 101      1       0.7907          0.4898   0.5948  <- chosen
MATH 101      2       0.7907          0.4996   0.5908
MATH 101      3       0.7907          0.5095   0.5868
MATH 101      4       0.7907          0.5194   0.5829
MATH 101      5       0.7907          0.5293   0.5789
ECON 101      0       0.9089          0.4799   0.7170
ECON 101      1       0.9214          0.4898   0.7255  <- chosen
ECON 101      2       0.9214          0.4996   0.7215
ECON 101      3       0.9214          0.5095   0.7176
ECON 101      4       0.9214          0.5194   0.7136
ECON 101      5       0.9214          0.5293   0.7096
plan: 2 h in total, E[stress next] 0.4996, EU 1.5122
```

Day 5 (2026-12-11), lambda 0.4
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 101      0       0.7596          0.5068   0.5569
MATH 101      1       0.7907          0.5087   0.5872  <- chosen
MATH 101      2       0.7907          0.5106   0.5864
MATH 101      3       0.7907          0.5125   0.5856
MATH 101      4       0.7907          0.5144   0.5849
MATH 101      5       0.7907          0.5163   0.5841
ECON 101      0       0.9089          0.5068   0.7062
ECON 101      1       0.9214          0.5087   0.7179  <- chosen
ECON 101      2       0.9214          0.5106   0.7171
ECON 101      3       0.9214          0.5125   0.7164
ECON 101      4       0.9214          0.5144   0.7156
ECON 101      5       0.9214          0.5163   0.7149
plan: 2 h in total, E[stress next] 0.5106, EU 1.5078
```

Day 6 (2026-12-12), lambda 0.4
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 101      0       0.7596          0.5287   0.5481
MATH 101      1       0.7798          0.5233   0.5704
MATH 101      2       0.7907          0.5179   0.5835
MATH 101      3       0.7907          0.5125   0.5856  <- chosen
MATH 101      4       0.7907          0.5108   0.5864
MATH 101      5       0.7907          0.5108   0.5864
ECON 101      0       0.9089          0.5287   0.6974
ECON 101      1       0.9214          0.5233   0.7121  <- chosen
ECON 101      2       0.9214          0.5179   0.7142
ECON 101      3       0.9214          0.5125   0.7164
ECON 101      4       0.9214          0.5108   0.7171
ECON 101      5       0.9214          0.5108   0.7171
plan: 4 h in total, E[stress next] 0.5108, EU 1.5077
```

Day 7 (2026-12-13), lambda 0.4
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 101      0       0.7596          0.5295   0.5478
MATH 101      1       0.7798          0.5322   0.5669
MATH 101      2       0.7907          0.5349   0.5767  <- chosen
MATH 101      3       0.7907          0.5375   0.5756
MATH 101      4       0.7907          0.5384   0.5753
MATH 101      5       0.7907          0.5384   0.5753
ECON 101      0       0.9536          0.5295   0.7418
ECON 101      1       0.9642          0.5322   0.7513  <- chosen
ECON 101      2       0.9642          0.5349   0.7503
ECON 101      3       0.9642          0.5375   0.7492
ECON 101      4       0.9642          0.5384   0.7488
ECON 101      5       0.9642          0.5384   0.7488
plan: 3 h in total, E[stress next] 0.5375, EU 1.5399
```

