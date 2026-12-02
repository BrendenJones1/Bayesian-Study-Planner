# Week simulation: struggling (simulated data, seed 0)

Three exams in 4 to 9 days, mostly low mastery, little study so far, coursework near or below the target, two assignments due in the next two days.

Lambda: balanced (0.4). Each night plans tomorrow from events dated before it; on a day with new morning evidence the day is re-planned on demand and that plan is followed. The `.ics` holds the week's final blocks.

| Day | Date | Days left | Study so far | Load now / base tomorrow | H (source) | Hours per course | Total | P(final>=t) at chosen hours | E[stress next] | Re-plan | Evidence revealed | Why the hours changed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2026-12-07 Mon | MATH 100 7 (d3_7), CHEM 121 9 (gt7), ECON 101 12 (gt7) | MATH 100 low, CHEM 121 low, ECON 101 unobserved | high / med, tap high | 6 (manual hours) | MATH 100 2, CHEM 121 2, ECON 101 2 | 6 | MATH 100 0.424, CHEM 121 0.760, ECON 101 0.702 | 0.713 | night + on demand, hours unchanged | stress tap: high; ECON 101 module 4 graded: med; timer: CHEM 121 2 h | - |
| 2 | 2026-12-08 Tue | MATH 100 6 (d3_7), CHEM 121 8 (gt7), ECON 101 11 (gt7) | MATH 100 low, CHEM 121 low, ECON 101 unobserved | high / med, tap low | 6 (manual hours) | MATH 100 2, CHEM 121 2, ECON 101 2 | 6 | MATH 100 0.424, CHEM 121 0.760, ECON 101 0.702 | 0.405 | night + on demand, hours unchanged | stress tap: low; new deadline due day 3; timer: MATH 100 2 h; timer: CHEM 121 2 h | - |
| 3 | 2026-12-09 Wed | MATH 100 5 (d3_7), CHEM 121 7 (d3_7), ECON 101 10 (gt7) | MATH 100 low, CHEM 121 med, ECON 101 unobserved | med / low | 6 (manual hours) | MATH 100 2, CHEM 121 2, ECON 101 2 | 6 | MATH 100 0.424, CHEM 121 0.815, ECON 101 0.749 | 0.530 | night + on demand, hours unchanged | ECON 101 module 5 graded: high; timer: MATH 100 2 h; timer: CHEM 121 2 h | - |
| 4 | 2026-12-10 Thu | MATH 100 4 (d3_7), CHEM 121 6 (d3_7), ECON 101 9 (gt7) | MATH 100 med, CHEM 121 med, ECON 101 unobserved | low / low, tap med | 6 (manual hours) | MATH 100 2, CHEM 121 2, ECON 101 2 | 6 | MATH 100 0.518, CHEM 121 0.840, ECON 101 0.749 | 0.529 | night + on demand, hours unchanged | MATH 100 module 5 graded: med; CHEM 121 module 4 graded: med; stress tap: med; timer: ECON 101 2 h | - |
| 5 | 2026-12-11 Fri | MATH 100 3 (d3_7), CHEM 121 5 (d3_7), ECON 101 8 (gt7) | MATH 100 low, CHEM 121 med, ECON 101 low | low / med | 6 (manual hours) | MATH 100 2, CHEM 121 1, ECON 101 3 | 6 | MATH 100 0.437, CHEM 121 0.822, ECON 101 0.738 | 0.516 | night + on demand, hours unchanged | ECON 101 module 6 graded: high; timer: MATH 100 2 h; timer: CHEM 121 1 h; timer: ECON 101 3 h | CHEM 121 2 to 1, ECON 101 2 to 3; evidence that differs from the day before: MATH 100 study_so_far med to low; ECON 101 study_so_far unobserved to low; ECON 101 mastery_6 unobserved to high; base_load_tomorrow low to med |
| 6 | 2026-12-12 Sat | MATH 100 2 (le2), CHEM 121 4 (d3_7), ECON 101 7 (d3_7) | MATH 100 med, CHEM 121 med, ECON 101 low | med / med | 6 (manual hours) | MATH 100 1, CHEM 121 2, ECON 101 3 | 6 | MATH 100 0.483, CHEM 121 0.840, ECON 101 0.724 | 0.538 | night only | timer: MATH 100 1 h; timer: CHEM 121 2 h; timer: ECON 101 3 h | MATH 100 2 to 1, CHEM 121 1 to 2; evidence that differs from the day before: MATH 100 study_so_far low to med; load_now low to med |
| 7 | 2026-12-13 Sun | MATH 100 1 (le2), CHEM 121 3 (d3_7), ECON 101 6 (d3_7) | MATH 100 med, CHEM 121 med, ECON 101 med | med / high | 6 (manual hours) | MATH 100 1, CHEM 121 2, ECON 101 3 | 6 | MATH 100 0.575, CHEM 121 0.840, ECON 101 0.766 | 0.538 | night + on demand, hours unchanged | MATH 100 module 4 graded: high; CHEM 121 module 3 graded: low; timer: MATH 100 1 h; timer: CHEM 121 2 h; timer: ECON 101 3 h | - |

## Calendar requests

**Day 1 (2026-12-07)**
- night plan: MATH 100 2, CHEM 121 2, ECON 101 2; requests: POST 3
  - POST sim-struggling-001 MATH 100: 2 h study 08:00-10:00
  - POST sim-struggling-002 CHEM 121: 2 h study 10:00-12:00
  - POST sim-struggling-003 ECON 101: 2 h study 12:00-14:00
- on-demand plan: MATH 100 2, CHEM 121 2, ECON 101 2; requests: no requests

**Day 2 (2026-12-08)**
- night plan: MATH 100 2, CHEM 121 2, ECON 101 2; requests: POST 3
  - POST sim-struggling-004 MATH 100: 2 h study 08:00-10:00
  - POST sim-struggling-005 CHEM 121: 2 h study 10:00-12:00
  - POST sim-struggling-006 ECON 101: 2 h study 12:00-14:00
- on-demand plan: MATH 100 2, CHEM 121 2, ECON 101 2; requests: no requests

**Day 3 (2026-12-09)**
- night plan: MATH 100 2, CHEM 121 2, ECON 101 2; requests: POST 3
  - POST sim-struggling-007 MATH 100: 2 h study 08:00-10:00
  - POST sim-struggling-008 CHEM 121: 2 h study 10:00-12:00
  - POST sim-struggling-009 ECON 101: 2 h study 12:00-14:00
- on-demand plan: MATH 100 2, CHEM 121 2, ECON 101 2; requests: no requests

**Day 4 (2026-12-10)**
- night plan: MATH 100 2, CHEM 121 2, ECON 101 2; requests: POST 3
  - POST sim-struggling-010 MATH 100: 2 h study 08:00-10:00
  - POST sim-struggling-011 CHEM 121: 2 h study 10:00-12:00
  - POST sim-struggling-012 ECON 101: 2 h study 12:00-14:00
- on-demand plan: MATH 100 2, CHEM 121 2, ECON 101 2; requests: no requests

**Day 5 (2026-12-11)**
- night plan: MATH 100 2, CHEM 121 1, ECON 101 3; requests: POST 3
  - POST sim-struggling-013 MATH 100: 2 h study 08:00-10:00
  - POST sim-struggling-014 CHEM 121: 1 h review 10:00-11:00
  - POST sim-struggling-015 ECON 101: 3 h study 11:00-14:00
- on-demand plan: MATH 100 2, CHEM 121 1, ECON 101 3; requests: no requests

**Day 6 (2026-12-12)**
- night plan: MATH 100 1, CHEM 121 2, ECON 101 3; requests: POST 3
  - POST sim-struggling-016 MATH 100: 1 h review 08:00-09:00
  - POST sim-struggling-017 CHEM 121: 2 h study 09:00-11:00
  - POST sim-struggling-018 ECON 101: 3 h study 11:00-14:00

**Day 7 (2026-12-13)**
- night plan: MATH 100 1, CHEM 121 2, ECON 101 3; requests: POST 3
  - POST sim-struggling-019 MATH 100: 1 h review 08:00-09:00
  - POST sim-struggling-020 CHEM 121: 2 h study 09:00-11:00
  - POST sim-struggling-021 ECON 101: 3 h study 11:00-14:00
- on-demand plan: MATH 100 1, CHEM 121 2, ECON 101 3; requests: no requests

## EU tables of the plan followed each day

Day 1 (2026-12-07), lambda 0.4
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 100      0       0.3523          0.7000   0.0723
MATH 100      1       0.3946          0.7027   0.1135
MATH 100      2       0.4242          0.7054   0.1420  <- chosen
MATH 100      3       0.4411          0.7080   0.1579
MATH 100      4       0.4518          0.7107   0.1675
MATH 100      5       0.4593          0.7134   0.1739
CHEM 121      0       0.6786          0.7000   0.3986
CHEM 121      1       0.7279          0.7027   0.4469
CHEM 121      2       0.7598          0.7054   0.4776  <- chosen
CHEM 121      3       0.7756          0.7080   0.4924
CHEM 121      4       0.7867          0.7107   0.5024
CHEM 121      5       0.7945          0.7134   0.5091
ECON 101      0       0.6286          0.7000   0.3486
ECON 101      1       0.6763          0.7027   0.3952
ECON 101      2       0.7018          0.7054   0.4196  <- chosen
ECON 101      3       0.7127          0.7080   0.4295
ECON 101      4       0.7175          0.7107   0.4332
ECON 101      5       0.7209          0.7134   0.4355
plan: 6 h in total, E[stress next] 0.7134, EU 1.6004
```

Day 2 (2026-12-08), lambda 0.4
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 100      0       0.3523          0.3561   0.2099
MATH 100      1       0.3946          0.3658   0.2483
MATH 100      2       0.4242          0.3755   0.2740  <- chosen
MATH 100      3       0.4411          0.3853   0.2870
MATH 100      4       0.4518          0.3950   0.2938
MATH 100      5       0.4593          0.4048   0.2974
CHEM 121      0       0.6786          0.3561   0.5362
CHEM 121      1       0.7279          0.3658   0.5816
CHEM 121      2       0.7598          0.3755   0.6095  <- chosen
CHEM 121      3       0.7756          0.3853   0.6215
CHEM 121      4       0.7867          0.3950   0.6287
CHEM 121      5       0.7945          0.4048   0.6326
ECON 101      0       0.6286          0.3561   0.4862
ECON 101      1       0.6763          0.3658   0.5300
ECON 101      2       0.7018          0.3755   0.5516  <- chosen
ECON 101      3       0.7127          0.3853   0.5586
ECON 101      4       0.7175          0.3950   0.5595
ECON 101      5       0.7209          0.4048   0.5590
plan: 6 h in total, E[stress next] 0.4048, EU 1.7238
```

Day 3 (2026-12-09), lambda 0.4
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 100      0       0.3523          0.4788   0.1608
MATH 100      1       0.3946          0.4889   0.1990
MATH 100      2       0.4242          0.4991   0.2246  <- chosen
MATH 100      3       0.4411          0.5092   0.2374
MATH 100      4       0.4518          0.5194   0.2440
MATH 100      5       0.4593          0.5295   0.2475
CHEM 121      0       0.7648          0.4788   0.5733
CHEM 121      1       0.7967          0.4889   0.6011
CHEM 121      2       0.8150          0.4991   0.6153  <- chosen
CHEM 121      3       0.8278          0.5092   0.6241
CHEM 121      4       0.8310          0.5194   0.6232
CHEM 121      5       0.8310          0.5295   0.6191
ECON 101      0       0.6837          0.4788   0.4922
ECON 101      1       0.7277          0.4889   0.5321
ECON 101      2       0.7490          0.4991   0.5494  <- chosen
ECON 101      3       0.7577          0.5092   0.5540
ECON 101      4       0.7610          0.5194   0.5533
ECON 101      5       0.7633          0.5295   0.5515
plan: 6 h in total, E[stress next] 0.5295, EU 1.7763
```

Day 4 (2026-12-10), lambda 0.4
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 100      0       0.4589          0.4639   0.2733
MATH 100      1       0.4960          0.4768   0.3053
MATH 100      2       0.5184          0.4898   0.3224  <- chosen
MATH 100      3       0.5340          0.5028   0.3329
MATH 100      4       0.5378          0.5157   0.3315
MATH 100      5       0.5378          0.5287   0.3264
CHEM 121      0       0.7921          0.4639   0.6066
CHEM 121      1       0.8225          0.4768   0.6317
CHEM 121      2       0.8402          0.4898   0.6443  <- chosen
CHEM 121      3       0.8526          0.5028   0.6515
CHEM 121      4       0.8557          0.5157   0.6494
CHEM 121      5       0.8557          0.5287   0.6442
ECON 101      0       0.6837          0.4639   0.4981
ECON 101      1       0.7277          0.4768   0.5369
ECON 101      2       0.7490          0.4898   0.5531  <- chosen
ECON 101      3       0.7577          0.5028   0.5566
ECON 101      4       0.7610          0.5157   0.5547
ECON 101      5       0.7633          0.5287   0.5518
plan: 6 h in total, E[stress next] 0.5287, EU 1.8961
```

Day 5 (2026-12-11), lambda 0.4
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 100      0       0.3655          0.5068   0.1628
MATH 100      1       0.4078          0.5087   0.2043
MATH 100      2       0.4374          0.5106   0.2331  <- chosen
MATH 100      3       0.4542          0.5125   0.2492
MATH 100      4       0.4649          0.5144   0.2591
MATH 100      5       0.4723          0.5163   0.2658
CHEM 121      0       0.7921          0.5068   0.5894
CHEM 121      1       0.8225          0.5087   0.6190  <- chosen
CHEM 121      2       0.8402          0.5106   0.6360
CHEM 121      3       0.8526          0.5125   0.6476
CHEM 121      4       0.8557          0.5144   0.6499
CHEM 121      5       0.8557          0.5163   0.6492
ECON 101      0       0.6292          0.5068   0.4265
ECON 101      1       0.6837          0.5087   0.4802
ECON 101      2       0.7194          0.5106   0.5151
ECON 101      3       0.7385          0.5125   0.5334  <- chosen
ECON 101      4       0.7518          0.5144   0.5460
ECON 101      5       0.7612          0.5163   0.5546
plan: 6 h in total, E[stress next] 0.5163, EU 1.7918
```

Day 6 (2026-12-12), lambda 0.4
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 100      0       0.4589          0.5295   0.2471
MATH 100      1       0.4833          0.5322   0.2704  <- chosen
MATH 100      2       0.4967          0.5349   0.2827
MATH 100      3       0.5060          0.5375   0.2910
MATH 100      4       0.5126          0.5384   0.2972
MATH 100      5       0.5172          0.5384   0.3018
CHEM 121      0       0.7921          0.5295   0.5803
CHEM 121      1       0.8225          0.5322   0.6096
CHEM 121      2       0.8402          0.5349   0.6263  <- chosen
CHEM 121      3       0.8526          0.5375   0.6376
CHEM 121      4       0.8557          0.5384   0.6403
CHEM 121      5       0.8557          0.5384   0.6403
ECON 101      0       0.6292          0.5295   0.4174
ECON 101      1       0.6746          0.5322   0.4617
ECON 101      2       0.7064          0.5349   0.4925
ECON 101      3       0.7242          0.5375   0.5092  <- chosen
ECON 101      4       0.7354          0.5384   0.5200
ECON 101      5       0.7432          0.5384   0.5278
plan: 6 h in total, E[stress next] 0.5384, EU 1.8324
```

Day 7 (2026-12-13), lambda 0.4
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 100      0       0.5494          0.5384   0.3340
MATH 100      1       0.5746          0.5384   0.3593  <- chosen
MATH 100      2       0.5885          0.5384   0.3732
MATH 100      3       0.5983          0.5384   0.3829
MATH 100      4       0.6051          0.5384   0.3897
MATH 100      5       0.6098          0.5384   0.3945
CHEM 121      0       0.7916          0.5384   0.5763
CHEM 121      1       0.8220          0.5384   0.6067
CHEM 121      2       0.8398          0.5384   0.6245  <- chosen
CHEM 121      3       0.8523          0.5384   0.6369
CHEM 121      4       0.8554          0.5384   0.6400
CHEM 121      5       0.8554          0.5384   0.6400
ECON 101      0       0.6874          0.5384   0.4720
ECON 101      1       0.7265          0.5384   0.5112
ECON 101      2       0.7497          0.5384   0.5343
ECON 101      3       0.7659          0.5384   0.5505  <- chosen
ECON 101      4       0.7699          0.5384   0.5545
ECON 101      5       0.7699          0.5384   0.5545
plan: 6 h in total, E[stress next] 0.5384, EU 1.9650
```

