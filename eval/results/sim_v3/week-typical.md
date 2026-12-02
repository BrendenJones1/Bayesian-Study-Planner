# Week simulation: typical (simulated data, seed 0)

Three exams in 3 to 10 days, med mastery and study so far, coursework around the target, busy 09:00-18:00 with classes and work.

Lambda: balanced (0.4). Each night plans tomorrow from events dated before it; on a day with new morning evidence the day is re-planned on demand and that plan is followed. The `.ics` holds the week's final blocks.

| Day | Date | Days left | Study so far | Load now / base tomorrow | H (source) | Hours per course | Total | P(final>=t) at chosen hours | E[stress next] | Re-plan | Evidence revealed | Why the hours changed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2026-12-07 Mon | MATH 200 7 (d3_7), COSC 111 9 (gt7), MATH 221 14 (gt7) | MATH 200 med, COSC 111 med, MATH 221 unobserved | med / med | 5 (free/busy) | MATH 200 2, COSC 111 2, MATH 221 1 | 5 | MATH 200 0.692, COSC 111 0.495, MATH 221 0.757 | 0.538 | night + on demand, hours unchanged | MATH 221 module 4 graded: med; timer: COSC 111 2 h | - |
| 2 | 2026-12-08 Tue | MATH 200 6 (d3_7), COSC 111 8 (gt7), MATH 221 13 (gt7) | MATH 200 med, COSC 111 med, MATH 221 unobserved | high / med, tap low | 5 (free/busy) | MATH 200 2, COSC 111 2, MATH 221 1 | 5 | MATH 200 0.692, COSC 111 0.495, MATH 221 0.757 | 0.405 | night + on demand, hours unchanged | stress tap: low; new deadline due day 3; timer: MATH 200 2 h; timer: COSC 111 2 h | - |
| 3 | 2026-12-09 Wed | MATH 200 5 (d3_7), COSC 111 7 (d3_7), MATH 221 12 (gt7) | MATH 200 med, COSC 111 med, MATH 221 unobserved | med / low | 5 (free/busy) | MATH 200 2, COSC 111 2, MATH 221 1 | 5 | MATH 200 0.692, COSC 111 0.486, MATH 221 0.777 | 0.530 | night + on demand, hours unchanged | MATH 221 module 5 graded: high; timer: MATH 200 2 h; timer: COSC 111 2 h | - |
| 4 | 2026-12-10 Thu | MATH 200 4 (d3_7), COSC 111 6 (d3_7), MATH 221 11 (gt7) | MATH 200 med, COSC 111 high, MATH 221 unobserved | low / low, tap med | 5 (free/busy) | MATH 200 3, COSC 111 1, MATH 221 1 | 5 | MATH 200 0.704, COSC 111 0.537, MATH 221 0.758 | 0.529 | night + on demand, hours unchanged | COSC 111 module 4 graded: high; MATH 221 module 3 graded: med; stress tap: med; timer: MATH 221 1 h | MATH 200 2 to 3, COSC 111 2 to 1; evidence that differs from the day before: COSC 111 study_so_far med to high; COSC 111 mastery_4 unobserved to high; MATH 221 mastery_3 unobserved to med; load_now med to low; stress_now none to med |
| 5 | 2026-12-11 Fri | MATH 200 3 (d3_7), COSC 111 5 (d3_7), MATH 221 10 (gt7) | MATH 200 med, COSC 111 med, MATH 221 low | low / med | 5 (free/busy) | MATH 200 1, COSC 111 2, MATH 221 2 | 5 | MATH 200 0.674, COSC 111 0.522, MATH 221 0.732 | 0.516 | night + on demand, hours unchanged | MATH 221 module 6 graded: high; timer: MATH 200 1 h; timer: COSC 111 2 h; timer: MATH 221 2 h | MATH 200 3 to 1, COSC 111 1 to 2, MATH 221 1 to 2; evidence that differs from the day before: COSC 111 study_so_far high to med; MATH 221 study_so_far unobserved to low; MATH 221 mastery_6 unobserved to high; base_load_tomorrow low to med |
| 6 | 2026-12-12 Sat | MATH 200 2 (le2), COSC 111 4 (d3_7), MATH 221 9 (gt7) | MATH 200 med, COSC 111 high, MATH 221 low | med / med | 5 (free/busy) | MATH 200 1, COSC 111 1, MATH 221 3 | 5 | MATH 200 0.664, COSC 111 0.537, MATH 221 0.749 | 0.538 | night only | timer: MATH 200 1 h; timer: COSC 111 1 h; timer: MATH 221 3 h | COSC 111 2 to 1, MATH 221 2 to 3; evidence that differs from the day before: COSC 111 study_so_far med to high; load_now low to med |
| 7 | 2026-12-13 Sun | MATH 200 1 (le2), COSC 111 3 (d3_7), MATH 221 8 (gt7) | MATH 200 med, COSC 111 high, MATH 221 med | med / high | 5 (free/busy) | MATH 200 2, COSC 111 1, MATH 221 2 | 5 | MATH 200 0.824, COSC 111 0.534, MATH 221 0.770 | 0.538 | night + on demand, hours unchanged | MATH 200 module 4 graded: high; COSC 111 module 5 graded: low; timer: MATH 200 2 h; timer: COSC 111 1 h; timer: MATH 221 2 h | MATH 200 1 to 2, MATH 221 3 to 2; evidence that differs from the day before: MATH 200 mastery_4 unobserved to high; COSC 111 mastery_5 unobserved to low; MATH 221 study_so_far low to med; base_load_tomorrow med to high |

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
MATH 200      0       0.6411          0.5295   0.4293
MATH 200      1       0.6739          0.5313   0.4613
MATH 200      2       0.6918          0.5331   0.4786  <- chosen
MATH 200      3       0.7044          0.5349   0.4904
MATH 200      4       0.7075          0.5366   0.4928
MATH 200      5       0.7075          0.5384   0.4921
COSC 111      0       0.4335          0.5295   0.2217
COSC 111      1       0.4716          0.5313   0.2591
COSC 111      2       0.4955          0.5331   0.2822  <- chosen
COSC 111      3       0.5032          0.5349   0.2892
COSC 111      4       0.5032          0.5366   0.2885
COSC 111      5       0.5032          0.5384   0.2878
MATH 221      0       0.7232          0.5295   0.5114
MATH 221      1       0.7575          0.5313   0.5450  <- chosen
MATH 221      2       0.7725          0.5331   0.5593
MATH 221      3       0.7785          0.5349   0.5645
MATH 221      4       0.7805          0.5366   0.5658
MATH 221      5       0.7818          0.5384   0.5665
plan: 5 h in total, E[stress next] 0.5384, EU 1.7294
```

Day 2 (2026-12-08), lambda 0.4
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 200      0       0.6411          0.3561   0.4987
MATH 200      1       0.6739          0.3658   0.5276
MATH 200      2       0.6918          0.3755   0.5416  <- chosen
MATH 200      3       0.7044          0.3853   0.5503
MATH 200      4       0.7075          0.3950   0.5495
MATH 200      5       0.7075          0.4048   0.5456
COSC 111      0       0.4335          0.3561   0.2911
COSC 111      1       0.4716          0.3658   0.3253
COSC 111      2       0.4955          0.3755   0.3453  <- chosen
COSC 111      3       0.5032          0.3853   0.3491
COSC 111      4       0.5032          0.3950   0.3452
COSC 111      5       0.5032          0.4048   0.3413
MATH 221      0       0.7232          0.3561   0.5808
MATH 221      1       0.7575          0.3658   0.6112  <- chosen
MATH 221      2       0.7725          0.3755   0.6223
MATH 221      3       0.7785          0.3853   0.6244
MATH 221      4       0.7805          0.3950   0.6224
MATH 221      5       0.7818          0.4048   0.6199
plan: 5 h in total, E[stress next] 0.4048, EU 1.7829
```

Day 3 (2026-12-09), lambda 0.4
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 200      0       0.6411          0.4788   0.4496
MATH 200      1       0.6739          0.4889   0.4783
MATH 200      2       0.6918          0.4991   0.4922  <- chosen
MATH 200      3       0.7044          0.5092   0.5007
MATH 200      4       0.7075          0.5194   0.4997
MATH 200      5       0.7075          0.5295   0.4956
COSC 111      0       0.4335          0.4788   0.2420
COSC 111      1       0.4659          0.4889   0.2704
COSC 111      2       0.4858          0.4991   0.2862  <- chosen
COSC 111      3       0.4997          0.5092   0.2960
COSC 111      4       0.5032          0.5194   0.2954
COSC 111      5       0.5032          0.5295   0.2914
MATH 221      0       0.7463          0.4788   0.5548
MATH 221      1       0.7772          0.4889   0.5817  <- chosen
MATH 221      2       0.7889          0.4991   0.5893
MATH 221      3       0.7933          0.5092   0.5896
MATH 221      4       0.7944          0.5194   0.5867
MATH 221      5       0.7952          0.5295   0.5834
plan: 5 h in total, E[stress next] 0.5295, EU 1.7430
```

Day 4 (2026-12-10), lambda 0.4
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 200      0       0.6411          0.4639   0.4556
MATH 200      1       0.6739          0.4768   0.4831
MATH 200      2       0.6918          0.4898   0.4959
MATH 200      3       0.7044          0.5028   0.5033  <- chosen
MATH 200      4       0.7075          0.5157   0.5012
MATH 200      5       0.7075          0.5287   0.4960
COSC 111      0       0.5102          0.4639   0.3247
COSC 111      1       0.5370          0.4768   0.3462  <- chosen
COSC 111      2       0.5370          0.4898   0.3411
COSC 111      3       0.5370          0.5028   0.3359
COSC 111      4       0.5370          0.5157   0.3307
COSC 111      5       0.5370          0.5287   0.3255
MATH 221      0       0.7248          0.4639   0.5393
MATH 221      1       0.7578          0.4768   0.5671  <- chosen
MATH 221      2       0.7700          0.4898   0.5741
MATH 221      3       0.7745          0.5028   0.5734
MATH 221      4       0.7756          0.5157   0.5693
MATH 221      5       0.7763          0.5287   0.5649
plan: 5 h in total, E[stress next] 0.5287, EU 1.7877
```

Day 5 (2026-12-11), lambda 0.4
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 200      0       0.6411          0.5068   0.4384
MATH 200      1       0.6739          0.5087   0.4704  <- chosen
MATH 200      2       0.6918          0.5106   0.4876
MATH 200      3       0.7044          0.5125   0.4994
MATH 200      4       0.7075          0.5144   0.5017
MATH 200      5       0.7075          0.5163   0.5009
COSC 111      0       0.4683          0.5068   0.2656
COSC 111      1       0.5019          0.5087   0.2984
COSC 111      2       0.5219          0.5106   0.3177  <- chosen
COSC 111      3       0.5360          0.5125   0.3310
COSC 111      4       0.5395          0.5144   0.3337
COSC 111      5       0.5395          0.5163   0.3329
MATH 221      0       0.6548          0.5068   0.4521
MATH 221      1       0.7018          0.5087   0.4983
MATH 221      2       0.7324          0.5106   0.5282  <- chosen
MATH 221      3       0.7488          0.5125   0.5438
MATH 221      4       0.7602          0.5144   0.5545
MATH 221      5       0.7682          0.5163   0.5617
plan: 5 h in total, E[stress next] 0.5163, EU 1.7217
```

Day 6 (2026-12-12), lambda 0.4
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 200      0       0.6411          0.5295   0.4293
MATH 200      1       0.6636          0.5322   0.4507  <- chosen
MATH 200      2       0.6744          0.5349   0.4604
MATH 200      3       0.6819          0.5375   0.4669
MATH 200      4       0.6872          0.5384   0.4718
MATH 200      5       0.6909          0.5384   0.4755
COSC 111      0       0.5102          0.5295   0.2984
COSC 111      1       0.5370          0.5322   0.3241  <- chosen
COSC 111      2       0.5370          0.5349   0.3230
COSC 111      3       0.5370          0.5375   0.3220
COSC 111      4       0.5370          0.5384   0.3216
COSC 111      5       0.5370          0.5384   0.3216
MATH 221      0       0.6548          0.5295   0.4430
MATH 221      1       0.7018          0.5322   0.4889
MATH 221      2       0.7324          0.5349   0.5185
MATH 221      3       0.7488          0.5375   0.5338  <- chosen
MATH 221      4       0.7602          0.5384   0.5449
MATH 221      5       0.7682          0.5384   0.5529
plan: 5 h in total, E[stress next] 0.5384, EU 1.7340
```

Day 7 (2026-12-13), lambda 0.4
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 200      0       0.7945          0.5384   0.5792
MATH 200      1       0.8161          0.5384   0.6008
MATH 200      2       0.8240          0.5384   0.6087  <- chosen
MATH 200      3       0.8296          0.5384   0.6142
MATH 200      4       0.8335          0.5384   0.6181
MATH 200      5       0.8362          0.5384   0.6208
COSC 111      0       0.5066          0.5384   0.2913
COSC 111      1       0.5337          0.5384   0.3184  <- chosen
COSC 111      2       0.5337          0.5384   0.3184
COSC 111      3       0.5337          0.5384   0.3184
COSC 111      4       0.5337          0.5384   0.3184
COSC 111      5       0.5337          0.5384   0.3184
MATH 221      0       0.7079          0.5384   0.4925
MATH 221      1       0.7466          0.5384   0.5313
MATH 221      2       0.7701          0.5384   0.5547  <- chosen
MATH 221      3       0.7777          0.5384   0.5623
MATH 221      4       0.7777          0.5384   0.5623
MATH 221      5       0.7777          0.5384   0.5623
plan: 5 h in total, E[stress next] 0.5384, EU 1.9125
```

