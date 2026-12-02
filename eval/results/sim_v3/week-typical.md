# Week simulation: typical (simulated data, seed 0)

Three exams in 3 to 10 days, med mastery and study so far, coursework around the target, busy 09:00-18:00 with classes and work.

Lambda: balanced (1.0). Each night plans tomorrow from events dated before it; on a day with new morning evidence the day is re-planned on demand and that plan is followed. The `.ics` holds the week's final blocks.

| Day | Date | Days left | Study so far | Load now / base tomorrow | H (source) | Hours per course | Total | P(final>=t) at chosen hours | E[stress next] | Re-plan | Evidence revealed | Why the hours changed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2026-12-07 Mon | MATH 200 7 (d3_7), COSC 111 9 (gt7), MATH 221 14 (gt7) | MATH 200 med, COSC 111 med, MATH 221 unobserved | med / med | 5 (free/busy) | MATH 200 2, COSC 111 2, MATH 221 1 | 5 | MATH 200 0.692, COSC 111 0.495, MATH 221 0.757 | 0.538 | night + on demand, hours unchanged | MATH 221 module 4 graded: med; timer: COSC 111 2 h | - |
| 2 | 2026-12-08 Tue | MATH 200 6 (d3_7), COSC 111 8 (gt7), MATH 221 13 (gt7) | MATH 200 med, COSC 111 med, MATH 221 unobserved | high / med, tap low | 5 (free/busy) | MATH 200 2, COSC 111 2, MATH 221 1 | 5 | MATH 200 0.692, COSC 111 0.495, MATH 221 0.757 | 0.405 | night + on demand, hours unchanged | stress tap: low; new deadline due day 3; timer: MATH 200 2 h; timer: COSC 111 2 h | - |
| 3 | 2026-12-09 Wed | MATH 200 5 (d3_7), COSC 111 7 (d3_7), MATH 221 12 (gt7) | MATH 200 med, COSC 111 med, MATH 221 unobserved | med / low | 5 (free/busy) | MATH 200 2, COSC 111 2, MATH 221 1 | 5 | MATH 200 0.692, COSC 111 0.486, MATH 221 0.777 | 0.530 | night + on demand, hours unchanged | MATH 221 module 5 graded: high; timer: MATH 200 2 h; timer: COSC 111 2 h | - |
| 4 | 2026-12-10 Thu | MATH 200 4 (d3_7), COSC 111 6 (d3_7), MATH 221 11 (gt7) | MATH 200 med, COSC 111 high, MATH 221 unobserved | low / low, tap med | 5 (free/busy) | MATH 200 2, COSC 111 1, MATH 221 1 | 4 | MATH 200 0.692, COSC 111 0.537, MATH 221 0.758 | 0.516 | night + on demand, hours changed | COSC 111 module 4 graded: high; MATH 221 module 3 graded: med; stress tap: med; timer: MATH 221 1 h | COSC 111 2 to 1; evidence that differs from the day before: COSC 111 study_so_far med to high; COSC 111 mastery_4 unobserved to high; MATH 221 mastery_3 unobserved to med; load_now med to low; stress_now none to med |
| 5 | 2026-12-11 Fri | MATH 200 3 (d3_7), COSC 111 5 (d3_7), MATH 221 10 (gt7) | MATH 200 med, COSC 111 med, MATH 221 low | low / med | 5 (free/busy) | MATH 200 1, COSC 111 2, MATH 221 2 | 5 | MATH 200 0.674, COSC 111 0.522, MATH 221 0.732 | 0.516 | night + on demand, hours unchanged | MATH 221 module 6 graded: high; timer: MATH 200 1 h; timer: COSC 111 2 h; timer: MATH 221 2 h | MATH 200 2 to 1, COSC 111 1 to 2, MATH 221 1 to 2; evidence that differs from the day before: COSC 111 study_so_far high to med; MATH 221 study_so_far unobserved to low; MATH 221 mastery_6 unobserved to high; base_load_tomorrow low to med |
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
- on-demand plan: MATH 200 2, COSC 111 1, MATH 221 1; requests: PATCH 2
  - PATCH sim-typical-011 MATH 200: 2 h study 18:00-20:00
  - PATCH sim-typical-012 MATH 221: 1 h review 20:00-21:00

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

Day 1 (2026-12-07), lambda 1.0
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 200      0       0.6411          0.5295   0.1116
MATH 200      1       0.6739          0.5313   0.1426
MATH 200      2       0.6918          0.5331   0.1587  <- chosen
MATH 200      3       0.7044          0.5349   0.1695
MATH 200      4       0.7075          0.5366   0.1708
MATH 200      5       0.7075          0.5384   0.1691
COSC 111      0       0.4335          0.5295  -0.0961
COSC 111      1       0.4716          0.5313  -0.0597
COSC 111      2       0.4955          0.5331  -0.0376  <- chosen
COSC 111      3       0.5032          0.5349  -0.0317
COSC 111      4       0.5032          0.5366  -0.0335
COSC 111      5       0.5032          0.5384  -0.0352
MATH 221      0       0.7232          0.5295   0.1937
MATH 221      1       0.7575          0.5313   0.2262  <- chosen
MATH 221      2       0.7725          0.5331   0.2394
MATH 221      3       0.7785          0.5349   0.2436
MATH 221      4       0.7805          0.5366   0.2438
MATH 221      5       0.7818          0.5384   0.2434
plan: 5 h in total, E[stress next] 0.5384, EU 1.4064
```

Day 2 (2026-12-08), lambda 1.0
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 200      0       0.6411          0.3561   0.2851
MATH 200      1       0.6739          0.3658   0.3081
MATH 200      2       0.6918          0.3755   0.3163  <- chosen
MATH 200      3       0.7044          0.3853   0.3191
MATH 200      4       0.7075          0.3950   0.3124
MATH 200      5       0.7075          0.4048   0.3027
COSC 111      0       0.4335          0.3561   0.0774
COSC 111      1       0.4716          0.3658   0.1058
COSC 111      2       0.4955          0.3755   0.1199  <- chosen
COSC 111      3       0.5032          0.3853   0.1179
COSC 111      4       0.5032          0.3950   0.1082
COSC 111      5       0.5032          0.4048   0.0984
MATH 221      0       0.7232          0.3561   0.3671
MATH 221      1       0.7575          0.3658   0.3917  <- chosen
MATH 221      2       0.7725          0.3755   0.3970
MATH 221      3       0.7785          0.3853   0.3932
MATH 221      4       0.7805          0.3950   0.3854
MATH 221      5       0.7818          0.4048   0.3771
plan: 5 h in total, E[stress next] 0.4048, EU 1.5400
```

Day 3 (2026-12-09), lambda 1.0
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 200      0       0.6411          0.4788   0.1624
MATH 200      1       0.6739          0.4889   0.1850
MATH 200      2       0.6918          0.4991   0.1927  <- chosen
MATH 200      3       0.7044          0.5092   0.1951
MATH 200      4       0.7075          0.5194   0.1881
MATH 200      5       0.7075          0.5295   0.1779
COSC 111      0       0.4335          0.4788  -0.0453
COSC 111      1       0.4659          0.4889  -0.0230
COSC 111      2       0.4858          0.4991  -0.0133  <- chosen
COSC 111      3       0.4997          0.5092  -0.0095
COSC 111      4       0.5032          0.5194  -0.0162
COSC 111      5       0.5032          0.5295  -0.0264
MATH 221      0       0.7463          0.4788   0.2675
MATH 221      1       0.7772          0.4889   0.2883  <- chosen
MATH 221      2       0.7889          0.4991   0.2898
MATH 221      3       0.7933          0.5092   0.2841
MATH 221      4       0.7944          0.5194   0.2750
MATH 221      5       0.7952          0.5295   0.2657
plan: 5 h in total, E[stress next] 0.5295, EU 1.4253
```

Day 4 (2026-12-10), lambda 1.0
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 200      0       0.6411          0.4639   0.1772
MATH 200      1       0.6739          0.4768   0.1970
MATH 200      2       0.6918          0.4898   0.2020  <- chosen
MATH 200      3       0.7044          0.5028   0.2016
MATH 200      4       0.7075          0.5157   0.1917
MATH 200      5       0.7075          0.5287   0.1788
COSC 111      0       0.5102          0.4639   0.0463
COSC 111      1       0.5370          0.4768   0.0601  <- chosen
COSC 111      2       0.5370          0.4898   0.0472
COSC 111      3       0.5370          0.5028   0.0342
COSC 111      4       0.5370          0.5157   0.0213
COSC 111      5       0.5370          0.5287   0.0083
MATH 221      0       0.7248          0.4639   0.2609
MATH 221      1       0.7578          0.4768   0.2810  <- chosen
MATH 221      2       0.7700          0.4898   0.2802
MATH 221      3       0.7745          0.5028   0.2718
MATH 221      4       0.7756          0.5157   0.2599
MATH 221      5       0.7763          0.5287   0.2477
plan: 4 h in total, E[stress next] 0.5157, EU 1.4709
```

Day 5 (2026-12-11), lambda 1.0
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 200      0       0.6411          0.5068   0.1343
MATH 200      1       0.6739          0.5087   0.1652  <- chosen
MATH 200      2       0.6918          0.5106   0.1812
MATH 200      3       0.7044          0.5125   0.1918
MATH 200      4       0.7075          0.5144   0.1930
MATH 200      5       0.7075          0.5163   0.1911
COSC 111      0       0.4683          0.5068  -0.0384
COSC 111      1       0.5019          0.5087  -0.0068
COSC 111      2       0.5219          0.5106   0.0113  <- chosen
COSC 111      3       0.5360          0.5125   0.0235
COSC 111      4       0.5395          0.5144   0.0250
COSC 111      5       0.5395          0.5163   0.0231
MATH 221      0       0.6548          0.5068   0.1480
MATH 221      1       0.7018          0.5087   0.1931
MATH 221      2       0.7324          0.5106   0.2218  <- chosen
MATH 221      3       0.7488          0.5125   0.2363
MATH 221      4       0.7602          0.5144   0.2458
MATH 221      5       0.7682          0.5163   0.2519
plan: 5 h in total, E[stress next] 0.5163, EU 1.4119
```

Day 6 (2026-12-12), lambda 1.0
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 200      0       0.6411          0.5295   0.1116
MATH 200      1       0.6636          0.5322   0.1314  <- chosen
MATH 200      2       0.6744          0.5349   0.1395
MATH 200      3       0.6819          0.5375   0.1444
MATH 200      4       0.6872          0.5384   0.1488
MATH 200      5       0.6909          0.5384   0.1525
COSC 111      0       0.5102          0.5295  -0.0193
COSC 111      1       0.5370          0.5322   0.0048  <- chosen
COSC 111      2       0.5370          0.5349   0.0021
COSC 111      3       0.5370          0.5375  -0.0005
COSC 111      4       0.5370          0.5384  -0.0014
COSC 111      5       0.5370          0.5384  -0.0014
MATH 221      0       0.6548          0.5295   0.1253
MATH 221      1       0.7018          0.5322   0.1695
MATH 221      2       0.7324          0.5349   0.1976
MATH 221      3       0.7488          0.5375   0.2113  <- chosen
MATH 221      4       0.7602          0.5384   0.2218
MATH 221      5       0.7682          0.5384   0.2298
plan: 5 h in total, E[stress next] 0.5384, EU 1.4110
```

Day 7 (2026-12-13), lambda 1.0
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 200      0       0.7945          0.5384   0.2561
MATH 200      1       0.8161          0.5384   0.2777
MATH 200      2       0.8240          0.5384   0.2856  <- chosen
MATH 200      3       0.8296          0.5384   0.2912
MATH 200      4       0.8335          0.5384   0.2951
MATH 200      5       0.8362          0.5384   0.2978
COSC 111      0       0.5066          0.5384  -0.0318
COSC 111      1       0.5337          0.5384  -0.0047  <- chosen
COSC 111      2       0.5337          0.5384  -0.0047
COSC 111      3       0.5337          0.5384  -0.0047
COSC 111      4       0.5337          0.5384  -0.0047
COSC 111      5       0.5337          0.5384  -0.0047
MATH 221      0       0.7079          0.5384   0.1695
MATH 221      1       0.7466          0.5384   0.2082
MATH 221      2       0.7701          0.5384   0.2317  <- chosen
MATH 221      3       0.7777          0.5384   0.2393
MATH 221      4       0.7777          0.5384   0.2393
MATH 221      5       0.7777          0.5384   0.2393
plan: 5 h in total, E[stress next] 0.5384, EU 1.5895
```

