# Week simulation: rest-week (simulated data, seed 0)

Scenario: the last coursework marks arrive on day 4 and settle both targets by bounds.

Lambda: balanced (1.0). Each night plans tomorrow from events dated before it; on a day with new morning evidence the day is re-planned on demand and that plan is followed. The `.ics` holds the week's final blocks.

| Day | Date | Days left | Study so far | Load now / base tomorrow | H (source) | Hours per course | Total | P(final>=t) at chosen hours | E[stress next] | Re-plan | Evidence revealed | Why the hours changed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2026-12-07 Mon | ECON 101 7 (d3_7), MATH 101 9 (gt7) | ECON 101 med, MATH 101 med | low / low | 6 (manual hours) | ECON 101 1, MATH 101 2 | 3 | ECON 101 0.954, MATH 101 0.242 | 0.486 | night + on demand, hours unchanged | MATH 101 module 5 graded: low; timer: ECON 101 1 h; timer: MATH 101 2 h | - |
| 2 | 2026-12-08 Tue | ECON 101 6 (d3_7), MATH 101 8 (gt7) | ECON 101 med, MATH 101 med | low / low | 6 (manual hours) | ECON 101 1, MATH 101 2 | 3 | ECON 101 0.954, MATH 101 0.242 | 0.486 | night only | timer: MATH 101 2 h | - |
| 3 | 2026-12-09 Wed | ECON 101 5 (d3_7), MATH 101 7 (d3_7) | ECON 101 med, MATH 101 med | low / low | 6 (manual hours) | ECON 101 1, MATH 101 2 | 3 | ECON 101 0.954, MATH 101 0.237 | 0.486 | night only | timer: ECON 101 1 h; timer: MATH 101 2 h | - |
| 4 | 2026-12-10 Thu | ECON 101 4 (d3_7), MATH 101 6 (d3_7) | ECON 101 bounds, MATH 101 bounds | low / low | 6 (manual hours) | ECON 101 0 (bounds), MATH 101 0 (bounds) | 0 | ECON 101 1.000, MATH 101 0.000 | 0.454 | night + on demand, hours changed | coursework marks: ECON 101 now 78% on 80% graded; coursework marks: MATH 101 now 56% on 60% graded; ECON 101 module 4 graded: high; MATH 101 module 4 graded: high | ECON 101 1 to 0, MATH 101 2 to 0; evidence that differs from the day before: ECON 101 settled by bounds; MATH 101 settled by bounds |
| 5 | 2026-12-11 Fri | ECON 101 3 (d3_7), MATH 101 5 (d3_7) | ECON 101 bounds, MATH 101 bounds | low / med | 6 (manual hours) | ECON 101 0 (bounds), MATH 101 0 (bounds) | 0 | ECON 101 1.000, MATH 101 0.000 | 0.507 | night only | none | - |
| 6 | 2026-12-12 Sat | ECON 101 2 (le2), MATH 101 4 (d3_7) | ECON 101 bounds, MATH 101 bounds | med / med | 6 (manual hours) | ECON 101 0 (bounds), MATH 101 0 (bounds) | 0 | ECON 101 1.000, MATH 101 0.000 | 0.530 | night only | none | - |
| 7 | 2026-12-13 Sun | ECON 101 1 (le2), MATH 101 3 (d3_7) | ECON 101 bounds, MATH 101 bounds | med / high | 6 (manual hours) | ECON 101 0 (bounds), MATH 101 0 (bounds) | 0 | ECON 101 1.000, MATH 101 0.000 | 0.538 | night + on demand, hours unchanged | ECON 101 module 3 graded: med; MATH 101 module 3 graded: low | - |

## Calendar requests

**Day 1 (2026-12-07)**
- night plan: ECON 101 1, MATH 101 2; requests: POST 2
  - POST sim-rest-week-001 ECON 101: 1 h review 08:00-09:00
  - POST sim-rest-week-002 MATH 101: 2 h study 09:00-11:00
- on-demand plan: ECON 101 1, MATH 101 2; requests: no requests

**Day 2 (2026-12-08)**
- night plan: ECON 101 1, MATH 101 2; requests: POST 2
  - POST sim-rest-week-003 ECON 101: 1 h review 08:00-09:00
  - POST sim-rest-week-004 MATH 101: 2 h study 09:00-11:00

**Day 3 (2026-12-09)**
- night plan: ECON 101 1, MATH 101 2; requests: POST 2
  - POST sim-rest-week-005 ECON 101: 1 h review 08:00-09:00
  - POST sim-rest-week-006 MATH 101: 2 h study 09:00-11:00

**Day 4 (2026-12-10)**
- night plan: ECON 101 1, MATH 101 1; requests: POST 2
  - POST sim-rest-week-007 ECON 101: 1 h review 08:00-09:00
  - POST sim-rest-week-008 MATH 101: 1 h review 09:00-10:00
- on-demand plan: ECON 101 0 (bounds), MATH 101 0 (bounds); requests: DELETE 2
  - DELETE sim-rest-week-007 (ECON 101 08:00-09:00)
  - DELETE sim-rest-week-008 (MATH 101 09:00-10:00)

**Day 5 (2026-12-11)**
- night plan: ECON 101 0 (bounds), MATH 101 0 (bounds); requests: no requests

**Day 6 (2026-12-12)**
- night plan: ECON 101 0 (bounds), MATH 101 0 (bounds); requests: no requests

**Day 7 (2026-12-13)**
- night plan: ECON 101 0 (bounds), MATH 101 0 (bounds); requests: no requests
- on-demand plan: ECON 101 0 (bounds), MATH 101 0 (bounds); requests: no requests

## EU tables of the plan followed each day

Day 1 (2026-12-07), lambda 1.0
```
course    hours  P(final>=t)  E[stress next]       EU
ECON 101      0       0.9416          0.4541   0.4874
ECON 101      1       0.9543          0.4647   0.4897  <- chosen
ECON 101      2       0.9608          0.4752   0.4856
ECON 101      3       0.9654          0.4857   0.4797
ECON 101      4       0.9665          0.4963   0.4703
ECON 101      5       0.9665          0.5068   0.4597
MATH 101      0       0.2058          0.4541  -0.2484
MATH 101      1       0.2282          0.4647  -0.2365
MATH 101      2       0.2423          0.4752  -0.2329  <- chosen
MATH 101      3       0.2469          0.4857  -0.2389
MATH 101      4       0.2469          0.4963  -0.2494
MATH 101      5       0.2469          0.5068  -0.2599
plan: 3 h in total, E[stress next] 0.4857, EU 0.7109
```

Day 2 (2026-12-08), lambda 1.0
```
course    hours  P(final>=t)  E[stress next]       EU
ECON 101      0       0.9416          0.4541   0.4874
ECON 101      1       0.9543          0.4647   0.4897  <- chosen
ECON 101      2       0.9608          0.4752   0.4856
ECON 101      3       0.9654          0.4857   0.4797
ECON 101      4       0.9665          0.4963   0.4703
ECON 101      5       0.9665          0.5068   0.4597
MATH 101      0       0.2058          0.4541  -0.2484
MATH 101      1       0.2282          0.4647  -0.2365
MATH 101      2       0.2423          0.4752  -0.2329  <- chosen
MATH 101      3       0.2469          0.4857  -0.2389
MATH 101      4       0.2469          0.4963  -0.2494
MATH 101      5       0.2469          0.5068  -0.2599
plan: 3 h in total, E[stress next] 0.4857, EU 0.7109
```

Day 3 (2026-12-09), lambda 1.0
```
course    hours  P(final>=t)  E[stress next]       EU
ECON 101      0       0.9416          0.4541   0.4874
ECON 101      1       0.9543          0.4647   0.4897  <- chosen
ECON 101      2       0.9608          0.4752   0.4856
ECON 101      3       0.9654          0.4857   0.4797
ECON 101      4       0.9665          0.4963   0.4703
ECON 101      5       0.9665          0.5068   0.4597
MATH 101      0       0.2058          0.4541  -0.2484
MATH 101      1       0.2248          0.4647  -0.2399
MATH 101      2       0.2366          0.4752  -0.2386  <- chosen
MATH 101      3       0.2448          0.4857  -0.2409
MATH 101      4       0.2469          0.4963  -0.2494
MATH 101      5       0.2469          0.5068  -0.2599
plan: 3 h in total, E[stress next] 0.4857, EU 0.7052
```

Day 4 (2026-12-10), lambda 1.0
```
course    hours  P(final>=t)  E[stress next]       EU
ECON 101      0       1.0000          0.4541   0.5459  <- chosen
ECON 101      1       1.0000          0.4647   0.5353
ECON 101      2       1.0000          0.4752   0.5248
ECON 101      3       1.0000          0.4857   0.5143
ECON 101      4       1.0000          0.4963   0.5037
ECON 101      5       1.0000          0.5068   0.4932
MATH 101      0       0.0000          0.4541  -0.4541  <- chosen
MATH 101      1       0.0000          0.4647  -0.4647
MATH 101      2       0.0000          0.4752  -0.4752
MATH 101      3       0.0000          0.4857  -0.4857
MATH 101      4       0.0000          0.4963  -0.4963
MATH 101      5       0.0000          0.5068  -0.5068
plan: 0 h in total, E[stress next] 0.4541, EU 0.5459
```

Day 5 (2026-12-11), lambda 1.0
```
course    hours  P(final>=t)  E[stress next]       EU
ECON 101      0       1.0000          0.5068   0.4932  <- chosen
ECON 101      1       1.0000          0.5087   0.4913
ECON 101      2       1.0000          0.5106   0.4894
ECON 101      3       1.0000          0.5125   0.4875
ECON 101      4       1.0000          0.5144   0.4856
ECON 101      5       1.0000          0.5163   0.4837
MATH 101      0       0.0000          0.5068  -0.5068  <- chosen
MATH 101      1       0.0000          0.5087  -0.5087
MATH 101      2       0.0000          0.5106  -0.5106
MATH 101      3       0.0000          0.5125  -0.5125
MATH 101      4       0.0000          0.5144  -0.5144
MATH 101      5       0.0000          0.5163  -0.5163
plan: 0 h in total, E[stress next] 0.5068, EU 0.4932
```

Day 6 (2026-12-12), lambda 1.0
```
course    hours  P(final>=t)  E[stress next]       EU
ECON 101      0       1.0000          0.5295   0.4705  <- chosen
ECON 101      1       1.0000          0.5322   0.4678
ECON 101      2       1.0000          0.5349   0.4651
ECON 101      3       1.0000          0.5375   0.4625
ECON 101      4       1.0000          0.5384   0.4616
ECON 101      5       1.0000          0.5384   0.4616
MATH 101      0       0.0000          0.5295  -0.5295  <- chosen
MATH 101      1       0.0000          0.5322  -0.5322
MATH 101      2       0.0000          0.5349  -0.5349
MATH 101      3       0.0000          0.5375  -0.5375
MATH 101      4       0.0000          0.5384  -0.5384
MATH 101      5       0.0000          0.5384  -0.5384
plan: 0 h in total, E[stress next] 0.5295, EU 0.4705
```

Day 7 (2026-12-13), lambda 1.0
```
course    hours  P(final>=t)  E[stress next]       EU
ECON 101      0       1.0000          0.5384   0.4616  <- chosen
ECON 101      1       1.0000          0.5384   0.4616
ECON 101      2       1.0000          0.5384   0.4616
ECON 101      3       1.0000          0.5384   0.4616
ECON 101      4       1.0000          0.5384   0.4616
ECON 101      5       1.0000          0.5384   0.4616
MATH 101      0       0.0000          0.5384  -0.5384  <- chosen
MATH 101      1       0.0000          0.5384  -0.5384
MATH 101      2       0.0000          0.5384  -0.5384
MATH 101      3       0.0000          0.5384  -0.5384
MATH 101      4       0.0000          0.5384  -0.5384
MATH 101      5       0.0000          0.5384  -0.5384
plan: 0 h in total, E[stress next] 0.5384, EU 0.4616
```

