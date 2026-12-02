# Week simulation: struggling (simulated data, seed 0)

Three exams in 4 to 9 days, mostly low mastery, little study so far, coursework near or below the target, two assignments due in the next two days.

Lambda: balanced (5.0). Each night plans tomorrow from events dated before it; on a day with new morning evidence the day is re-planned on demand and that plan is followed. The `.ics` holds the week's final blocks.

| Day | Date | Days left | Study so far | Load now / base tomorrow | H (source) | Hours per course | Total | P(final>=t) at chosen hours | E[stress next] | Re-plan | Evidence revealed | Why the hours changed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2026-12-07 Mon | MATH 100 7 (d3_7), CHEM 121 9 (gt7), ECON 101 12 (gt7) | MATH 100 low, CHEM 121 low, ECON 101 unobserved | high / med, tap high | 6 (manual hours) | MATH 100 0, CHEM 121 1, ECON 101 1 | 2 | MATH 100 0.364, CHEM 121 0.743, ECON 101 0.698 | 0.705 | night + on demand, hours unchanged | stress tap: high; ECON 101 module 4 graded: med; timer: ECON 101 1 h | - |
| 2 | 2026-12-08 Tue | MATH 100 6 (d3_7), CHEM 121 8 (gt7), ECON 101 11 (gt7) | MATH 100 low, CHEM 121 low, ECON 101 low | high / med | 6 (manual hours) | MATH 100 0, CHEM 121 1, ECON 101 0 | 1 | MATH 100 0.364, CHEM 121 0.743, ECON 101 0.638 | 0.532 | night + on demand, hours changed | new deadline due day 3; timer: CHEM 121 1 h | ECON 101 1 to 0; evidence that differs from the day before: ECON 101 study_so_far unobserved to low |
| 3 | 2026-12-09 Wed | MATH 100 5 (d3_7), CHEM 121 7 (d3_7), ECON 101 10 (gt7) | MATH 100 low, CHEM 121 low, ECON 101 low | med / med | 6 (manual hours) | MATH 100 0, CHEM 121 2, ECON 101 4 | 6 | MATH 100 0.364, CHEM 121 0.749, ECON 101 0.768 | 0.538 | night + on demand, hours changed | ECON 101 module 5 graded: med; new deadline due day 6; timer: ECON 101 4 h | CHEM 121 1 to 2, ECON 101 0 to 4; evidence that differs from the day before: ECON 101 mastery_5 unobserved to med; load_now high to med |
| 4 | 2026-12-10 Thu | MATH 100 4 (d3_7), CHEM 121 6 (d3_7), ECON 101 9 (gt7) | MATH 100 low, CHEM 121 low, ECON 101 low | med / med | 6 (manual hours) | MATH 100 0, CHEM 121 2, ECON 101 4 | 6 | MATH 100 0.578, CHEM 121 0.672, ECON 101 0.768 | 0.538 | night + on demand, hours unchanged | MATH 100 module 5 graded: high; CHEM 121 module 4 graded: low; timer: CHEM 121 2 h; timer: ECON 101 4 h | - |
| 5 | 2026-12-11 Fri | MATH 100 3 (d3_7), CHEM 121 5 (d3_7), ECON 101 8 (gt7) | MATH 100 low, CHEM 121 low, ECON 101 med | med / high | 6 (manual hours) | MATH 100 0, CHEM 121 3, ECON 101 3 | 6 | MATH 100 0.578, CHEM 121 0.676, ECON 101 0.782 | 0.538 | night + on demand, hours unchanged | ECON 101 module 6 graded: low | CHEM 121 2 to 3, ECON 101 4 to 3; evidence that differs from the day before: ECON 101 study_so_far low to med; ECON 101 mastery_6 unobserved to low; base_load_tomorrow med to high |
| 6 | 2026-12-12 Sat | MATH 100 2 (le2), CHEM 121 4 (d3_7), ECON 101 7 (d3_7) | MATH 100 low, CHEM 121 low, ECON 101 med | high / med | 6 (manual hours) | MATH 100 0, CHEM 121 3, ECON 101 3 | 6 | MATH 100 0.578, CHEM 121 0.676, ECON 101 0.779 | 0.541 | night only | timer: CHEM 121 3 h; timer: ECON 101 3 h | - |
| 7 | 2026-12-13 Sun | MATH 100 1 (le2), CHEM 121 3 (d3_7), ECON 101 6 (d3_7) | MATH 100 low, CHEM 121 med, ECON 101 med | med / high | 6 (manual hours) | MATH 100 0, CHEM 121 1, ECON 101 4 | 5 | MATH 100 0.578, CHEM 121 0.520, ECON 101 0.782 | 0.538 | night + on demand, hours changed | MATH 100 module 4 graded: med; CHEM 121 module 3 graded: low; timer: CHEM 121 1 h; timer: ECON 101 4 h | CHEM 121 3 to 1, ECON 101 3 to 4; evidence that differs from the day before: MATH 100 mastery_4 unobserved to med; CHEM 121 study_so_far low to med; CHEM 121 mastery_3 unobserved to low; load_now high to med; base_load_tomorrow med to high |

## Calendar requests

**Day 1 (2026-12-07)**
- night plan: MATH 100 0, CHEM 121 1, ECON 101 1; requests: POST 2
  - POST sim-struggling-001 CHEM 121: 1 h review 08:00-09:00
  - POST sim-struggling-002 ECON 101: 1 h review 09:00-10:00
- on-demand plan: MATH 100 0, CHEM 121 1, ECON 101 1; requests: no requests

**Day 2 (2026-12-08)**
- night plan: MATH 100 0, CHEM 121 0, ECON 101 0; requests: no requests
- on-demand plan: MATH 100 0, CHEM 121 1, ECON 101 0; requests: POST 1
  - POST sim-struggling-003 CHEM 121: 1 h review 08:00-09:00

**Day 3 (2026-12-09)**
- night plan: MATH 100 0, CHEM 121 0, ECON 101 0; requests: no requests
- on-demand plan: MATH 100 0, CHEM 121 2, ECON 101 4; requests: POST 2
  - POST sim-struggling-004 CHEM 121: 2 h study 08:00-10:00
  - POST sim-struggling-005 ECON 101: 4 h study 10:00-14:00

**Day 4 (2026-12-10)**
- night plan: MATH 100 0, CHEM 121 2, ECON 101 4; requests: POST 2
  - POST sim-struggling-006 CHEM 121: 2 h study 08:00-10:00
  - POST sim-struggling-007 ECON 101: 4 h study 10:00-14:00
- on-demand plan: MATH 100 0, CHEM 121 2, ECON 101 4; requests: no requests

**Day 5 (2026-12-11)**
- night plan: MATH 100 0, CHEM 121 3, ECON 101 3; requests: POST 2
  - POST sim-struggling-008 CHEM 121: 3 h study 08:00-11:00
  - POST sim-struggling-009 ECON 101: 3 h study 11:00-14:00
- on-demand plan: MATH 100 0, CHEM 121 3, ECON 101 3; requests: no requests

**Day 6 (2026-12-12)**
- night plan: MATH 100 0, CHEM 121 3, ECON 101 3; requests: POST 2
  - POST sim-struggling-010 CHEM 121: 3 h study 08:00-11:00
  - POST sim-struggling-011 ECON 101: 3 h study 11:00-14:00

**Day 7 (2026-12-13)**
- night plan: MATH 100 0, CHEM 121 3, ECON 101 3; requests: POST 2
  - POST sim-struggling-012 CHEM 121: 3 h study 08:00-11:00
  - POST sim-struggling-013 ECON 101: 3 h study 11:00-14:00
- on-demand plan: MATH 100 0, CHEM 121 1, ECON 101 4; requests: PATCH 2
  - PATCH sim-struggling-012 CHEM 121: 1 h review 08:00-09:00
  - PATCH sim-struggling-013 ECON 101: 4 h study 09:00-13:00

## EU tables of the plan followed each day

Day 1 (2026-12-07), lambda 5.0
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 100      0       0.3644          0.7000  -3.1356  <- chosen
MATH 100      1       0.3691          0.7027  -3.1443
MATH 100      2       0.3724          0.7054  -3.1544
MATH 100      3       0.3777          0.7080  -3.1626
MATH 100      4       0.3822          0.7107  -3.1714
MATH 100      5       0.3854          0.7134  -3.1817
CHEM 121      0       0.7300          0.7000  -2.7700
CHEM 121      1       0.7434          0.7027  -2.7700  <- chosen
CHEM 121      2       0.7528          0.7054  -2.7740
CHEM 121      3       0.7593          0.7080  -2.7809
CHEM 121      4       0.7639          0.7107  -2.7898
CHEM 121      5       0.7671          0.7134  -2.8000
ECON 101      0       0.6830          0.7000  -2.8170
ECON 101      1       0.6979          0.7027  -2.8155  <- chosen
ECON 101      2       0.7080          0.7054  -2.8189
ECON 101      3       0.7137          0.7080  -2.8266
ECON 101      4       0.7162          0.7107  -2.8375
ECON 101      5       0.7179          0.7134  -2.8491
plan: 2 h in total, E[stress next] 0.7054, EU -1.7211
```

Day 2 (2026-12-08), lambda 5.0
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 100      0       0.3644          0.5293  -2.2823  <- chosen
MATH 100      1       0.3691          0.5316  -2.2890
MATH 100      2       0.3724          0.5339  -2.2971
MATH 100      3       0.3777          0.5362  -2.3033
MATH 100      4       0.3822          0.5385  -2.3101
MATH 100      5       0.3854          0.5407  -2.3183
CHEM 121      0       0.7300          0.5293  -1.9167
CHEM 121      1       0.7434          0.5316  -1.9147  <- chosen
CHEM 121      2       0.7528          0.5339  -1.9167
CHEM 121      3       0.7593          0.5362  -1.9216
CHEM 121      4       0.7639          0.5385  -1.9284
CHEM 121      5       0.7671          0.5407  -1.9367
ECON 101      0       0.6376          0.5293  -2.0090  <- chosen
ECON 101      1       0.6487          0.5316  -2.0094
ECON 101      2       0.6577          0.5339  -2.0118
ECON 101      3       0.6670          0.5362  -2.0139
ECON 101      4       0.6735          0.5385  -2.0189
ECON 101      5       0.6780          0.5407  -2.0257
plan: 1 h in total, E[stress next] 0.5316, EU -0.9127
```

Day 3 (2026-12-09), lambda 5.0
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 100      0       0.3644          0.5295  -2.2833  <- chosen
MATH 100      1       0.3691          0.5313  -2.2875
MATH 100      2       0.3724          0.5331  -2.2930
MATH 100      3       0.3777          0.5349  -2.2966
MATH 100      4       0.3822          0.5366  -2.3009
MATH 100      5       0.3854          0.5384  -2.3066
CHEM 121      0       0.7300          0.5295  -1.9177
CHEM 121      1       0.7412          0.5313  -1.9154
CHEM 121      2       0.7490          0.5331  -1.9164  <- chosen
CHEM 121      3       0.7545          0.5349  -1.9198
CHEM 121      4       0.7583          0.5366  -1.9249
CHEM 121      5       0.7609          0.5384  -1.9311
ECON 101      0       0.7326          0.5295  -1.9151
ECON 101      1       0.7396          0.5313  -1.9169
ECON 101      2       0.7474          0.5331  -1.9180
ECON 101      3       0.7596          0.5349  -1.9147
ECON 101      4       0.7682          0.5366  -1.9150  <- chosen
ECON 101      5       0.7741          0.5384  -1.9179
plan: 6 h in total, E[stress next] 0.5384, EU -0.8105
```

Day 4 (2026-12-10), lambda 5.0
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 100      0       0.5780          0.5295  -2.0697  <- chosen
MATH 100      1       0.5745          0.5313  -2.0821
MATH 100      2       0.5720          0.5331  -2.0935
MATH 100      3       0.5811          0.5349  -2.0932
MATH 100      4       0.5909          0.5366  -2.0923
MATH 100      5       0.5977          0.5384  -2.0944
CHEM 121      0       0.6513          0.5295  -1.9964
CHEM 121      1       0.6636          0.5313  -1.9930
CHEM 121      2       0.6722          0.5331  -1.9932  <- chosen
CHEM 121      3       0.6763          0.5349  -1.9980
CHEM 121      4       0.6785          0.5366  -2.0047
CHEM 121      5       0.6801          0.5384  -2.0120
ECON 101      0       0.7326          0.5295  -1.9151
ECON 101      1       0.7396          0.5313  -1.9169
ECON 101      2       0.7474          0.5331  -1.9180
ECON 101      3       0.7596          0.5349  -1.9147
ECON 101      4       0.7682          0.5366  -1.9150  <- chosen
ECON 101      5       0.7741          0.5384  -1.9179
plan: 6 h in total, E[stress next] 0.5384, EU -0.6736
```

Day 5 (2026-12-11), lambda 5.0
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 100      0       0.5780          0.5384  -2.1140  <- chosen
MATH 100      1       0.5745          0.5384  -2.1176
MATH 100      2       0.5720          0.5384  -2.1201
MATH 100      3       0.5811          0.5384  -2.1109
MATH 100      4       0.5909          0.5384  -2.1012
MATH 100      5       0.5977          0.5384  -2.0944
CHEM 121      0       0.6513          0.5384  -2.0407
CHEM 121      1       0.6636          0.5384  -2.0284
CHEM 121      2       0.6722          0.5384  -2.0198
CHEM 121      3       0.6763          0.5384  -2.0158  <- chosen
CHEM 121      4       0.6785          0.5384  -2.0135
CHEM 121      5       0.6801          0.5384  -2.0120
ECON 101      0       0.7407          0.5384  -1.9513
ECON 101      1       0.7588          0.5384  -1.9333
ECON 101      2       0.7762          0.5384  -1.9159
ECON 101      3       0.7818          0.5384  -1.9102  <- chosen
ECON 101      4       0.7818          0.5384  -1.9102
ECON 101      5       0.7818          0.5384  -1.9102
plan: 6 h in total, E[stress next] 0.5384, EU -0.6559
```

Day 6 (2026-12-12), lambda 5.0
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 100      0       0.5780          0.5293  -2.0687  <- chosen
MATH 100      1       0.5759          0.5328  -2.0879
MATH 100      2       0.5744          0.5362  -2.1065
MATH 100      3       0.5733          0.5396  -2.1247
MATH 100      4       0.5726          0.5407  -2.1312
MATH 100      5       0.5721          0.5407  -2.1317
CHEM 121      0       0.6513          0.5293  -1.9953
CHEM 121      1       0.6636          0.5328  -2.0002
CHEM 121      2       0.6722          0.5362  -2.0087
CHEM 121      3       0.6763          0.5396  -2.0218  <- chosen
CHEM 121      4       0.6785          0.5407  -2.0253
CHEM 121      5       0.6801          0.5407  -2.0237
ECON 101      0       0.7407          0.5293  -1.9060
ECON 101      1       0.7546          0.5328  -1.9092
ECON 101      2       0.7691          0.5362  -1.9118
ECON 101      3       0.7793          0.5396  -1.9188  <- chosen
ECON 101      4       0.7818          0.5407  -1.9219
ECON 101      5       0.7818          0.5407  -1.9219
plan: 6 h in total, E[stress next] 0.5407, EU -0.6702
```

Day 7 (2026-12-13), lambda 5.0
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 100      0       0.5780          0.5384  -2.1140  <- chosen
MATH 100      1       0.5759          0.5384  -2.1162
MATH 100      2       0.5744          0.5384  -2.1177
MATH 100      3       0.5733          0.5384  -2.1187
MATH 100      4       0.5726          0.5384  -2.1194
MATH 100      5       0.5721          0.5384  -2.1199
CHEM 121      0       0.5146          0.5384  -2.1774
CHEM 121      1       0.5198          0.5384  -2.1722  <- chosen
CHEM 121      2       0.5180          0.5384  -2.1740
CHEM 121      3       0.5167          0.5384  -2.1753
CHEM 121      4       0.5164          0.5384  -2.1756
CHEM 121      5       0.5164          0.5384  -2.1756
ECON 101      0       0.7407          0.5384  -1.9513
ECON 101      1       0.7546          0.5384  -1.9374
ECON 101      2       0.7691          0.5384  -1.9229
ECON 101      3       0.7793          0.5384  -1.9127
ECON 101      4       0.7818          0.5384  -1.9102  <- chosen
ECON 101      5       0.7818          0.5384  -1.9102
plan: 5 h in total, E[stress next] 0.5384, EU -0.8124
```

