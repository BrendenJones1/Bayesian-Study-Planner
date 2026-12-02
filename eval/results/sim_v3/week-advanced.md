# Week simulation: advanced (simulated data, seed 0)

Two exams in 3 and 8 days, high mastery, high study so far, coursework well above the target, nothing else due.

Lambda: balanced (1.0). Each night plans tomorrow from events dated before it; on a day with new morning evidence the day is re-planned on demand and that plan is followed. The `.ics` holds the week's final blocks.

| Day | Date | Days left | Study so far | Load now / base tomorrow | H (source) | Hours per course | Total | P(final>=t) at chosen hours | E[stress next] | Re-plan | Evidence revealed | Why the hours changed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2026-12-07 Mon | MATH 101 7 (d3_7), ECON 101 12 (gt7) | MATH 101 high, ECON 101 high | low / med | 6 (manual hours) | MATH 101 1, ECON 101 1 | 2 | MATH 101 0.607, ECON 101 0.887 | 0.511 | night + on demand, hours unchanged | new deadline due day 4; timer: MATH 101 1 h | - |
| 2 | 2026-12-08 Tue | MATH 101 6 (d3_7), ECON 101 11 (gt7) | MATH 101 high, ECON 101 high | med / med | 6 (manual hours) | MATH 101 1, ECON 101 1 | 2 | MATH 101 0.607, ECON 101 0.887 | 0.533 | night only | timer: MATH 101 1 h | - |
| 3 | 2026-12-09 Wed | MATH 101 5 (d3_7), ECON 101 10 (gt7) | MATH 101 high, ECON 101 med | high / high, tap low | 6 (manual hours) | MATH 101 1, ECON 101 3 | 4 | MATH 101 0.607, ECON 101 0.872 | 0.405 | night + on demand, hours unchanged | stress tap: low; new deadline due day 4; timer: MATH 101 1 h; timer: ECON 101 3 h | ECON 101 1 to 3; evidence that differs from the day before: ECON 101 study_so_far high to med; load_now med to high; base_load_tomorrow med to high; stress_now none to low |
| 4 | 2026-12-10 Thu | MATH 101 4 (d3_7), ECON 101 9 (gt7) | MATH 101 high, ECON 101 high | high / low | 6 (manual hours) | MATH 101 1, ECON 101 1 | 2 | MATH 101 0.675, ECON 101 0.887 | 0.500 | night + on demand, hours unchanged | MATH 101 module 6 graded: high; timer: ECON 101 1 h | ECON 101 3 to 1; evidence that differs from the day before: MATH 101 mastery_6 unobserved to high; ECON 101 study_so_far med to high; base_load_tomorrow high to low |
| 5 | 2026-12-11 Fri | MATH 101 3 (d3_7), ECON 101 8 (gt7) | MATH 101 high, ECON 101 high | low / med | 6 (manual hours) | MATH 101 1, ECON 101 1 | 2 | MATH 101 0.675, ECON 101 0.887 | 0.511 | night only | timer: MATH 101 1 h; timer: ECON 101 1 h | - |
| 6 | 2026-12-12 Sat | MATH 101 2 (le2), ECON 101 7 (d3_7) | MATH 101 high, ECON 101 high | med / med, tap med | 6 (manual hours) | MATH 101 3, ECON 101 1 | 4 | MATH 101 0.675, ECON 101 0.887 | 0.511 | night + on demand, hours changed | stress tap: med | MATH 101 1 to 3; evidence that differs from the day before: load_now low to med; stress_now none to med |
| 7 | 2026-12-13 Sun | MATH 101 1 (le2), ECON 101 6 (d3_7) | MATH 101 high, ECON 101 high | med / med | 6 (manual hours) | MATH 101 2, ECON 101 1 | 3 | MATH 101 0.675, ECON 101 0.925 | 0.538 | night + on demand, hours unchanged | MATH 101 module 5 graded: med; ECON 101 module 4 graded: high; timer: MATH 101 2 h; timer: ECON 101 1 h | MATH 101 3 to 2; evidence that differs from the day before: MATH 101 mastery_5 unobserved to med; ECON 101 mastery_4 unobserved to high |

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

Day 1 (2026-12-07), lambda 1.0
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 101      0       0.5767          0.5068   0.0699
MATH 101      1       0.6067          0.5087   0.0980  <- chosen
MATH 101      2       0.6067          0.5106   0.0961
MATH 101      3       0.6067          0.5125   0.0942
MATH 101      4       0.6067          0.5144   0.0923
MATH 101      5       0.6067          0.5163   0.0904
ECON 101      0       0.8701          0.5068   0.3633
ECON 101      1       0.8869          0.5087   0.3782  <- chosen
ECON 101      2       0.8869          0.5106   0.3762
ECON 101      3       0.8869          0.5125   0.3743
ECON 101      4       0.8869          0.5144   0.3724
ECON 101      5       0.8869          0.5163   0.3705
plan: 2 h in total, E[stress next] 0.5106, EU 0.9829
```

Day 2 (2026-12-08), lambda 1.0
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 101      0       0.5767          0.5295   0.0472
MATH 101      1       0.6067          0.5313   0.0754  <- chosen
MATH 101      2       0.6067          0.5331   0.0736
MATH 101      3       0.6067          0.5349   0.0718
MATH 101      4       0.6067          0.5366   0.0700
MATH 101      5       0.6067          0.5384   0.0683
ECON 101      0       0.8701          0.5295   0.3405
ECON 101      1       0.8869          0.5313   0.3555  <- chosen
ECON 101      2       0.8869          0.5331   0.3538
ECON 101      3       0.8869          0.5349   0.3520
ECON 101      4       0.8869          0.5366   0.3502
ECON 101      5       0.8869          0.5384   0.3485
plan: 2 h in total, E[stress next] 0.5331, EU 0.9605
```

Day 3 (2026-12-09), lambda 1.0
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 101      0       0.5767          0.4048   0.1720
MATH 101      1       0.6067          0.4048   0.2019  <- chosen
MATH 101      2       0.6067          0.4048   0.2019
MATH 101      3       0.6067          0.4048   0.2019
MATH 101      4       0.6067          0.4048   0.2019
MATH 101      5       0.6067          0.4048   0.2019
ECON 101      0       0.8191          0.4048   0.4144
ECON 101      1       0.8504          0.4048   0.4457
ECON 101      2       0.8668          0.4048   0.4621
ECON 101      3       0.8721          0.4048   0.4673  <- chosen
ECON 101      4       0.8721          0.4048   0.4673
ECON 101      5       0.8721          0.4048   0.4673
plan: 4 h in total, E[stress next] 0.4048, EU 1.0740
```

Day 4 (2026-12-10), lambda 1.0
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 101      0       0.6433          0.4799   0.1635
MATH 101      1       0.6746          0.4898   0.1849  <- chosen
MATH 101      2       0.6746          0.4996   0.1750
MATH 101      3       0.6746          0.5095   0.1651
MATH 101      4       0.6746          0.5194   0.1552
MATH 101      5       0.6746          0.5293   0.1453
ECON 101      0       0.8701          0.4799   0.3902
ECON 101      1       0.8869          0.4898   0.3971  <- chosen
ECON 101      2       0.8869          0.4996   0.3872
ECON 101      3       0.8869          0.5095   0.3773
ECON 101      4       0.8869          0.5194   0.3674
ECON 101      5       0.8869          0.5293   0.3575
plan: 2 h in total, E[stress next] 0.4996, EU 1.0618
```

Day 5 (2026-12-11), lambda 1.0
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 101      0       0.6433          0.5068   0.1365
MATH 101      1       0.6746          0.5087   0.1659  <- chosen
MATH 101      2       0.6746          0.5106   0.1640
MATH 101      3       0.6746          0.5125   0.1621
MATH 101      4       0.6746          0.5144   0.1602
MATH 101      5       0.6746          0.5163   0.1583
ECON 101      0       0.8701          0.5068   0.3633
ECON 101      1       0.8869          0.5087   0.3782  <- chosen
ECON 101      2       0.8869          0.5106   0.3762
ECON 101      3       0.8869          0.5125   0.3743
ECON 101      4       0.8869          0.5144   0.3724
ECON 101      5       0.8869          0.5163   0.3705
plan: 2 h in total, E[stress next] 0.5106, EU 1.0509
```

Day 6 (2026-12-12), lambda 1.0
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 101      0       0.6433          0.5287   0.1146
MATH 101      1       0.6636          0.5233   0.1403
MATH 101      2       0.6746          0.5179   0.1567
MATH 101      3       0.6746          0.5125   0.1621  <- chosen
MATH 101      4       0.6746          0.5108   0.1639
MATH 101      5       0.6746          0.5108   0.1639
ECON 101      0       0.8701          0.5287   0.3414
ECON 101      1       0.8869          0.5233   0.3635  <- chosen
ECON 101      2       0.8869          0.5179   0.3689
ECON 101      3       0.8869          0.5125   0.3743
ECON 101      4       0.8869          0.5108   0.3761
ECON 101      5       0.8869          0.5108   0.3761
plan: 4 h in total, E[stress next] 0.5108, EU 1.0507
```

Day 7 (2026-12-13), lambda 1.0
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 101      0       0.6433          0.5295   0.1138
MATH 101      1       0.6636          0.5322   0.1314
MATH 101      2       0.6746          0.5349   0.1398  <- chosen
MATH 101      3       0.6746          0.5375   0.1371
MATH 101      4       0.6746          0.5384   0.1362
MATH 101      5       0.6746          0.5384   0.1362
ECON 101      0       0.9125          0.5295   0.3829
ECON 101      1       0.9253          0.5322   0.3931  <- chosen
ECON 101      2       0.9253          0.5349   0.3905
ECON 101      3       0.9253          0.5375   0.3878
ECON 101      4       0.9253          0.5384   0.3869
ECON 101      5       0.9253          0.5384   0.3869
plan: 3 h in total, E[stress next] 0.5375, EU 1.0624
```

