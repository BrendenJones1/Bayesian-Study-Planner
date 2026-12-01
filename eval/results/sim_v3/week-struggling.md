# Week simulation: struggling (simulated data, seed 0)

Three exams in 4 to 9 days, mostly low mastery, little study so far, coursework near or below the target, two assignments due in the next two days.

Lambda: balanced (0.4). Each night plans tomorrow from events dated before it; on a day with new morning evidence the day is re-planned on demand and that plan is followed. The `.ics` holds the week's final blocks.

| Day | Date | Days left | Study so far | Load now / base tomorrow | H (source) | Hours per course | Total | P(final>=t) at chosen hours | E[stress next] | Re-plan | Evidence revealed | Why the hours changed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2026-12-07 Mon | MATH 100 7 (d3_7), CHEM 121 9 (gt7), ECON 101 12 (gt7) | MATH 100 low, CHEM 121 low, ECON 101 unobserved | high / med, tap high | 6 (manual hours) | MATH 100 0, CHEM 121 3, ECON 101 3 | 6 | MATH 100 0.364, CHEM 121 0.759, ECON 101 0.714 | 0.713 | night + on demand, hours unchanged | stress tap: high; ECON 101 module 4 graded: med; timer: ECON 101 3 h | - |
| 2 | 2026-12-08 Tue | MATH 100 6 (d3_7), CHEM 121 8 (gt7), ECON 101 11 (gt7) | MATH 100 low, CHEM 121 low, ECON 101 low | high / med | 6 (manual hours) | MATH 100 0, CHEM 121 3, ECON 101 3 | 6 | MATH 100 0.364, CHEM 121 0.759, ECON 101 0.667 | 0.541 | night + on demand, hours unchanged | new deadline due day 3; timer: CHEM 121 3 h; timer: ECON 101 3 h | - |
| 3 | 2026-12-09 Wed | MATH 100 5 (d3_7), CHEM 121 7 (d3_7), ECON 101 10 (gt7) | MATH 100 low, CHEM 121 low, ECON 101 low | med / low | 6 (manual hours) | MATH 100 0, CHEM 121 2, ECON 101 4 | 6 | MATH 100 0.364, CHEM 121 0.749, ECON 101 0.768 | 0.530 | night + on demand, hours unchanged | ECON 101 module 5 graded: med; timer: ECON 101 4 h | CHEM 121 3 to 2, ECON 101 3 to 4; evidence that differs from the day before: ECON 101 mastery_5 unobserved to med; load_now high to med; base_load_tomorrow med to low |
| 4 | 2026-12-10 Thu | MATH 100 4 (d3_7), CHEM 121 6 (d3_7), ECON 101 9 (gt7) | MATH 100 low, CHEM 121 low, ECON 101 med | low / low | 6 (manual hours) | MATH 100 0, CHEM 121 3, ECON 101 3 | 6 | MATH 100 0.578, CHEM 121 0.676, ECON 101 0.782 | 0.507 | night + on demand, hours unchanged | MATH 100 module 5 graded: high; CHEM 121 module 4 graded: low; timer: CHEM 121 3 h; timer: ECON 101 3 h | CHEM 121 2 to 3, ECON 101 4 to 3; evidence that differs from the day before: MATH 100 mastery_5 unobserved to high; CHEM 121 mastery_4 unobserved to low; ECON 101 study_so_far low to med; load_now med to low |
| 5 | 2026-12-11 Fri | MATH 100 3 (d3_7), CHEM 121 5 (d3_7), ECON 101 8 (gt7) | MATH 100 low, CHEM 121 low, ECON 101 med | low / med | 6 (manual hours) | MATH 100 0, CHEM 121 3, ECON 101 3 | 6 | MATH 100 0.578, CHEM 121 0.676, ECON 101 0.782 | 0.516 | night + on demand, hours unchanged | ECON 101 module 6 graded: low | - |
| 6 | 2026-12-12 Sat | MATH 100 2 (le2), CHEM 121 4 (d3_7), ECON 101 7 (d3_7) | MATH 100 low, CHEM 121 low, ECON 101 med | med / med | 6 (manual hours) | MATH 100 0, CHEM 121 3, ECON 101 3 | 6 | MATH 100 0.578, CHEM 121 0.676, ECON 101 0.779 | 0.538 | night only | timer: CHEM 121 3 h; timer: ECON 101 3 h | - |
| 7 | 2026-12-13 Sun | MATH 100 1 (le2), CHEM 121 3 (d3_7), ECON 101 6 (d3_7) | MATH 100 low, CHEM 121 med, ECON 101 high | med / high | 6 (manual hours) | MATH 100 0, CHEM 121 1, ECON 101 1 | 2 | MATH 100 0.578, CHEM 121 0.520, ECON 101 0.782 | 0.538 | night + on demand, hours changed | MATH 100 module 4 graded: med; CHEM 121 module 3 graded: low; timer: CHEM 121 1 h; timer: ECON 101 1 h | CHEM 121 3 to 1, ECON 101 3 to 1; evidence that differs from the day before: MATH 100 mastery_4 unobserved to med; CHEM 121 study_so_far low to med; CHEM 121 mastery_3 unobserved to low; ECON 101 study_so_far med to high; base_load_tomorrow med to high |

## Calendar requests

**Day 1 (2026-12-07)**
- night plan: MATH 100 0, CHEM 121 3, ECON 101 3; requests: POST 2
  - POST sim-struggling-001 CHEM 121: 3 h study 08:00-11:00
  - POST sim-struggling-002 ECON 101: 3 h study 11:00-14:00
- on-demand plan: MATH 100 0, CHEM 121 3, ECON 101 3; requests: no requests

**Day 2 (2026-12-08)**
- night plan: MATH 100 0, CHEM 121 3, ECON 101 3; requests: POST 2
  - POST sim-struggling-003 CHEM 121: 3 h study 08:00-11:00
  - POST sim-struggling-004 ECON 101: 3 h study 11:00-14:00
- on-demand plan: MATH 100 0, CHEM 121 3, ECON 101 3; requests: no requests

**Day 3 (2026-12-09)**
- night plan: MATH 100 0, CHEM 121 2, ECON 101 4; requests: POST 2
  - POST sim-struggling-005 CHEM 121: 2 h study 08:00-10:00
  - POST sim-struggling-006 ECON 101: 4 h study 10:00-14:00
- on-demand plan: MATH 100 0, CHEM 121 2, ECON 101 4; requests: no requests

**Day 4 (2026-12-10)**
- night plan: MATH 100 0, CHEM 121 3, ECON 101 3; requests: POST 2
  - POST sim-struggling-007 CHEM 121: 3 h study 08:00-11:00
  - POST sim-struggling-008 ECON 101: 3 h study 11:00-14:00
- on-demand plan: MATH 100 0, CHEM 121 3, ECON 101 3; requests: no requests

**Day 5 (2026-12-11)**
- night plan: MATH 100 0, CHEM 121 3, ECON 101 3; requests: POST 2
  - POST sim-struggling-009 CHEM 121: 3 h study 08:00-11:00
  - POST sim-struggling-010 ECON 101: 3 h study 11:00-14:00
- on-demand plan: MATH 100 0, CHEM 121 3, ECON 101 3; requests: no requests

**Day 6 (2026-12-12)**
- night plan: MATH 100 0, CHEM 121 3, ECON 101 3; requests: POST 2
  - POST sim-struggling-011 CHEM 121: 3 h study 08:00-11:00
  - POST sim-struggling-012 ECON 101: 3 h study 11:00-14:00

**Day 7 (2026-12-13)**
- night plan: MATH 100 0, CHEM 121 4, ECON 101 1; requests: POST 2
  - POST sim-struggling-013 CHEM 121: 4 h study 08:00-12:00
  - POST sim-struggling-014 ECON 101: 1 h review 12:00-13:00
- on-demand plan: MATH 100 0, CHEM 121 1, ECON 101 1; requests: PATCH 2
  - PATCH sim-struggling-013 CHEM 121: 1 h review 08:00-09:00
  - PATCH sim-struggling-014 ECON 101: 1 h review 09:00-10:00

## EU tables of the plan followed each day

Day 1 (2026-12-07), lambda 0.4
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 100      0       0.3644          0.7000   0.0844  <- chosen
MATH 100      1       0.3691          0.7027   0.0880
MATH 100      2       0.3724          0.7054   0.0903
MATH 100      3       0.3777          0.7080   0.0944
MATH 100      4       0.3822          0.7107   0.0979
MATH 100      5       0.3854          0.7134   0.1001
CHEM 121      0       0.7300          0.7000   0.4500
CHEM 121      1       0.7434          0.7027   0.4623
CHEM 121      2       0.7528          0.7054   0.4707
CHEM 121      3       0.7593          0.7080   0.4761  <- chosen
CHEM 121      4       0.7639          0.7107   0.4796
CHEM 121      5       0.7671          0.7134   0.4817
ECON 101      0       0.6830          0.7000   0.4030
ECON 101      1       0.6979          0.7027   0.4168
ECON 101      2       0.7080          0.7054   0.4258
ECON 101      3       0.7137          0.7080   0.4305  <- chosen
ECON 101      4       0.7162          0.7107   0.4319
ECON 101      5       0.7179          0.7134   0.4326
plan: 6 h in total, E[stress next] 0.7134, EU 1.5520
```

Day 2 (2026-12-08), lambda 0.4
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 100      0       0.3644          0.5293   0.1526  <- chosen
MATH 100      1       0.3691          0.5316   0.1565
MATH 100      2       0.3724          0.5339   0.1589
MATH 100      3       0.3777          0.5362   0.1632
MATH 100      4       0.3822          0.5385   0.1668
MATH 100      5       0.3854          0.5407   0.1691
CHEM 121      0       0.7300          0.5293   0.5182
CHEM 121      1       0.7434          0.5316   0.5308
CHEM 121      2       0.7528          0.5339   0.5393
CHEM 121      3       0.7593          0.5362   0.5449  <- chosen
CHEM 121      4       0.7639          0.5385   0.5485
CHEM 121      5       0.7671          0.5407   0.5508
ECON 101      0       0.6376          0.5293   0.4259
ECON 101      1       0.6487          0.5316   0.4361
ECON 101      2       0.6577          0.5339   0.4442
ECON 101      3       0.6670          0.5362   0.4525  <- chosen
ECON 101      4       0.6735          0.5385   0.4581
ECON 101      5       0.6780          0.5407   0.4617
plan: 6 h in total, E[stress next] 0.5407, EU 1.5744
```

Day 3 (2026-12-09), lambda 0.4
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 100      0       0.3644          0.4788   0.1729  <- chosen
MATH 100      1       0.3691          0.4889   0.1735
MATH 100      2       0.3724          0.4991   0.1728
MATH 100      3       0.3777          0.5092   0.1740
MATH 100      4       0.3822          0.5194   0.1745
MATH 100      5       0.3854          0.5295   0.1736
CHEM 121      0       0.7300          0.4788   0.5385
CHEM 121      1       0.7412          0.4889   0.5456
CHEM 121      2       0.7490          0.4991   0.5494  <- chosen
CHEM 121      3       0.7545          0.5092   0.5508
CHEM 121      4       0.7583          0.5194   0.5505
CHEM 121      5       0.7609          0.5295   0.5491
ECON 101      0       0.7326          0.4788   0.5411
ECON 101      1       0.7396          0.4889   0.5441
ECON 101      2       0.7474          0.4991   0.5478
ECON 101      3       0.7596          0.5092   0.5559
ECON 101      4       0.7682          0.5194   0.5604  <- chosen
ECON 101      5       0.7741          0.5295   0.5623
plan: 6 h in total, E[stress next] 0.5295, EU 1.6697
```

Day 4 (2026-12-10), lambda 0.4
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 100      0       0.5780          0.4541   0.3964  <- chosen
MATH 100      1       0.5745          0.4647   0.3886
MATH 100      2       0.5720          0.4752   0.3819
MATH 100      3       0.5811          0.4857   0.3868
MATH 100      4       0.5909          0.4963   0.3924
MATH 100      5       0.5977          0.5068   0.3950
CHEM 121      0       0.6513          0.4541   0.4697
CHEM 121      1       0.6636          0.4647   0.4778
CHEM 121      2       0.6722          0.4752   0.4821
CHEM 121      3       0.6763          0.4857   0.4820  <- chosen
CHEM 121      4       0.6785          0.4963   0.4800
CHEM 121      5       0.6801          0.5068   0.4773
ECON 101      0       0.7407          0.4541   0.5591
ECON 101      1       0.7588          0.4647   0.5729
ECON 101      2       0.7762          0.4752   0.5861
ECON 101      3       0.7818          0.4857   0.5875  <- chosen
ECON 101      4       0.7818          0.4963   0.5833
ECON 101      5       0.7818          0.5068   0.5791
plan: 6 h in total, E[stress next] 0.5068, EU 1.8334
```

Day 5 (2026-12-11), lambda 0.4
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 100      0       0.5780          0.5068   0.3753  <- chosen
MATH 100      1       0.5745          0.5087   0.3710
MATH 100      2       0.5720          0.5106   0.3677
MATH 100      3       0.5811          0.5125   0.3761
MATH 100      4       0.5909          0.5144   0.3851
MATH 100      5       0.5977          0.5163   0.3911
CHEM 121      0       0.6513          0.5068   0.4486
CHEM 121      1       0.6636          0.5087   0.4601
CHEM 121      2       0.6722          0.5106   0.4680
CHEM 121      3       0.6763          0.5125   0.4713  <- chosen
CHEM 121      4       0.6785          0.5144   0.4727
CHEM 121      5       0.6801          0.5163   0.4735
ECON 101      0       0.7407          0.5068   0.5380
ECON 101      1       0.7588          0.5087   0.5553
ECON 101      2       0.7762          0.5106   0.5719
ECON 101      3       0.7818          0.5125   0.5768  <- chosen
ECON 101      4       0.7818          0.5144   0.5760
ECON 101      5       0.7818          0.5163   0.5753
plan: 6 h in total, E[stress next] 0.5163, EU 1.8296
```

Day 6 (2026-12-12), lambda 0.4
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 100      0       0.5780          0.5295   0.3662  <- chosen
MATH 100      1       0.5759          0.5322   0.3630
MATH 100      2       0.5744          0.5349   0.3604
MATH 100      3       0.5733          0.5375   0.3583
MATH 100      4       0.5726          0.5384   0.3572
MATH 100      5       0.5721          0.5384   0.3567
CHEM 121      0       0.6513          0.5295   0.4395
CHEM 121      1       0.6636          0.5322   0.4507
CHEM 121      2       0.6722          0.5349   0.4583
CHEM 121      3       0.6763          0.5375   0.4613  <- chosen
CHEM 121      4       0.6785          0.5384   0.4631
CHEM 121      5       0.6801          0.5384   0.4647
ECON 101      0       0.7407          0.5295   0.5289
ECON 101      1       0.7546          0.5322   0.5417
ECON 101      2       0.7691          0.5349   0.5552
ECON 101      3       0.7793          0.5375   0.5643  <- chosen
ECON 101      4       0.7818          0.5384   0.5664
ECON 101      5       0.7818          0.5384   0.5664
plan: 6 h in total, E[stress next] 0.5384, EU 1.8182
```

Day 7 (2026-12-13), lambda 0.4
```
course    hours  P(final>=t)  E[stress next]       EU
MATH 100      0       0.5780          0.5384   0.3627  <- chosen
MATH 100      1       0.5759          0.5384   0.3605
MATH 100      2       0.5744          0.5384   0.3590
MATH 100      3       0.5733          0.5384   0.3580
MATH 100      4       0.5726          0.5384   0.3572
MATH 100      5       0.5721          0.5384   0.3567
CHEM 121      0       0.5146          0.5384   0.2992
CHEM 121      1       0.5198          0.5384   0.3045  <- chosen
CHEM 121      2       0.5180          0.5384   0.3027
CHEM 121      3       0.5167          0.5384   0.3014
CHEM 121      4       0.5164          0.5384   0.3011
CHEM 121      5       0.5164          0.5384   0.3011
ECON 101      0       0.7626          0.5384   0.5473
ECON 101      1       0.7818          0.5384   0.5664  <- chosen
ECON 101      2       0.7818          0.5384   0.5664
ECON 101      3       0.7818          0.5384   0.5664
ECON 101      4       0.7818          0.5384   0.5664
ECON 101      5       0.7818          0.5384   0.5664
plan: 2 h in total, E[stress next] 0.5384, EU 1.6643
```

