# Week simulation: typical (simulated data, seed 0)

Three exams in 3 to 10 days, med mastery and study so far, coursework around the target, busy 09:00-18:00 with classes and work.

Lambda: balanced (5.0). Each night plans tomorrow from events dated before it; on a day with new morning evidence the day is re-planned on demand and that plan is followed. The `.ics` holds the week's final blocks.

| Day | Date | Days left | Study so far | Load now / base tomorrow | H (source) | Hours per course | Total | P(final>=t) at chosen hours | E[stress next] | Re-plan | Evidence revealed | Why the hours changed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2026-12-07 Mon | MATH 200 7 (d3_7), COSC 111 9 (gt7), MATH 221 14 (gt7) | MATH 200 med, COSC 111 med, MATH 221 unobserved | med / med | 5 (free/busy) | MATH 200 2, COSC 111 2, MATH 221 1 | 5 | MATH 200 0.712, COSC 111 0.480, MATH 221 0.776 | 0.538 | night + on demand, hours unchanged | MATH 221 module 4 graded: med; timer: COSC 111 2 h | - |
| 2 | 2026-12-08 Tue | MATH 200 6 (d3_7), COSC 111 8 (gt7), MATH 221 13 (gt7) | MATH 200 med, COSC 111 med, MATH 221 unobserved | high / med, tap low | 5 (free/busy) | MATH 200 0, COSC 111 0, MATH 221 0 | 0 | MATH 200 0.684, COSC 111 0.442, MATH 221 0.760 | 0.356 | night + on demand, hours unchanged | stress tap: low; new deadline due day 3 | MATH 200 2 to 0, COSC 111 2 to 0, MATH 221 1 to 0; evidence that differs from the day before: load_now med to high; stress_now none to low |
| 3 | 2026-12-09 Wed | MATH 200 5 (d3_7), COSC 111 7 (d3_7), MATH 221 12 (gt7) | MATH 200 med, COSC 111 med, MATH 221 unobserved | med / low | 5 (free/busy) | MATH 200 0, COSC 111 0, MATH 221 0 | 0 | MATH 200 0.684, COSC 111 0.442, MATH 221 0.751 | 0.479 | night + on demand, hours unchanged | MATH 221 module 5 graded: med | - |
| 4 | 2026-12-10 Thu | MATH 200 4 (d3_7), COSC 111 6 (d3_7), MATH 221 11 (gt7) | MATH 200 med, COSC 111 med, MATH 221 unobserved | low / low | 5 (free/busy) | MATH 200 0, COSC 111 0, MATH 221 0 | 0 | MATH 200 0.684, COSC 111 0.481, MATH 221 0.754 | 0.454 | night + on demand, hours unchanged | COSC 111 module 4 graded: high; MATH 221 module 3 graded: high | - |
| 5 | 2026-12-11 Fri | MATH 200 3 (d3_7), COSC 111 5 (d3_7), MATH 221 10 (gt7) | MATH 200 low, COSC 111 med, MATH 221 unobserved | low / med | 5 (free/busy) | MATH 200 0, COSC 111 3, MATH 221 1 | 4 | MATH 200 0.653, COSC 111 0.528, MATH 221 0.773 | 0.514 | night + on demand, hours unchanged | MATH 221 module 6 graded: high; timer: COSC 111 3 h; timer: MATH 221 1 h | COSC 111 0 to 3, MATH 221 0 to 1; evidence that differs from the day before: MATH 200 study_so_far med to low; MATH 221 mastery_6 unobserved to high; base_load_tomorrow low to med |
| 6 | 2026-12-12 Sat | MATH 200 2 (le2), COSC 111 4 (d3_7), MATH 221 9 (gt7) | MATH 200 low, COSC 111 med, MATH 221 low | med / med | 5 (free/busy) | MATH 200 0, COSC 111 3, MATH 221 2 | 5 | MATH 200 0.653, COSC 111 0.528, MATH 221 0.751 | 0.538 | night only | none | MATH 221 1 to 2; evidence that differs from the day before: MATH 221 study_so_far unobserved to low; load_now low to med |
| 7 | 2026-12-13 Sun | MATH 200 1 (le2), COSC 111 3 (d3_7), MATH 221 8 (gt7) | MATH 200 low, COSC 111 med, MATH 221 low | med / high | 5 (free/busy) | MATH 200 0, COSC 111 3, MATH 221 2 | 5 | MATH 200 0.597, COSC 111 0.528, MATH 221 0.751 | 0.538 | night + on demand, hours unchanged | MATH 200 module 4 graded: low; COSC 111 module 5 graded: high; timer: COSC 111 3 h; timer: MATH 221 2 h | - |

## Calendar requests

**Day 1 (2026-12-07)**
- night plan: MATH 200 2, COSC 111 2, MATH 221 1; requests: POST 3
  - POST sim-typical-001 MATH 221: 1 h review 08:00-09:00
  - POST sim-typical-002 MATH 200: 2 h study 18:00-20:00
  - POST sim-typical-003 COSC 111: 2 h study 20:00-22:00
- on-demand plan: MATH 200 2, COSC 111 2, MATH 221 1; requests: no requests

**Day 2 (2026-12-08)**
- night plan: MATH 200 0, COSC 111 0, MATH 221 0; requests: no requests
- on-demand plan: MATH 200 0, COSC 111 0, MATH 221 0; requests: no requests

**Day 3 (2026-12-09)**
- night plan: MATH 200 0, COSC 111 0, MATH 221 0; requests: no requests
- on-demand plan: MATH 200 0, COSC 111 0, MATH 221 0; requests: no requests

**Day 4 (2026-12-10)**
- night plan: MATH 200 0, COSC 111 0, MATH 221 0; requests: no requests
- on-demand plan: MATH 200 0, COSC 111 0, MATH 221 0; requests: no requests

**Day 5 (2026-12-11)**
- night plan: MATH 200 0, COSC 111 3, MATH 221 1; requests: POST 2
  - POST sim-typical-004 MATH 221: 1 h review 08:00-09:00
  - POST sim-typical-005 COSC 111: 3 h study 18:00-21:00
- on-demand plan: MATH 200 0, COSC 111 3, MATH 221 1; requests: no requests

**Day 6 (2026-12-12)**
- night plan: MATH 200 0, COSC 111 3, MATH 221 2; requests: POST 3
  - POST sim-typical-006 MATH 221: 1 h study 08:00-09:00
  - POST sim-typical-007 COSC 111: 3 h study 18:00-21:00
  - POST sim-typical-008 MATH 221: 1 h study 21:00-22:00

**Day 7 (2026-12-13)**
- night plan: MATH 200 0, COSC 111 3, MATH 221 2; requests: POST 3
  - POST sim-typical-009 MATH 221: 1 h study 08:00-09:00
  - POST sim-typical-010 COSC 111: 3 h study 18:00-21:00
  - POST sim-typical-011 MATH 221: 1 h study 21:00-22:00
- on-demand plan: MATH 200 0, COSC 111 3, MATH 221 2; requests: no requests

## EU tables of the plan followed each day

Day 1 (2026-12-07), lambda 5.0
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 200      0       0.6840          0.5295  -1.9637
MATH 200      1       0.6963          0.5313  -1.9603
MATH 200      2       0.7122          0.5331  -1.9532  <- chosen
MATH 200      3       0.7234          0.5349  -1.9509
MATH 200      4       0.7261          0.5366  -1.9570
MATH 200      5       0.7261          0.5384  -1.9659
COSC 111      0       0.4419          0.5295  -2.2058
COSC 111      1       0.4593          0.5313  -2.1972
COSC 111      2       0.4798          0.5331  -2.1856  <- chosen
COSC 111      3       0.4864          0.5349  -2.1879
COSC 111      4       0.4864          0.5366  -2.1968
COSC 111      5       0.4864          0.5384  -2.2056
MATH 221      0       0.7604          0.5295  -1.8873
MATH 221      1       0.7757          0.5313  -1.8809  <- chosen
MATH 221      2       0.7840          0.5331  -1.8814
MATH 221      3       0.7882          0.5349  -1.8861
MATH 221      4       0.7896          0.5366  -1.8936
MATH 221      5       0.7905          0.5384  -1.9015
plan: 5 h in total, E[stress next] 0.5384, EU -0.7243
```

Day 2 (2026-12-08), lambda 5.0
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 200      0       0.6840          0.3561  -1.0963  <- chosen
MATH 200      1       0.6963          0.3658  -1.1327
MATH 200      2       0.7122          0.3755  -1.1655
MATH 200      3       0.7234          0.3853  -1.2030
MATH 200      4       0.7261          0.3950  -1.2490
MATH 200      5       0.7261          0.4048  -1.2977
COSC 111      0       0.4419          0.3561  -1.3384  <- chosen
COSC 111      1       0.4593          0.3658  -1.3697
COSC 111      2       0.4798          0.3755  -1.3979
COSC 111      3       0.4864          0.3853  -1.4400
COSC 111      4       0.4864          0.3950  -1.4887
COSC 111      5       0.4864          0.4048  -1.5374
MATH 221      0       0.7604          0.3561  -1.0199  <- chosen
MATH 221      1       0.7757          0.3658  -1.0533
MATH 221      2       0.7840          0.3755  -1.0937
MATH 221      3       0.7882          0.3853  -1.1382
MATH 221      4       0.7896          0.3950  -1.1855
MATH 221      5       0.7905          0.4048  -1.2333
plan: 0 h in total, E[stress next] 0.3561, EU 0.1061
```

Day 3 (2026-12-09), lambda 5.0
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 200      0       0.6840          0.4788  -1.7098  <- chosen
MATH 200      1       0.6963          0.4889  -1.7483
MATH 200      2       0.7122          0.4991  -1.7832
MATH 200      3       0.7234          0.5092  -1.8228
MATH 200      4       0.7261          0.5194  -1.8708
MATH 200      5       0.7261          0.5295  -1.9216
COSC 111      0       0.4419          0.4788  -1.9519  <- chosen
COSC 111      1       0.4545          0.4889  -1.9901
COSC 111      2       0.4715          0.4991  -2.0238
COSC 111      3       0.4835          0.5092  -2.0627
COSC 111      4       0.4864          0.5194  -2.1105
COSC 111      5       0.4864          0.5295  -2.1613
MATH 221      0       0.7512          0.4788  -1.6426  <- chosen
MATH 221      1       0.7670          0.4889  -1.6776
MATH 221      2       0.7757          0.4991  -1.7197
MATH 221      3       0.7799          0.5092  -1.7663
MATH 221      4       0.7811          0.5194  -1.8158
MATH 221      5       0.7820          0.5295  -1.8657
plan: 0 h in total, E[stress next] 0.4788, EU -0.5166
```

Day 4 (2026-12-10), lambda 5.0
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 200      0       0.6840          0.4541  -1.5867  <- chosen
MATH 200      1       0.6963          0.4647  -1.6271
MATH 200      2       0.7122          0.4752  -1.6638
MATH 200      3       0.7234          0.4857  -1.7053
MATH 200      4       0.7261          0.4963  -1.7552
MATH 200      5       0.7261          0.5068  -1.8078
COSC 111      0       0.4812          0.4541  -1.7895  <- chosen
COSC 111      1       0.4950          0.4647  -1.8284
COSC 111      2       0.5145          0.4752  -1.8615
COSC 111      3       0.5282          0.4857  -1.9005
COSC 111      4       0.5316          0.4963  -1.9497
COSC 111      5       0.5316          0.5068  -2.0024
MATH 221      0       0.7539          0.4541  -1.5168  <- chosen
MATH 221      1       0.7704          0.4647  -1.5529
MATH 221      2       0.7780          0.4752  -1.5980
MATH 221      3       0.7812          0.4857  -1.6474
MATH 221      4       0.7820          0.4963  -1.6994
MATH 221      5       0.7825          0.5068  -1.7515
plan: 0 h in total, E[stress next] 0.4541, EU -0.3516
```

Day 5 (2026-12-11), lambda 5.0
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 200      0       0.6526          0.5068  -1.8814  <- chosen
MATH 200      1       0.6518          0.5087  -1.8917
MATH 200      2       0.6513          0.5106  -1.9018
MATH 200      3       0.6593          0.5125  -1.9033
MATH 200      4       0.6674          0.5144  -1.9047
MATH 200      5       0.6731          0.5163  -1.9086
COSC 111      0       0.4812          0.5068  -2.0527
COSC 111      1       0.4950          0.5087  -2.0485
COSC 111      2       0.5145          0.5106  -2.0385
COSC 111      3       0.5282          0.5125  -2.0344  <- chosen
COSC 111      4       0.5316          0.5144  -2.0406
COSC 111      5       0.5316          0.5163  -2.0501
MATH 221      0       0.7563          0.5068  -1.7777
MATH 221      1       0.7733          0.5087  -1.7702  <- chosen
MATH 221      2       0.7796          0.5106  -1.7734
MATH 221      3       0.7821          0.5125  -1.7805
MATH 221      4       0.7825          0.5144  -1.7896
MATH 221      5       0.7828          0.5163  -1.7989
plan: 4 h in total, E[stress next] 0.5144, EU -0.6181
```

Day 6 (2026-12-12), lambda 5.0
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 200      0       0.6526          0.5295  -1.9951  <- chosen
MATH 200      1       0.6521          0.5322  -2.0089
MATH 200      2       0.6518          0.5349  -2.0225
MATH 200      3       0.6516          0.5375  -2.0360
MATH 200      4       0.6514          0.5384  -2.0406
MATH 200      5       0.6513          0.5384  -2.0407
COSC 111      0       0.4812          0.5295  -2.1665
COSC 111      1       0.4950          0.5322  -2.1660
COSC 111      2       0.5145          0.5349  -2.1598
COSC 111      3       0.5282          0.5375  -2.1594  <- chosen
COSC 111      4       0.5316          0.5384  -2.1605
COSC 111      5       0.5316          0.5384  -2.1605
MATH 221      0       0.7360          0.5295  -1.9117
MATH 221      1       0.7435          0.5322  -1.9175
MATH 221      2       0.7512          0.5349  -1.9231  <- chosen
MATH 221      3       0.7625          0.5375  -1.9251
MATH 221      4       0.7705          0.5384  -1.9216
MATH 221      5       0.7760          0.5384  -1.9160
plan: 5 h in total, E[stress next] 0.5384, EU -0.7600
```

Day 7 (2026-12-13), lambda 5.0
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 200      0       0.5967          0.5384  -2.0953  <- chosen
MATH 200      1       0.5955          0.5384  -2.0965
MATH 200      2       0.5947          0.5384  -2.0973
MATH 200      3       0.5941          0.5384  -2.0979
MATH 200      4       0.5937          0.5384  -2.0983
MATH 200      5       0.5934          0.5384  -2.0986
COSC 111      0       0.4812          0.5384  -2.2108
COSC 111      1       0.4950          0.5384  -2.1970
COSC 111      2       0.5145          0.5384  -2.1775
COSC 111      3       0.5282          0.5384  -2.1638  <- chosen
COSC 111      4       0.5316          0.5384  -2.1605
COSC 111      5       0.5316          0.5384  -2.1605
MATH 221      0       0.7360          0.5384  -1.9560
MATH 221      1       0.7435          0.5384  -1.9486
MATH 221      2       0.7512          0.5384  -1.9408  <- chosen
MATH 221      3       0.7625          0.5384  -1.9295
MATH 221      4       0.7705          0.5384  -1.9216
MATH 221      5       0.7760          0.5384  -1.9160
plan: 5 h in total, E[stress next] 0.5384, EU -0.8159
```

