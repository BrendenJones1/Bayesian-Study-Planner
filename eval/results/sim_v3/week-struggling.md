# Week simulation: struggling (simulated data, seed 0)

Three exams in 4 to 9 days, mostly low mastery, little study so far, coursework near or below the target, two assignments due in the next two days.

Lambda: balanced (5.0). Each night plans tomorrow from events dated before it; on a day with new morning evidence the day is re-planned on demand and that plan is followed. The `.ics` holds the week's final blocks.

| Day | Date | Days left | Study so far | Load now / base tomorrow | H (source) | Hours per course | Total | P(final>=t) at chosen hours | E[stress next] | Re-plan | Evidence revealed | Why the hours changed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2026-12-07 Mon | MATH 100 7 (d3_7), CHEM 121 9 (gt7), ECON 101 12 (gt7) | MATH 100 low, CHEM 121 low, ECON 101 unobserved | high / med, tap high | 6 (manual hours) | MATH 100 2, CHEM 121 2, ECON 101 2 | 6 | MATH 100 0.391, CHEM 121 0.743, ECON 101 0.689 | 0.713 | night + on demand, hours unchanged | stress tap: high; ECON 101 module 4 graded: med; timer: CHEM 121 2 h | - |
| 2 | 2026-12-08 Tue | MATH 100 6 (d3_7), CHEM 121 8 (gt7), ECON 101 11 (gt7) | MATH 100 low, CHEM 121 low, ECON 101 unobserved | high / med, tap low | 6 (manual hours) | MATH 100 0, CHEM 121 0, ECON 101 0 | 0 | MATH 100 0.328, CHEM 121 0.665, ECON 101 0.617 | 0.356 | night + on demand, hours unchanged | stress tap: low; new deadline due day 3 | MATH 100 2 to 0, CHEM 121 2 to 0, ECON 101 2 to 0; evidence that differs from the day before: stress_now high to low |
| 3 | 2026-12-09 Wed | MATH 100 5 (d3_7), CHEM 121 7 (d3_7), ECON 101 10 (gt7) | MATH 100 low, CHEM 121 low, ECON 101 unobserved | med / low | 6 (manual hours) | MATH 100 0, CHEM 121 0, ECON 101 0 | 0 | MATH 100 0.328, CHEM 121 0.665, ECON 101 0.667 | 0.479 | night + on demand, hours unchanged | ECON 101 module 5 graded: med | - |
| 4 | 2026-12-10 Thu | MATH 100 4 (d3_7), CHEM 121 6 (d3_7), ECON 101 9 (gt7) | MATH 100 low, CHEM 121 low, ECON 101 unobserved | low / low | 6 (manual hours) | MATH 100 0, CHEM 121 0, ECON 101 0 | 0 | MATH 100 0.475, CHEM 121 0.735, ECON 101 0.667 | 0.454 | night + on demand, hours unchanged | MATH 100 module 5 graded: high; CHEM 121 module 4 graded: high | - |
| 5 | 2026-12-11 Fri | MATH 100 3 (d3_7), CHEM 121 5 (d3_7), ECON 101 8 (gt7) | MATH 100 low, CHEM 121 low, ECON 101 unobserved | low / med | 6 (manual hours) | MATH 100 2, CHEM 121 2, ECON 101 2 | 6 | MATH 100 0.550, CHEM 121 0.796, ECON 101 0.745 | 0.516 | night + on demand, hours unchanged | ECON 101 module 6 graded: high; timer: MATH 100 2 h; timer: CHEM 121 2 h; timer: ECON 101 2 h | MATH 100 0 to 2, CHEM 121 0 to 2, ECON 101 0 to 2; evidence that differs from the day before: ECON 101 mastery_6 unobserved to high; base_load_tomorrow low to med |
| 6 | 2026-12-12 Sat | MATH 100 2 (le2), CHEM 121 4 (d3_7), ECON 101 7 (d3_7) | MATH 100 low, CHEM 121 low, ECON 101 low | med / med | 6 (manual hours) | MATH 100 2, CHEM 121 2, ECON 101 2 | 6 | MATH 100 0.520, CHEM 121 0.796, ECON 101 0.698 | 0.538 | night only | timer: CHEM 121 2 h | - |
| 7 | 2026-12-13 Sun | MATH 100 1 (le2), CHEM 121 3 (d3_7), ECON 101 6 (d3_7) | MATH 100 low, CHEM 121 med, ECON 101 low | med / high | 6 (manual hours) | MATH 100 2, CHEM 121 2, ECON 101 2 | 6 | MATH 100 0.517, CHEM 121 0.833, ECON 101 0.698 | 0.538 | night + on demand, hours unchanged | MATH 100 module 4 graded: low; CHEM 121 module 3 graded: high; new deadline due day 10; timer: MATH 100 2 h; timer: CHEM 121 2 h; timer: ECON 101 2 h | - |

## Calendar requests

**Day 1 (2026-12-07)**
- night plan: MATH 100 2, CHEM 121 2, ECON 101 2; requests: POST 3
  - POST sim-struggling-001 MATH 100: 2 h study 08:00-10:00
  - POST sim-struggling-002 CHEM 121: 2 h study 10:00-12:00
  - POST sim-struggling-003 ECON 101: 2 h study 12:00-14:00
- on-demand plan: MATH 100 2, CHEM 121 2, ECON 101 2; requests: no requests

**Day 2 (2026-12-08)**
- night plan: MATH 100 0, CHEM 121 0, ECON 101 0; requests: no requests
- on-demand plan: MATH 100 0, CHEM 121 0, ECON 101 0; requests: no requests

**Day 3 (2026-12-09)**
- night plan: MATH 100 0, CHEM 121 0, ECON 101 0; requests: no requests
- on-demand plan: MATH 100 0, CHEM 121 0, ECON 101 0; requests: no requests

**Day 4 (2026-12-10)**
- night plan: MATH 100 0, CHEM 121 0, ECON 101 0; requests: no requests
- on-demand plan: MATH 100 0, CHEM 121 0, ECON 101 0; requests: no requests

**Day 5 (2026-12-11)**
- night plan: MATH 100 2, CHEM 121 2, ECON 101 2; requests: POST 3
  - POST sim-struggling-004 MATH 100: 2 h study 08:00-10:00
  - POST sim-struggling-005 CHEM 121: 2 h study 10:00-12:00
  - POST sim-struggling-006 ECON 101: 2 h study 12:00-14:00
- on-demand plan: MATH 100 2, CHEM 121 2, ECON 101 2; requests: no requests

**Day 6 (2026-12-12)**
- night plan: MATH 100 2, CHEM 121 2, ECON 101 2; requests: POST 3
  - POST sim-struggling-007 MATH 100: 2 h study 08:00-10:00
  - POST sim-struggling-008 CHEM 121: 2 h study 10:00-12:00
  - POST sim-struggling-009 ECON 101: 2 h study 12:00-14:00

**Day 7 (2026-12-13)**
- night plan: MATH 100 2, CHEM 121 2, ECON 101 2; requests: POST 3
  - POST sim-struggling-010 MATH 100: 2 h study 08:00-10:00
  - POST sim-struggling-011 CHEM 121: 2 h study 10:00-12:00
  - POST sim-struggling-012 ECON 101: 2 h study 12:00-14:00
- on-demand plan: MATH 100 2, CHEM 121 2, ECON 101 2; requests: no requests

## EU tables of the plan followed each day

Day 1 (2026-12-07), lambda 5.0
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 100      0       0.3281          0.7000  -3.1719
MATH 100      1       0.3654          0.7027  -3.1481
MATH 100      2       0.3914          0.7054  -3.1354  <- chosen
MATH 100      3       0.4077          0.7080  -3.1325
MATH 100      4       0.4185          0.7107  -3.1351
MATH 100      5       0.4261          0.7134  -3.1410
CHEM 121      0       0.6645          0.7000  -2.8355
CHEM 121      1       0.7123          0.7027  -2.8011
CHEM 121      2       0.7434          0.7054  -2.7835  <- chosen
CHEM 121      3       0.7596          0.7080  -2.7807
CHEM 121      4       0.7710          0.7107  -2.7827
CHEM 121      5       0.7789          0.7134  -2.7882
ECON 101      0       0.6174          0.7000  -2.8826
ECON 101      1       0.6637          0.7027  -2.8497
ECON 101      2       0.6888          0.7054  -2.8380  <- chosen
ECON 101      3       0.6998          0.7080  -2.8404
ECON 101      4       0.7047          0.7107  -2.8489
ECON 101      5       0.7082          0.7134  -2.8589
plan: 6 h in total, E[stress next] 0.7134, EU -1.7435
```

Day 2 (2026-12-08), lambda 5.0
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 100      0       0.3281          0.3561  -1.4522  <- chosen
MATH 100      1       0.3654          0.3658  -1.4637
MATH 100      2       0.3914          0.3755  -1.4863
MATH 100      3       0.4077          0.3853  -1.5187
MATH 100      4       0.4185          0.3950  -1.5566
MATH 100      5       0.4261          0.4048  -1.5977
CHEM 121      0       0.6645          0.3561  -1.1158  <- chosen
CHEM 121      1       0.7123          0.3658  -1.1167
CHEM 121      2       0.7434          0.3755  -1.1344
CHEM 121      3       0.7596          0.3853  -1.1668
CHEM 121      4       0.7710          0.3950  -1.2042
CHEM 121      5       0.7789          0.4048  -1.2449
ECON 101      0       0.6174          0.3561  -1.1629  <- chosen
ECON 101      1       0.6637          0.3658  -1.1653
ECON 101      2       0.6888          0.3755  -1.1889
ECON 101      3       0.6998          0.3853  -1.2266
ECON 101      4       0.7047          0.3950  -1.2704
ECON 101      5       0.7082          0.4048  -1.3157
plan: 0 h in total, E[stress next] 0.3561, EU -0.1703
```

Day 3 (2026-12-09), lambda 5.0
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 100      0       0.3281          0.4788  -2.0657  <- chosen
MATH 100      1       0.3654          0.4889  -2.0792
MATH 100      2       0.3914          0.4991  -2.1039
MATH 100      3       0.4077          0.5092  -2.1384
MATH 100      4       0.4185          0.5194  -2.1784
MATH 100      5       0.4261          0.5295  -2.2216
CHEM 121      0       0.6645          0.4788  -1.7292  <- chosen
CHEM 121      1       0.7043          0.4889  -1.7403
CHEM 121      2       0.7322          0.4991  -1.7632
CHEM 121      3       0.7475          0.5092  -1.7987
CHEM 121      4       0.7570          0.5194  -1.8400
CHEM 121      5       0.7636          0.5295  -1.8841
ECON 101      0       0.6673          0.4788  -1.7265  <- chosen
ECON 101      1       0.7132          0.4889  -1.7314
ECON 101      2       0.7378          0.4991  -1.7576
ECON 101      3       0.7484          0.5092  -1.7978
ECON 101      4       0.7528          0.5194  -1.8441
ECON 101      5       0.7559          0.5295  -1.8918
plan: 0 h in total, E[stress next] 0.4788, EU -0.7338
```

Day 4 (2026-12-10), lambda 5.0
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 100      0       0.4747          0.4541  -1.7961  <- chosen
MATH 100      1       0.5190          0.4647  -1.8044
MATH 100      2       0.5500          0.4752  -1.8260
MATH 100      3       0.5679          0.4857  -1.8607
MATH 100      4       0.5793          0.4963  -1.9020
MATH 100      5       0.5873          0.5068  -1.9467
CHEM 121      0       0.7347          0.4541  -1.5360  <- chosen
CHEM 121      1       0.7707          0.4647  -1.5527
CHEM 121      2       0.7959          0.4752  -1.5802
CHEM 121      3       0.8099          0.4857  -1.6187
CHEM 121      4       0.8187          0.4963  -1.6626
CHEM 121      5       0.8248          0.5068  -1.7091
ECON 101      0       0.6673          0.4541  -1.6034  <- chosen
ECON 101      1       0.7132          0.4647  -1.6102
ECON 101      2       0.7378          0.4752  -1.6382
ECON 101      3       0.7484          0.4857  -1.6803
ECON 101      4       0.7528          0.4963  -1.7285
ECON 101      5       0.7559          0.5068  -1.7780
plan: 0 h in total, E[stress next] 0.4541, EU -0.3940
```

Day 5 (2026-12-11), lambda 5.0
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 100      0       0.4747          0.5068  -2.0593
MATH 100      1       0.5190          0.5087  -2.0245
MATH 100      2       0.5500          0.5106  -2.0030  <- chosen
MATH 100      3       0.5679          0.5125  -1.9947
MATH 100      4       0.5793          0.5144  -1.9928
MATH 100      5       0.5873          0.5163  -1.9944
CHEM 121      0       0.7347          0.5068  -1.7992
CHEM 121      1       0.7707          0.5087  -1.7728
CHEM 121      2       0.7959          0.5106  -1.7572  <- chosen
CHEM 121      3       0.8099          0.5125  -1.7526
CHEM 121      4       0.8187          0.5144  -1.7534
CHEM 121      5       0.8248          0.5163  -1.7568
ECON 101      0       0.6809          0.5068  -1.8531
ECON 101      1       0.7242          0.5087  -1.8193
ECON 101      2       0.7451          0.5106  -1.8079  <- chosen
ECON 101      3       0.7537          0.5125  -1.8089
ECON 101      4       0.7566          0.5144  -1.8155
ECON 101      5       0.7587          0.5163  -1.8229
plan: 6 h in total, E[stress next] 0.5163, EU -0.4907
```

Day 6 (2026-12-12), lambda 5.0
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 100      0       0.4747          0.5295  -2.1731
MATH 100      1       0.5013          0.5322  -2.1598
MATH 100      2       0.5199          0.5349  -2.1544  <- chosen
MATH 100      3       0.5329          0.5375  -2.1547
MATH 100      4       0.5420          0.5384  -2.1500
MATH 100      5       0.5484          0.5384  -2.1436
CHEM 121      0       0.7347          0.5295  -1.9130
CHEM 121      1       0.7707          0.5322  -1.8903
CHEM 121      2       0.7959          0.5349  -1.8785  <- chosen
CHEM 121      3       0.8099          0.5375  -1.8777
CHEM 121      4       0.8187          0.5384  -1.8733
CHEM 121      5       0.8248          0.5384  -1.8672
ECON 101      0       0.6238          0.5295  -2.0239
ECON 101      1       0.6676          0.5322  -1.9934
ECON 101      2       0.6983          0.5349  -1.9760  <- chosen
ECON 101      3       0.7161          0.5375  -1.9715
ECON 101      4       0.7274          0.5384  -1.9647
ECON 101      5       0.7353          0.5384  -1.9567
plan: 6 h in total, E[stress next] 0.5384, EU -0.6780
```

Day 7 (2026-12-13), lambda 5.0
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 100      0       0.4715          0.5384  -2.2205
MATH 100      1       0.4982          0.5384  -2.1939
MATH 100      2       0.5168          0.5384  -2.1752  <- chosen
MATH 100      3       0.5299          0.5384  -2.1621
MATH 100      4       0.5390          0.5384  -2.1530
MATH 100      5       0.5454          0.5384  -2.1466
CHEM 121      0       0.7848          0.5384  -1.9073
CHEM 121      1       0.8151          0.5384  -1.8769
CHEM 121      2       0.8330          0.5384  -1.8590  <- chosen
CHEM 121      3       0.8455          0.5384  -1.8465
CHEM 121      4       0.8486          0.5384  -1.8434
CHEM 121      5       0.8486          0.5384  -1.8434
ECON 101      0       0.6238          0.5384  -2.0682
ECON 101      1       0.6676          0.5384  -2.0244
ECON 101      2       0.6983          0.5384  -1.9938  <- chosen
ECON 101      3       0.7161          0.5384  -1.9760
ECON 101      4       0.7274          0.5384  -1.9647
ECON 101      5       0.7353          0.5384  -1.9567
plan: 6 h in total, E[stress next] 0.5384, EU -0.6439
```

