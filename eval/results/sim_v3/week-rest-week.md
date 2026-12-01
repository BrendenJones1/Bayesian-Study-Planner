# Week simulation: rest-week (simulated data, seed 0)

Scenario: the last coursework marks arrive on day 4 and settle both targets by bounds.

Lambda: balanced (0.4). Each night plans tomorrow from events dated before it; on a day with new morning evidence the day is re-planned on demand and that plan is followed. The `.ics` holds the week's final blocks.

| Day | Date | Days left | Study so far | Load now / base tomorrow | H (source) | Hours per course | Total | P(final>=t) at chosen hours | E[stress next] | Re-plan | Evidence revealed | Why the hours changed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2026-12-07 Mon | ECON 101 7 (d3_7), MATH 101 9 (gt7) | ECON 101 med, MATH 101 med | low / low | 6 (manual hours) | ECON 101 3, MATH 101 3 | 6 | ECON 101 0.974, MATH 101 0.188 | 0.507 | night + on demand, hours unchanged | MATH 101 module 5 graded: low; timer: ECON 101 3 h; timer: MATH 101 3 h | - |
| 2 | 2026-12-08 Tue | ECON 101 6 (d3_7), MATH 101 8 (gt7) | ECON 101 med, MATH 101 med | low / low | 6 (manual hours) | ECON 101 3, MATH 101 3 | 6 | ECON 101 0.974, MATH 101 0.188 | 0.507 | night only | timer: MATH 101 3 h | - |
| 3 | 2026-12-09 Wed | ECON 101 5 (d3_7), MATH 101 7 (d3_7) | ECON 101 med, MATH 101 med | low / low | 6 (manual hours) | ECON 101 3, MATH 101 3 | 6 | ECON 101 0.974, MATH 101 0.186 | 0.507 | night only | timer: ECON 101 3 h; timer: MATH 101 3 h | - |
| 4 | 2026-12-10 Thu | ECON 101 4 (d3_7), MATH 101 6 (d3_7) | ECON 101 bounds, MATH 101 bounds | low / low | 6 (manual hours) | ECON 101 0 (bounds), MATH 101 0 (bounds) | 0 | ECON 101 1.000, MATH 101 0.000 | 0.454 | night + on demand, hours changed | coursework marks: ECON 101 now 78% on 80% graded; coursework marks: MATH 101 now 56% on 60% graded; ECON 101 module 4 graded: high; MATH 101 module 4 graded: high | ECON 101 3 to 0, MATH 101 3 to 0; evidence that differs from the day before: ECON 101 settled by bounds; MATH 101 settled by bounds |
| 5 | 2026-12-11 Fri | ECON 101 3 (d3_7), MATH 101 5 (d3_7) | ECON 101 bounds, MATH 101 bounds | low / med | 6 (manual hours) | ECON 101 0 (bounds), MATH 101 0 (bounds) | 0 | ECON 101 1.000, MATH 101 0.000 | 0.507 | night only | none | - |
| 6 | 2026-12-12 Sat | ECON 101 2 (le2), MATH 101 4 (d3_7) | ECON 101 bounds, MATH 101 bounds | med / med | 6 (manual hours) | ECON 101 0 (bounds), MATH 101 0 (bounds) | 0 | ECON 101 1.000, MATH 101 0.000 | 0.530 | night only | none | - |
| 7 | 2026-12-13 Sun | ECON 101 1 (le2), MATH 101 3 (d3_7) | ECON 101 bounds, MATH 101 bounds | med / high | 6 (manual hours) | ECON 101 0 (bounds), MATH 101 0 (bounds) | 0 | ECON 101 1.000, MATH 101 0.000 | 0.538 | night + on demand, hours unchanged | ECON 101 module 3 graded: med; MATH 101 module 3 graded: low | - |

## Calendar requests

**Day 1 (2026-12-07)**
- night plan: ECON 101 3, MATH 101 3; requests: POST 2
  - POST sim-rest-week-001 ECON 101: 3 h study 08:00-11:00
  - POST sim-rest-week-002 MATH 101: 3 h study 11:00-14:00
- on-demand plan: ECON 101 3, MATH 101 3; requests: no requests

**Day 2 (2026-12-08)**
- night plan: ECON 101 3, MATH 101 3; requests: POST 2
  - POST sim-rest-week-003 ECON 101: 3 h study 08:00-11:00
  - POST sim-rest-week-004 MATH 101: 3 h study 11:00-14:00

**Day 3 (2026-12-09)**
- night plan: ECON 101 3, MATH 101 3; requests: POST 2
  - POST sim-rest-week-005 ECON 101: 3 h study 08:00-11:00
  - POST sim-rest-week-006 MATH 101: 3 h study 11:00-14:00

**Day 4 (2026-12-10)**
- night plan: ECON 101 0, MATH 101 1; requests: POST 1
  - POST sim-rest-week-007 MATH 101: 1 h review 08:00-09:00
- on-demand plan: ECON 101 0 (bounds), MATH 101 0 (bounds); requests: DELETE 1
  - DELETE sim-rest-week-007 (MATH 101 08:00-09:00)

**Day 5 (2026-12-11)**
- night plan: ECON 101 0 (bounds), MATH 101 0 (bounds); requests: no requests

**Day 6 (2026-12-12)**
- night plan: ECON 101 0 (bounds), MATH 101 0 (bounds); requests: no requests

**Day 7 (2026-12-13)**
- night plan: ECON 101 0 (bounds), MATH 101 0 (bounds); requests: no requests
- on-demand plan: ECON 101 0 (bounds), MATH 101 0 (bounds); requests: no requests

## EU tables of the plan followed each day

Day 1 (2026-12-07), lambda 0.4
```
course    hours  P(final>=t)  E[stress next]       EU
ECON 101      0       0.9646          0.4541   0.7829
ECON 101      1       0.9683          0.4647   0.7824
ECON 101      2       0.9716          0.4752   0.7815
ECON 101      3       0.9738          0.4857   0.7796  <- chosen
ECON 101      4       0.9744          0.4963   0.7759
ECON 101      5       0.9744          0.5068   0.7717
MATH 101      0       0.1590          0.4541  -0.0227
MATH 101      1       0.1694          0.4647  -0.0164
MATH 101      2       0.1838          0.4752  -0.0063
MATH 101      3       0.1884          0.4857  -0.0059  <- chosen
MATH 101      4       0.1884          0.4963  -0.0101
MATH 101      5       0.1884          0.5068  -0.0143
plan: 6 h in total, E[stress next] 0.5068, EU 0.9595
```

Day 2 (2026-12-08), lambda 0.4
```
course    hours  P(final>=t)  E[stress next]       EU
ECON 101      0       0.9646          0.4541   0.7829
ECON 101      1       0.9683          0.4647   0.7824
ECON 101      2       0.9716          0.4752   0.7815
ECON 101      3       0.9738          0.4857   0.7796  <- chosen
ECON 101      4       0.9744          0.4963   0.7759
ECON 101      5       0.9744          0.5068   0.7717
MATH 101      0       0.1590          0.4541  -0.0227
MATH 101      1       0.1694          0.4647  -0.0164
MATH 101      2       0.1838          0.4752  -0.0063
MATH 101      3       0.1884          0.4857  -0.0059  <- chosen
MATH 101      4       0.1884          0.4963  -0.0101
MATH 101      5       0.1884          0.5068  -0.0143
plan: 6 h in total, E[stress next] 0.5068, EU 0.9595
```

Day 3 (2026-12-09), lambda 0.4
```
course    hours  P(final>=t)  E[stress next]       EU
ECON 101      0       0.9646          0.4541   0.7829
ECON 101      1       0.9683          0.4647   0.7824
ECON 101      2       0.9716          0.4752   0.7815
ECON 101      3       0.9738          0.4857   0.7796  <- chosen
ECON 101      4       0.9744          0.4963   0.7759
ECON 101      5       0.9744          0.5068   0.7717
MATH 101      0       0.1590          0.4541  -0.0227
MATH 101      1       0.1660          0.4647  -0.0198
MATH 101      2       0.1780          0.4752  -0.0121
MATH 101      3       0.1863          0.4857  -0.0080  <- chosen
MATH 101      4       0.1884          0.4963  -0.0101
MATH 101      5       0.1884          0.5068  -0.0143
plan: 6 h in total, E[stress next] 0.5068, EU 0.9574
```

Day 4 (2026-12-10), lambda 0.4
```
course    hours  P(final>=t)  E[stress next]       EU
ECON 101      0       1.0000          0.4541   0.8183  <- chosen
ECON 101      1       1.0000          0.4647   0.8141
ECON 101      2       1.0000          0.4752   0.8099
ECON 101      3       1.0000          0.4857   0.8057
ECON 101      4       1.0000          0.4963   0.8015
ECON 101      5       1.0000          0.5068   0.7973
MATH 101      0       0.0000          0.4541  -0.1817  <- chosen
MATH 101      1       0.0000          0.4647  -0.1859
MATH 101      2       0.0000          0.4752  -0.1901
MATH 101      3       0.0000          0.4857  -0.1943
MATH 101      4       0.0000          0.4963  -0.1985
MATH 101      5       0.0000          0.5068  -0.2027
plan: 0 h in total, E[stress next] 0.4541, EU 0.8183
```

Day 5 (2026-12-11), lambda 0.4
```
course    hours  P(final>=t)  E[stress next]       EU
ECON 101      0       1.0000          0.5068   0.7973  <- chosen
ECON 101      1       1.0000          0.5087   0.7965
ECON 101      2       1.0000          0.5106   0.7958
ECON 101      3       1.0000          0.5125   0.7950
ECON 101      4       1.0000          0.5144   0.7942
ECON 101      5       1.0000          0.5163   0.7935
MATH 101      0       0.0000          0.5068  -0.2027  <- chosen
MATH 101      1       0.0000          0.5087  -0.2035
MATH 101      2       0.0000          0.5106  -0.2042
MATH 101      3       0.0000          0.5125  -0.2050
MATH 101      4       0.0000          0.5144  -0.2058
MATH 101      5       0.0000          0.5163  -0.2065
plan: 0 h in total, E[stress next] 0.5068, EU 0.7973
```

Day 6 (2026-12-12), lambda 0.4
```
course    hours  P(final>=t)  E[stress next]       EU
ECON 101      0       1.0000          0.5295   0.7882  <- chosen
ECON 101      1       1.0000          0.5322   0.7871
ECON 101      2       1.0000          0.5349   0.7861
ECON 101      3       1.0000          0.5375   0.7850
ECON 101      4       1.0000          0.5384   0.7846
ECON 101      5       1.0000          0.5384   0.7846
MATH 101      0       0.0000          0.5295  -0.2118  <- chosen
MATH 101      1       0.0000          0.5322  -0.2129
MATH 101      2       0.0000          0.5349  -0.2139
MATH 101      3       0.0000          0.5375  -0.2150
MATH 101      4       0.0000          0.5384  -0.2154
MATH 101      5       0.0000          0.5384  -0.2154
plan: 0 h in total, E[stress next] 0.5295, EU 0.7882
```

Day 7 (2026-12-13), lambda 0.4
```
course    hours  P(final>=t)  E[stress next]       EU
ECON 101      0       1.0000          0.5384   0.7846  <- chosen
ECON 101      1       1.0000          0.5384   0.7846
ECON 101      2       1.0000          0.5384   0.7846
ECON 101      3       1.0000          0.5384   0.7846
ECON 101      4       1.0000          0.5384   0.7846
ECON 101      5       1.0000          0.5384   0.7846
MATH 101      0       0.0000          0.5384  -0.2154  <- chosen
MATH 101      1       0.0000          0.5384  -0.2154
MATH 101      2       0.0000          0.5384  -0.2154
MATH 101      3       0.0000          0.5384  -0.2154
MATH 101      4       0.0000          0.5384  -0.2154
MATH 101      5       0.0000          0.5384  -0.2154
plan: 0 h in total, E[stress next] 0.5384, EU 0.7846
```

