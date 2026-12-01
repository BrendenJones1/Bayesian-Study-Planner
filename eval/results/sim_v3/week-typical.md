# Week simulation: typical (simulated data, seed 0)

Three exams in 3 to 10 days, med mastery and study so far, coursework around the target, busy 09:00-18:00 with classes and work.

Lambda: balanced (0.4). Each night plans tomorrow from events dated before it; on a day with new morning evidence the day is re-planned on demand and that plan is followed. The `.ics` holds the week's final blocks.

| Day | Date | Days left | Study so far | Load now / base tomorrow | H (source) | Hours per course | Total | P(final>=t) at chosen hours | E[stress next] | Re-plan | Evidence revealed | Why the hours changed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2026-12-07 Mon | MATH 200 7 (d3_7), COSC 111 9 (gt7), MATH 221 14 (gt7) | MATH 200 med, COSC 111 med, MATH 221 unobserved | med / med | 5 (free/busy) | MATH 200 2, COSC 111 2, MATH 221 1 | 5 | MATH 200 0.712, COSC 111 0.480, MATH 221 0.776 | 0.538 | night + on demand, hours unchanged | MATH 221 module 4 graded: med; timer: COSC 111 2 h | - |
| 2 | 2026-12-08 Tue | MATH 200 6 (d3_7), COSC 111 8 (gt7), MATH 221 13 (gt7) | MATH 200 med, COSC 111 med, MATH 221 unobserved | high / med, tap low | 5 (free/busy) | MATH 200 2, COSC 111 2, MATH 221 1 | 5 | MATH 200 0.712, COSC 111 0.480, MATH 221 0.776 | 0.405 | night + on demand, hours unchanged | stress tap: low; new deadline due day 3; timer: MATH 200 2 h; timer: COSC 111 2 h | - |
| 3 | 2026-12-09 Wed | MATH 200 5 (d3_7), COSC 111 7 (d3_7), MATH 221 12 (gt7) | MATH 200 med, COSC 111 med, MATH 221 unobserved | med / low | 5 (free/busy) | MATH 200 2, COSC 111 2, MATH 221 1 | 5 | MATH 200 0.712, COSC 111 0.472, MATH 221 0.796 | 0.530 | night + on demand, hours unchanged | MATH 221 module 5 graded: high; timer: MATH 200 2 h; timer: COSC 111 2 h | - |
| 4 | 2026-12-10 Thu | MATH 200 4 (d3_7), COSC 111 6 (d3_7), MATH 221 11 (gt7) | MATH 200 med, COSC 111 high, MATH 221 unobserved | low / low, tap med | 5 (free/busy) | MATH 200 3, COSC 111 1, MATH 221 1 | 5 | MATH 200 0.723, COSC 111 0.532, MATH 221 0.770 | 0.529 | night + on demand, hours unchanged | COSC 111 module 4 graded: high; MATH 221 module 3 graded: med; stress tap: med; timer: MATH 221 1 h | MATH 200 2 to 3, COSC 111 2 to 1; evidence that differs from the day before: COSC 111 study_so_far med to high; COSC 111 mastery_4 unobserved to high; MATH 221 mastery_3 unobserved to med; load_now med to low; stress_now none to med |
| 5 | 2026-12-11 Fri | MATH 200 3 (d3_7), COSC 111 5 (d3_7), MATH 221 10 (gt7) | MATH 200 med, COSC 111 med, MATH 221 low | low / med | 5 (free/busy) | MATH 200 2, COSC 111 3, MATH 221 0 | 5 | MATH 200 0.712, COSC 111 0.528, MATH 221 0.736 | 0.516 | night + on demand, hours unchanged | MATH 221 module 6 graded: high; timer: MATH 200 2 h; timer: COSC 111 3 h | MATH 200 3 to 2, COSC 111 1 to 3, MATH 221 1 to 0; evidence that differs from the day before: COSC 111 study_so_far high to med; MATH 221 study_so_far unobserved to low; MATH 221 mastery_6 unobserved to high; base_load_tomorrow low to med |
| 6 | 2026-12-12 Sat | MATH 200 2 (le2), COSC 111 4 (d3_7), MATH 221 9 (gt7) | MATH 200 med, COSC 111 high, MATH 221 low | med / med | 5 (free/busy) | MATH 200 0, COSC 111 1, MATH 221 4 | 5 | MATH 200 0.684, COSC 111 0.532, MATH 221 0.770 | 0.538 | night only | timer: COSC 111 1 h; timer: MATH 221 4 h | MATH 200 2 to 0, COSC 111 3 to 1, MATH 221 0 to 4; evidence that differs from the day before: COSC 111 study_so_far med to high; load_now low to med |
| 7 | 2026-12-13 Sun | MATH 200 1 (le2), COSC 111 3 (d3_7), MATH 221 8 (gt7) | MATH 200 med, COSC 111 high, MATH 221 low | high / high | 5 (free/busy) | MATH 200 0, COSC 111 1, MATH 221 4 | 5 | MATH 200 0.594, COSC 111 0.532, MATH 221 0.770 | 0.541 | night + on demand, hours unchanged | MATH 200 module 4 graded: low; COSC 111 module 5 graded: med; new deadline due day 9; timer: COSC 111 1 h; timer: MATH 221 4 h | - |

## Calendar requests

**Day 1 (2026-12-07)**
- night plan: MATH 200 2, COSC 111 2, MATH 221 1; requests: POST 3
  - POST sim-typical-001 MATH 221: 1 h review 08:00-09:00
  - POST sim-typical-002 MATH 200: 2 h study 18:00-20:00
  - POST sim-typical-003 COSC 111: 2 h study 20:00-22:00
- on-demand plan: MATH 200 2, COSC 111 2, MATH 221 1; requests: no requests

**Day 2 (2026-12-08)**
- night plan: MATH 200 2, COSC 111 2, MATH 221 1; requests: POST 3
  - POST sim-typical-004 MATH 221: 1 h review 08:00-09:00
  - POST sim-typical-005 MATH 200: 2 h study 18:00-20:00
  - POST sim-typical-006 COSC 111: 2 h study 20:00-22:00
- on-demand plan: MATH 200 2, COSC 111 2, MATH 221 1; requests: no requests

**Day 3 (2026-12-09)**
- night plan: MATH 200 2, COSC 111 2, MATH 221 1; requests: POST 3
  - POST sim-typical-007 MATH 221: 1 h review 08:00-09:00
  - POST sim-typical-008 MATH 200: 2 h study 18:00-20:00
  - POST sim-typical-009 COSC 111: 2 h study 20:00-22:00
- on-demand plan: MATH 200 2, COSC 111 2, MATH 221 1; requests: no requests

**Day 4 (2026-12-10)**
- night plan: MATH 200 3, COSC 111 1, MATH 221 1; requests: POST 3
  - POST sim-typical-010 COSC 111: 1 h review 08:00-09:00
  - POST sim-typical-011 MATH 200: 3 h study 18:00-21:00
  - POST sim-typical-012 MATH 221: 1 h review 21:00-22:00
- on-demand plan: MATH 200 3, COSC 111 1, MATH 221 1; requests: no requests

**Day 5 (2026-12-11)**
- night plan: MATH 200 2, COSC 111 3, MATH 221 0; requests: POST 3
  - POST sim-typical-013 COSC 111: 1 h study 08:00-09:00
  - POST sim-typical-014 MATH 200: 2 h study 18:00-20:00
  - POST sim-typical-015 COSC 111: 2 h study 20:00-22:00
- on-demand plan: MATH 200 2, COSC 111 3, MATH 221 0; requests: no requests

**Day 6 (2026-12-12)**
- night plan: MATH 200 0, COSC 111 1, MATH 221 4; requests: POST 2
  - POST sim-typical-016 COSC 111: 1 h review 08:00-09:00
  - POST sim-typical-017 MATH 221: 4 h study 18:00-22:00

**Day 7 (2026-12-13)**
- night plan: MATH 200 0, COSC 111 1, MATH 221 4; requests: POST 2
  - POST sim-typical-018 COSC 111: 1 h review 08:00-09:00
  - POST sim-typical-019 MATH 221: 4 h study 18:00-22:00
- on-demand plan: MATH 200 0, COSC 111 1, MATH 221 4; requests: no requests

## EU tables of the plan followed each day

Day 1 (2026-12-07), lambda 0.4
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 200      0       0.6840          0.5295   0.4722
MATH 200      1       0.6963          0.5313   0.4837
MATH 200      2       0.7122          0.5331   0.4990  <- chosen
MATH 200      3       0.7234          0.5349   0.5094
MATH 200      4       0.7261          0.5366   0.5115
MATH 200      5       0.7261          0.5384   0.5108
COSC 111      0       0.4419          0.5295   0.2301
COSC 111      1       0.4593          0.5313   0.2468
COSC 111      2       0.4798          0.5331   0.2666  <- chosen
COSC 111      3       0.4864          0.5349   0.2725
COSC 111      4       0.4864          0.5366   0.2718
COSC 111      5       0.4864          0.5384   0.2710
MATH 221      0       0.7604          0.5295   0.5486
MATH 221      1       0.7757          0.5313   0.5632  <- chosen
MATH 221      2       0.7840          0.5331   0.5708
MATH 221      3       0.7882          0.5349   0.5743
MATH 221      4       0.7896          0.5366   0.5749
MATH 221      5       0.7905          0.5384   0.5751
plan: 5 h in total, E[stress next] 0.5384, EU 1.7524
```

Day 2 (2026-12-08), lambda 0.4
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 200      0       0.6840          0.3561   0.5416
MATH 200      1       0.6963          0.3658   0.5499
MATH 200      2       0.7122          0.3755   0.5620  <- chosen
MATH 200      3       0.7234          0.3853   0.5693
MATH 200      4       0.7261          0.3950   0.5681
MATH 200      5       0.7261          0.4048   0.5642
COSC 111      0       0.4419          0.3561   0.2995
COSC 111      1       0.4593          0.3658   0.3130
COSC 111      2       0.4798          0.3755   0.3296  <- chosen
COSC 111      3       0.4864          0.3853   0.3323
COSC 111      4       0.4864          0.3950   0.3284
COSC 111      5       0.4864          0.4048   0.3245
MATH 221      0       0.7604          0.3561   0.6180
MATH 221      1       0.7757          0.3658   0.6294  <- chosen
MATH 221      2       0.7840          0.3755   0.6338
MATH 221      3       0.7882          0.3853   0.6341
MATH 221      4       0.7896          0.3950   0.6316
MATH 221      5       0.7905          0.4048   0.6286
plan: 5 h in total, E[stress next] 0.4048, EU 1.8058
```

Day 3 (2026-12-09), lambda 0.4
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 200      0       0.6840          0.4788   0.4925
MATH 200      1       0.6963          0.4889   0.5007
MATH 200      2       0.7122          0.4991   0.5126  <- chosen
MATH 200      3       0.7234          0.5092   0.5197
MATH 200      4       0.7261          0.5194   0.5184
MATH 200      5       0.7261          0.5295   0.5143
COSC 111      0       0.4419          0.4788   0.2504
COSC 111      1       0.4545          0.4889   0.2589
COSC 111      2       0.4715          0.4991   0.2719  <- chosen
COSC 111      3       0.4835          0.5092   0.2798
COSC 111      4       0.4864          0.5194   0.2787
COSC 111      5       0.4864          0.5295   0.2746
MATH 221      0       0.7803          0.4788   0.5888
MATH 221      1       0.7955          0.4889   0.5999  <- chosen
MATH 221      2       0.8025          0.4991   0.6028
MATH 221      3       0.8056          0.5092   0.6019
MATH 221      4       0.8063          0.5194   0.5986
MATH 221      5       0.8069          0.5295   0.5951
plan: 5 h in total, E[stress next] 0.5295, EU 1.7674
```

Day 4 (2026-12-10), lambda 0.4
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 200      0       0.6840          0.4639   0.4985
MATH 200      1       0.6963          0.4768   0.5055
MATH 200      2       0.7122          0.4898   0.5163
MATH 200      3       0.7234          0.5028   0.5223  <- chosen
MATH 200      4       0.7261          0.5157   0.5198
MATH 200      5       0.7261          0.5287   0.5147
COSC 111      0       0.5058          0.4639   0.3202
COSC 111      1       0.5316          0.4768   0.3408  <- chosen
COSC 111      2       0.5316          0.4898   0.3356
COSC 111      3       0.5316          0.5028   0.3305
COSC 111      4       0.5316          0.5157   0.3253
COSC 111      5       0.5316          0.5287   0.3201
MATH 221      0       0.7539          0.4639   0.5683
MATH 221      1       0.7704          0.4768   0.5797  <- chosen
MATH 221      2       0.7780          0.4898   0.5821
MATH 221      3       0.7812          0.5028   0.5801
MATH 221      4       0.7820          0.5157   0.5757
MATH 221      5       0.7825          0.5287   0.5710
plan: 5 h in total, E[stress next] 0.5287, EU 1.8139
```

Day 5 (2026-12-11), lambda 0.4
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 200      0       0.6840          0.5068   0.4813
MATH 200      1       0.6963          0.5087   0.4928
MATH 200      2       0.7122          0.5106   0.5080  <- chosen
MATH 200      3       0.7234          0.5125   0.5184
MATH 200      4       0.7261          0.5144   0.5204
MATH 200      5       0.7261          0.5163   0.5196
COSC 111      0       0.4812          0.5068   0.2785
COSC 111      1       0.4950          0.5087   0.2915
COSC 111      2       0.5145          0.5106   0.3103
COSC 111      3       0.5282          0.5125   0.3232  <- chosen
COSC 111      4       0.5316          0.5144   0.3258
COSC 111      5       0.5316          0.5163   0.3250
MATH 221      0       0.7360          0.5068   0.5333  <- chosen
MATH 221      1       0.7435          0.5087   0.5400
MATH 221      2       0.7512          0.5106   0.5470
MATH 221      3       0.7625          0.5125   0.5575
MATH 221      4       0.7705          0.5144   0.5647
MATH 221      5       0.7760          0.5163   0.5695
plan: 5 h in total, E[stress next] 0.5163, EU 1.7699
```

Day 6 (2026-12-12), lambda 0.4
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 200      0       0.6840          0.5295   0.4722  <- chosen
MATH 200      1       0.6872          0.5322   0.4743
MATH 200      2       0.6967          0.5349   0.4828
MATH 200      3       0.7034          0.5375   0.4884
MATH 200      4       0.7081          0.5384   0.4927
MATH 200      5       0.7114          0.5384   0.4960
COSC 111      0       0.5058          0.5295   0.2940
COSC 111      1       0.5316          0.5322   0.3187  <- chosen
COSC 111      2       0.5316          0.5349   0.3176
COSC 111      3       0.5316          0.5375   0.3166
COSC 111      4       0.5316          0.5384   0.3162
COSC 111      5       0.5316          0.5384   0.3162
MATH 221      0       0.7360          0.5295   0.5242
MATH 221      1       0.7435          0.5322   0.5306
MATH 221      2       0.7512          0.5349   0.5373
MATH 221      3       0.7625          0.5375   0.5475
MATH 221      4       0.7705          0.5384   0.5551  <- chosen
MATH 221      5       0.7760          0.5384   0.5606
plan: 5 h in total, E[stress next] 0.5384, EU 1.7707
```

Day 7 (2026-12-13), lambda 0.4
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 200      0       0.5940          0.5407   0.3777  <- chosen
MATH 200      1       0.5965          0.5407   0.3802
MATH 200      2       0.6072          0.5407   0.3909
MATH 200      3       0.6146          0.5407   0.3983
MATH 200      4       0.6198          0.5407   0.4035
MATH 200      5       0.6234          0.5407   0.4071
COSC 111      0       0.5058          0.5407   0.2895
COSC 111      1       0.5316          0.5407   0.3153  <- chosen
COSC 111      2       0.5316          0.5407   0.3153
COSC 111      3       0.5316          0.5407   0.3153
COSC 111      4       0.5316          0.5407   0.3153
COSC 111      5       0.5316          0.5407   0.3153
MATH 221      0       0.7360          0.5407   0.5197
MATH 221      1       0.7435          0.5407   0.5272
MATH 221      2       0.7512          0.5407   0.5349
MATH 221      3       0.7625          0.5407   0.5462
MATH 221      4       0.7705          0.5407   0.5542  <- chosen
MATH 221      5       0.7760          0.5407   0.5597
plan: 5 h in total, E[stress next] 0.5407, EU 1.6797
```

