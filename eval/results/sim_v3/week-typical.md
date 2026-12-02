# Week simulation: typical (simulated data, seed 0)

Three exams in 3 to 10 days, med mastery and study so far, coursework around the target, busy 09:00-18:00 with classes and work.

Lambda: balanced (0.4). Each night plans tomorrow from events dated before it; on a day with new morning evidence the day is re-planned on demand and that plan is followed. The `.ics` holds the week's final blocks.

| Day | Date | Days left | Study so far | Load now / base tomorrow | H (source) | Hours per course | Total | P(final>=t) at chosen hours | E[stress next] | Re-plan | Evidence revealed | Why the hours changed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2026-12-07 Mon | MATH 200 7 (d3_7), COSC 111 9 (gt7), MATH 221 14 (gt7) | MATH 200 med, COSC 111 med, MATH 221 unobserved | med / med | 5 (free/busy) | MATH 200 2, COSC 111 2, MATH 221 1 | 5 | MATH 200 0.706, COSC 111 0.513, MATH 221 0.769 | 0.538 | night + on demand, hours unchanged | MATH 221 module 4 graded: med; timer: COSC 111 2 h | - |
| 2 | 2026-12-08 Tue | MATH 200 6 (d3_7), COSC 111 8 (gt7), MATH 221 13 (gt7) | MATH 200 med, COSC 111 med, MATH 221 unobserved | high / med, tap low | 5 (free/busy) | MATH 200 2, COSC 111 2, MATH 221 1 | 5 | MATH 200 0.706, COSC 111 0.513, MATH 221 0.769 | 0.405 | night + on demand, hours unchanged | stress tap: low; new deadline due day 3; timer: MATH 200 2 h; timer: COSC 111 2 h | - |
| 3 | 2026-12-09 Wed | MATH 200 5 (d3_7), COSC 111 7 (d3_7), MATH 221 12 (gt7) | MATH 200 med, COSC 111 med, MATH 221 unobserved | med / low | 5 (free/busy) | MATH 200 2, COSC 111 2, MATH 221 1 | 5 | MATH 200 0.706, COSC 111 0.503, MATH 221 0.788 | 0.530 | night + on demand, hours unchanged | MATH 221 module 5 graded: high; timer: MATH 200 2 h; timer: COSC 111 2 h | - |
| 4 | 2026-12-10 Thu | MATH 200 4 (d3_7), COSC 111 6 (d3_7), MATH 221 11 (gt7) | MATH 200 med, COSC 111 high, MATH 221 unobserved | low / low, tap med | 5 (free/busy) | MATH 200 3, COSC 111 1, MATH 221 1 | 5 | MATH 200 0.719, COSC 111 0.552, MATH 221 0.770 | 0.529 | night + on demand, hours unchanged | COSC 111 module 4 graded: high; MATH 221 module 3 graded: med; stress tap: med; timer: MATH 221 1 h | MATH 200 2 to 3, COSC 111 2 to 1; evidence that differs from the day before: COSC 111 study_so_far med to high; COSC 111 mastery_4 unobserved to high; MATH 221 mastery_3 unobserved to med; load_now med to low; stress_now none to med |
| 5 | 2026-12-11 Fri | MATH 200 3 (d3_7), COSC 111 5 (d3_7), MATH 221 10 (gt7) | MATH 200 med, COSC 111 med, MATH 221 low | low / med | 5 (free/busy) | MATH 200 1, COSC 111 2, MATH 221 2 | 5 | MATH 200 0.687, COSC 111 0.536, MATH 221 0.744 | 0.516 | night + on demand, hours unchanged | MATH 221 module 6 graded: high; timer: MATH 200 1 h; timer: COSC 111 2 h; timer: MATH 221 2 h | MATH 200 3 to 1, COSC 111 1 to 2, MATH 221 1 to 2; evidence that differs from the day before: COSC 111 study_so_far high to med; MATH 221 study_so_far unobserved to low; MATH 221 mastery_6 unobserved to high; base_load_tomorrow low to med |
| 6 | 2026-12-12 Sat | MATH 200 2 (le2), COSC 111 4 (d3_7), MATH 221 9 (gt7) | MATH 200 med, COSC 111 high, MATH 221 low | med / med | 5 (free/busy) | MATH 200 1, COSC 111 1, MATH 221 3 | 5 | MATH 200 0.677, COSC 111 0.552, MATH 221 0.761 | 0.538 | night only | timer: MATH 200 1 h; timer: COSC 111 1 h; timer: MATH 221 3 h | COSC 111 2 to 1, MATH 221 2 to 3; evidence that differs from the day before: COSC 111 study_so_far med to high; load_now low to med |
| 7 | 2026-12-13 Sun | MATH 200 1 (le2), COSC 111 3 (d3_7), MATH 221 8 (gt7) | MATH 200 med, COSC 111 high, MATH 221 med | med / high | 5 (free/busy) | MATH 200 2, COSC 111 1, MATH 221 2 | 5 | MATH 200 0.836, COSC 111 0.548, MATH 221 0.782 | 0.538 | night + on demand, hours unchanged | MATH 200 module 4 graded: high; COSC 111 module 5 graded: low; timer: MATH 200 2 h; timer: COSC 111 1 h; timer: MATH 221 2 h | MATH 200 1 to 2, MATH 221 3 to 2; evidence that differs from the day before: MATH 200 mastery_4 unobserved to high; COSC 111 mastery_5 unobserved to low; MATH 221 study_so_far low to med; base_load_tomorrow med to high |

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
- night plan: MATH 200 1, COSC 111 2, MATH 221 2; requests: POST 3
  - POST sim-typical-013 MATH 200: 1 h review 08:00-09:00
  - POST sim-typical-014 COSC 111: 2 h study 18:00-20:00
  - POST sim-typical-015 MATH 221: 2 h study 20:00-22:00
- on-demand plan: MATH 200 1, COSC 111 2, MATH 221 2; requests: no requests

**Day 6 (2026-12-12)**
- night plan: MATH 200 1, COSC 111 1, MATH 221 3; requests: POST 3
  - POST sim-typical-016 MATH 200: 1 h review 08:00-09:00
  - POST sim-typical-017 COSC 111: 1 h review 18:00-19:00
  - POST sim-typical-018 MATH 221: 3 h study 19:00-22:00

**Day 7 (2026-12-13)**
- night plan: MATH 200 2, COSC 111 1, MATH 221 2; requests: POST 3
  - POST sim-typical-019 COSC 111: 1 h review 08:00-09:00
  - POST sim-typical-020 MATH 200: 2 h study 18:00-20:00
  - POST sim-typical-021 MATH 221: 2 h study 20:00-22:00
- on-demand plan: MATH 200 2, COSC 111 1, MATH 221 2; requests: no requests

## EU tables of the plan followed each day

Day 1 (2026-12-07), lambda 0.4
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 200      0       0.6532          0.5295   0.4413
MATH 200      1       0.6873          0.5313   0.4747
MATH 200      2       0.7059          0.5331   0.4927  <- chosen
MATH 200      3       0.7189          0.5349   0.5050
MATH 200      4       0.7222          0.5366   0.5075
MATH 200      5       0.7222          0.5384   0.5068
COSC 111      0       0.4494          0.5295   0.2375
COSC 111      1       0.4885          0.5313   0.2760
COSC 111      2       0.5129          0.5331   0.2997  <- chosen
COSC 111      3       0.5208          0.5349   0.3068
COSC 111      4       0.5208          0.5366   0.3061
COSC 111      5       0.5208          0.5384   0.3054
MATH 221      0       0.7347          0.5295   0.5229
MATH 221      1       0.7691          0.5313   0.5566  <- chosen
MATH 221      2       0.7842          0.5331   0.5710
MATH 221      3       0.7901          0.5349   0.5762
MATH 221      4       0.7921          0.5366   0.5775
MATH 221      5       0.7935          0.5384   0.5781
plan: 5 h in total, E[stress next] 0.5384, EU 1.7726
```

Day 2 (2026-12-08), lambda 0.4
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 200      0       0.6532          0.3561   0.5107
MATH 200      1       0.6873          0.3658   0.5409
MATH 200      2       0.7059          0.3755   0.5557  <- chosen
MATH 200      3       0.7189          0.3853   0.5648
MATH 200      4       0.7222          0.3950   0.5642
MATH 200      5       0.7222          0.4048   0.5603
COSC 111      0       0.4494          0.3561   0.3069
COSC 111      1       0.4885          0.3658   0.3422
COSC 111      2       0.5129          0.3755   0.3627  <- chosen
COSC 111      3       0.5208          0.3853   0.3667
COSC 111      4       0.5208          0.3950   0.3628
COSC 111      5       0.5208          0.4048   0.3589
MATH 221      0       0.7347          0.3561   0.5923
MATH 221      1       0.7691          0.3658   0.6228  <- chosen
MATH 221      2       0.7842          0.3755   0.6340
MATH 221      3       0.7901          0.3853   0.6360
MATH 221      4       0.7921          0.3950   0.6341
MATH 221      5       0.7935          0.4048   0.6316
plan: 5 h in total, E[stress next] 0.4048, EU 1.8261
```

Day 3 (2026-12-09), lambda 0.4
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 200      0       0.6532          0.4788   0.4617
MATH 200      1       0.6873          0.4889   0.4917
MATH 200      2       0.7059          0.4991   0.5063  <- chosen
MATH 200      3       0.7189          0.5092   0.5153
MATH 200      4       0.7222          0.5194   0.5144
MATH 200      5       0.7222          0.5295   0.5103
COSC 111      0       0.4494          0.4788   0.2579
COSC 111      1       0.4827          0.4889   0.2872
COSC 111      2       0.5031          0.4991   0.3034  <- chosen
COSC 111      3       0.5173          0.5092   0.3136
COSC 111      4       0.5208          0.5194   0.3130
COSC 111      5       0.5208          0.5295   0.3090
MATH 221      0       0.7571          0.4788   0.5656
MATH 221      1       0.7883          0.4889   0.5928  <- chosen
MATH 221      2       0.8000          0.4991   0.6004
MATH 221      3       0.8044          0.5092   0.6007
MATH 221      4       0.8056          0.5194   0.5978
MATH 221      5       0.8064          0.5295   0.5946
plan: 5 h in total, E[stress next] 0.5295, EU 1.7855
```

Day 4 (2026-12-10), lambda 0.4
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 200      0       0.6532          0.4639   0.4676
MATH 200      1       0.6873          0.4768   0.4965
MATH 200      2       0.7059          0.4898   0.5100
MATH 200      3       0.7189          0.5028   0.5178  <- chosen
MATH 200      4       0.7222          0.5157   0.5159
MATH 200      5       0.7222          0.5287   0.5107
COSC 111      0       0.5240          0.4639   0.3385
COSC 111      1       0.5517          0.4768   0.3609  <- chosen
COSC 111      2       0.5517          0.4898   0.3557
COSC 111      3       0.5517          0.5028   0.3506
COSC 111      4       0.5517          0.5157   0.3454
COSC 111      5       0.5517          0.5287   0.3402
MATH 221      0       0.7367          0.4639   0.5512
MATH 221      1       0.7697          0.4768   0.5790  <- chosen
MATH 221      2       0.7819          0.4898   0.5860
MATH 221      3       0.7865          0.5028   0.5854
MATH 221      4       0.7875          0.5157   0.5812
MATH 221      5       0.7883          0.5287   0.5768
plan: 5 h in total, E[stress next] 0.5287, EU 1.8289
```

Day 5 (2026-12-11), lambda 0.4
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 200      0       0.6532          0.5068   0.4504
MATH 200      1       0.6873          0.5087   0.4838  <- chosen
MATH 200      2       0.7059          0.5106   0.5017
MATH 200      3       0.7189          0.5125   0.5139
MATH 200      4       0.7222          0.5144   0.5164
MATH 200      5       0.7222          0.5163   0.5156
COSC 111      0       0.4812          0.5068   0.2785
COSC 111      1       0.5156          0.5087   0.3121
COSC 111      2       0.5364          0.5106   0.3321  <- chosen
COSC 111      3       0.5509          0.5125   0.3459
COSC 111      4       0.5545          0.5144   0.3488
COSC 111      5       0.5545          0.5163   0.3480
MATH 221      0       0.6662          0.5068   0.4635
MATH 221      1       0.7135          0.5087   0.5100
MATH 221      2       0.7444          0.5106   0.5401  <- chosen
MATH 221      3       0.7607          0.5125   0.5557
MATH 221      4       0.7721          0.5144   0.5664
MATH 221      5       0.7801          0.5163   0.5736
plan: 5 h in total, E[stress next] 0.5163, EU 1.7615
```

Day 6 (2026-12-12), lambda 0.4
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 200      0       0.6532          0.5295   0.4413
MATH 200      1       0.6766          0.5322   0.4637  <- chosen
MATH 200      2       0.6878          0.5349   0.4739
MATH 200      3       0.6956          0.5375   0.4806
MATH 200      4       0.7011          0.5384   0.4857
MATH 200      5       0.7049          0.5384   0.4896
COSC 111      0       0.5240          0.5295   0.3122
COSC 111      1       0.5517          0.5322   0.3388  <- chosen
COSC 111      2       0.5517          0.5349   0.3377
COSC 111      3       0.5517          0.5375   0.3367
COSC 111      4       0.5517          0.5384   0.3363
COSC 111      5       0.5517          0.5384   0.3363
MATH 221      0       0.6662          0.5295   0.4544
MATH 221      1       0.7135          0.5322   0.5006
MATH 221      2       0.7444          0.5349   0.5304
MATH 221      3       0.7607          0.5375   0.5457  <- chosen
MATH 221      4       0.7721          0.5384   0.5568
MATH 221      5       0.7801          0.5384   0.5648
plan: 5 h in total, E[stress next] 0.5384, EU 1.7736
```

Day 7 (2026-12-13), lambda 0.4
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 200      0       0.8031          0.5384   0.5878
MATH 200      1       0.8275          0.5384   0.6122
MATH 200      2       0.8361          0.5384   0.6207  <- chosen
MATH 200      3       0.8420          0.5384   0.6267
MATH 200      4       0.8462          0.5384   0.6309
MATH 200      5       0.8491          0.5384   0.6338
COSC 111      0       0.5199          0.5384   0.3046
COSC 111      1       0.5478          0.5384   0.3325  <- chosen
COSC 111      2       0.5478          0.5384   0.3325
COSC 111      3       0.5478          0.5384   0.3325
COSC 111      4       0.5478          0.5384   0.3325
COSC 111      5       0.5478          0.5384   0.3325
MATH 221      0       0.7198          0.5384   0.5044
MATH 221      1       0.7586          0.5384   0.5432
MATH 221      2       0.7820          0.5384   0.5667  <- chosen
MATH 221      3       0.7896          0.5384   0.5742
MATH 221      4       0.7896          0.5384   0.5742
MATH 221      5       0.7896          0.5384   0.5742
plan: 5 h in total, E[stress next] 0.5384, EU 1.9505
```

