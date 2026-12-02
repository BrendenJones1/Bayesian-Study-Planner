# Greedy versus the DP (v3)

Greedy (marginal allocation, Fox 1966) adds one hour at a time to the course whose next hour raises expected utility most and stops when no single hour helps; the DP (Bellman 1957) is exact. This file counts how often greedy finds the DP's optimum and how much EU it loses when it does not. Loss = DP EU minus greedy EU; a loss within 1e-09 is a tie and counts as 0. Greedy is a comparison only: it never chooses a plan (invariant 5k).

Simulated students and synthetic instances only. The three sources are reported separately and are never pooled into one rate. Regenerate with `python -m bsp_eval.greedy_report --out eval/results/greedy_vs_dp.md`; `eval/tests/test_greedy_report.py` regenerates it and compares. Nothing here changes a persona, scenario, constant or table.

## Summary

Every number below is computed from the per-instance rows further down.

| Group | Instances | Greedy optimal | Optimality rate | Average loss, all instances | Average loss, where greedy loses | Worst loss |
| --- | --- | --- | --- | --- | --- | --- |
| A: Simulated runs (night and on-demand), 4 weeks x 3 seeds | 143 | 124 | 86.7% | 0.00085509 | 0.00643565 | 0.01526794 |
| B: Named scenarios | 46 | 46 | 100.0% | 0.00000000 | 0.00000000 | 0.00000000 |
| C: Synthetic random instances (stress test of the solver, not model behaviour) | 2000 | 1471 | 73.6% | 0.07858934 | 0.29712414 | 1.23591703 |

- **Model-based sources (A and B).** Greedy found the DP's optimum on 124 of 143 simulated runs (A) and on 46 of 46 named scenarios (B). Where it lost, the largest loss was 0.01526794 EU (advanced seed 2 day 6 night); that is -1.17% of the DP plan's EU. These are the rates as found; nothing was tuned to move them.
- **Synthetic stress test (C).** The failure rate here depends on how the random instances were built (a third of them have threshold rows, a third arbitrary rows), so it is not a rate for students. What it shows is where greedy is exact and where it is not: see the table by kind of p row.

## Why greedy can fail here

Greedy is exact when each course's return per hour diminishes (Fox 1966). The reward here is P(final >= t), the chance of crossing a threshold, and that need not diminish: the first hours can move the chance very little while a later hour moves it a lot. A greedy step looks one hour ahead, sees an EU change of (small gain in P) minus (stress cost of one more hour), and stops when that is not positive, before it reaches the hour where P jumps. The DP looks at every allocation, so it takes the hours together. The worked example and the failures below show it.

In the worst model-based case (advanced seed 2 day 6 night), MATH 101's successive hours raise P(final>=t) by +0.0009, +0.0130, +0.0091, +0.0064, +0.0045: the gains do not diminish (a later hour gains more than an earlier one), so Fox's condition fails and a step-by-step rule can stop before the hour that pays.

## The design's own example, reproduced

p(0..3 h) = 0.30, 0.31, 0.33, 0.60 (0.60 at 4 and 5 h), one course, lambda 1 and E[stress next] = 0.04 per hour, H = 5 h. The first hour changes EU by 0.01 - 0.04 = -0.03, so greedy stops at 0 h.

- Greedy: 0 h, EU 0.30
- DP: 3 h, EU 0.48
- Loss: 0.18 EU

## Worst case in the model-based sources (A and B)

advanced seed 2 day 6 night: lambda 5, H = 6 h. Loss 0.01526794 EU.

```
course    hours  P(final>=t)  E[stress next]       EU
MATH 101      0       0.5857          0.5295  -2.0620
MATH 101      1       0.5866          0.5322  -2.0744
MATH 101      2       0.5996          0.5349  -2.0748
MATH 101      3       0.6086          0.5375  -2.0790  <- chosen
MATH 101      4       0.6150          0.5384  -2.0770
MATH 101      5       0.6195          0.5384  -2.0726
ECON 101      0       0.7447          0.5295  -1.9030
ECON 101      1       0.7576          0.5322  -1.9034
ECON 101      2       0.7716          0.5349  -1.9027
ECON 101      3       0.7813          0.5375  -1.9063  <- chosen
ECON 101      4       0.7838          0.5384  -1.9083
ECON 101      5       0.7838          0.5384  -1.9083
plan: 6 h in total, E[stress next] 0.5384, EU -1.3021
```

- DP plan: MATH 101 3 h, ECON 101 3 h (6 h), EU -1.3021
- Greedy plan: MATH 101 0 h, ECON 101 0 h (0 h), EU -1.3173

Greedy stopped at 0 h because the best next hour, ECON 101 from 0 to 1 h, changes EU by -0.0004 (P(final>=t) +0.0129 against a stress cost of 0.0133), so no single hour looked worth taking. The DP went past it to MATH 101 3 h, ECON 101 3 h (6 h): MATH 101 from 0 h to 3 h (P(final>=t) 0.5857 to 0.6086); ECON 101 from 0 h to 3 h (P(final>=t) 0.7447 to 0.7813). Its EU is -1.3021 (P sum 1.3900 less stress cost 2.6920) against greedy's -1.3173 (P sum 1.3304 less stress cost 2.6477), a gain of 0.0153 that no single one-hour step shows.

## Source C by kind of p row

Synthetic. Every course of an instance has p rows of one kind. Concave rows have gains per hour that shrink, so Fox's result says greedy is exact; threshold-shaped rows are nearly flat and then jump; arbitrary rows are random and non-monotone.

| Group | Instances | Greedy optimal | Optimality rate | Average loss, all instances | Average loss, where greedy loses | Worst loss |
| --- | --- | --- | --- | --- | --- | --- |
| concave (diminishing returns) | 667 | 667 | 100.0% | 0.00000000 | 0.00000000 | 0.00000000 |
| threshold-shaped (a late jump) | 667 | 358 | 53.7% | 0.14925160 | 0.32217092 | 1.14594439 |
| arbitrary non-monotone | 666 | 446 | 67.0% | 0.08652831 | 0.26194480 | 1.23591703 |

## Source A by simulated week

| Group | Instances | Greedy optimal | Optimality rate | Average loss, all instances | Average loss, where greedy loses | Worst loss |
| --- | --- | --- | --- | --- | --- | --- |
| struggling seed 0 | 13 | 9 | 69.2% | 0.00238258 | 0.00774339 | 0.00868742 |
| struggling seed 1 | 13 | 12 | 92.3% | 0.00027792 | 0.00361297 | 0.00361297 |
| struggling seed 2 | 11 | 8 | 72.7% | 0.00092113 | 0.00337748 | 0.00447052 |
| typical seed 0 | 13 | 13 | 100.0% | 0.00000000 | 0.00000000 | 0.00000000 |
| typical seed 1 | 13 | 13 | 100.0% | 0.00000000 | 0.00000000 | 0.00000000 |
| typical seed 2 | 12 | 9 | 75.0% | 0.00107114 | 0.00428454 | 0.00725767 |
| advanced seed 0 | 11 | 8 | 72.7% | 0.00164249 | 0.00602247 | 0.00794349 |
| advanced seed 1 | 12 | 12 | 100.0% | 0.00000000 | 0.00000000 | 0.00000000 |
| advanced seed 2 | 10 | 7 | 70.0% | 0.00379967 | 0.01266558 | 0.01526794 |
| rest-week seed 0 | 11 | 11 | 100.0% | 0.00000000 | 0.00000000 | 0.00000000 |
| rest-week seed 1 | 13 | 12 | 92.3% | 0.00031986 | 0.00415813 | 0.00415813 |
| rest-week seed 2 | 11 | 10 | 90.9% | 0.00040750 | 0.00448248 | 0.00448248 |

## Source A rows: every simulated run

| Run | Courses | lambda | H | DP hours | Greedy hours | Greedy optimal | Loss |
| --- | --- | --- | --- | --- | --- | --- | --- |
| struggling seed 0 day 1 night | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 0/1/1 | 0/1/1 | yes | 0.00000000 |
| struggling seed 0 day 1 on-demand | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 0/1/1 | 0/1/1 | yes | 0.00000000 |
| struggling seed 0 day 2 night | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 0/0/0 | 0/0/0 | yes | 0.00000000 |
| struggling seed 0 day 2 on-demand | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 0/1/0 | 0/1/0 | yes | 0.00000000 |
| struggling seed 0 day 3 night | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 0/0/0 | 0/0/0 | yes | 0.00000000 |
| struggling seed 0 day 3 on-demand | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 0/2/4 | 0/1/0 | no | 0.00793679 |
| struggling seed 0 day 4 night | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 0/2/4 | 0/1/0 | no | 0.00793679 |
| struggling seed 0 day 4 on-demand | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 0/2/4 | 0/1/0 | no | 0.00868742 |
| struggling seed 0 day 5 night | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 0/3/3 | 0/3/3 | yes | 0.00000000 |
| struggling seed 0 day 5 on-demand | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 0/3/3 | 0/3/3 | yes | 0.00000000 |
| struggling seed 0 day 6 night | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 0/3/3 | 0/0/0 | no | 0.00641256 |
| struggling seed 0 day 7 night | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 0/3/3 | 0/3/3 | yes | 0.00000000 |
| struggling seed 0 day 7 on-demand | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 0/1/4 | 0/1/4 | yes | 0.00000000 |
| struggling seed 1 day 1 night | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 0/1/1 | 0/1/1 | yes | 0.00000000 |
| struggling seed 1 day 1 on-demand | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 0/1/1 | 0/1/1 | yes | 0.00000000 |
| struggling seed 1 day 2 night | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 0/0/0 | 0/0/0 | yes | 0.00000000 |
| struggling seed 1 day 2 on-demand | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 0/0/0 | 0/0/0 | yes | 0.00000000 |
| struggling seed 1 day 3 night | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 0/0/0 | 0/0/0 | yes | 0.00000000 |
| struggling seed 1 day 3 on-demand | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 0/0/0 | 0/0/0 | yes | 0.00000000 |
| struggling seed 1 day 4 night | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 0/0/0 | 0/0/0 | yes | 0.00000000 |
| struggling seed 1 day 5 night | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 1/2/3 | 0/1/2 | no | 0.00361297 |
| struggling seed 1 day 5 on-demand | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 2/2/2 | 2/2/2 | yes | 0.00000000 |
| struggling seed 1 day 6 night | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 1/2/3 | 1/2/3 | yes | 0.00000000 |
| struggling seed 1 day 6 on-demand | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 1/2/3 | 1/2/3 | yes | 0.00000000 |
| struggling seed 1 day 7 night | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 1/2/3 | 1/2/3 | yes | 0.00000000 |
| struggling seed 1 day 7 on-demand | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 1/2/3 | 1/2/3 | yes | 0.00000000 |
| struggling seed 2 day 1 night | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 0/1/1 | 0/1/1 | yes | 0.00000000 |
| struggling seed 2 day 1 on-demand | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 0/4/2 | 0/4/2 | yes | 0.00000000 |
| struggling seed 2 day 2 night | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 0/0/0 | 0/0/0 | yes | 0.00000000 |
| struggling seed 2 day 3 night | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 0/0/0 | 0/0/0 | yes | 0.00000000 |
| struggling seed 2 day 3 on-demand | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 0/0/0 | 0/0/0 | yes | 0.00000000 |
| struggling seed 2 day 4 night | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 0/0/0 | 0/0/0 | yes | 0.00000000 |
| struggling seed 2 day 5 night | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 0/2/4 | 0/1/0 | no | 0.00447052 |
| struggling seed 2 day 5 on-demand | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 0/2/4 | 0/2/4 | yes | 0.00000000 |
| struggling seed 2 day 6 night | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 0/0/0 | 0/0/0 | yes | 0.00000000 |
| struggling seed 2 day 7 night | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 0/2/4 | 0/4/2 | no | 0.00283096 |
| struggling seed 2 day 7 on-demand | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 0/2/4 | 0/4/2 | no | 0.00283096 |
| typical seed 0 day 1 night | MATH 200, COSC 111, MATH 221 | 5 | 5 | 2/2/1 | 2/2/1 | yes | 0.00000000 |
| typical seed 0 day 1 on-demand | MATH 200, COSC 111, MATH 221 | 5 | 5 | 2/2/1 | 2/2/1 | yes | 0.00000000 |
| typical seed 0 day 2 night | MATH 200, COSC 111, MATH 221 | 5 | 5 | 0/0/0 | 0/0/0 | yes | 0.00000000 |
| typical seed 0 day 2 on-demand | MATH 200, COSC 111, MATH 221 | 5 | 5 | 0/0/0 | 0/0/0 | yes | 0.00000000 |
| typical seed 0 day 3 night | MATH 200, COSC 111, MATH 221 | 5 | 5 | 0/0/0 | 0/0/0 | yes | 0.00000000 |
| typical seed 0 day 3 on-demand | MATH 200, COSC 111, MATH 221 | 5 | 5 | 0/0/0 | 0/0/0 | yes | 0.00000000 |
| typical seed 0 day 4 night | MATH 200, COSC 111, MATH 221 | 5 | 5 | 0/0/0 | 0/0/0 | yes | 0.00000000 |
| typical seed 0 day 4 on-demand | MATH 200, COSC 111, MATH 221 | 5 | 5 | 0/0/0 | 0/0/0 | yes | 0.00000000 |
| typical seed 0 day 5 night | MATH 200, COSC 111, MATH 221 | 5 | 5 | 0/3/1 | 0/3/1 | yes | 0.00000000 |
| typical seed 0 day 5 on-demand | MATH 200, COSC 111, MATH 221 | 5 | 5 | 0/3/1 | 0/3/1 | yes | 0.00000000 |
| typical seed 0 day 6 night | MATH 200, COSC 111, MATH 221 | 5 | 5 | 0/3/2 | 0/3/2 | yes | 0.00000000 |
| typical seed 0 day 7 night | MATH 200, COSC 111, MATH 221 | 5 | 5 | 0/3/2 | 0/3/2 | yes | 0.00000000 |
| typical seed 0 day 7 on-demand | MATH 200, COSC 111, MATH 221 | 5 | 5 | 0/3/2 | 0/3/2 | yes | 0.00000000 |
| typical seed 1 day 1 night | MATH 200, COSC 111, MATH 221 | 5 | 5 | 2/2/1 | 2/2/1 | yes | 0.00000000 |
| typical seed 1 day 1 on-demand | MATH 200, COSC 111, MATH 221 | 5 | 5 | 2/2/1 | 2/2/1 | yes | 0.00000000 |
| typical seed 1 day 2 night | MATH 200, COSC 111, MATH 221 | 5 | 5 | 0/0/0 | 0/0/0 | yes | 0.00000000 |
| typical seed 1 day 2 on-demand | MATH 200, COSC 111, MATH 221 | 5 | 5 | 0/0/0 | 0/0/0 | yes | 0.00000000 |
| typical seed 1 day 3 night | MATH 200, COSC 111, MATH 221 | 5 | 5 | 0/0/0 | 0/0/0 | yes | 0.00000000 |
| typical seed 1 day 3 on-demand | MATH 200, COSC 111, MATH 221 | 5 | 5 | 2/3/0 | 2/3/0 | yes | 0.00000000 |
| typical seed 1 day 4 night | MATH 200, COSC 111, MATH 221 | 5 | 5 | 0/0/0 | 0/0/0 | yes | 0.00000000 |
| typical seed 1 day 4 on-demand | MATH 200, COSC 111, MATH 221 | 5 | 5 | 2/3/0 | 2/3/0 | yes | 0.00000000 |
| typical seed 1 day 5 night | MATH 200, COSC 111, MATH 221 | 5 | 5 | 2/3/0 | 2/3/0 | yes | 0.00000000 |
| typical seed 1 day 5 on-demand | MATH 200, COSC 111, MATH 221 | 5 | 5 | 2/3/0 | 2/3/0 | yes | 0.00000000 |
| typical seed 1 day 6 night | MATH 200, COSC 111, MATH 221 | 5 | 5 | 1/3/1 | 1/3/1 | yes | 0.00000000 |
| typical seed 1 day 7 night | MATH 200, COSC 111, MATH 221 | 5 | 5 | 1/3/1 | 1/3/1 | yes | 0.00000000 |
| typical seed 1 day 7 on-demand | MATH 200, COSC 111, MATH 221 | 5 | 5 | 1/3/1 | 1/3/1 | yes | 0.00000000 |
| typical seed 2 day 1 night | MATH 200, COSC 111, MATH 221 | 5 | 5 | 2/2/1 | 2/2/1 | yes | 0.00000000 |
| typical seed 2 day 1 on-demand | MATH 200, COSC 111, MATH 221 | 5 | 5 | 2/2/1 | 2/2/1 | yes | 0.00000000 |
| typical seed 2 day 2 night | MATH 200, COSC 111, MATH 221 | 5 | 5 | 0/0/0 | 0/0/0 | yes | 0.00000000 |
| typical seed 2 day 3 night | MATH 200, COSC 111, MATH 221 | 5 | 5 | 0/0/0 | 0/0/0 | yes | 0.00000000 |
| typical seed 2 day 3 on-demand | MATH 200, COSC 111, MATH 221 | 5 | 5 | 0/0/0 | 0/0/0 | yes | 0.00000000 |
| typical seed 2 day 4 night | MATH 200, COSC 111, MATH 221 | 5 | 5 | 0/0/0 | 0/0/0 | yes | 0.00000000 |
| typical seed 2 day 4 on-demand | MATH 200, COSC 111, MATH 221 | 5 | 5 | 3/2/0 | 3/2/0 | yes | 0.00000000 |
| typical seed 2 day 5 night | MATH 200, COSC 111, MATH 221 | 5 | 5 | 3/2/0 | 3/2/0 | yes | 0.00000000 |
| typical seed 2 day 6 night | MATH 200, COSC 111, MATH 221 | 5 | 5 | 0/0/0 | 0/0/0 | yes | 0.00000000 |
| typical seed 2 day 6 on-demand | MATH 200, COSC 111, MATH 221 | 5 | 5 | 2/3/0 | 0/3/2 | no | 0.00279798 |
| typical seed 2 day 7 night | MATH 200, COSC 111, MATH 221 | 5 | 5 | 2/3/0 | 0/3/2 | no | 0.00279798 |
| typical seed 2 day 7 on-demand | MATH 200, COSC 111, MATH 221 | 5 | 5 | 2/3/0 | 1/4/0 | no | 0.00725767 |
| advanced seed 0 day 1 night | MATH 101, ECON 101 | 5 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| advanced seed 0 day 1 on-demand | MATH 101, ECON 101 | 5 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| advanced seed 0 day 2 night | MATH 101, ECON 101 | 5 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| advanced seed 0 day 3 night | MATH 101, ECON 101 | 5 | 6 | 1/2 | 1/2 | yes | 0.00000000 |
| advanced seed 0 day 3 on-demand | MATH 101, ECON 101 | 5 | 6 | 1/3 | 1/3 | yes | 0.00000000 |
| advanced seed 0 day 4 night | MATH 101, ECON 101 | 5 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| advanced seed 0 day 4 on-demand | MATH 101, ECON 101 | 5 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| advanced seed 0 day 5 night | MATH 101, ECON 101 | 5 | 6 | 1/2 | 1/2 | yes | 0.00000000 |
| advanced seed 0 day 6 night | MATH 101, ECON 101 | 5 | 6 | 2/4 | 1/0 | no | 0.00794349 |
| advanced seed 0 day 7 night | MATH 101, ECON 101 | 5 | 6 | 2/4 | 1/0 | no | 0.00794349 |
| advanced seed 0 day 7 on-demand | MATH 101, ECON 101 | 5 | 6 | 2/4 | 1/0 | no | 0.00218043 |
| advanced seed 1 day 1 night | MATH 101, ECON 101 | 5 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| advanced seed 1 day 1 on-demand | MATH 101, ECON 101 | 5 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| advanced seed 1 day 2 night | MATH 101, ECON 101 | 5 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| advanced seed 1 day 2 on-demand | MATH 101, ECON 101 | 5 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| advanced seed 1 day 3 night | MATH 101, ECON 101 | 5 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| advanced seed 1 day 4 night | MATH 101, ECON 101 | 5 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| advanced seed 1 day 4 on-demand | MATH 101, ECON 101 | 5 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| advanced seed 1 day 5 night | MATH 101, ECON 101 | 5 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| advanced seed 1 day 5 on-demand | MATH 101, ECON 101 | 5 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| advanced seed 1 day 6 night | MATH 101, ECON 101 | 5 | 6 | 2/1 | 2/1 | yes | 0.00000000 |
| advanced seed 1 day 7 night | MATH 101, ECON 101 | 5 | 6 | 1/0 | 1/0 | yes | 0.00000000 |
| advanced seed 1 day 7 on-demand | MATH 101, ECON 101 | 5 | 6 | 1/0 | 1/0 | yes | 0.00000000 |
| advanced seed 2 day 1 night | MATH 101, ECON 101 | 5 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| advanced seed 2 day 1 on-demand | MATH 101, ECON 101 | 5 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| advanced seed 2 day 2 night | MATH 101, ECON 101 | 5 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| advanced seed 2 day 2 on-demand | MATH 101, ECON 101 | 5 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| advanced seed 2 day 3 night | MATH 101, ECON 101 | 5 | 6 | 3/1 | 3/1 | yes | 0.00000000 |
| advanced seed 2 day 4 night | MATH 101, ECON 101 | 5 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| advanced seed 2 day 5 night | MATH 101, ECON 101 | 5 | 6 | 3/3 | 3/3 | yes | 0.00000000 |
| advanced seed 2 day 6 night | MATH 101, ECON 101 | 5 | 6 | 3/3 | 0/0 | no | 0.01526794 |
| advanced seed 2 day 7 night | MATH 101, ECON 101 | 5 | 6 | 3/3 | 0/0 | no | 0.01526794 |
| advanced seed 2 day 7 on-demand | MATH 101, ECON 101 | 5 | 6 | 3/3 | 2/4 | no | 0.00746087 |
| rest-week seed 0 day 1 night | ECON 101, MATH 101 | 5 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 0 day 1 on-demand | ECON 101, MATH 101 | 5 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 0 day 2 night | ECON 101, MATH 101 | 5 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 0 day 3 night | ECON 101, MATH 101 | 5 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 0 day 4 night | ECON 101, MATH 101 | 5 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 0 day 4 on-demand | ECON 101, MATH 101 | 5 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 0 day 5 night | ECON 101, MATH 101 | 5 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 0 day 5 on-demand | ECON 101, MATH 101 | 5 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 0 day 6 night | ECON 101, MATH 101 | 5 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 0 day 7 night | ECON 101, MATH 101 | 5 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 0 day 7 on-demand | ECON 101, MATH 101 | 5 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 1 day 1 night | ECON 101, MATH 101 | 5 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 1 day 1 on-demand | ECON 101, MATH 101 | 5 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 1 day 2 night | ECON 101, MATH 101 | 5 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 1 day 2 on-demand | ECON 101, MATH 101 | 5 | 6 | 0/2 | 0/2 | yes | 0.00000000 |
| rest-week seed 1 day 3 night | ECON 101, MATH 101 | 5 | 6 | 0/3 | 0/0 | no | 0.00415813 |
| rest-week seed 1 day 4 night | ECON 101, MATH 101 | 5 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 1 day 4 on-demand | ECON 101, MATH 101 | 5 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 1 day 5 night | ECON 101, MATH 101 | 5 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 1 day 5 on-demand | ECON 101, MATH 101 | 5 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 1 day 6 night | ECON 101, MATH 101 | 5 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 1 day 6 on-demand | ECON 101, MATH 101 | 5 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 1 day 7 night | ECON 101, MATH 101 | 5 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 1 day 7 on-demand | ECON 101, MATH 101 | 5 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 2 day 1 night | ECON 101, MATH 101 | 5 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 2 day 1 on-demand | ECON 101, MATH 101 | 5 | 6 | 0/2 | 0/2 | yes | 0.00000000 |
| rest-week seed 2 day 2 night | ECON 101, MATH 101 | 5 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 2 day 2 on-demand | ECON 101, MATH 101 | 5 | 6 | 0/2 | 0/2 | yes | 0.00000000 |
| rest-week seed 2 day 3 night | ECON 101, MATH 101 | 5 | 6 | 0/3 | 0/0 | no | 0.00448248 |
| rest-week seed 2 day 4 night | ECON 101, MATH 101 | 5 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 2 day 4 on-demand | ECON 101, MATH 101 | 5 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 2 day 5 night | ECON 101, MATH 101 | 5 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 2 day 6 night | ECON 101, MATH 101 | 5 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 2 day 7 night | ECON 101, MATH 101 | 5 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 2 day 7 on-demand | ECON 101, MATH 101 | 5 | 6 | 0/0 | 0/0 | yes | 0.00000000 |

## Source B rows: the named scenarios

| Scenario | Courses | lambda | H | DP hours | Greedy hours | Greedy optimal | Loss |
| --- | --- | --- | --- | --- | --- | --- | --- |
| persona-struggling | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 0/0/1 | 0/0/1 | yes | 0.00000000 |
| persona-typical | MATH 200, COSC 111, MATH 221 | 5 | 5 | 2/2/1 | 2/2/1 | yes | 0.00000000 |
| persona-advanced | MATH 101, ECON 101 | 5 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| lambda-struggling-grades | MATH 100, CHEM 121, ECON 101 | 1 | 6 | 0/3/3 | 0/3/3 | yes | 0.00000000 |
| lambda-struggling-balanced | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 0/0/1 | 0/0/1 | yes | 0.00000000 |
| lambda-struggling-wellbeing | MATH 100, CHEM 121, ECON 101 | 20 | 6 | 0/0/0 | 0/0/0 | yes | 0.00000000 |
| lambda-typical-grades | MATH 200, COSC 111, MATH 221 | 1 | 5 | 2/2/1 | 2/2/1 | yes | 0.00000000 |
| lambda-typical-balanced | MATH 200, COSC 111, MATH 221 | 5 | 5 | 2/2/1 | 2/2/1 | yes | 0.00000000 |
| lambda-typical-wellbeing | MATH 200, COSC 111, MATH 221 | 20 | 5 | 2/2/1 | 2/2/1 | yes | 0.00000000 |
| lambda-advanced-grades | MATH 101, ECON 101 | 1 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| lambda-advanced-balanced | MATH 101, ECON 101 | 5 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| lambda-advanced-wellbeing | MATH 101, ECON 101 | 20 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| difficulty-struggling-easy-all | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 0/0/1 | 0/0/1 | yes | 0.00000000 |
| difficulty-struggling-easy-graded | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 0/0/1 | 0/0/1 | yes | 0.00000000 |
| difficulty-struggling-easy-ungraded | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 0/0/1 | 0/0/1 | yes | 0.00000000 |
| difficulty-struggling-hard-all | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 0/0/1 | 0/0/1 | yes | 0.00000000 |
| difficulty-struggling-hard-graded | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 0/0/1 | 0/0/1 | yes | 0.00000000 |
| difficulty-struggling-hard-ungraded | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 0/0/1 | 0/0/1 | yes | 0.00000000 |
| difficulty-typical-easy-all | MATH 200, COSC 111, MATH 221 | 5 | 5 | 2/2/1 | 2/2/1 | yes | 0.00000000 |
| difficulty-typical-easy-graded | MATH 200, COSC 111, MATH 221 | 5 | 5 | 2/2/1 | 2/2/1 | yes | 0.00000000 |
| difficulty-typical-easy-ungraded | MATH 200, COSC 111, MATH 221 | 5 | 5 | 2/2/1 | 2/2/1 | yes | 0.00000000 |
| difficulty-typical-hard-all | MATH 200, COSC 111, MATH 221 | 5 | 5 | 2/2/1 | 2/2/1 | yes | 0.00000000 |
| difficulty-typical-hard-graded | MATH 200, COSC 111, MATH 221 | 5 | 5 | 2/2/1 | 2/2/1 | yes | 0.00000000 |
| difficulty-typical-hard-ungraded | MATH 200, COSC 111, MATH 221 | 5 | 5 | 2/2/1 | 2/2/1 | yes | 0.00000000 |
| difficulty-advanced-easy-all | MATH 101, ECON 101 | 5 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| difficulty-advanced-easy-graded | MATH 101, ECON 101 | 5 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| difficulty-advanced-easy-ungraded | MATH 101, ECON 101 | 5 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| difficulty-advanced-hard-all | MATH 101, ECON 101 | 5 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| difficulty-advanced-hard-graded | MATH 101, ECON 101 | 5 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| difficulty-advanced-hard-ungraded | MATH 101, ECON 101 | 5 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| days-left-struggling-gt7 | MATH 100 | 5 | 6 | 0 | 0 | yes | 0.00000000 |
| days-left-struggling-d3_7 | MATH 100 | 5 | 6 | 0 | 0 | yes | 0.00000000 |
| days-left-struggling-le2 | MATH 100 | 5 | 6 | 5 | 5 | yes | 0.00000000 |
| days-left-typical-gt7 | MATH 200 | 5 | 5 | 3 | 3 | yes | 0.00000000 |
| days-left-typical-d3_7 | MATH 200 | 5 | 5 | 3 | 3 | yes | 0.00000000 |
| days-left-typical-le2 | MATH 200 | 5 | 5 | 5 | 5 | yes | 0.00000000 |
| days-left-advanced-gt7 | MATH 101 | 5 | 6 | 1 | 1 | yes | 0.00000000 |
| days-left-advanced-d3_7 | MATH 101 | 5 | 6 | 0 | 0 | yes | 0.00000000 |
| days-left-advanced-le2 | MATH 101 | 5 | 6 | 1 | 1 | yes | 0.00000000 |
| far-below-grades | MATH 100 | 1 | 6 | 0 | 0 | yes | 0.00000000 |
| far-below-balanced | MATH 100 | 5 | 6 | 0 | 0 | yes | 0.00000000 |
| far-below-wellbeing | MATH 100 | 20 | 6 | 0 | 0 | yes | 0.00000000 |
| unreachable-in-network-grades | MATH 100 | 1 | 6 | 0 | 0 | yes | 0.00000000 |
| unreachable-in-network-wellbeing | MATH 100 | 20 | 6 | 0 | 0 | yes | 0.00000000 |
| multi-course-mixed | MATH 101, MATH 200, CHEM 121 | 5 | 6 | 1/3/2 | 1/3/2 | yes | 0.00000000 |
| rest-day | ECON 101, MATH 101 | 5 | 6 | 0/0 | 0/0 | yes | 0.00000000 |

## Source C rows: the synthetic instances where greedy loses

529 of 2000 instances (seed 211); the other 1471 are optimal and are not listed. Hours are in course order.

| Instance | Kind | Courses | lambda | H | DP hours | Greedy hours | Loss |
| --- | --- | --- | --- | --- | --- | --- | --- |
| synthetic 3 | arbitrary | 2 | 1 | 5 | 1/3 | 1/0 | 0.02829877 |
| synthetic 5 | threshold | 1 | 5 | 10 | 2 | 0 | 0.02032289 |
| synthetic 8 | threshold | 3 | 5 | 3 | 3/0/0 | 2/1/0 | 0.00228757 |
| synthetic 11 | threshold | 1 | 2 | 7 | 2 | 0 | 0.05501616 |
| synthetic 15 | arbitrary | 4 | 20 | 10 | 4/2/4/0 | 2/0/1/1 | 1.23591703 |
| synthetic 32 | threshold | 4 | 2 | 7 | 0/3/0/4 | 2/0/1/4 | 0.24031153 |
| synthetic 39 | arbitrary | 3 | 2 | 7 | 2/0/1 | 0/0/1 | 0.44546883 |
| synthetic 42 | arbitrary | 3 | 5 | 12 | 4/2/5 | 1/0/0 | 0.56264337 |
| synthetic 44 | threshold | 5 | 5 | 4 | 0/0/0/2/0 | 0/0/0/0/0 | 0.09811671 |
| synthetic 45 | arbitrary | 4 | 1 | 3 | 0/0/2/1 | 0/1/0/1 | 0.28550667 |
| synthetic 47 | threshold | 2 | 20 | 4 | 2/0 | 0/0 | 0.15986165 |
| synthetic 50 | threshold | 4 | 5 | 8 | 0/2/0/0 | 0/0/0/0 | 0.12125334 |
| synthetic 51 | arbitrary | 1 | 10 | 2 | 2 | 0 | 0.00248303 |
| synthetic 56 | threshold | 5 | 20 | 6 | 0/0/4/2/0 | 0/1/1/2/2 | 0.44176482 |
| synthetic 57 | arbitrary | 5 | 1 | 4 | 0/1/0/0/3 | 0/2/0/0/1 | 0.05206148 |
| synthetic 59 | threshold | 1 | 1 | 5 | 3 | 1 | 0.30899170 |
| synthetic 60 | arbitrary | 2 | 5 | 7 | 2/5 | 0/1 | 0.56965037 |
| synthetic 65 | threshold | 5 | 5 | 10 | 0/0/0/2/0 | 0/0/0/0/0 | 0.14284369 |
| synthetic 68 | threshold | 2 | 2 | 2 | 0/2 | 0/0 | 0.47218853 |
| synthetic 71 | threshold | 1 | 2 | 11 | 5 | 0 | 0.31047131 |
| synthetic 74 | threshold | 4 | 2 | 9 | 3/4/0/2 | 0/0/0/2 | 0.31689245 |
| synthetic 77 | threshold | 4 | 1 | 3 | 0/3/0/0 | 2/1/0/0 | 0.37896472 |
| synthetic 80 | threshold | 3 | 1 | 7 | 3/0/2 | 0/0/0 | 0.56559479 |
| synthetic 81 | arbitrary | 3 | 1 | 7 | 3/0/3 | 0/0/1 | 0.06668760 |
| synthetic 83 | threshold | 1 | 2 | 6 | 3 | 0 | 0.37428213 |
| synthetic 86 | threshold | 2 | 5 | 10 | 2/0 | 0/0 | 0.11983937 |
| synthetic 89 | threshold | 3 | 5 | 12 | 0/2/2 | 0/0/0 | 0.25161146 |
| synthetic 90 | arbitrary | 3 | 5 | 12 | 3/0/0 | 0/1/0 | 0.23321576 |
| synthetic 93 | arbitrary | 3 | 10 | 3 | 3/0/0 | 0/0/0 | 0.11087371 |
| synthetic 95 | threshold | 1 | 5 | 10 | 2 | 0 | 0.34675730 |
| synthetic 96 | arbitrary | 4 | 2 | 6 | 1/0/3/0 | 1/0/0/0 | 0.31250240 |
| synthetic 102 | arbitrary | 3 | 5 | 12 | 2/1/0 | 0/1/0 | 0.42331215 |
| synthetic 104 | threshold | 5 | 2 | 9 | 2/2/3/0/2 | 0/0/0/0/0 | 0.69172809 |
| synthetic 107 | threshold | 5 | 5 | 10 | 0/2/0/0/0 | 0/0/0/0/0 | 0.08944774 |
| synthetic 116 | threshold | 3 | 2 | 9 | 0/5/3 | 0/0/0 | 0.53409639 |
| synthetic 117 | arbitrary | 4 | 5 | 9 | 0/4/0/1 | 0/0/1/1 | 0.12417969 |
| synthetic 119 | threshold | 3 | 5 | 9 | 0/3/0 | 0/0/0 | 0.16877840 |
| synthetic 122 | threshold | 5 | 1 | 6 | 4/0/0/0/2 | 0/1/0/0/0 | 0.73200289 |
| synthetic 126 | arbitrary | 4 | 1 | 10 | 4/1/0/5 | 2/1/0/2 | 0.43764521 |
| synthetic 129 | arbitrary | 3 | 1 | 7 | 1/5/1 | 2/1/1 | 0.10712804 |
| synthetic 131 | threshold | 3 | 20 | 8 | 3/4/1 | 3/0/5 | 0.08077895 |
| synthetic 132 | arbitrary | 3 | 2 | 9 | 5/1/3 | 1/1/0 | 0.42630317 |
| synthetic 135 | arbitrary | 3 | 10 | 12 | 0/3/1 | 0/1/1 | 0.04530290 |
| synthetic 137 | threshold | 3 | 2 | 7 | 5/2/0 | 1/5/1 | 0.29632167 |
| synthetic 138 | arbitrary | 2 | 5 | 8 | 2/0 | 0/0 | 0.10842003 |
| synthetic 140 | threshold | 5 | 1 | 6 | 4/0/0/0/2 | 0/0/0/0/0 | 0.55418953 |
| synthetic 141 | arbitrary | 2 | 20 | 6 | 1/4 | 1/2 | 0.33381964 |
| synthetic 152 | threshold | 3 | 1 | 3 | 1/0/2 | 2/1/0 | 0.44447771 |
| synthetic 153 | arbitrary | 3 | 5 | 3 | 0/2/1 | 0/0/2 | 0.01804729 |
| synthetic 156 | arbitrary | 4 | 1 | 9 | 0/3/4/0 | 0/0/0/0 | 0.50472685 |
| synthetic 158 | threshold | 5 | 5 | 5 | 0/0/0/2/0 | 0/0/0/0/0 | 0.24532473 |
| synthetic 159 | arbitrary | 5 | 1 | 3 | 3/0/0/0/0 | 0/0/0/1/1 | 0.02881745 |
| synthetic 161 | threshold | 3 | 1 | 4 | 4/0/0 | 0/0/0 | 0.23314737 |
| synthetic 165 | arbitrary | 5 | 20 | 3 | 1/0/2/0/0 | 1/0/0/0/0 | 0.17182283 |
| synthetic 168 | arbitrary | 4 | 1 | 5 | 2/0/2/1 | 2/2/0/1 | 0.35257681 |
| synthetic 173 | threshold | 4 | 5 | 7 | 0/0/2/0 | 0/0/0/0 | 0.29923511 |
| synthetic 174 | arbitrary | 4 | 10 | 5 | 0/1/4/0 | 0/1/1/0 | 0.38883787 |
| synthetic 182 | threshold | 2 | 2 | 7 | 5/2 | 3/4 | 0.42047998 |
| synthetic 183 | arbitrary | 4 | 1 | 12 | 5/1/1/2 | 0/1/1/0 | 0.27137491 |
| synthetic 188 | threshold | 5 | 2 | 10 | 2/0/0/5/3 | 3/1/1/0/5 | 0.27695407 |
| synthetic 194 | threshold | 1 | 2 | 5 | 4 | 0 | 0.11804655 |
| synthetic 197 | threshold | 5 | 1 | 11 | 2/3/2/0/3 | 0/0/0/0/0 | 0.91775301 |
| synthetic 198 | arbitrary | 2 | 5 | 5 | 2/1 | 0/1 | 0.09857757 |
| synthetic 203 | threshold | 3 | 5 | 8 | 3/4/1 | 2/1/5 | 0.40231329 |
| synthetic 209 | threshold | 3 | 2 | 5 | 4/0/0 | 0/0/0 | 0.17329957 |
| synthetic 210 | arbitrary | 2 | 1 | 12 | 3/3 | 0/0 | 0.36852762 |
| synthetic 212 | threshold | 4 | 1 | 10 | 2/4/0/2 | 0/0/0/0 | 0.66522861 |
| synthetic 215 | threshold | 1 | 1 | 2 | 2 | 0 | 0.40065041 |
| synthetic 216 | arbitrary | 1 | 1 | 11 | 3 | 1 | 0.33788987 |
| synthetic 219 | arbitrary | 3 | 1 | 11 | 1/1/5 | 1/1/2 | 0.12217777 |
| synthetic 221 | threshold | 3 | 5 | 8 | 0/2/0 | 0/0/0 | 0.13912158 |
| synthetic 224 | threshold | 4 | 1 | 10 | 4/0/0/4 | 0/0/0/0 | 0.55024402 |
| synthetic 227 | threshold | 3 | 2 | 5 | 4/0/0 | 0/0/0 | 0.17110696 |
| synthetic 233 | threshold | 2 | 5 | 9 | 2/0 | 0/0 | 0.16639079 |
| synthetic 234 | arbitrary | 5 | 5 | 12 | 4/1/4/1/1 | 1/1/4/1/1 | 0.16661498 |
| synthetic 237 | arbitrary | 3 | 1 | 11 | 4/2/3 | 1/2/0 | 0.12934354 |
| synthetic 243 | arbitrary | 5 | 5 | 7 | 1/0/1/1/3 | 1/0/1/1/1 | 0.41077517 |
| synthetic 245 | threshold | 4 | 1 | 5 | 0/0/0/5 | 1/0/0/0 | 0.35105279 |
| synthetic 248 | threshold | 4 | 5 | 12 | 0/4/0/0 | 0/0/0/0 | 0.18762529 |
| synthetic 249 | arbitrary | 4 | 1 | 6 | 3/1/0/0 | 0/1/0/0 | 0.12206055 |
| synthetic 254 | threshold | 2 | 1 | 12 | 3/5 | 0/0 | 0.25364730 |
| synthetic 260 | threshold | 3 | 10 | 8 | 2/0/0 | 0/0/0 | 0.21077565 |
| synthetic 264 | arbitrary | 1 | 2 | 6 | 4 | 0 | 0.01449366 |
| synthetic 267 | arbitrary | 4 | 1 | 6 | 2/3/1/0 | 2/1/1/0 | 0.04084940 |
| synthetic 269 | threshold | 5 | 1 | 10 | 4/0/0/2/3 | 0/0/0/0/0 | 0.78940563 |
| synthetic 272 | threshold | 5 | 1 | 6 | 0/2/0/4/0 | 0/0/0/0/0 | 0.50078168 |
| synthetic 273 | arbitrary | 2 | 5 | 10 | 0/2 | 1/0 | 0.15341345 |
| synthetic 285 | arbitrary | 1 | 5 | 8 | 3 | 1 | 0.27207401 |
| synthetic 291 | arbitrary | 2 | 5 | 11 | 0/3 | 0/0 | 0.12524918 |
| synthetic 296 | threshold | 3 | 2 | 3 | 0/0/3 | 0/0/0 | 0.18253778 |
| synthetic 297 | arbitrary | 2 | 2 | 12 | 1/2 | 1/0 | 0.74308594 |
| synthetic 302 | threshold | 3 | 1 | 12 | 2/5/3 | 0/0/0 | 0.44661606 |
| synthetic 309 | arbitrary | 3 | 5 | 5 | 3/2/0 | 4/0/0 | 0.00421325 |
| synthetic 312 | arbitrary | 1 | 1 | 8 | 5 | 0 | 0.45306047 |
| synthetic 315 | arbitrary | 1 | 2 | 10 | 4 | 0 | 0.10663124 |
| synthetic 318 | arbitrary | 2 | 5 | 8 | 0/2 | 0/0 | 0.18741514 |
| synthetic 324 | arbitrary | 4 | 1 | 4 | 3/0/0/0 | 1/0/0/0 | 0.64901311 |
| synthetic 327 | arbitrary | 4 | 1 | 3 | 0/1/2/0 | 0/1/0/1 | 0.04224634 |
| synthetic 336 | arbitrary | 4 | 5 | 8 | 3/4/0/0 | 0/2/0/0 | 0.33099937 |
| synthetic 338 | threshold | 3 | 20 | 6 | 2/4/0 | 3/1/2 | 0.41674477 |
| synthetic 342 | arbitrary | 2 | 10 | 11 | 0/3 | 0/0 | 0.22318688 |
| synthetic 347 | threshold | 3 | 5 | 2 | 0/0/2 | 0/0/0 | 0.05737522 |
| synthetic 356 | threshold | 4 | 1 | 4 | 3/0/0/0 | 0/0/0/0 | 0.23323919 |
| synthetic 363 | arbitrary | 5 | 5 | 3 | 0/0/2/1/0 | 0/0/1/2/0 | 0.11723009 |
| synthetic 369 | arbitrary | 5 | 1 | 12 | 1/4/1/0/0 | 1/2/1/0/0 | 0.10450640 |
| synthetic 374 | threshold | 4 | 5 | 3 | 0/0/0/3 | 2/0/0/1 | 0.41016694 |
| synthetic 375 | arbitrary | 5 | 5 | 5 | 4/0/1/0/0 | 0/0/1/0/0 | 0.41737093 |
| synthetic 377 | threshold | 1 | 10 | 4 | 2 | 0 | 0.32405272 |
| synthetic 380 | threshold | 2 | 2 | 9 | 2/2 | 0/0 | 0.58284999 |
| synthetic 381 | arbitrary | 2 | 5 | 4 | 0/3 | 0/0 | 0.21222365 |
| synthetic 383 | threshold | 4 | 1 | 9 | 3/5/0/0 | 0/0/1/0 | 0.62584693 |
| synthetic 386 | threshold | 5 | 2 | 4 | 0/2/0/0/2 | 0/2/2/0/0 | 0.47542255 |
| synthetic 392 | threshold | 5 | 5 | 7 | 0/0/0/2/5 | 1/4/0/0/2 | 0.36985861 |
| synthetic 396 | arbitrary | 1 | 1 | 4 | 2 | 0 | 0.11828393 |
| synthetic 399 | arbitrary | 4 | 1 | 11 | 0/2/0/0 | 0/0/0/1 | 0.23118579 |
| synthetic 401 | threshold | 3 | 10 | 12 | 4/4/4 | 4/3/5 | 0.31429879 |
| synthetic 404 | threshold | 5 | 1 | 12 | 2/3/4/0/2 | 0/0/0/0/0 | 0.78627269 |
| synthetic 405 | arbitrary | 5 | 10 | 9 | 1/2/2/4/0 | 1/2/2/0/0 | 0.29830964 |
| synthetic 407 | threshold | 1 | 1 | 3 | 3 | 0 | 0.23808833 |
| synthetic 413 | threshold | 5 | 10 | 11 | 0/0/0/2/0 | 0/0/0/0/0 | 0.13462157 |
| synthetic 414 | arbitrary | 5 | 2 | 9 | 2/0/0/0/0 | 0/0/0/0/0 | 0.34511545 |
| synthetic 416 | threshold | 4 | 1 | 11 | 3/5/0/0 | 0/0/0/0 | 0.72350541 |
| synthetic 419 | threshold | 2 | 1 | 6 | 5/0 | 0/0 | 0.26518128 |
| synthetic 422 | threshold | 5 | 20 | 7 | 2/2/0/0/3 | 2/0/5/0/0 | 0.41995412 |
| synthetic 428 | threshold | 5 | 1 | 6 | 5/0/0/0/0 | 0/0/0/0/0 | 0.38951702 |
| synthetic 429 | arbitrary | 3 | 2 | 2 | 0/0/2 | 1/0/1 | 0.19933678 |
| synthetic 431 | threshold | 4 | 5 | 7 | 3/2/0/2 | 0/0/0/0 | 0.34114537 |
| synthetic 434 | threshold | 5 | 2 | 10 | 4/4/0/0/2 | 1/4/1/2/2 | 0.46189752 |
| synthetic 440 | threshold | 5 | 20 | 10 | 1/4/0/0/5 | 4/1/5/0/0 | 0.38689570 |
| synthetic 444 | arbitrary | 2 | 2 | 5 | 3/0 | 1/0 | 0.33172947 |
| synthetic 446 | threshold | 2 | 5 | 10 | 0/2 | 0/0 | 0.26559093 |
| synthetic 452 | threshold | 3 | 20 | 3 | 0/3/0 | 0/0/3 | 0.01944316 |
| synthetic 453 | arbitrary | 5 | 5 | 5 | 1/1/0/1/2 | 1/1/0/1/0 | 0.06866013 |
| synthetic 464 | threshold | 2 | 1 | 8 | 0/3 | 0/0 | 0.35744052 |
| synthetic 467 | threshold | 2 | 2 | 7 | 4/0 | 0/0 | 0.12226813 |
| synthetic 470 | threshold | 4 | 5 | 2 | 2/0/0/0 | 0/0/0/0 | 0.06532231 |
| synthetic 473 | threshold | 1 | 1 | 4 | 3 | 0 | 0.24480220 |
| synthetic 476 | threshold | 3 | 10 | 4 | 4/0/0 | 2/2/0 | 0.34117618 |
| synthetic 477 | arbitrary | 5 | 1 | 12 | 2/2/2/1/5 | 2/0/2/1/0 | 0.39714470 |
| synthetic 479 | threshold | 3 | 2 | 3 | 2/0/0 | 0/0/0 | 0.34843095 |
| synthetic 483 | arbitrary | 5 | 10 | 2 | 2/0/0/0/0 | 0/1/0/0/0 | 0.21317587 |
| synthetic 485 | threshold | 3 | 1 | 10 | 2/2/5 | 0/0/0 | 0.68433773 |
| synthetic 486 | arbitrary | 2 | 10 | 11 | 2/5 | 2/0 | 0.57563082 |
| synthetic 494 | threshold | 4 | 1 | 6 | 2/0/3/0 | 0/0/0/0 | 0.52635073 |
| synthetic 500 | threshold | 2 | 2 | 7 | 2/4 | 0/0 | 0.23175892 |
| synthetic 501 | arbitrary | 4 | 5 | 6 | 3/0/1/2 | 0/0/1/2 | 0.03110768 |
| synthetic 507 | arbitrary | 3 | 10 | 7 | 2/1/1 | 0/1/1 | 0.07440121 |
| synthetic 518 | threshold | 2 | 5 | 7 | 3/4 | 2/5 | 0.48309464 |
| synthetic 521 | threshold | 5 | 2 | 12 | 0/3/0/2/0 | 0/0/0/0/0 | 0.37812507 |
| synthetic 524 | threshold | 4 | 20 | 12 | 0/5/5/2 | 1/3/3/5 | 0.48857801 |
| synthetic 527 | threshold | 2 | 5 | 7 | 2/0 | 0/0 | 0.12248179 |
| synthetic 530 | threshold | 4 | 2 | 8 | 2/0/2/3 | 0/0/0/0 | 0.57035065 |
| synthetic 531 | arbitrary | 1 | 5 | 12 | 4 | 0 | 0.22558124 |
| synthetic 533 | threshold | 4 | 2 | 10 | 2/2/0/5 | 0/0/1/0 | 0.56974138 |
| synthetic 539 | threshold | 5 | 2 | 8 | 2/0/4/2/0 | 4/0/1/0/3 | 0.37744182 |
| synthetic 540 | arbitrary | 5 | 5 | 8 | 0/0/1/0/2 | 1/0/1/0/0 | 0.04531861 |
| synthetic 542 | threshold | 3 | 2 | 12 | 4/4/4 | 5/5/2 | 0.00219175 |
| synthetic 545 | threshold | 3 | 5 | 2 | 2/0/0 | 0/2/0 | 0.38637071 |
| synthetic 551 | threshold | 3 | 5 | 12 | 0/3/0 | 0/0/0 | 0.02222088 |
| synthetic 554 | threshold | 5 | 5 | 12 | 0/0/2/0/0 | 0/0/0/0/0 | 0.06674499 |
| synthetic 555 | arbitrary | 5 | 1 | 3 | 0/0/0/3/0 | 0/0/0/0/0 | 0.36549118 |
| synthetic 561 | arbitrary | 5 | 1 | 5 | 4/1/0/0/0 | 0/1/0/0/0 | 0.49946110 |
| synthetic 563 | threshold | 4 | 20 | 11 | 1/5/0/5 | 5/0/5/1 | 0.20100874 |
| synthetic 566 | threshold | 3 | 2 | 11 | 0/2/4 | 0/0/0 | 0.37795542 |
| synthetic 569 | threshold | 2 | 2 | 3 | 2/0 | 0/0 | 0.20932251 |
| synthetic 572 | threshold | 1 | 2 | 2 | 2 | 0 | 0.16742427 |
| synthetic 576 | arbitrary | 4 | 10 | 10 | 3/4/1/2 | 0/4/1/2 | 0.00348986 |
| synthetic 578 | threshold | 2 | 2 | 11 | 0/2 | 0/0 | 0.26171494 |
| synthetic 579 | arbitrary | 1 | 1 | 3 | 2 | 0 | 0.56243479 |
| synthetic 591 | arbitrary | 5 | 5 | 12 | 1/0/0/2/0 | 1/0/0/0/0 | 0.34158787 |
| synthetic 605 | threshold | 3 | 1 | 7 | 5/2/0 | 0/2/0 | 0.30556122 |
| synthetic 608 | threshold | 5 | 10 | 5 | 0/2/3/0/0 | 1/2/1/1/0 | 0.30687811 |
| synthetic 614 | threshold | 3 | 5 | 2 | 2/0/0 | 0/0/0 | 0.01635069 |
| synthetic 617 | threshold | 4 | 5 | 4 | 1/3/0/0 | 3/0/0/1 | 0.46152671 |
| synthetic 620 | threshold | 5 | 5 | 6 | 2/2/0/2/0 | 4/0/1/0/1 | 0.68341182 |
| synthetic 627 | arbitrary | 3 | 20 | 12 | 5/3/4 | 0/3/1 | 0.38113012 |
| synthetic 635 | threshold | 5 | 1 | 7 | 0/3/0/2/2 | 0/0/0/0/0 | 1.13083424 |
| synthetic 641 | threshold | 4 | 1 | 10 | 0/2/4/0 | 0/0/0/0 | 0.29281456 |
| synthetic 647 | threshold | 1 | 10 | 5 | 2 | 0 | 0.07790547 |
| synthetic 650 | threshold | 5 | 2 | 10 | 0/3/0/0/0 | 0/0/0/0/0 | 0.21722074 |
| synthetic 653 | threshold | 3 | 10 | 8 | 0/0/2 | 0/0/0 | 0.18721382 |
| synthetic 654 | arbitrary | 4 | 5 | 6 | 2/1/1/0 | 0/1/1/0 | 0.12955281 |
| synthetic 657 | arbitrary | 5 | 5 | 10 | 1/0/2/0/0 | 1/0/0/0/0 | 0.35730104 |
| synthetic 663 | arbitrary | 2 | 20 | 10 | 5/0 | 0/0 | 0.19806577 |
| synthetic 665 | threshold | 3 | 2 | 12 | 4/0/4 | 0/0/0 | 0.22448405 |
| synthetic 669 | arbitrary | 3 | 5 | 7 | 2/1/4 | 2/1/0 | 0.26024518 |
| synthetic 671 | threshold | 4 | 2 | 7 | 0/0/2/0 | 0/0/0/0 | 0.14925512 |
| synthetic 674 | threshold | 1 | 5 | 8 | 2 | 0 | 0.21399689 |
| synthetic 677 | threshold | 4 | 2 | 3 | 0/0/0/3 | 2/0/1/0 | 0.00444296 |
| synthetic 683 | threshold | 1 | 5 | 11 | 2 | 0 | 0.40360259 |
| synthetic 687 | arbitrary | 2 | 20 | 2 | 0/2 | 0/0 | 0.15750007 |
| synthetic 689 | threshold | 5 | 5 | 11 | 0/2/0/2/0 | 0/0/0/0/0 | 0.35327539 |
| synthetic 695 | threshold | 3 | 2 | 9 | 3/0/2 | 0/0/0 | 0.75089662 |
| synthetic 699 | arbitrary | 5 | 5 | 10 | 1/2/0/5/2 | 1/2/3/0/0 | 0.71462643 |
| synthetic 701 | threshold | 2 | 2 | 9 | 5/2 | 0/0 | 0.36713326 |
| synthetic 708 | arbitrary | 3 | 20 | 11 | 0/3/1 | 0/0/1 | 0.07509017 |
| synthetic 713 | threshold | 5 | 5 | 8 | 3/0/0/3/0 | 0/0/0/0/0 | 0.25649772 |
| synthetic 714 | arbitrary | 2 | 10 | 5 | 2/0 | 0/0 | 0.02191884 |
| synthetic 720 | arbitrary | 5 | 2 | 5 | 0/2/3/0/0 | 0/2/1/0/0 | 0.00550238 |
| synthetic 722 | threshold | 5 | 1 | 8 | 4/4/0/0/0 | 5/2/0/1/0 | 0.45793604 |
| synthetic 738 | arbitrary | 2 | 5 | 10 | 1/3 | 1/0 | 0.31591550 |
| synthetic 740 | threshold | 5 | 2 | 3 | 0/0/0/0/3 | 0/1/0/0/0 | 0.26883251 |
| synthetic 743 | threshold | 3 | 2 | 7 | 0/4/3 | 5/0/2 | 0.28201555 |
| synthetic 744 | arbitrary | 4 | 1 | 7 | 3/0/0/1 | 1/0/0/1 | 0.21530277 |
| synthetic 746 | threshold | 4 | 1 | 11 | 2/2/3/2 | 0/0/0/0 | 1.14594439 |
| synthetic 747 | arbitrary | 5 | 20 | 12 | 0/1/1/3/4 | 0/1/1/0/0 | 0.50063442 |
| synthetic 755 | threshold | 3 | 1 | 12 | 3/4/3 | 0/0/0 | 0.57455384 |
| synthetic 756 | arbitrary | 1 | 5 | 4 | 3 | 0 | 0.72932466 |
| synthetic 759 | arbitrary | 2 | 5 | 7 | 3/3 | 3/1 | 0.08681876 |
| synthetic 764 | threshold | 5 | 5 | 2 | 0/0/2/0/0 | 0/0/0/0/0 | 0.24655279 |
| synthetic 768 | arbitrary | 4 | 2 | 11 | 4/1/0/1 | 1/1/0/1 | 0.19107208 |
| synthetic 776 | threshold | 4 | 2 | 12 | 0/0/4/0 | 0/0/0/0 | 0.12340031 |
| synthetic 782 | threshold | 5 | 2 | 11 | 0/0/4/0/3 | 0/0/0/0/0 | 0.27505667 |
| synthetic 786 | arbitrary | 4 | 5 | 8 | 0/1/2/0 | 0/1/0/1 | 0.08554425 |
| synthetic 792 | arbitrary | 4 | 5 | 10 | 1/0/2/0 | 1/0/0/0 | 0.12471922 |
| synthetic 794 | threshold | 4 | 1 | 12 | 2/0/5/5 | 5/0/2/5 | 0.21473880 |
| synthetic 795 | arbitrary | 4 | 5 | 9 | 1/1/0/4 | 1/1/0/0 | 0.19829394 |
| synthetic 797 | threshold | 2 | 2 | 9 | 4/5 | 5/4 | 0.38452245 |
| synthetic 800 | threshold | 4 | 5 | 7 | 2/0/0/0 | 0/0/0/0 | 0.19528596 |
| synthetic 809 | threshold | 5 | 10 | 5 | 0/0/2/3/0 | 1/2/0/1/1 | 0.45672155 |
| synthetic 812 | threshold | 5 | 1 | 2 | 0/0/2/0/0 | 0/2/0/0/0 | 0.25423509 |
| synthetic 813 | arbitrary | 1 | 5 | 9 | 4 | 0 | 0.44871441 |
| synthetic 815 | threshold | 3 | 20 | 8 | 5/3/0 | 1/5/2 | 0.27847219 |
| synthetic 816 | arbitrary | 4 | 5 | 8 | 2/3/0/0 | 0/0/0/0 | 0.63633432 |
| synthetic 827 | threshold | 4 | 1 | 10 | 0/2/3/2 | 0/0/1/2 | 0.76335011 |
| synthetic 830 | threshold | 5 | 5 | 10 | 0/0/0/3/0 | 0/0/0/0/0 | 0.03777618 |
| synthetic 833 | threshold | 3 | 1 | 12 | 0/2/5 | 0/0/0 | 0.19399251 |
| synthetic 836 | threshold | 3 | 1 | 3 | 3/0/0 | 0/0/1 | 0.39326816 |
| synthetic 837 | arbitrary | 5 | 5 | 10 | 2/0/0/1/1 | 0/0/1/1/1 | 0.23203636 |
| synthetic 839 | threshold | 1 | 2 | 11 | 2 | 0 | 0.12049016 |
| synthetic 846 | arbitrary | 5 | 1 | 4 | 0/2/2/0/0 | 1/0/2/0/0 | 0.26849279 |
| synthetic 851 | threshold | 4 | 5 | 12 | 0/0/3/0 | 0/0/0/0 | 0.07993072 |
| synthetic 854 | threshold | 3 | 2 | 7 | 4/0/2 | 0/2/0 | 0.50783771 |
| synthetic 855 | arbitrary | 4 | 5 | 7 | 0/1/1/2 | 0/1/2/0 | 0.15177573 |
| synthetic 872 | threshold | 4 | 5 | 8 | 0/2/0/0 | 0/0/0/0 | 0.20140649 |
| synthetic 876 | arbitrary | 5 | 2 | 8 | 2/0/0/0/2 | 0/0/0/0/2 | 0.17756724 |
| synthetic 884 | threshold | 3 | 5 | 9 | 5/0/4 | 3/5/1 | 0.58640967 |
| synthetic 888 | arbitrary | 2 | 2 | 6 | 3/3 | 1/3 | 0.09359380 |
| synthetic 891 | arbitrary | 4 | 5 | 12 | 2/2/1/5 | 0/2/1/0 | 0.71730937 |
| synthetic 897 | arbitrary | 4 | 1 | 3 | 2/0/0/0 | 0/0/0/0 | 0.28661147 |
| synthetic 900 | arbitrary | 5 | 10 | 9 | 3/0/3/1/1 | 1/0/1/1/1 | 0.74705269 |
| synthetic 909 | arbitrary | 5 | 2 | 4 | 0/0/2/1/1 | 0/0/0/1/1 | 0.36358713 |
| synthetic 914 | threshold | 2 | 1 | 12 | 3/2 | 0/0 | 0.40569375 |
| synthetic 915 | arbitrary | 4 | 1 | 8 | 0/1/0/2 | 0/1/0/0 | 0.11198893 |
| synthetic 917 | threshold | 2 | 5 | 2 | 0/2 | 0/0 | 0.36838007 |
| synthetic 921 | arbitrary | 3 | 20 | 3 | 0/2/1 | 1/1/1 | 0.03583067 |
| synthetic 926 | threshold | 4 | 10 | 11 | 2/3/0/2 | 0/0/0/0 | 0.40933958 |
| synthetic 938 | threshold | 5 | 2 | 5 | 0/0/0/0/5 | 1/0/0/2/2 | 0.44923442 |
| synthetic 941 | threshold | 2 | 10 | 7 | 4/3 | 2/5 | 0.00261372 |
| synthetic 942 | arbitrary | 3 | 20 | 3 | 1/2/0 | 1/0/0 | 0.67585912 |
| synthetic 944 | threshold | 4 | 5 | 12 | 0/0/2/0 | 0/0/0/0 | 0.06446239 |
| synthetic 947 | threshold | 2 | 5 | 5 | 0/2 | 0/0 | 0.16311429 |
| synthetic 948 | arbitrary | 4 | 1 | 12 | 2/1/0/2 | 0/1/0/2 | 0.46206701 |
| synthetic 950 | threshold | 2 | 5 | 2 | 2/0 | 0/0 | 0.11478920 |
| synthetic 951 | arbitrary | 4 | 2 | 5 | 1/3/0/1 | 1/0/3/1 | 0.10828825 |
| synthetic 953 | threshold | 2 | 1 | 12 | 5/0 | 0/0 | 0.18982103 |
| synthetic 957 | arbitrary | 3 | 5 | 11 | 1/1/2 | 1/1/0 | 0.08264547 |
| synthetic 959 | threshold | 3 | 1 | 10 | 0/5/5 | 0/0/0 | 0.33890687 |
| synthetic 960 | arbitrary | 1 | 20 | 7 | 2 | 0 | 0.29595199 |
| synthetic 968 | threshold | 4 | 10 | 11 | 4/4/0/3 | 4/5/1/1 | 0.48048241 |
| synthetic 971 | threshold | 2 | 2 | 8 | 5/0 | 0/0 | 0.11075395 |
| synthetic 977 | threshold | 2 | 1 | 9 | 5/0 | 0/0 | 0.33896053 |
| synthetic 978 | arbitrary | 3 | 10 | 6 | 5/0/0 | 1/0/0 | 0.13375317 |
| synthetic 980 | threshold | 4 | 1 | 6 | 2/0/3/0 | 0/0/0/0 | 0.59550791 |
| synthetic 981 | arbitrary | 2 | 2 | 11 | 2/0 | 0/0 | 0.34559733 |
| synthetic 983 | threshold | 4 | 10 | 3 | 0/2/0/0 | 0/0/0/0 | 0.01400559 |
| synthetic 986 | threshold | 3 | 1 | 11 | 5/0/2 | 0/0/0 | 0.61860336 |
| synthetic 989 | threshold | 4 | 5 | 4 | 0/0/0/2 | 0/0/0/0 | 0.31931963 |
| synthetic 992 | threshold | 1 | 2 | 5 | 5 | 0 | 0.24550307 |
| synthetic 993 | arbitrary | 5 | 10 | 5 | 0/1/1/0/2 | 0/1/1/1/0 | 0.17388674 |
| synthetic 995 | threshold | 3 | 5 | 12 | 5/4/3 | 5/5/2 | 0.34980011 |
| synthetic 996 | arbitrary | 5 | 1 | 10 | 0/0/1/1/3 | 0/0/1/1/0 | 0.07297723 |
| synthetic 998 | threshold | 5 | 5 | 11 | 0/4/0/0/0 | 0/0/0/0/0 | 0.15363035 |
| synthetic 1001 | threshold | 5 | 1 | 11 | 2/0/0/2/5 | 2/0/0/0/0 | 0.68230742 |
| synthetic 1007 | threshold | 4 | 20 | 6 | 3/0/0/3 | 3/0/1/2 | 0.22393678 |
| synthetic 1010 | threshold | 1 | 1 | 3 | 3 | 0 | 0.00530704 |
| synthetic 1013 | threshold | 2 | 2 | 5 | 3/0 | 0/0 | 0.06161326 |
| synthetic 1014 | arbitrary | 5 | 5 | 8 | 2/1/0/0/0 | 0/1/0/0/0 | 0.05991186 |
| synthetic 1016 | threshold | 1 | 5 | 4 | 3 | 0 | 0.03417135 |
| synthetic 1020 | arbitrary | 3 | 5 | 7 | 0/2/3 | 0/2/0 | 0.12339777 |
| synthetic 1022 | threshold | 2 | 5 | 5 | 2/0 | 0/0 | 0.03128403 |
| synthetic 1028 | threshold | 4 | 1 | 3 | 3/0/0/0 | 0/0/0/0 | 0.13009153 |
| synthetic 1029 | arbitrary | 3 | 1 | 11 | 2/2/0 | 2/0/0 | 0.03717172 |
| synthetic 1034 | threshold | 4 | 2 | 11 | 3/0/4/0 | 0/0/0/1 | 0.51460801 |
| synthetic 1037 | threshold | 3 | 1 | 8 | 5/2/1 | 2/2/4 | 0.07557954 |
| synthetic 1038 | arbitrary | 1 | 1 | 7 | 3 | 0 | 0.01766133 |
| synthetic 1040 | threshold | 1 | 5 | 7 | 2 | 0 | 0.00111319 |
| synthetic 1046 | threshold | 5 | 1 | 8 | 0/4/4/0/0 | 0/1/1/3/3 | 0.58658423 |
| synthetic 1047 | arbitrary | 3 | 5 | 7 | 0/0/5 | 0/0/0 | 0.14585720 |
| synthetic 1050 | arbitrary | 5 | 20 | 6 | 0/1/4/0/1 | 0/1/2/1/1 | 0.13031986 |
| synthetic 1052 | threshold | 2 | 2 | 7 | 3/4 | 4/3 | 0.26662073 |
| synthetic 1053 | arbitrary | 5 | 1 | 7 | 0/1/5/1/0 | 0/1/0/1/0 | 0.40437672 |
| synthetic 1058 | threshold | 5 | 2 | 6 | 4/2/0/0/0 | 0/0/0/0/0 | 0.17391228 |
| synthetic 1061 | threshold | 3 | 5 | 5 | 3/0/0 | 0/0/0 | 0.31210668 |
| synthetic 1064 | threshold | 4 | 1 | 12 | 3/5/4/0 | 3/5/0/3 | 0.18033624 |
| synthetic 1067 | threshold | 4 | 5 | 11 | 5/2/4/0 | 2/4/5/0 | 0.16913916 |
| synthetic 1071 | arbitrary | 3 | 2 | 9 | 0/5/3 | 0/1/3 | 0.01273342 |
| synthetic 1073 | threshold | 3 | 1 | 7 | 3/0/3 | 0/0/0 | 0.53372183 |
| synthetic 1077 | arbitrary | 4 | 2 | 10 | 0/2/2/1 | 0/0/2/1 | 0.11653942 |
| synthetic 1080 | arbitrary | 4 | 5 | 6 | 1/2/1/1 | 1/0/1/1 | 0.05860305 |
| synthetic 1082 | threshold | 5 | 20 | 10 | 0/3/1/2/4 | 1/5/2/0/2 | 0.57487178 |
| synthetic 1088 | threshold | 5 | 5 | 10 | 0/0/2/0/0 | 0/0/0/0/0 | 0.11900877 |
| synthetic 1089 | arbitrary | 2 | 1 | 6 | 4/2 | 0/0 | 0.56170318 |
| synthetic 1094 | threshold | 4 | 5 | 7 | 0/0/2/5 | 0/1/5/1 | 0.16892154 |
| synthetic 1097 | threshold | 3 | 2 | 9 | 0/5/0 | 0/0/0 | 0.19577898 |
| synthetic 1103 | threshold | 3 | 5 | 12 | 0/2/0 | 0/0/0 | 0.01126846 |
| synthetic 1106 | threshold | 4 | 1 | 7 | 2/2/0/2 | 0/0/0/0 | 0.96741488 |
| synthetic 1109 | threshold | 4 | 2 | 3 | 0/3/0/0 | 0/0/0/0 | 0.30226309 |
| synthetic 1112 | threshold | 4 | 10 | 6 | 3/0/0/0 | 0/0/0/0 | 0.14111718 |
| synthetic 1113 | arbitrary | 1 | 1 | 5 | 4 | 0 | 0.06128315 |
| synthetic 1115 | threshold | 4 | 20 | 4 | 4/0/0/0 | 0/4/0/0 | 0.31515682 |
| synthetic 1118 | threshold | 5 | 1 | 2 | 0/0/0/2/0 | 0/0/0/0/0 | 0.29550297 |
| synthetic 1121 | threshold | 2 | 20 | 7 | 0/2 | 0/0 | 0.23719861 |
| synthetic 1127 | threshold | 3 | 20 | 8 | 2/0/0 | 0/0/0 | 0.02248565 |
| synthetic 1133 | threshold | 4 | 2 | 3 | 0/0/2/0 | 0/0/0/0 | 0.31978863 |
| synthetic 1148 | threshold | 2 | 10 | 9 | 4/5 | 5/4 | 0.22190515 |
| synthetic 1151 | threshold | 2 | 5 | 5 | 1/4 | 5/0 | 0.12037681 |
| synthetic 1155 | arbitrary | 1 | 5 | 3 | 2 | 0 | 0.03188670 |
| synthetic 1166 | threshold | 3 | 20 | 8 | 3/2/3 | 3/3/2 | 0.23243234 |
| synthetic 1179 | arbitrary | 4 | 10 | 5 | 0/1/3/0 | 0/1/0/0 | 0.65459076 |
| synthetic 1185 | arbitrary | 5 | 5 | 9 | 0/3/0/3/1 | 0/0/0/1/1 | 0.12953208 |
| synthetic 1187 | threshold | 5 | 1 | 6 | 2/0/3/0/1 | 0/0/0/0/3 | 0.48203891 |
| synthetic 1191 | arbitrary | 5 | 1 | 3 | 0/0/1/2/0 | 0/0/1/0/0 | 0.00097375 |
| synthetic 1196 | threshold | 3 | 2 | 10 | 3/2/0 | 0/0/0 | 0.25101669 |
| synthetic 1202 | threshold | 3 | 5 | 12 | 2/0/2 | 0/0/0 | 0.64847903 |
| synthetic 1205 | threshold | 3 | 5 | 10 | 0/0/2 | 0/0/0 | 0.28719602 |
| synthetic 1206 | arbitrary | 5 | 5 | 2 | 0/0/0/2/0 | 0/1/0/1/0 | 0.00574303 |
| synthetic 1208 | threshold | 5 | 20 | 5 | 0/0/3/2/0 | 1/1/1/2/0 | 0.32973575 |
| synthetic 1209 | arbitrary | 4 | 10 | 8 | 0/1/0/5 | 0/1/0/3 | 0.32454367 |
| synthetic 1211 | threshold | 5 | 1 | 10 | 2/0/0/5/3 | 2/0/0/0/0 | 0.45780160 |
| synthetic 1214 | threshold | 1 | 5 | 9 | 5 | 0 | 0.01248527 |
| synthetic 1215 | arbitrary | 3 | 10 | 12 | 1/2/3 | 1/2/1 | 0.32974214 |
| synthetic 1217 | threshold | 5 | 2 | 11 | 0/3/3/0/4 | 0/0/0/0/0 | 0.67276489 |
| synthetic 1223 | threshold | 4 | 5 | 3 | 0/3/0/0 | 0/0/2/1 | 0.25651149 |
| synthetic 1230 | arbitrary | 3 | 2 | 4 | 0/3/1 | 0/1/1 | 0.03488578 |
| synthetic 1239 | arbitrary | 3 | 5 | 4 | 0/2/2 | 0/0/2 | 0.12274786 |
| synthetic 1244 | threshold | 5 | 2 | 12 | 3/3/3/3/0 | 0/0/0/0/0 | 0.85472414 |
| synthetic 1248 | arbitrary | 3 | 5 | 6 | 0/0/2 | 0/0/0 | 0.09061823 |
| synthetic 1251 | arbitrary | 2 | 2 | 10 | 3/0 | 0/0 | 0.11958380 |
| synthetic 1253 | threshold | 2 | 2 | 6 | 0/5 | 0/0 | 0.17163779 |
| synthetic 1259 | threshold | 5 | 2 | 8 | 4/4/0/0/0 | 1/1/4/0/2 | 0.59964902 |
| synthetic 1262 | threshold | 5 | 5 | 3 | 1/0/2/0/0 | 3/0/0/0/0 | 0.19287970 |
| synthetic 1266 | arbitrary | 2 | 20 | 5 | 5/0 | 2/0 | 0.00314340 |
| synthetic 1271 | threshold | 4 | 10 | 12 | 2/5/2/3 | 3/5/3/1 | 0.13385088 |
| synthetic 1275 | arbitrary | 1 | 2 | 8 | 3 | 0 | 0.10304850 |
| synthetic 1278 | arbitrary | 5 | 5 | 6 | 0/0/2/0/0 | 0/1/0/0/0 | 0.04385173 |
| synthetic 1281 | arbitrary | 4 | 2 | 12 | 2/0/0/0 | 0/0/0/0 | 0.19062328 |
| synthetic 1283 | threshold | 1 | 1 | 7 | 5 | 0 | 0.10321878 |
| synthetic 1286 | threshold | 5 | 5 | 8 | 0/2/0/0/0 | 0/0/0/0/0 | 0.09886359 |
| synthetic 1292 | threshold | 1 | 5 | 11 | 2 | 0 | 0.26098614 |
| synthetic 1295 | threshold | 5 | 20 | 4 | 0/0/0/0/4 | 1/0/0/1/2 | 0.43611331 |
| synthetic 1298 | threshold | 5 | 5 | 11 | 2/3/0/2/0 | 0/0/0/0/0 | 0.65776479 |
| synthetic 1302 | arbitrary | 5 | 5 | 10 | 0/2/0/0/0 | 0/0/0/1/0 | 0.03658746 |
| synthetic 1326 | arbitrary | 4 | 5 | 10 | 0/0/0/2 | 0/0/0/0 | 0.19853433 |
| synthetic 1328 | threshold | 2 | 1 | 7 | 2/5 | 0/0 | 0.40776603 |
| synthetic 1331 | threshold | 2 | 2 | 10 | 0/3 | 0/0 | 0.13901719 |
| synthetic 1334 | threshold | 5 | 20 | 5 | 3/0/1/1/0 | 0/0/4/1/0 | 0.43614728 |
| synthetic 1344 | arbitrary | 4 | 2 | 4 | 0/1/2/0 | 0/1/0/0 | 0.01420325 |
| synthetic 1347 | arbitrary | 5 | 5 | 8 | 0/1/2/4/1 | 0/1/3/1/1 | 0.27220815 |
| synthetic 1349 | threshold | 3 | 10 | 4 | 0/2/2 | 0/0/4 | 0.33695772 |
| synthetic 1352 | threshold | 3 | 5 | 3 | 0/2/0 | 0/0/0 | 0.15769691 |
| synthetic 1356 | arbitrary | 3 | 20 | 11 | 0/1/5 | 0/1/2 | 0.28040169 |
| synthetic 1362 | arbitrary | 4 | 10 | 8 | 2/2/0/4 | 2/2/0/1 | 0.40089778 |
| synthetic 1368 | arbitrary | 3 | 20 | 5 | 5/0/0 | 0/1/0 | 0.22360879 |
| synthetic 1370 | threshold | 4 | 20 | 7 | 2/3/2/0 | 2/0/0/5 | 0.53098963 |
| synthetic 1376 | threshold | 4 | 1 | 5 | 0/5/0/0 | 0/0/0/0 | 0.32849837 |
| synthetic 1383 | arbitrary | 1 | 2 | 7 | 3 | 0 | 0.09485773 |
| synthetic 1385 | threshold | 4 | 20 | 8 | 3/0/0/5 | 1/5/0/2 | 0.55681790 |
| synthetic 1388 | threshold | 3 | 10 | 10 | 0/0/2 | 0/0/0 | 0.17158924 |
| synthetic 1391 | threshold | 2 | 1 | 2 | 0/2 | 0/0 | 0.39461833 |
| synthetic 1397 | threshold | 2 | 2 | 6 | 2/0 | 0/0 | 0.19428550 |
| synthetic 1400 | threshold | 2 | 2 | 4 | 3/0 | 0/0 | 0.26864773 |
| synthetic 1404 | arbitrary | 5 | 5 | 4 | 2/0/1/1/0 | 0/0/1/1/0 | 0.04353959 |
| synthetic 1407 | arbitrary | 4 | 5 | 11 | 3/2/0/1 | 0/0/0/1 | 0.47935158 |
| synthetic 1409 | threshold | 2 | 2 | 9 | 2/3 | 0/0 | 0.58934073 |
| synthetic 1413 | arbitrary | 2 | 2 | 8 | 3/2 | 1/0 | 0.50174402 |
| synthetic 1421 | threshold | 1 | 1 | 5 | 5 | 0 | 0.06296913 |
| synthetic 1424 | threshold | 4 | 5 | 3 | 0/3/0/0 | 0/0/0/0 | 0.24271821 |
| synthetic 1427 | threshold | 1 | 1 | 9 | 3 | 0 | 0.30872223 |
| synthetic 1431 | arbitrary | 1 | 1 | 4 | 2 | 0 | 0.26003117 |
| synthetic 1433 | threshold | 3 | 1 | 7 | 2/0/4 | 0/0/0 | 0.52685630 |
| synthetic 1440 | arbitrary | 4 | 1 | 6 | 1/0/0/5 | 1/0/0/2 | 0.02707007 |
| synthetic 1452 | arbitrary | 5 | 1 | 4 | 1/0/0/3/0 | 1/0/0/1/0 | 0.24931632 |
| synthetic 1457 | threshold | 2 | 2 | 8 | 3/0 | 0/0 | 0.29893564 |
| synthetic 1463 | threshold | 4 | 5 | 9 | 2/2/0/0 | 0/0/0/0 | 0.28063285 |
| synthetic 1466 | threshold | 3 | 1 | 7 | 4/3/0 | 2/5/0 | 0.44392584 |
| synthetic 1469 | threshold | 3 | 2 | 2 | 2/0/0 | 0/1/1 | 0.13385581 |
| synthetic 1476 | arbitrary | 2 | 5 | 6 | 1/3 | 1/0 | 0.38108909 |
| synthetic 1479 | arbitrary | 4 | 5 | 12 | 0/1/2/2 | 0/1/2/0 | 0.42170074 |
| synthetic 1490 | threshold | 5 | 20 | 4 | 0/4/0/0/0 | 1/1/1/1/0 | 0.42354201 |
| synthetic 1497 | arbitrary | 4 | 2 | 3 | 0/0/2/1 | 1/0/1/1 | 0.05581310 |
| synthetic 1499 | threshold | 4 | 10 | 10 | 0/2/5/3 | 0/5/5/0 | 0.20269551 |
| synthetic 1503 | arbitrary | 3 | 20 | 12 | 3/2/0 | 0/2/0 | 0.24071704 |
| synthetic 1508 | threshold | 3 | 5 | 6 | 2/0/4 | 5/1/0 | 0.27073315 |
| synthetic 1509 | arbitrary | 3 | 1 | 8 | 1/3/1 | 1/0/1 | 0.17844602 |
| synthetic 1517 | threshold | 2 | 5 | 7 | 2/0 | 0/0 | 0.02815310 |
| synthetic 1518 | arbitrary | 3 | 5 | 12 | 1/4/5 | 1/0/0 | 0.56094842 |
| synthetic 1526 | threshold | 1 | 2 | 6 | 3 | 0 | 0.26030997 |
| synthetic 1532 | threshold | 4 | 1 | 3 | 3/0/0/0 | 0/3/0/0 | 0.32779337 |
| synthetic 1536 | arbitrary | 3 | 20 | 10 | 5/4/1 | 0/1/1 | 0.19638785 |
| synthetic 1544 | threshold | 2 | 2 | 4 | 3/0 | 0/0 | 0.10009518 |
| synthetic 1547 | threshold | 3 | 5 | 10 | 5/0/5 | 1/5/4 | 0.47646455 |
| synthetic 1553 | threshold | 4 | 5 | 11 | 3/0/4/4 | 0/0/0/0 | 0.78602258 |
| synthetic 1557 | arbitrary | 3 | 2 | 3 | 1/0/2 | 1/0/0 | 0.09746415 |
| synthetic 1559 | threshold | 3 | 5 | 2 | 2/0/0 | 0/0/0 | 0.21964282 |
| synthetic 1565 | threshold | 1 | 1 | 12 | 5 | 0 | 0.12830565 |
| synthetic 1577 | threshold | 4 | 1 | 10 | 4/2/3/1 | 0/0/5/5 | 0.62650453 |
| synthetic 1578 | arbitrary | 3 | 5 | 12 | 2/1/3 | 0/1/0 | 0.47022125 |
| synthetic 1581 | arbitrary | 3 | 10 | 11 | 2/1/3 | 0/1/1 | 0.45038585 |
| synthetic 1583 | threshold | 5 | 5 | 8 | 0/2/0/0/0 | 0/0/0/0/0 | 0.09557259 |
| synthetic 1586 | threshold | 5 | 5 | 12 | 2/0/5/0/5 | 5/0/0/5/2 | 0.48810393 |
| synthetic 1589 | threshold | 4 | 2 | 11 | 2/2/0/3 | 0/0/0/0 | 0.92750412 |
| synthetic 1592 | threshold | 4 | 5 | 11 | 0/0/2/0 | 0/0/0/0 | 0.16318453 |
| synthetic 1593 | arbitrary | 4 | 5 | 4 | 3/1/0/0 | 1/1/0/0 | 0.59028740 |
| synthetic 1598 | threshold | 5 | 20 | 6 | 2/1/0/0/3 | 0/4/0/0/2 | 0.46564563 |
| synthetic 1599 | arbitrary | 2 | 10 | 8 | 0/5 | 0/0 | 0.13701277 |
| synthetic 1601 | threshold | 2 | 5 | 6 | 2/0 | 0/0 | 0.03242024 |
| synthetic 1602 | arbitrary | 5 | 1 | 7 | 2/1/0/3/0 | 0/1/0/3/0 | 0.19590233 |
| synthetic 1604 | threshold | 3 | 2 | 2 | 0/0/2 | 0/0/0 | 0.05868286 |
| synthetic 1607 | threshold | 4 | 5 | 6 | 4/2/0/0 | 5/1/0/0 | 0.21407567 |
| synthetic 1610 | threshold | 3 | 2 | 8 | 3/5/0 | 0/3/5 | 0.36782741 |
| synthetic 1614 | arbitrary | 1 | 1 | 9 | 4 | 1 | 0.02784925 |
| synthetic 1617 | arbitrary | 4 | 2 | 11 | 0/4/0/4 | 0/0/0/0 | 1.10343798 |
| synthetic 1622 | threshold | 5 | 5 | 6 | 0/0/2/0/0 | 0/0/0/0/0 | 0.10868098 |
| synthetic 1625 | threshold | 4 | 1 | 11 | 4/4/0/3 | 0/0/0/1 | 0.62602180 |
| synthetic 1626 | arbitrary | 2 | 1 | 9 | 3/3 | 0/0 | 0.25755627 |
| synthetic 1628 | threshold | 5 | 1 | 5 | 0/0/3/2/0 | 0/0/1/0/0 | 0.69517098 |
| synthetic 1632 | arbitrary | 5 | 2 | 12 | 1/0/0/2/2 | 1/0/0/0/0 | 0.17783985 |
| synthetic 1634 | threshold | 4 | 2 | 7 | 0/0/2/3 | 0/0/0/0 | 0.63254509 |
| synthetic 1635 | arbitrary | 3 | 1 | 6 | 2/3/1 | 0/0/1 | 0.52296537 |
| synthetic 1652 | threshold | 3 | 2 | 9 | 0/0/4 | 0/0/0 | 0.17662860 |
| synthetic 1653 | arbitrary | 3 | 2 | 7 | 2/0/4 | 0/0/0 | 0.72278932 |
| synthetic 1658 | threshold | 3 | 10 | 7 | 2/3/2 | 0/0/0 | 0.55143949 |
| synthetic 1659 | arbitrary | 4 | 2 | 8 | 0/1/1/5 | 0/1/1/0 | 0.12301879 |
| synthetic 1664 | threshold | 5 | 5 | 10 | 2/0/0/0/0 | 0/0/0/0/0 | 0.12662194 |
| synthetic 1674 | arbitrary | 1 | 5 | 11 | 4 | 0 | 0.40489809 |
| synthetic 1676 | threshold | 1 | 2 | 7 | 2 | 0 | 0.24437327 |
| synthetic 1685 | threshold | 5 | 5 | 12 | 0/0/0/2/0 | 0/0/0/0/0 | 0.15711978 |
| synthetic 1691 | threshold | 5 | 5 | 11 | 0/2/0/0/0 | 0/0/0/0/0 | 0.34850955 |
| synthetic 1694 | threshold | 4 | 1 | 8 | 0/0/3/3 | 0/1/0/0 | 0.76127980 |
| synthetic 1700 | threshold | 3 | 2 | 11 | 2/2/2 | 0/0/0 | 0.88023047 |
| synthetic 1704 | arbitrary | 3 | 2 | 3 | 1/2/0 | 1/0/0 | 0.08678719 |
| synthetic 1706 | threshold | 4 | 2 | 10 | 2/0/5/0 | 0/0/0/0 | 0.48568752 |
| synthetic 1707 | arbitrary | 3 | 2 | 3 | 3/0/0 | 0/0/0 | 0.43071049 |
| synthetic 1712 | threshold | 2 | 1 | 11 | 5/5 | 0/0 | 0.38009042 |
| synthetic 1721 | threshold | 3 | 5 | 10 | 3/3/4 | 4/1/5 | 0.42811200 |
| synthetic 1722 | arbitrary | 5 | 10 | 8 | 3/0/2/2/1 | 0/0/2/0/1 | 0.78447992 |
| synthetic 1725 | arbitrary | 3 | 1 | 12 | 3/2/2 | 1/2/0 | 0.60047451 |
| synthetic 1734 | arbitrary | 4 | 1 | 10 | 2/0/0/3 | 0/0/0/0 | 0.76661771 |
| synthetic 1736 | threshold | 5 | 2 | 7 | 2/2/0/2/0 | 0/2/0/0/0 | 0.40057678 |
| synthetic 1737 | arbitrary | 3 | 20 | 10 | 5/0/2 | 1/0/0 | 0.27874204 |
| synthetic 1739 | threshold | 2 | 1 | 4 | 0/3 | 0/0 | 0.28630533 |
| synthetic 1742 | threshold | 5 | 20 | 7 | 3/0/0/2/2 | 1/1/0/3/2 | 0.41565492 |
| synthetic 1745 | threshold | 2 | 5 | 9 | 4/5 | 5/4 | 0.00012042 |
| synthetic 1748 | threshold | 3 | 1 | 5 | 1/0/4 | 3/2/0 | 0.15275022 |
| synthetic 1752 | arbitrary | 2 | 1 | 11 | 3/4 | 1/0 | 0.83126598 |
| synthetic 1758 | arbitrary | 3 | 5 | 12 | 0/2/2 | 0/0/2 | 0.12814777 |
| synthetic 1766 | threshold | 5 | 2 | 8 | 0/3/0/2/0 | 0/0/0/0/0 | 0.31843675 |
| synthetic 1770 | arbitrary | 2 | 2 | 12 | 0/4 | 0/0 | 0.14919578 |
| synthetic 1772 | threshold | 2 | 5 | 3 | 0/3 | 0/0 | 0.00052041 |
| synthetic 1785 | arbitrary | 5 | 1 | 11 | 1/3/2/0/0 | 1/3/0/0/0 | 0.04521210 |
| synthetic 1787 | threshold | 5 | 2 | 12 | 5/0/0/0/0 | 0/0/0/0/0 | 0.13765160 |
| synthetic 1788 | arbitrary | 2 | 2 | 12 | 2/0 | 0/0 | 0.08802742 |
| synthetic 1790 | threshold | 4 | 5 | 6 | 0/2/4/0 | 1/3/0/2 | 0.37226350 |
| synthetic 1794 | arbitrary | 4 | 2 | 5 | 1/1/0/2 | 1/1/0/0 | 0.17221881 |
| synthetic 1796 | threshold | 5 | 10 | 3 | 2/0/0/1/0 | 0/0/0/2/1 | 0.15147199 |
| synthetic 1800 | arbitrary | 4 | 20 | 11 | 5/4/0/1 | 1/0/0/1 | 0.19749090 |
| synthetic 1802 | threshold | 2 | 5 | 5 | 0/2 | 0/0 | 0.06746844 |
| synthetic 1805 | threshold | 3 | 5 | 9 | 2/0/0 | 0/0/0 | 0.05720095 |
| synthetic 1811 | threshold | 5 | 5 | 8 | 2/0/0/0/0 | 0/0/0/0/0 | 0.02260745 |
| synthetic 1817 | threshold | 4 | 10 | 11 | 0/2/0/0 | 0/0/0/0 | 0.10718310 |
| synthetic 1821 | arbitrary | 1 | 5 | 5 | 5 | 0 | 0.06427107 |
| synthetic 1823 | threshold | 4 | 2 | 7 | 2/0/0/0 | 0/0/0/0 | 0.30127985 |
| synthetic 1824 | arbitrary | 4 | 5 | 4 | 1/0/3/0 | 1/0/1/0 | 0.13501879 |
| synthetic 1827 | arbitrary | 5 | 2 | 7 | 1/4/2/0/0 | 1/1/0/0/0 | 0.37455047 |
| synthetic 1838 | threshold | 4 | 1 | 9 | 3/2/0/3 | 0/0/0/0 | 0.74513887 |
| synthetic 1839 | arbitrary | 4 | 2 | 5 | 1/3/0/0 | 1/0/1/1 | 0.35912597 |
| synthetic 1844 | threshold | 3 | 2 | 12 | 0/2/2 | 0/0/0 | 0.42139883 |
| synthetic 1848 | arbitrary | 5 | 5 | 12 | 0/5/0/1/3 | 0/2/0/1/3 | 0.03979124 |
| synthetic 1851 | arbitrary | 1 | 1 | 7 | 3 | 0 | 0.20390763 |
| synthetic 1853 | threshold | 2 | 2 | 12 | 0/2 | 0/0 | 0.10432092 |
| synthetic 1856 | threshold | 4 | 5 | 11 | 0/3/4/4 | 3/3/5/0 | 0.24629935 |
| synthetic 1857 | arbitrary | 3 | 10 | 9 | 0/3/0 | 0/1/0 | 0.06153237 |
| synthetic 1859 | threshold | 5 | 5 | 11 | 3/0/0/0/0 | 0/0/0/0/0 | 0.06968205 |
| synthetic 1860 | arbitrary | 5 | 1 | 9 | 1/0/0/2/0 | 1/0/0/0/0 | 0.57691607 |
| synthetic 1863 | arbitrary | 5 | 2 | 5 | 0/2/2/1/0 | 0/0/0/1/0 | 0.73395335 |
| synthetic 1866 | arbitrary | 2 | 1 | 8 | 3/3 | 0/1 | 0.30267686 |
| synthetic 1868 | threshold | 5 | 1 | 6 | 2/0/0/0/3 | 0/0/0/0/0 | 0.68184512 |
| synthetic 1871 | threshold | 3 | 20 | 6 | 3/0/3 | 3/3/0 | 0.02304658 |
| synthetic 1877 | threshold | 4 | 1 | 11 | 5/3/2/0 | 0/0/0/0 | 0.76247948 |
| synthetic 1880 | threshold | 4 | 1 | 3 | 0/0/2/0 | 0/0/0/0 | 0.39378532 |
| synthetic 1881 | arbitrary | 1 | 1 | 12 | 5 | 1 | 0.13432626 |
| synthetic 1883 | threshold | 2 | 2 | 4 | 0/3 | 0/0 | 0.24709150 |
| synthetic 1887 | arbitrary | 4 | 20 | 12 | 0/5/1/0 | 0/0/1/0 | 0.18760384 |
| synthetic 1893 | arbitrary | 2 | 5 | 12 | 0/2 | 0/0 | 0.00493117 |
| synthetic 1896 | arbitrary | 3 | 10 | 6 | 3/1/2 | 1/1/2 | 0.07907539 |
| synthetic 1899 | arbitrary | 5 | 2 | 9 | 2/1/1/1/2 | 0/1/1/1/0 | 0.65068925 |
| synthetic 1908 | arbitrary | 4 | 5 | 9 | 1/0/2/0 | 1/0/0/0 | 0.14588549 |
| synthetic 1916 | threshold | 1 | 2 | 8 | 2 | 0 | 0.18978212 |
| synthetic 1917 | arbitrary | 4 | 2 | 7 | 2/4/1/0 | 0/0/1/0 | 0.82210861 |
| synthetic 1922 | threshold | 5 | 2 | 8 | 0/3/2/2/0 | 0/0/0/0/0 | 0.58292849 |
| synthetic 1923 | arbitrary | 5 | 5 | 3 | 0/0/1/0/2 | 0/0/1/1/1 | 0.01470816 |
| synthetic 1925 | threshold | 4 | 1 | 8 | 2/0/3/3 | 0/0/0/0 | 0.71178378 |
| synthetic 1929 | arbitrary | 1 | 5 | 4 | 3 | 1 | 0.04314073 |
| synthetic 1931 | threshold | 4 | 5 | 4 | 0/0/1/3 | 0/0/3/1 | 0.02849938 |
| synthetic 1932 | arbitrary | 1 | 2 | 3 | 3 | 1 | 0.17838914 |
| synthetic 1934 | threshold | 5 | 10 | 2 | 2/0/0/0/0 | 0/0/0/0/0 | 0.27052981 |
| synthetic 1938 | arbitrary | 5 | 5 | 7 | 0/0/2/0/2 | 0/0/2/0/0 | 0.16549283 |
| synthetic 1947 | arbitrary | 2 | 5 | 4 | 3/0 | 0/0 | 0.35499275 |
| synthetic 1950 | arbitrary | 1 | 2 | 12 | 2 | 0 | 0.31774492 |
| synthetic 1952 | threshold | 3 | 5 | 12 | 5/3/4 | 3/4/5 | 0.01125266 |
| synthetic 1955 | threshold | 2 | 1 | 5 | 3/2 | 0/0 | 0.41724027 |
| synthetic 1956 | arbitrary | 4 | 5 | 6 | 1/0/2/2 | 1/0/0/2 | 0.08356813 |
| synthetic 1962 | arbitrary | 4 | 5 | 9 | 3/0/2/4 | 0/0/0/0 | 0.80753147 |
| synthetic 1964 | threshold | 5 | 1 | 12 | 4/0/2/4/2 | 0/0/0/1/0 | 1.02114159 |
| synthetic 1967 | threshold | 1 | 5 | 4 | 2 | 0 | 0.17344105 |
| synthetic 1974 | arbitrary | 2 | 1 | 11 | 1/3 | 1/1 | 0.28118301 |
| synthetic 1976 | threshold | 3 | 20 | 10 | 5/0/5 | 5/4/1 | 0.08432891 |
| synthetic 1979 | threshold | 2 | 1 | 7 | 0/4 | 0/0 | 0.32803540 |
| synthetic 1980 | arbitrary | 5 | 1 | 4 | 1/2/0/0/0 | 1/0/0/0/0 | 0.20219159 |
| synthetic 1982 | threshold | 3 | 1 | 9 | 0/3/5 | 0/0/0 | 0.18044703 |
| synthetic 1983 | arbitrary | 2 | 1 | 7 | 3/1 | 1/1 | 0.11484545 |
| synthetic 1985 | threshold | 5 | 2 | 9 | 0/0/4/0/5 | 0/2/0/5/2 | 0.49884459 |
| synthetic 1986 | arbitrary | 2 | 10 | 9 | 4/5 | 0/0 | 0.17415179 |
| synthetic 1988 | threshold | 4 | 5 | 2 | 0/0/0/2 | 0/0/0/0 | 0.12717630 |
| synthetic 1989 | arbitrary | 2 | 10 | 10 | 3/1 | 0/1 | 0.23667321 |
| synthetic 1991 | threshold | 5 | 1 | 9 | 2/2/0/0/5 | 0/0/0/0/0 | 0.77787201 |
| synthetic 1992 | arbitrary | 4 | 5 | 3 | 0/0/0/2 | 0/0/0/0 | 0.23096447 |
| synthetic 1995 | arbitrary | 4 | 1 | 6 | 2/2/0/1 | 0/0/0/1 | 0.77360737 |
