# Week simulation: rest-week (simulated data, seed 0)

Scenario: the last coursework marks arrive on day 4 and settle both targets by bounds.

Lambda: balanced (5.0). Each night plans tomorrow from events dated before it; on a day with new morning evidence the day is re-planned on demand and that plan is followed. The `.ics` holds the week's final blocks.

| Day | Date | Days left | Study so far | Load now / base tomorrow | H (source) | Hours per course | Total | P(final>=t) at chosen hours | E[stress next] | Re-plan | Evidence revealed | Why the hours changed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2026-12-07 Mon | ECON 101 7 (d3_7), MATH 101 9 (gt7) | ECON 101 med, MATH 101 med | low / low | 6 (manual hours) | ECON 101 0, MATH 101 0 | 0 | ECON 101 0.942, MATH 101 0.206 | 0.454 | night + on demand, hours unchanged | MATH 101 module 5 graded: low | - |
| 2 | 2026-12-08 Tue | ECON 101 6 (d3_7), MATH 101 8 (gt7) | ECON 101 med, MATH 101 med | low / low | 6 (manual hours) | ECON 101 0, MATH 101 0 | 0 | ECON 101 0.942, MATH 101 0.206 | 0.454 | night only | none | - |
| 3 | 2026-12-09 Wed | ECON 101 5 (d3_7), MATH 101 7 (d3_7) | ECON 101 med, MATH 101 med | low / low | 6 (manual hours) | ECON 101 0, MATH 101 0 | 0 | ECON 101 0.942, MATH 101 0.206 | 0.454 | night only | none | - |
| 4 | 2026-12-10 Thu | ECON 101 4 (d3_7), MATH 101 6 (d3_7) | ECON 101 bounds, MATH 101 bounds | low / low | 6 (manual hours) | ECON 101 0 (bounds), MATH 101 0 (bounds) | 0 | ECON 101 1.000, MATH 101 0.000 | 0.454 | night + on demand, hours unchanged | coursework marks: ECON 101 now 78% on 80% graded; coursework marks: MATH 101 now 56% on 60% graded; ECON 101 module 4 graded: high; MATH 101 module 4 graded: med | - |
| 5 | 2026-12-11 Fri | ECON 101 3 (d3_7), MATH 101 5 (d3_7) | ECON 101 bounds, MATH 101 bounds | low / high | 6 (manual hours) | ECON 101 0 (bounds), MATH 101 0 (bounds) | 0 | ECON 101 1.000, MATH 101 0.000 | 0.516 | night + on demand, hours unchanged | new deadline due day 8 | - |
| 6 | 2026-12-12 Sat | ECON 101 2 (le2), MATH 101 4 (d3_7) | ECON 101 bounds, MATH 101 bounds | high / high | 6 (manual hours) | ECON 101 0 (bounds), MATH 101 0 (bounds) | 0 | ECON 101 1.000, MATH 101 0.000 | 0.541 | night only | none | - |
| 7 | 2026-12-13 Sun | ECON 101 1 (le2), MATH 101 3 (d3_7) | ECON 101 bounds, MATH 101 bounds | high / high | 6 (manual hours) | ECON 101 0 (bounds), MATH 101 0 (bounds) | 0 | ECON 101 1.000, MATH 101 0.000 | 0.541 | night + on demand, hours unchanged | ECON 101 module 3 graded: high; MATH 101 module 3 graded: low | - |

## Calendar requests

**Day 1 (2026-12-07)**
- night plan: ECON 101 0, MATH 101 0; requests: no requests
- on-demand plan: ECON 101 0, MATH 101 0; requests: no requests

**Day 2 (2026-12-08)**
- night plan: ECON 101 0, MATH 101 0; requests: no requests

**Day 3 (2026-12-09)**
- night plan: ECON 101 0, MATH 101 0; requests: no requests

**Day 4 (2026-12-10)**
- night plan: ECON 101 0, MATH 101 0; requests: no requests
- on-demand plan: ECON 101 0 (bounds), MATH 101 0 (bounds); requests: no requests

**Day 5 (2026-12-11)**
- night plan: ECON 101 0 (bounds), MATH 101 0 (bounds); requests: no requests
- on-demand plan: ECON 101 0 (bounds), MATH 101 0 (bounds); requests: no requests

**Day 6 (2026-12-12)**
- night plan: ECON 101 0 (bounds), MATH 101 0 (bounds); requests: no requests

**Day 7 (2026-12-13)**
- night plan: ECON 101 0 (bounds), MATH 101 0 (bounds); requests: no requests
- on-demand plan: ECON 101 0 (bounds), MATH 101 0 (bounds); requests: no requests

## EU tables of the plan followed each day

Day 1 (2026-12-07), lambda 5.0
```
course    hours  P(final>=t)  E[stress next]       EU
ECON 101      0       0.9416          0.4541  -1.3291  <- chosen
ECON 101      1       0.9543          0.4647  -1.3690
ECON 101      2       0.9608          0.4752  -1.4152
ECON 101      3       0.9654          0.4857  -1.4633
ECON 101      4       0.9665          0.4963  -1.5148
ECON 101      5       0.9665          0.5068  -1.5674
MATH 101      0       0.2058          0.4541  -2.0650  <- chosen
MATH 101      1       0.2282          0.4647  -2.0952
MATH 101      2       0.2423          0.4752  -2.1337
MATH 101      3       0.2469          0.4857  -2.1818
MATH 101      4       0.2469          0.4963  -2.2344
MATH 101      5       0.2469          0.5068  -2.2871
plan: 0 h in total, E[stress next] 0.4541, EU -1.1234
```

Day 2 (2026-12-08), lambda 5.0
```
course    hours  P(final>=t)  E[stress next]       EU
ECON 101      0       0.9416          0.4541  -1.3291  <- chosen
ECON 101      1       0.9543          0.4647  -1.3690
ECON 101      2       0.9608          0.4752  -1.4152
ECON 101      3       0.9654          0.4857  -1.4633
ECON 101      4       0.9665          0.4963  -1.5148
ECON 101      5       0.9665          0.5068  -1.5674
MATH 101      0       0.2058          0.4541  -2.0650  <- chosen
MATH 101      1       0.2282          0.4647  -2.0952
MATH 101      2       0.2423          0.4752  -2.1337
MATH 101      3       0.2469          0.4857  -2.1818
MATH 101      4       0.2469          0.4963  -2.2344
MATH 101      5       0.2469          0.5068  -2.2871
plan: 0 h in total, E[stress next] 0.4541, EU -1.1234
```

Day 3 (2026-12-09), lambda 5.0
```
course    hours  P(final>=t)  E[stress next]       EU
ECON 101      0       0.9416          0.4541  -1.3291  <- chosen
ECON 101      1       0.9543          0.4647  -1.3690
ECON 101      2       0.9608          0.4752  -1.4152
ECON 101      3       0.9654          0.4857  -1.4633
ECON 101      4       0.9665          0.4963  -1.5148
ECON 101      5       0.9665          0.5068  -1.5674
MATH 101      0       0.2058          0.4541  -2.0650  <- chosen
MATH 101      1       0.2248          0.4647  -2.0985
MATH 101      2       0.2366          0.4752  -2.1394
MATH 101      3       0.2448          0.4857  -2.1838
MATH 101      4       0.2469          0.4963  -2.2344
MATH 101      5       0.2469          0.5068  -2.2871
plan: 0 h in total, E[stress next] 0.4541, EU -1.1234
```

Day 4 (2026-12-10), lambda 5.0
```
course    hours  P(final>=t)  E[stress next]       EU
ECON 101      0       1.0000          0.4541  -1.2707  <- chosen
ECON 101      1       1.0000          0.4647  -1.3234
ECON 101      2       1.0000          0.4752  -1.3760
ECON 101      3       1.0000          0.4857  -1.4287
ECON 101      4       1.0000          0.4963  -1.4813
ECON 101      5       1.0000          0.5068  -1.5340
MATH 101      0       0.0000          0.4541  -2.2707  <- chosen
MATH 101      1       0.0000          0.4647  -2.3234
MATH 101      2       0.0000          0.4752  -2.3760
MATH 101      3       0.0000          0.4857  -2.4287
MATH 101      4       0.0000          0.4963  -2.4813
MATH 101      5       0.0000          0.5068  -2.5340
plan: 0 h in total, E[stress next] 0.4541, EU -1.2707
```

Day 5 (2026-12-11), lambda 5.0
```
course    hours  P(final>=t)  E[stress next]       EU
ECON 101      0       1.0000          0.5163  -1.5817  <- chosen
ECON 101      1       1.0000          0.5163  -1.5817
ECON 101      2       1.0000          0.5163  -1.5817
ECON 101      3       1.0000          0.5163  -1.5817
ECON 101      4       1.0000          0.5163  -1.5817
ECON 101      5       1.0000          0.5163  -1.5817
MATH 101      0       0.0000          0.5163  -2.5817  <- chosen
MATH 101      1       0.0000          0.5163  -2.5817
MATH 101      2       0.0000          0.5163  -2.5817
MATH 101      3       0.0000          0.5163  -2.5817
MATH 101      4       0.0000          0.5163  -2.5817
MATH 101      5       0.0000          0.5163  -2.5817
plan: 0 h in total, E[stress next] 0.5163, EU -1.5817
```

Day 6 (2026-12-12), lambda 5.0
```
course    hours  P(final>=t)  E[stress next]       EU
ECON 101      0       1.0000          0.5407  -1.7037  <- chosen
ECON 101      1       1.0000          0.5407  -1.7037
ECON 101      2       1.0000          0.5407  -1.7037
ECON 101      3       1.0000          0.5407  -1.7037
ECON 101      4       1.0000          0.5407  -1.7037
ECON 101      5       1.0000          0.5407  -1.7037
MATH 101      0       0.0000          0.5407  -2.7037  <- chosen
MATH 101      1       0.0000          0.5407  -2.7037
MATH 101      2       0.0000          0.5407  -2.7037
MATH 101      3       0.0000          0.5407  -2.7037
MATH 101      4       0.0000          0.5407  -2.7037
MATH 101      5       0.0000          0.5407  -2.7037
plan: 0 h in total, E[stress next] 0.5407, EU -1.7037
```

Day 7 (2026-12-13), lambda 5.0
```
course    hours  P(final>=t)  E[stress next]       EU
ECON 101      0       1.0000          0.5407  -1.7037  <- chosen
ECON 101      1       1.0000          0.5407  -1.7037
ECON 101      2       1.0000          0.5407  -1.7037
ECON 101      3       1.0000          0.5407  -1.7037
ECON 101      4       1.0000          0.5407  -1.7037
ECON 101      5       1.0000          0.5407  -1.7037
MATH 101      0       0.0000          0.5407  -2.7037  <- chosen
MATH 101      1       0.0000          0.5407  -2.7037
MATH 101      2       0.0000          0.5407  -2.7037
MATH 101      3       0.0000          0.5407  -2.7037
MATH 101      4       0.0000          0.5407  -2.7037
MATH 101      5       0.0000          0.5407  -2.7037
plan: 0 h in total, E[stress next] 0.5407, EU -1.7037
```

