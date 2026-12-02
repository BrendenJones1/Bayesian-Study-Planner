# Week simulation: typical (simulated data, seed 0)

Three exams in 3 to 10 days, med mastery and study so far, coursework around the target, busy 09:00-18:00 with classes and work.

Lambda: balanced (5.0). Each night plans tomorrow from events dated before it; on a day with new morning evidence the day is re-planned on demand and that plan is followed. The `.ics` holds the week's final blocks.

| Day | Date | Days left | Study so far | Load now / base tomorrow | H (source) | Hours per course | Total | P(final>=t) at chosen hours | E[stress next] | Re-plan | Evidence revealed | Why the hours changed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2026-12-07 Mon | MATH 200 7 (d3_7), COSC 111 9 (gt7), MATH 221 14 (gt7) | MATH 200 med, COSC 111 med, MATH 221 unobserved | med / med | 5 (free/busy) | MATH 200 2, COSC 111 2, MATH 221 1 | 5 | MATH 200 0.692, COSC 111 0.495, MATH 221 0.757 | 0.538 | night + on demand, hours unchanged | MATH 221 module 4 graded: med; timer: COSC 111 2 h | - |
| 2 | 2026-12-08 Tue | MATH 200 6 (d3_7), COSC 111 8 (gt7), MATH 221 13 (gt7) | MATH 200 med, COSC 111 med, MATH 221 unobserved | high / med, tap low | 5 (free/busy) | MATH 200 0, COSC 111 0, MATH 221 0 | 0 | MATH 200 0.641, COSC 111 0.433, MATH 221 0.723 | 0.356 | night + on demand, hours unchanged | stress tap: low; new deadline due day 3 | MATH 200 2 to 0, COSC 111 2 to 0, MATH 221 1 to 0; evidence that differs from the day before: load_now med to high; stress_now none to low |
| 3 | 2026-12-09 Wed | MATH 200 5 (d3_7), COSC 111 7 (d3_7), MATH 221 12 (gt7) | MATH 200 med, COSC 111 med, MATH 221 unobserved | med / low | 5 (free/busy) | MATH 200 0, COSC 111 0, MATH 221 0 | 0 | MATH 200 0.641, COSC 111 0.433, MATH 221 0.717 | 0.479 | night + on demand, hours unchanged | MATH 221 module 5 graded: med | - |
| 4 | 2026-12-10 Thu | MATH 200 4 (d3_7), COSC 111 6 (d3_7), MATH 221 11 (gt7) | MATH 200 med, COSC 111 med, MATH 221 unobserved | low / low | 5 (free/busy) | MATH 200 0, COSC 111 0, MATH 221 0 | 0 | MATH 200 0.641, COSC 111 0.468, MATH 221 0.725 | 0.454 | night + on demand, hours unchanged | COSC 111 module 4 graded: high; MATH 221 module 3 graded: high | - |
| 5 | 2026-12-11 Fri | MATH 200 3 (d3_7), COSC 111 5 (d3_7), MATH 221 10 (gt7) | MATH 200 low, COSC 111 med, MATH 221 unobserved | low / med | 5 (free/busy) | MATH 200 2, COSC 111 2, MATH 221 1 | 5 | MATH 200 0.629, COSC 111 0.522, MATH 221 0.763 | 0.516 | night + on demand, hours unchanged | MATH 221 module 6 graded: high; timer: MATH 200 2 h; timer: COSC 111 2 h; timer: MATH 221 1 h | MATH 200 0 to 2, COSC 111 0 to 2, MATH 221 0 to 1; evidence that differs from the day before: MATH 200 study_so_far med to low; MATH 221 mastery_6 unobserved to high; base_load_tomorrow low to med |
| 6 | 2026-12-12 Sat | MATH 200 2 (le2), COSC 111 4 (d3_7), MATH 221 9 (gt7) | MATH 200 med, COSC 111 med, MATH 221 low | med / med | 5 (free/busy) | MATH 200 1, COSC 111 2, MATH 221 2 | 5 | MATH 200 0.664, COSC 111 0.522, MATH 221 0.732 | 0.538 | night only | timer: COSC 111 2 h | MATH 200 2 to 1, MATH 221 1 to 2; evidence that differs from the day before: MATH 200 study_so_far low to med; MATH 221 study_so_far unobserved to low; load_now low to med |
| 7 | 2026-12-13 Sun | MATH 200 1 (le2), COSC 111 3 (d3_7), MATH 221 8 (gt7) | MATH 200 med, COSC 111 med, MATH 221 low | med / high | 5 (free/busy) | MATH 200 1, COSC 111 2, MATH 221 2 | 5 | MATH 200 0.594, COSC 111 0.525, MATH 221 0.732 | 0.538 | night + on demand, hours unchanged | MATH 200 module 4 graded: low; COSC 111 module 5 graded: high; new deadline due day 10; timer: MATH 200 1 h; timer: COSC 111 2 h; timer: MATH 221 2 h | - |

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
- night plan: MATH 200 2, COSC 111 2, MATH 221 1; requests: POST 3
  - POST sim-typical-004 MATH 221: 1 h review 08:00-09:00
  - POST sim-typical-005 MATH 200: 2 h study 18:00-20:00
  - POST sim-typical-006 COSC 111: 2 h study 20:00-22:00
- on-demand plan: MATH 200 2, COSC 111 2, MATH 221 1; requests: no requests

**Day 6 (2026-12-12)**
- night plan: MATH 200 1, COSC 111 2, MATH 221 2; requests: POST 3
  - POST sim-typical-007 MATH 200: 1 h review 08:00-09:00
  - POST sim-typical-008 COSC 111: 2 h study 18:00-20:00
  - POST sim-typical-009 MATH 221: 2 h study 20:00-22:00

**Day 7 (2026-12-13)**
- night plan: MATH 200 1, COSC 111 2, MATH 221 2; requests: POST 3
  - POST sim-typical-010 MATH 200: 1 h review 08:00-09:00
  - POST sim-typical-011 COSC 111: 2 h study 18:00-20:00
  - POST sim-typical-012 MATH 221: 2 h study 20:00-22:00
- on-demand plan: MATH 200 1, COSC 111 2, MATH 221 2; requests: no requests

## EU tables of the plan followed each day

Day 1 (2026-12-07), lambda 5.0
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 200      0       0.6411          0.5295  -2.0066
MATH 200      1       0.6739          0.5313  -1.9827
MATH 200      2       0.6918          0.5331  -1.9736  <- chosen
MATH 200      3       0.7044          0.5349  -1.9699
MATH 200      4       0.7075          0.5366  -1.9757
MATH 200      5       0.7075          0.5384  -1.9846
COSC 111      0       0.4335          0.5295  -2.2142
COSC 111      1       0.4716          0.5313  -2.1850
COSC 111      2       0.4955          0.5331  -2.1700  <- chosen
COSC 111      3       0.5032          0.5349  -2.1711
COSC 111      4       0.5032          0.5366  -2.1800
COSC 111      5       0.5032          0.5384  -2.1889
MATH 221      0       0.7232          0.5295  -1.9245
MATH 221      1       0.7575          0.5313  -1.8991  <- chosen
MATH 221      2       0.7725          0.5331  -1.8929
MATH 221      3       0.7785          0.5349  -1.8958
MATH 221      4       0.7805          0.5366  -1.9027
MATH 221      5       0.7818          0.5384  -1.9102
plan: 5 h in total, E[stress next] 0.5384, EU -0.7473
```

Day 2 (2026-12-08), lambda 5.0
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 200      0       0.6411          0.3561  -1.1392  <- chosen
MATH 200      1       0.6739          0.3658  -1.1551
MATH 200      2       0.6918          0.3755  -1.1859
MATH 200      3       0.7044          0.3853  -1.2220
MATH 200      4       0.7075          0.3950  -1.2676
MATH 200      5       0.7075          0.4048  -1.3163
COSC 111      0       0.4335          0.3561  -1.3468  <- chosen
COSC 111      1       0.4716          0.3658  -1.3574
COSC 111      2       0.4955          0.3755  -1.3822
COSC 111      3       0.5032          0.3853  -1.4232
COSC 111      4       0.5032          0.3950  -1.4719
COSC 111      5       0.5032          0.4048  -1.5206
MATH 221      0       0.7232          0.3561  -1.0571  <- chosen
MATH 221      1       0.7575          0.3658  -1.0715
MATH 221      2       0.7725          0.3755  -1.1052
MATH 221      3       0.7785          0.3853  -1.1479
MATH 221      4       0.7805          0.3950  -1.1947
MATH 221      5       0.7818          0.4048  -1.2420
plan: 0 h in total, E[stress next] 0.3561, EU 0.0175
```

Day 3 (2026-12-09), lambda 5.0
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 200      0       0.6411          0.4788  -1.7527  <- chosen
MATH 200      1       0.6739          0.4889  -1.7707
MATH 200      2       0.6918          0.4991  -1.8036
MATH 200      3       0.7044          0.5092  -1.8418
MATH 200      4       0.7075          0.5194  -1.8895
MATH 200      5       0.7075          0.5295  -1.9403
COSC 111      0       0.4335          0.4788  -1.9603  <- chosen
COSC 111      1       0.4659          0.4889  -1.9786
COSC 111      2       0.4858          0.4991  -2.0095
COSC 111      3       0.4997          0.5092  -2.0464
COSC 111      4       0.5032          0.5194  -2.0938
COSC 111      5       0.5032          0.5295  -2.1445
MATH 221      0       0.7165          0.4788  -1.6773  <- chosen
MATH 221      1       0.7514          0.4889  -1.6932
MATH 221      2       0.7665          0.4991  -1.7289
MATH 221      3       0.7724          0.5092  -1.7737
MATH 221      4       0.7742          0.5194  -1.8227
MATH 221      5       0.7755          0.5295  -1.8722
plan: 0 h in total, E[stress next] 0.4788, EU -0.6026
```

Day 4 (2026-12-10), lambda 5.0
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 200      0       0.6411          0.4541  -1.6296  <- chosen
MATH 200      1       0.6739          0.4647  -1.6495
MATH 200      2       0.6918          0.4752  -1.6842
MATH 200      3       0.7044          0.4857  -1.7243
MATH 200      4       0.7075          0.4963  -1.7738
MATH 200      5       0.7075          0.5068  -1.8265
COSC 111      0       0.4683          0.4541  -1.8024  <- chosen
COSC 111      1       0.5019          0.4647  -1.8215
COSC 111      2       0.5219          0.4752  -1.8541
COSC 111      3       0.5360          0.4857  -1.8927
COSC 111      4       0.5395          0.4963  -1.9418
COSC 111      5       0.5395          0.5068  -1.9945
MATH 221      0       0.7248          0.4541  -1.5459  <- chosen
MATH 221      1       0.7578          0.4647  -1.5656
MATH 221      2       0.7700          0.4752  -1.6060
MATH 221      3       0.7745          0.4857  -1.6541
MATH 221      4       0.7756          0.4963  -1.7057
MATH 221      5       0.7763          0.5068  -1.7576
plan: 0 h in total, E[stress next] 0.4541, EU -0.4364
```

Day 5 (2026-12-11), lambda 5.0
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 200      0       0.5595          0.5068  -1.9744
MATH 200      1       0.6005          0.5087  -1.9430
MATH 200      2       0.6292          0.5106  -1.9239  <- chosen
MATH 200      3       0.6444          0.5125  -1.9182
MATH 200      4       0.6535          0.5144  -1.9186
MATH 200      5       0.6600          0.5163  -1.9217
COSC 111      0       0.4683          0.5068  -2.0656
COSC 111      1       0.5019          0.5087  -2.0416
COSC 111      2       0.5219          0.5106  -2.0311  <- chosen
COSC 111      3       0.5360          0.5125  -2.0266
COSC 111      4       0.5395          0.5144  -2.0327
COSC 111      5       0.5395          0.5163  -2.0422
MATH 221      0       0.7314          0.5068  -1.8025
MATH 221      1       0.7628          0.5087  -1.7807  <- chosen
MATH 221      2       0.7725          0.5106  -1.7805
MATH 221      3       0.7760          0.5125  -1.7866
MATH 221      4       0.7765          0.5144  -1.7956
MATH 221      5       0.7770          0.5163  -1.8047
plan: 5 h in total, E[stress next] 0.5163, EU -0.6677
```

Day 6 (2026-12-12), lambda 5.0
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 200      0       0.6411          0.5295  -2.0066
MATH 200      1       0.6636          0.5322  -1.9974  <- chosen
MATH 200      2       0.6744          0.5349  -1.9999
MATH 200      3       0.6819          0.5375  -2.0057
MATH 200      4       0.6872          0.5384  -2.0048
MATH 200      5       0.6909          0.5384  -2.0012
COSC 111      0       0.4683          0.5295  -2.1794
COSC 111      1       0.5019          0.5322  -2.1591
COSC 111      2       0.5219          0.5349  -2.1524  <- chosen
COSC 111      3       0.5360          0.5375  -2.1516
COSC 111      4       0.5395          0.5384  -2.1526
COSC 111      5       0.5395          0.5384  -2.1526
MATH 221      0       0.6548          0.5295  -1.9929
MATH 221      1       0.7018          0.5322  -1.9593
MATH 221      2       0.7324          0.5349  -1.9419  <- chosen
MATH 221      3       0.7488          0.5375  -1.9388
MATH 221      4       0.7602          0.5384  -1.9318
MATH 221      5       0.7682          0.5384  -1.9238
plan: 5 h in total, E[stress next] 0.5384, EU -0.7740
```

Day 7 (2026-12-13), lambda 5.0
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 200      0       0.5711          0.5384  -2.1210
MATH 200      1       0.5940          0.5384  -2.0981  <- chosen
MATH 200      2       0.6060          0.5384  -2.0860
MATH 200      3       0.6145          0.5384  -2.0776
MATH 200      4       0.6204          0.5384  -2.0716
MATH 200      5       0.6245          0.5384  -2.0675
COSC 111      0       0.4721          0.5384  -2.2199
COSC 111      1       0.5055          0.5384  -2.1866
COSC 111      2       0.5253          0.5384  -2.1667  <- chosen
COSC 111      3       0.5392          0.5384  -2.1528
COSC 111      4       0.5426          0.5384  -2.1494
COSC 111      5       0.5426          0.5384  -2.1494
MATH 221      0       0.6548          0.5384  -2.0372
MATH 221      1       0.7018          0.5384  -1.9903
MATH 221      2       0.7324          0.5384  -1.9596  <- chosen
MATH 221      3       0.7488          0.5384  -1.9433
MATH 221      4       0.7602          0.5384  -1.9318
MATH 221      5       0.7682          0.5384  -1.9238
plan: 5 h in total, E[stress next] 0.5384, EU -0.8403
```

