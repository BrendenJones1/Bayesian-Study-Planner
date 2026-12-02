# Week simulation: advanced (simulated data, seed 0)

Two exams in 3 and 8 days, high mastery, high study so far, coursework well above the target, nothing else due.

Lambda: balanced (0.4). Each night plans tomorrow from events dated before it; on a day with new morning evidence the day is re-planned on demand and that plan is followed. The `.ics` holds the week's final blocks.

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

Day 1 (2026-12-07), lambda 0.4
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 101      0       0.5767          0.5068   0.3740
MATH 101      1       0.6067          0.5087   0.4032  <- chosen
MATH 101      2       0.6067          0.5106   0.4024
MATH 101      3       0.6067          0.5125   0.4017
MATH 101      4       0.6067          0.5144   0.4009
MATH 101      5       0.6067          0.5163   0.4001
ECON 101      0       0.8701          0.5068   0.6673
ECON 101      1       0.8869          0.5087   0.6834  <- chosen
ECON 101      2       0.8869          0.5106   0.6826
ECON 101      3       0.8869          0.5125   0.6819
ECON 101      4       0.8869          0.5144   0.6811
ECON 101      5       0.8869          0.5163   0.6803
plan: 2 h in total, E[stress next] 0.5106, EU 1.2893
```

Day 2 (2026-12-08), lambda 0.4
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 101      0       0.5767          0.5295   0.3649
MATH 101      1       0.6067          0.5313   0.3942  <- chosen
MATH 101      2       0.6067          0.5331   0.3934
MATH 101      3       0.6067          0.5349   0.3927
MATH 101      4       0.6067          0.5366   0.3920
MATH 101      5       0.6067          0.5384   0.3913
ECON 101      0       0.8701          0.5295   0.6582
ECON 101      1       0.8869          0.5313   0.6743  <- chosen
ECON 101      2       0.8869          0.5331   0.6736
ECON 101      3       0.8869          0.5349   0.6729
ECON 101      4       0.8869          0.5366   0.6722
ECON 101      5       0.8869          0.5384   0.6715
plan: 2 h in total, E[stress next] 0.5331, EU 1.2803
```

Day 3 (2026-12-09), lambda 0.4
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 101      0       0.5767          0.4048   0.4148
MATH 101      1       0.6067          0.4048   0.4448  <- chosen
MATH 101      2       0.6067          0.4048   0.4448
MATH 101      3       0.6067          0.4048   0.4448
MATH 101      4       0.6067          0.4048   0.4448
MATH 101      5       0.6067          0.4048   0.4448
ECON 101      0       0.8191          0.4048   0.6572
ECON 101      1       0.8504          0.4048   0.6885
ECON 101      2       0.8668          0.4048   0.7049
ECON 101      3       0.8721          0.4048   0.7102  <- chosen
ECON 101      4       0.8721          0.4048   0.7102
ECON 101      5       0.8721          0.4048   0.7102
plan: 4 h in total, E[stress next] 0.4048, EU 1.3169
```

Day 4 (2026-12-10), lambda 0.4
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 101      0       0.6433          0.4799   0.4514
MATH 101      1       0.6746          0.4898   0.4787  <- chosen
MATH 101      2       0.6746          0.4996   0.4748
MATH 101      3       0.6746          0.5095   0.4708
MATH 101      4       0.6746          0.5194   0.4669
MATH 101      5       0.6746          0.5293   0.4629
ECON 101      0       0.8701          0.4799   0.6781
ECON 101      1       0.8869          0.4898   0.6910  <- chosen
ECON 101      2       0.8869          0.4996   0.6870
ECON 101      3       0.8869          0.5095   0.6830
ECON 101      4       0.8869          0.5194   0.6791
ECON 101      5       0.8869          0.5293   0.6751
plan: 2 h in total, E[stress next] 0.4996, EU 1.3616
```

Day 5 (2026-12-11), lambda 0.4
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 101      0       0.6433          0.5068   0.4406
MATH 101      1       0.6746          0.5087   0.4712  <- chosen
MATH 101      2       0.6746          0.5106   0.4704
MATH 101      3       0.6746          0.5125   0.4696
MATH 101      4       0.6746          0.5144   0.4689
MATH 101      5       0.6746          0.5163   0.4681
ECON 101      0       0.8701          0.5068   0.6673
ECON 101      1       0.8869          0.5087   0.6834  <- chosen
ECON 101      2       0.8869          0.5106   0.6826
ECON 101      3       0.8869          0.5125   0.6819
ECON 101      4       0.8869          0.5144   0.6811
ECON 101      5       0.8869          0.5163   0.6803
plan: 2 h in total, E[stress next] 0.5106, EU 1.3572
```

Day 6 (2026-12-12), lambda 0.4
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 101      0       0.6433          0.5287   0.4318
MATH 101      1       0.6636          0.5233   0.4543
MATH 101      2       0.6746          0.5179   0.4675
MATH 101      3       0.6746          0.5125   0.4696  <- chosen
MATH 101      4       0.6746          0.5108   0.4703
MATH 101      5       0.6746          0.5108   0.4703
ECON 101      0       0.8701          0.5287   0.6586
ECON 101      1       0.8869          0.5233   0.6775  <- chosen
ECON 101      2       0.8869          0.5179   0.6797
ECON 101      3       0.8869          0.5125   0.6818
ECON 101      4       0.8869          0.5108   0.6826
ECON 101      5       0.8869          0.5108   0.6826
plan: 4 h in total, E[stress next] 0.5108, EU 1.3572
```

Day 7 (2026-12-13), lambda 0.4
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 101      0       0.6433          0.5295   0.4315
MATH 101      1       0.6636          0.5322   0.4508
MATH 101      2       0.6746          0.5349   0.4607  <- chosen
MATH 101      3       0.6746          0.5375   0.4596
MATH 101      4       0.6746          0.5384   0.4593
MATH 101      5       0.6746          0.5384   0.4593
ECON 101      0       0.9125          0.5295   0.7007
ECON 101      1       0.9253          0.5322   0.7125  <- chosen
ECON 101      2       0.9253          0.5349   0.7114
ECON 101      3       0.9253          0.5375   0.7103
ECON 101      4       0.9253          0.5384   0.7100
ECON 101      5       0.9253          0.5384   0.7100
plan: 3 h in total, E[stress next] 0.5375, EU 1.3850
```

