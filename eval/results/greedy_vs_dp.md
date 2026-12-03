# Greedy versus the DP (v3)

Greedy (marginal allocation, Fox 1966) adds one hour at a time to the course whose next hour raises expected utility most and stops when no single hour helps; the DP (Bellman 1957) is exact. This file counts how often greedy finds the DP's optimum and how much EU it loses when it does not. Loss = DP EU minus greedy EU; a loss within 1e-09 is a tie and counts as 0. Greedy is a comparison only: it never chooses a plan (invariant 5k).

Simulated students and synthetic instances only. The three sources are reported separately and are never pooled into one rate. Regenerate with `python -m bsp_eval.greedy_report --out eval/results/greedy_vs_dp.md`; `eval/tests/test_greedy_report.py` regenerates it and compares. Nothing here changes a persona, scenario, constant or table.

## Summary

Every number below is computed from the per-instance rows further down.

| Group | Instances | Greedy optimal | Optimality rate | Average loss, all instances | Average loss, where greedy loses | Worst loss |
| --- | --- | --- | --- | --- | --- | --- |
| A: Simulated runs (night and on-demand), 4 weeks x 3 seeds | 142 | 141 | 99.3% | 0.00001468 | 0.00208507 | 0.00208507 |
| B: Named scenarios | 46 | 46 | 100.0% | 0.00000000 | 0.00000000 | 0.00000000 |
| C: Synthetic random instances (stress test of the solver, not model behaviour) | 2000 | 1368 | 68.4% | 0.10615772 | 0.33594215 | 1.31620367 |

- **Model-based sources (A and B).** Greedy found the DP's optimum on 141 of 142 simulated runs (A) and on 46 of 46 named scenarios (B). Where it lost, the largest loss was 0.00208507 EU (rest-week seed 1 day 3 night); that is 0.29% of the DP plan's EU. These are the rates as found; nothing was tuned to move them.
- **Synthetic stress test (C).** The failure rate here depends on how the random instances were built (a third of them have threshold rows, a third arbitrary rows), so it is not a rate for students. What it shows is where greedy is exact and where it is not: see the table by kind of p row.

## Why greedy can fail here

Greedy is exact when each course's return per hour diminishes (Fox 1966). The reward here is P(final >= t), the chance of crossing a threshold, and that need not diminish: the first hours can move the chance very little while a later hour moves it a lot. A greedy step looks one hour ahead, sees an EU change of (small gain in P) minus (stress cost of one more hour), and stops when that is not positive, before it reaches the hour where P jumps. The DP looks at every allocation, so it takes the hours together. The worked example and the failures below show it.

In the worst model-based case (rest-week seed 1 day 3 night), ECON 101's successive hours raise P(final>=t) by +0.0156, +0.0086, +0.0060, +0.0015, +0.0000: the gains diminish here, so the shortfall comes from how the hours are split between courses.

## The design's own example, reproduced

p(0..3 h) = 0.30, 0.31, 0.33, 0.60 (0.60 at 4 and 5 h), one course, lambda 1 and E[stress next] = 0.04 per hour, H = 5 h. The first hour changes EU by 0.01 - 0.04 = -0.03, so greedy stops at 0 h.

- Greedy: 0 h, EU 0.30
- DP: 3 h, EU 0.48
- Loss: 0.18 EU

## Worst case in the model-based sources (A and B)

rest-week seed 1 day 3 night: lambda 1, H = 6 h. Loss 0.00208507 EU.

```
course    hours  P(final>=t)  E[stress next]       EU
ECON 101      0       0.9242          0.4541   0.4701
ECON 101      1       0.9399          0.4647   0.4752
ECON 101      2       0.9485          0.4752   0.4733
ECON 101      3       0.9545          0.4857   0.4688  <- chosen
ECON 101      4       0.9560          0.4963   0.4598
ECON 101      5       0.9560          0.5068   0.4492
MATH 101      0       0.2262          0.4541  -0.2280
MATH 101      1       0.2462          0.4647  -0.2185
MATH 101      2       0.2583          0.4752  -0.2169
MATH 101      3       0.2668          0.4857  -0.2189  <- chosen
MATH 101      4       0.2689          0.4963  -0.2273
MATH 101      5       0.2689          0.5068  -0.2379
plan: 6 h in total, E[stress next] 0.5068, EU 0.7146
```

- DP plan: ECON 101 3 h, MATH 101 3 h (6 h), EU 0.7146
- Greedy plan: ECON 101 1 h, MATH 101 2 h (3 h), EU 0.7125

Greedy stopped at 3 h because the best next hour, ECON 101 from 1 to 2 h, changes EU by -0.0019 (P(final>=t) +0.0086 against a stress cost of 0.0105), so no single hour looked worth taking. The DP went past it to ECON 101 3 h, MATH 101 3 h (6 h): ECON 101 from 1 h to 3 h (P(final>=t) 0.9399 to 0.9545); MATH 101 from 2 h to 3 h (P(final>=t) 0.2583 to 0.2668). Its EU is 0.7146 (P sum 1.2214 less stress cost 0.5068) against greedy's 0.7125 (P sum 1.1982 less stress cost 0.4857), a gain of 0.0021 that no single one-hour step shows.

## Source C by kind of p row

Synthetic. Every course of an instance has p rows of one kind. Concave rows have gains per hour that shrink, so Fox's result says greedy is exact; threshold-shaped rows are nearly flat and then jump; arbitrary rows are random and non-monotone.

| Group | Instances | Greedy optimal | Optimality rate | Average loss, all instances | Average loss, where greedy loses | Worst loss |
| --- | --- | --- | --- | --- | --- | --- |
| concave (diminishing returns) | 667 | 667 | 100.0% | 0.00000000 | 0.00000000 | 0.00000000 |
| threshold-shaped (a late jump) | 667 | 309 | 46.3% | 0.19398233 | 0.36141401 | 1.31620367 |
| arbitrary non-monotone | 666 | 392 | 58.9% | 0.12451835 | 0.30266140 | 1.18784345 |

## Source A by simulated week

| Group | Instances | Greedy optimal | Optimality rate | Average loss, all instances | Average loss, where greedy loses | Worst loss |
| --- | --- | --- | --- | --- | --- | --- |
| struggling seed 0 | 13 | 13 | 100.0% | 0.00000000 | 0.00000000 | 0.00000000 |
| struggling seed 1 | 13 | 13 | 100.0% | 0.00000000 | 0.00000000 | 0.00000000 |
| struggling seed 2 | 11 | 11 | 100.0% | 0.00000000 | 0.00000000 | 0.00000000 |
| typical seed 0 | 13 | 13 | 100.0% | 0.00000000 | 0.00000000 | 0.00000000 |
| typical seed 1 | 13 | 13 | 100.0% | 0.00000000 | 0.00000000 | 0.00000000 |
| typical seed 2 | 11 | 11 | 100.0% | 0.00000000 | 0.00000000 | 0.00000000 |
| advanced seed 0 | 12 | 12 | 100.0% | 0.00000000 | 0.00000000 | 0.00000000 |
| advanced seed 1 | 11 | 11 | 100.0% | 0.00000000 | 0.00000000 | 0.00000000 |
| advanced seed 2 | 11 | 11 | 100.0% | 0.00000000 | 0.00000000 | 0.00000000 |
| rest-week seed 0 | 10 | 10 | 100.0% | 0.00000000 | 0.00000000 | 0.00000000 |
| rest-week seed 1 | 13 | 12 | 92.3% | 0.00016039 | 0.00208507 | 0.00208507 |
| rest-week seed 2 | 11 | 11 | 100.0% | 0.00000000 | 0.00000000 | 0.00000000 |

## Source A rows: every simulated run

| Run | Courses | lambda | H | DP hours | Greedy hours | Greedy optimal | Loss |
| --- | --- | --- | --- | --- | --- | --- | --- |
| struggling seed 0 day 1 night | MATH 100, CHEM 121, ECON 101 | 1 | 6 | 2/2/2 | 2/2/2 | yes | 0.00000000 |
| struggling seed 0 day 1 on-demand | MATH 100, CHEM 121, ECON 101 | 1 | 6 | 2/2/2 | 2/2/2 | yes | 0.00000000 |
| struggling seed 0 day 2 night | MATH 100, CHEM 121, ECON 101 | 1 | 6 | 2/2/2 | 2/2/2 | yes | 0.00000000 |
| struggling seed 0 day 2 on-demand | MATH 100, CHEM 121, ECON 101 | 1 | 6 | 2/2/2 | 2/2/2 | yes | 0.00000000 |
| struggling seed 0 day 3 night | MATH 100, CHEM 121, ECON 101 | 1 | 6 | 2/2/2 | 2/2/2 | yes | 0.00000000 |
| struggling seed 0 day 3 on-demand | MATH 100, CHEM 121, ECON 101 | 1 | 6 | 2/2/2 | 2/2/2 | yes | 0.00000000 |
| struggling seed 0 day 4 night | MATH 100, CHEM 121, ECON 101 | 1 | 6 | 2/2/2 | 2/2/2 | yes | 0.00000000 |
| struggling seed 0 day 4 on-demand | MATH 100, CHEM 121, ECON 101 | 1 | 6 | 2/2/2 | 2/2/2 | yes | 0.00000000 |
| struggling seed 0 day 5 night | MATH 100, CHEM 121, ECON 101 | 1 | 6 | 2/1/3 | 2/1/3 | yes | 0.00000000 |
| struggling seed 0 day 5 on-demand | MATH 100, CHEM 121, ECON 101 | 1 | 6 | 2/1/3 | 2/1/3 | yes | 0.00000000 |
| struggling seed 0 day 6 night | MATH 100, CHEM 121, ECON 101 | 1 | 6 | 1/2/3 | 1/2/3 | yes | 0.00000000 |
| struggling seed 0 day 7 night | MATH 100, CHEM 121, ECON 101 | 1 | 6 | 1/2/3 | 1/2/3 | yes | 0.00000000 |
| struggling seed 0 day 7 on-demand | MATH 100, CHEM 121, ECON 101 | 1 | 6 | 1/2/3 | 1/2/3 | yes | 0.00000000 |
| struggling seed 1 day 1 night | MATH 100, CHEM 121, ECON 101 | 1 | 6 | 2/2/2 | 2/2/2 | yes | 0.00000000 |
| struggling seed 1 day 1 on-demand | MATH 100, CHEM 121, ECON 101 | 1 | 6 | 2/2/2 | 2/2/2 | yes | 0.00000000 |
| struggling seed 1 day 2 night | MATH 100, CHEM 121, ECON 101 | 1 | 6 | 2/2/2 | 2/2/2 | yes | 0.00000000 |
| struggling seed 1 day 2 on-demand | MATH 100, CHEM 121, ECON 101 | 1 | 6 | 2/2/2 | 2/2/2 | yes | 0.00000000 |
| struggling seed 1 day 3 night | MATH 100, CHEM 121, ECON 101 | 1 | 6 | 2/1/3 | 2/1/3 | yes | 0.00000000 |
| struggling seed 1 day 3 on-demand | MATH 100, CHEM 121, ECON 101 | 1 | 6 | 2/1/3 | 2/1/3 | yes | 0.00000000 |
| struggling seed 1 day 4 night | MATH 100, CHEM 121, ECON 101 | 1 | 6 | 2/2/2 | 2/2/2 | yes | 0.00000000 |
| struggling seed 1 day 5 night | MATH 100, CHEM 121, ECON 101 | 1 | 6 | 2/2/2 | 2/2/2 | yes | 0.00000000 |
| struggling seed 1 day 5 on-demand | MATH 100, CHEM 121, ECON 101 | 1 | 6 | 2/2/2 | 2/2/2 | yes | 0.00000000 |
| struggling seed 1 day 6 night | MATH 100, CHEM 121, ECON 101 | 1 | 6 | 2/3/1 | 2/3/1 | yes | 0.00000000 |
| struggling seed 1 day 6 on-demand | MATH 100, CHEM 121, ECON 101 | 1 | 6 | 2/3/1 | 2/3/1 | yes | 0.00000000 |
| struggling seed 1 day 7 night | MATH 100, CHEM 121, ECON 101 | 1 | 6 | 2/3/1 | 2/3/1 | yes | 0.00000000 |
| struggling seed 1 day 7 on-demand | MATH 100, CHEM 121, ECON 101 | 1 | 6 | 2/3/1 | 2/3/1 | yes | 0.00000000 |
| struggling seed 2 day 1 night | MATH 100, CHEM 121, ECON 101 | 1 | 6 | 2/2/2 | 2/2/2 | yes | 0.00000000 |
| struggling seed 2 day 1 on-demand | MATH 100, CHEM 121, ECON 101 | 1 | 6 | 2/2/2 | 2/2/2 | yes | 0.00000000 |
| struggling seed 2 day 2 night | MATH 100, CHEM 121, ECON 101 | 1 | 6 | 2/2/2 | 2/2/2 | yes | 0.00000000 |
| struggling seed 2 day 3 night | MATH 100, CHEM 121, ECON 101 | 1 | 6 | 2/2/2 | 2/2/2 | yes | 0.00000000 |
| struggling seed 2 day 3 on-demand | MATH 100, CHEM 121, ECON 101 | 1 | 6 | 2/2/2 | 2/2/2 | yes | 0.00000000 |
| struggling seed 2 day 4 night | MATH 100, CHEM 121, ECON 101 | 1 | 6 | 2/2/2 | 2/2/2 | yes | 0.00000000 |
| struggling seed 2 day 5 night | MATH 100, CHEM 121, ECON 101 | 1 | 6 | 2/2/2 | 2/2/2 | yes | 0.00000000 |
| struggling seed 2 day 5 on-demand | MATH 100, CHEM 121, ECON 101 | 1 | 6 | 2/2/2 | 2/2/2 | yes | 0.00000000 |
| struggling seed 2 day 6 night | MATH 100, CHEM 121, ECON 101 | 1 | 6 | 1/2/3 | 1/2/3 | yes | 0.00000000 |
| struggling seed 2 day 7 night | MATH 100, CHEM 121, ECON 101 | 1 | 6 | 1/2/3 | 1/2/3 | yes | 0.00000000 |
| struggling seed 2 day 7 on-demand | MATH 100, CHEM 121, ECON 101 | 1 | 6 | 1/2/3 | 1/2/3 | yes | 0.00000000 |
| typical seed 0 day 1 night | MATH 200, COSC 111, MATH 221 | 1 | 5 | 2/2/1 | 2/2/1 | yes | 0.00000000 |
| typical seed 0 day 1 on-demand | MATH 200, COSC 111, MATH 221 | 1 | 5 | 2/2/1 | 2/2/1 | yes | 0.00000000 |
| typical seed 0 day 2 night | MATH 200, COSC 111, MATH 221 | 1 | 5 | 2/2/1 | 2/2/1 | yes | 0.00000000 |
| typical seed 0 day 2 on-demand | MATH 200, COSC 111, MATH 221 | 1 | 5 | 2/2/1 | 2/2/1 | yes | 0.00000000 |
| typical seed 0 day 3 night | MATH 200, COSC 111, MATH 221 | 1 | 5 | 2/2/1 | 2/2/1 | yes | 0.00000000 |
| typical seed 0 day 3 on-demand | MATH 200, COSC 111, MATH 221 | 1 | 5 | 2/2/1 | 2/2/1 | yes | 0.00000000 |
| typical seed 0 day 4 night | MATH 200, COSC 111, MATH 221 | 1 | 5 | 3/1/1 | 3/1/1 | yes | 0.00000000 |
| typical seed 0 day 4 on-demand | MATH 200, COSC 111, MATH 221 | 1 | 5 | 2/1/1 | 2/1/1 | yes | 0.00000000 |
| typical seed 0 day 5 night | MATH 200, COSC 111, MATH 221 | 1 | 5 | 1/2/2 | 1/2/2 | yes | 0.00000000 |
| typical seed 0 day 5 on-demand | MATH 200, COSC 111, MATH 221 | 1 | 5 | 1/2/2 | 1/2/2 | yes | 0.00000000 |
| typical seed 0 day 6 night | MATH 200, COSC 111, MATH 221 | 1 | 5 | 1/1/3 | 1/1/3 | yes | 0.00000000 |
| typical seed 0 day 7 night | MATH 200, COSC 111, MATH 221 | 1 | 5 | 2/1/2 | 2/1/2 | yes | 0.00000000 |
| typical seed 0 day 7 on-demand | MATH 200, COSC 111, MATH 221 | 1 | 5 | 2/1/2 | 2/1/2 | yes | 0.00000000 |
| typical seed 1 day 1 night | MATH 200, COSC 111, MATH 221 | 1 | 5 | 2/2/1 | 2/2/1 | yes | 0.00000000 |
| typical seed 1 day 1 on-demand | MATH 200, COSC 111, MATH 221 | 1 | 5 | 1/2/2 | 1/2/2 | yes | 0.00000000 |
| typical seed 1 day 2 night | MATH 200, COSC 111, MATH 221 | 1 | 5 | 1/2/2 | 1/2/2 | yes | 0.00000000 |
| typical seed 1 day 2 on-demand | MATH 200, COSC 111, MATH 221 | 1 | 5 | 1/2/2 | 1/2/2 | yes | 0.00000000 |
| typical seed 1 day 3 night | MATH 200, COSC 111, MATH 221 | 1 | 5 | 1/2/2 | 1/2/2 | yes | 0.00000000 |
| typical seed 1 day 3 on-demand | MATH 200, COSC 111, MATH 221 | 1 | 5 | 1/2/2 | 1/2/2 | yes | 0.00000000 |
| typical seed 1 day 4 night | MATH 200, COSC 111, MATH 221 | 1 | 5 | 1/1/3 | 1/1/3 | yes | 0.00000000 |
| typical seed 1 day 5 night | MATH 200, COSC 111, MATH 221 | 1 | 5 | 1/1/3 | 1/1/3 | yes | 0.00000000 |
| typical seed 1 day 5 on-demand | MATH 200, COSC 111, MATH 221 | 1 | 5 | 1/1/3 | 1/1/3 | yes | 0.00000000 |
| typical seed 1 day 6 night | MATH 200, COSC 111, MATH 221 | 1 | 5 | 2/1/1 | 2/1/1 | yes | 0.00000000 |
| typical seed 1 day 6 on-demand | MATH 200, COSC 111, MATH 221 | 1 | 5 | 2/1/1 | 2/1/1 | yes | 0.00000000 |
| typical seed 1 day 7 night | MATH 200, COSC 111, MATH 221 | 1 | 5 | 2/1/1 | 2/1/1 | yes | 0.00000000 |
| typical seed 1 day 7 on-demand | MATH 200, COSC 111, MATH 221 | 1 | 5 | 2/1/1 | 2/1/1 | yes | 0.00000000 |
| typical seed 2 day 1 night | MATH 200, COSC 111, MATH 221 | 1 | 5 | 2/2/1 | 2/2/1 | yes | 0.00000000 |
| typical seed 2 day 1 on-demand | MATH 200, COSC 111, MATH 221 | 1 | 5 | 2/2/1 | 2/2/1 | yes | 0.00000000 |
| typical seed 2 day 2 night | MATH 200, COSC 111, MATH 221 | 1 | 5 | 1/2/2 | 1/2/2 | yes | 0.00000000 |
| typical seed 2 day 3 night | MATH 200, COSC 111, MATH 221 | 1 | 5 | 1/2/2 | 1/2/2 | yes | 0.00000000 |
| typical seed 2 day 3 on-demand | MATH 200, COSC 111, MATH 221 | 1 | 5 | 1/2/2 | 1/2/2 | yes | 0.00000000 |
| typical seed 2 day 4 night | MATH 200, COSC 111, MATH 221 | 1 | 5 | 1/2/2 | 1/2/2 | yes | 0.00000000 |
| typical seed 2 day 5 night | MATH 200, COSC 111, MATH 221 | 1 | 5 | 1/2/2 | 1/2/2 | yes | 0.00000000 |
| typical seed 2 day 5 on-demand | MATH 200, COSC 111, MATH 221 | 1 | 5 | 1/2/2 | 1/2/2 | yes | 0.00000000 |
| typical seed 2 day 6 night | MATH 200, COSC 111, MATH 221 | 1 | 5 | 1/2/2 | 1/2/2 | yes | 0.00000000 |
| typical seed 2 day 7 night | MATH 200, COSC 111, MATH 221 | 1 | 5 | 1/2/2 | 1/2/2 | yes | 0.00000000 |
| typical seed 2 day 7 on-demand | MATH 200, COSC 111, MATH 221 | 1 | 5 | 1/2/2 | 1/2/2 | yes | 0.00000000 |
| advanced seed 0 day 1 night | MATH 101, ECON 101 | 1 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| advanced seed 0 day 1 on-demand | MATH 101, ECON 101 | 1 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| advanced seed 0 day 2 night | MATH 101, ECON 101 | 1 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| advanced seed 0 day 3 night | MATH 101, ECON 101 | 1 | 6 | 1/3 | 1/3 | yes | 0.00000000 |
| advanced seed 0 day 3 on-demand | MATH 101, ECON 101 | 1 | 6 | 1/3 | 1/3 | yes | 0.00000000 |
| advanced seed 0 day 4 night | MATH 101, ECON 101 | 1 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| advanced seed 0 day 4 on-demand | MATH 101, ECON 101 | 1 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| advanced seed 0 day 5 night | MATH 101, ECON 101 | 1 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| advanced seed 0 day 6 night | MATH 101, ECON 101 | 1 | 6 | 2/1 | 2/1 | yes | 0.00000000 |
| advanced seed 0 day 6 on-demand | MATH 101, ECON 101 | 1 | 6 | 3/1 | 3/1 | yes | 0.00000000 |
| advanced seed 0 day 7 night | MATH 101, ECON 101 | 1 | 6 | 2/1 | 2/1 | yes | 0.00000000 |
| advanced seed 0 day 7 on-demand | MATH 101, ECON 101 | 1 | 6 | 2/1 | 2/1 | yes | 0.00000000 |
| advanced seed 1 day 1 night | MATH 101, ECON 101 | 1 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| advanced seed 1 day 1 on-demand | MATH 101, ECON 101 | 1 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| advanced seed 1 day 2 night | MATH 101, ECON 101 | 1 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| advanced seed 1 day 2 on-demand | MATH 101, ECON 101 | 1 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| advanced seed 1 day 3 night | MATH 101, ECON 101 | 1 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| advanced seed 1 day 4 night | MATH 101, ECON 101 | 1 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| advanced seed 1 day 5 night | MATH 101, ECON 101 | 1 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| advanced seed 1 day 5 on-demand | MATH 101, ECON 101 | 1 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| advanced seed 1 day 6 night | MATH 101, ECON 101 | 1 | 6 | 2/1 | 2/1 | yes | 0.00000000 |
| advanced seed 1 day 7 night | MATH 101, ECON 101 | 1 | 6 | 2/1 | 2/1 | yes | 0.00000000 |
| advanced seed 1 day 7 on-demand | MATH 101, ECON 101 | 1 | 6 | 2/1 | 2/1 | yes | 0.00000000 |
| advanced seed 2 day 1 night | MATH 101, ECON 101 | 1 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| advanced seed 2 day 1 on-demand | MATH 101, ECON 101 | 1 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| advanced seed 2 day 2 night | MATH 101, ECON 101 | 1 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| advanced seed 2 day 2 on-demand | MATH 101, ECON 101 | 1 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| advanced seed 2 day 3 night | MATH 101, ECON 101 | 1 | 6 | 4/1 | 4/1 | yes | 0.00000000 |
| advanced seed 2 day 4 night | MATH 101, ECON 101 | 1 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| advanced seed 2 day 5 night | MATH 101, ECON 101 | 1 | 6 | 4/1 | 4/1 | yes | 0.00000000 |
| advanced seed 2 day 6 night | MATH 101, ECON 101 | 1 | 6 | 5/1 | 5/1 | yes | 0.00000000 |
| advanced seed 2 day 6 on-demand | MATH 101, ECON 101 | 1 | 6 | 5/1 | 5/1 | yes | 0.00000000 |
| advanced seed 2 day 7 night | MATH 101, ECON 101 | 1 | 6 | 5/1 | 5/1 | yes | 0.00000000 |
| advanced seed 2 day 7 on-demand | MATH 101, ECON 101 | 1 | 6 | 5/1 | 5/1 | yes | 0.00000000 |
| rest-week seed 0 day 1 night | ECON 101, MATH 101 | 1 | 6 | 1/2 | 1/2 | yes | 0.00000000 |
| rest-week seed 0 day 1 on-demand | ECON 101, MATH 101 | 1 | 6 | 1/2 | 1/2 | yes | 0.00000000 |
| rest-week seed 0 day 2 night | ECON 101, MATH 101 | 1 | 6 | 1/2 | 1/2 | yes | 0.00000000 |
| rest-week seed 0 day 3 night | ECON 101, MATH 101 | 1 | 6 | 1/2 | 1/2 | yes | 0.00000000 |
| rest-week seed 0 day 4 night | ECON 101, MATH 101 | 1 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| rest-week seed 0 day 4 on-demand | ECON 101, MATH 101 | 1 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 0 day 5 night | ECON 101, MATH 101 | 1 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 0 day 6 night | ECON 101, MATH 101 | 1 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 0 day 7 night | ECON 101, MATH 101 | 1 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 0 day 7 on-demand | ECON 101, MATH 101 | 1 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 1 day 1 night | ECON 101, MATH 101 | 1 | 6 | 1/2 | 1/2 | yes | 0.00000000 |
| rest-week seed 1 day 1 on-demand | ECON 101, MATH 101 | 1 | 6 | 1/2 | 1/2 | yes | 0.00000000 |
| rest-week seed 1 day 2 night | ECON 101, MATH 101 | 1 | 6 | 1/2 | 1/2 | yes | 0.00000000 |
| rest-week seed 1 day 2 on-demand | ECON 101, MATH 101 | 1 | 6 | 1/2 | 1/2 | yes | 0.00000000 |
| rest-week seed 1 day 3 night | ECON 101, MATH 101 | 1 | 6 | 3/3 | 1/2 | no | 0.00208507 |
| rest-week seed 1 day 4 night | ECON 101, MATH 101 | 1 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| rest-week seed 1 day 4 on-demand | ECON 101, MATH 101 | 1 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 1 day 5 night | ECON 101, MATH 101 | 1 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 1 day 5 on-demand | ECON 101, MATH 101 | 1 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 1 day 6 night | ECON 101, MATH 101 | 1 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 1 day 6 on-demand | ECON 101, MATH 101 | 1 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 1 day 7 night | ECON 101, MATH 101 | 1 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 1 day 7 on-demand | ECON 101, MATH 101 | 1 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 2 day 1 night | ECON 101, MATH 101 | 1 | 6 | 1/2 | 1/2 | yes | 0.00000000 |
| rest-week seed 2 day 1 on-demand | ECON 101, MATH 101 | 1 | 6 | 3/3 | 3/3 | yes | 0.00000000 |
| rest-week seed 2 day 2 night | ECON 101, MATH 101 | 1 | 6 | 1/2 | 1/2 | yes | 0.00000000 |
| rest-week seed 2 day 2 on-demand | ECON 101, MATH 101 | 1 | 6 | 0/2 | 0/2 | yes | 0.00000000 |
| rest-week seed 2 day 3 night | ECON 101, MATH 101 | 1 | 6 | 1/2 | 1/2 | yes | 0.00000000 |
| rest-week seed 2 day 4 night | ECON 101, MATH 101 | 1 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| rest-week seed 2 day 4 on-demand | ECON 101, MATH 101 | 1 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 2 day 5 night | ECON 101, MATH 101 | 1 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 2 day 6 night | ECON 101, MATH 101 | 1 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 2 day 7 night | ECON 101, MATH 101 | 1 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 2 day 7 on-demand | ECON 101, MATH 101 | 1 | 6 | 0/0 | 0/0 | yes | 0.00000000 |

## Source B rows: the named scenarios

| Scenario | Courses | lambda | H | DP hours | Greedy hours | Greedy optimal | Loss |
| --- | --- | --- | --- | --- | --- | --- | --- |
| persona-struggling | MATH 100, CHEM 121, ECON 101 | 1 | 6 | 2/2/2 | 2/2/2 | yes | 0.00000000 |
| persona-typical | MATH 200, COSC 111, MATH 221 | 1 | 5 | 2/2/1 | 2/2/1 | yes | 0.00000000 |
| persona-advanced | MATH 101, ECON 101 | 1 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| lambda-struggling-grades | MATH 100, CHEM 121, ECON 101 | 0.5 | 6 | 2/2/2 | 2/2/2 | yes | 0.00000000 |
| lambda-struggling-balanced | MATH 100, CHEM 121, ECON 101 | 1 | 6 | 2/2/2 | 2/2/2 | yes | 0.00000000 |
| lambda-struggling-wellbeing | MATH 100, CHEM 121, ECON 101 | 2 | 6 | 2/2/2 | 2/2/2 | yes | 0.00000000 |
| lambda-typical-grades | MATH 200, COSC 111, MATH 221 | 0.5 | 5 | 2/2/1 | 2/2/1 | yes | 0.00000000 |
| lambda-typical-balanced | MATH 200, COSC 111, MATH 221 | 1 | 5 | 2/2/1 | 2/2/1 | yes | 0.00000000 |
| lambda-typical-wellbeing | MATH 200, COSC 111, MATH 221 | 2 | 5 | 2/2/1 | 2/2/1 | yes | 0.00000000 |
| lambda-advanced-grades | MATH 101, ECON 101 | 0.5 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| lambda-advanced-balanced | MATH 101, ECON 101 | 1 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| lambda-advanced-wellbeing | MATH 101, ECON 101 | 2 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| difficulty-struggling-easy-all | MATH 100, CHEM 121, ECON 101 | 1 | 6 | 2/2/2 | 2/2/2 | yes | 0.00000000 |
| difficulty-struggling-easy-graded | MATH 100, CHEM 121, ECON 101 | 1 | 6 | 2/2/2 | 2/2/2 | yes | 0.00000000 |
| difficulty-struggling-easy-ungraded | MATH 100, CHEM 121, ECON 101 | 1 | 6 | 2/2/2 | 2/2/2 | yes | 0.00000000 |
| difficulty-struggling-hard-all | MATH 100, CHEM 121, ECON 101 | 1 | 6 | 1/3/2 | 1/3/2 | yes | 0.00000000 |
| difficulty-struggling-hard-graded | MATH 100, CHEM 121, ECON 101 | 1 | 6 | 2/2/2 | 2/2/2 | yes | 0.00000000 |
| difficulty-struggling-hard-ungraded | MATH 100, CHEM 121, ECON 101 | 1 | 6 | 2/2/2 | 2/2/2 | yes | 0.00000000 |
| difficulty-typical-easy-all | MATH 200, COSC 111, MATH 221 | 1 | 5 | 2/1/2 | 2/1/2 | yes | 0.00000000 |
| difficulty-typical-easy-graded | MATH 200, COSC 111, MATH 221 | 1 | 5 | 1/2/2 | 1/2/2 | yes | 0.00000000 |
| difficulty-typical-easy-ungraded | MATH 200, COSC 111, MATH 221 | 1 | 5 | 2/2/1 | 2/2/1 | yes | 0.00000000 |
| difficulty-typical-hard-all | MATH 200, COSC 111, MATH 221 | 1 | 5 | 2/2/1 | 2/2/1 | yes | 0.00000000 |
| difficulty-typical-hard-graded | MATH 200, COSC 111, MATH 221 | 1 | 5 | 2/2/1 | 2/2/1 | yes | 0.00000000 |
| difficulty-typical-hard-ungraded | MATH 200, COSC 111, MATH 221 | 1 | 5 | 1/2/2 | 1/2/2 | yes | 0.00000000 |
| difficulty-advanced-easy-all | MATH 101, ECON 101 | 1 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| difficulty-advanced-easy-graded | MATH 101, ECON 101 | 1 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| difficulty-advanced-easy-ungraded | MATH 101, ECON 101 | 1 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| difficulty-advanced-hard-all | MATH 101, ECON 101 | 1 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| difficulty-advanced-hard-graded | MATH 101, ECON 101 | 1 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| difficulty-advanced-hard-ungraded | MATH 101, ECON 101 | 1 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| days-left-struggling-gt7 | MATH 100 | 1 | 6 | 5 | 5 | yes | 0.00000000 |
| days-left-struggling-d3_7 | MATH 100 | 1 | 6 | 5 | 5 | yes | 0.00000000 |
| days-left-struggling-le2 | MATH 100 | 1 | 6 | 5 | 5 | yes | 0.00000000 |
| days-left-typical-gt7 | MATH 200 | 1 | 5 | 3 | 3 | yes | 0.00000000 |
| days-left-typical-d3_7 | MATH 200 | 1 | 5 | 4 | 4 | yes | 0.00000000 |
| days-left-typical-le2 | MATH 200 | 1 | 5 | 5 | 5 | yes | 0.00000000 |
| days-left-advanced-gt7 | MATH 101 | 1 | 6 | 1 | 1 | yes | 0.00000000 |
| days-left-advanced-d3_7 | MATH 101 | 1 | 6 | 1 | 1 | yes | 0.00000000 |
| days-left-advanced-le2 | MATH 101 | 1 | 6 | 2 | 2 | yes | 0.00000000 |
| far-below-grades | MATH 100 | 0.5 | 6 | 5 | 5 | yes | 0.00000000 |
| far-below-balanced | MATH 100 | 1 | 6 | 5 | 5 | yes | 0.00000000 |
| far-below-wellbeing | MATH 100 | 2 | 6 | 3 | 3 | yes | 0.00000000 |
| unreachable-in-network-grades | MATH 100 | 0.5 | 6 | 0 | 0 | yes | 0.00000000 |
| unreachable-in-network-wellbeing | MATH 100 | 2 | 6 | 0 | 0 | yes | 0.00000000 |
| multi-course-mixed | MATH 101, MATH 200, CHEM 121 | 1 | 6 | 1/2/3 | 1/2/3 | yes | 0.00000000 |
| rest-day | ECON 101, MATH 101 | 1 | 6 | 0/0 | 0/0 | yes | 0.00000000 |

## Source C rows: the synthetic instances where greedy loses

632 of 2000 instances (seed 211); the other 1368 are optimal and are not listed. Hours are in course order.

| Instance | Kind | Courses | lambda | H | DP hours | Greedy hours | Loss |
| --- | --- | --- | --- | --- | --- | --- | --- |
| synthetic 5 | threshold | 4 | 5 | 9 | 4/0/0/0 | 0/0/0/0 | 0.15770490 |
| synthetic 6 | arbitrary | 4 | 2 | 9 | 0/4/0/1 | 0/1/0/1 | 0.27771220 |
| synthetic 8 | threshold | 2 | 10 | 3 | 2/0 | 0/0 | 0.01766362 |
| synthetic 11 | threshold | 5 | 2 | 10 | 2/0/0/5/0 | 0/0/0/0/0 | 0.20136763 |
| synthetic 14 | threshold | 3 | 1 | 3 | 3/0/0 | 0/0/0 | 0.32312676 |
| synthetic 15 | arbitrary | 5 | 0.5 | 7 | 0/0/3/1/3 | 1/0/3/1/0 | 0.14717616 |
| synthetic 17 | threshold | 5 | 10 | 6 | 0/2/0/0/0 | 0/0/0/0/0 | 0.19952639 |
| synthetic 23 | threshold | 3 | 2 | 8 | 3/0/3 | 0/1/0 | 0.55594075 |
| synthetic 24 | arbitrary | 5 | 10 | 8 | 1/0/0/2/4 | 1/0/0/0/0 | 0.45671876 |
| synthetic 27 | arbitrary | 5 | 5 | 3 | 0/0/0/1/2 | 0/0/0/1/0 | 0.12786143 |
| synthetic 32 | threshold | 4 | 5 | 8 | 0/2/2/0 | 0/0/0/0 | 0.28547740 |
| synthetic 33 | arbitrary | 2 | 1 | 12 | 4/4 | 0/1 | 0.22645950 |
| synthetic 39 | arbitrary | 3 | 2 | 10 | 4/5/1 | 0/0/1 | 0.53648029 |
| synthetic 41 | threshold | 4 | 0.5 | 10 | 3/3/4/0 | 4/5/0/1 | 0.32380825 |
| synthetic 42 | arbitrary | 5 | 1 | 12 | 2/4/5/0/1 | 0/1/0/0/1 | 0.39012372 |
| synthetic 45 | arbitrary | 3 | 1 | 12 | 1/2/3 | 1/2/0 | 0.22229184 |
| synthetic 47 | threshold | 4 | 1 | 8 | 3/2/3/0 | 0/0/0/0 | 0.77770227 |
| synthetic 50 | threshold | 2 | 2 | 7 | 4/0 | 0/0 | 0.05620887 |
| synthetic 53 | threshold | 5 | 2 | 6 | 0/0/4/2/0 | 0/1/1/2/2 | 0.44176482 |
| synthetic 54 | arbitrary | 5 | 0.5 | 4 | 0/1/0/0/3 | 0/2/0/0/1 | 0.06508562 |
| synthetic 56 | threshold | 1 | 0.5 | 5 | 3 | 1 | 0.32897580 |
| synthetic 57 | arbitrary | 2 | 1 | 7 | 2/5 | 0/1 | 0.56965037 |
| synthetic 65 | threshold | 3 | 1 | 7 | 0/4/3 | 0/1/0 | 0.55452556 |
| synthetic 66 | arbitrary | 4 | 5 | 3 | 1/0/2/0 | 1/1/0/0 | 0.04884433 |
| synthetic 68 | threshold | 4 | 0.5 | 12 | 5/3/4/0 | 3/4/4/1 | 0.20130535 |
| synthetic 71 | threshold | 4 | 0.5 | 12 | 5/0/0/4 | 1/0/2/2 | 0.70243804 |
| synthetic 74 | threshold | 4 | 10 | 5 | 0/5/0/0 | 0/3/0/2 | 0.42492823 |
| synthetic 77 | threshold | 3 | 0.5 | 7 | 3/0/2 | 0/0/0 | 0.64555356 |
| synthetic 78 | arbitrary | 3 | 0.5 | 7 | 3/0/3 | 0/0/1 | 0.06668760 |
| synthetic 80 | threshold | 1 | 5 | 6 | 3 | 0 | 0.21570966 |
| synthetic 84 | arbitrary | 4 | 10 | 4 | 0/4/0/0 | 0/0/0/0 | 0.34647794 |
| synthetic 86 | threshold | 3 | 10 | 12 | 0/0/2 | 0/0/0 | 0.09279244 |
| synthetic 87 | arbitrary | 3 | 1 | 12 | 3/1/2 | 0/1/0 | 0.41967642 |
| synthetic 92 | threshold | 4 | 10 | 5 | 0/0/5/0 | 1/0/2/2 | 0.40498699 |
| synthetic 95 | threshold | 1 | 2 | 11 | 5 | 0 | 0.29485829 |
| synthetic 101 | threshold | 3 | 2 | 3 | 0/0/3 | 0/0/0 | 0.28091538 |
| synthetic 105 | arbitrary | 1 | 0.5 | 7 | 5 | 1 | 0.19151173 |
| synthetic 110 | threshold | 5 | 2 | 10 | 2/2/2/4/0 | 0/2/3/0/5 | 0.33525970 |
| synthetic 116 | threshold | 4 | 1 | 10 | 4/0/2/3 | 0/0/0/0 | 0.60189507 |
| synthetic 122 | threshold | 2 | 2 | 6 | 0/4 | 1/0 | 0.40844832 |
| synthetic 125 | threshold | 4 | 0.5 | 10 | 2/3/0/5 | 0/0/1/1 | 0.84244784 |
| synthetic 128 | threshold | 3 | 0.5 | 7 | 0/4/0 | 0/0/1 | 0.46180163 |
| synthetic 131 | threshold | 5 | 5 | 3 | 0/0/0/0/2 | 0/0/0/0/0 | 0.18313482 |
| synthetic 132 | arbitrary | 4 | 2 | 6 | 4/0/2/0 | 0/0/0/0 | 0.60230025 |
| synthetic 137 | threshold | 3 | 5 | 3 | 2/0/0 | 0/0/0 | 0.06442140 |
| synthetic 140 | threshold | 4 | 5 | 5 | 2/3/0/0 | 0/1/3/1 | 0.38151808 |
| synthetic 141 | arbitrary | 3 | 0.5 | 12 | 4/3/5 | 1/1/3 | 0.54821982 |
| synthetic 144 | arbitrary | 3 | 5 | 7 | 3/0/3 | 1/0/3 | 0.30149917 |
| synthetic 146 | threshold | 4 | 2 | 6 | 2/0/4/0 | 0/0/0/0 | 0.18584217 |
| synthetic 149 | threshold | 2 | 2 | 8 | 5/3 | 3/5 | 0.06101178 |
| synthetic 150 | arbitrary | 1 | 10 | 3 | 3 | 0 | 0.30820873 |
| synthetic 152 | threshold | 4 | 0.5 | 6 | 2/3/0/0 | 0/0/1/0 | 0.73264723 |
| synthetic 153 | arbitrary | 5 | 1 | 9 | 3/2/3/0/0 | 0/2/1/0/0 | 0.59621657 |
| synthetic 161 | threshold | 3 | 1 | 12 | 0/3/0 | 0/0/0 | 0.20954614 |
| synthetic 162 | arbitrary | 4 | 0.5 | 12 | 0/0/2/3 | 0/0/2/1 | 0.06257525 |
| synthetic 167 | threshold | 3 | 5 | 8 | 3/5/0 | 5/1/2 | 0.34099500 |
| synthetic 168 | arbitrary | 4 | 0.5 | 5 | 2/0/2/1 | 2/2/0/1 | 0.35257681 |
| synthetic 170 | threshold | 3 | 2 | 11 | 0/4/0 | 0/0/0 | 0.11082582 |
| synthetic 171 | arbitrary | 2 | 1 | 9 | 1/2 | 1/0 | 0.13056333 |
| synthetic 173 | threshold | 4 | 1 | 7 | 0/0/2/3 | 1/0/0/0 | 0.71523348 |
| synthetic 174 | arbitrary | 4 | 2 | 5 | 0/4/0/1 | 2/0/0/1 | 0.07644855 |
| synthetic 182 | threshold | 2 | 2 | 9 | 2/3 | 2/0 | 0.02278022 |
| synthetic 183 | arbitrary | 5 | 1 | 5 | 1/3/0/0/1 | 1/0/0/0/1 | 0.41861581 |
| synthetic 185 | threshold | 3 | 1 | 10 | 2/2/2 | 0/0/0 | 0.86369736 |
| synthetic 186 | arbitrary | 5 | 0.5 | 11 | 4/0/5/0/1 | 0/0/1/0/1 | 0.42221557 |
| synthetic 188 | threshold | 3 | 5 | 8 | 2/3/3 | 0/0/0 | 0.81601257 |
| synthetic 189 | arbitrary | 5 | 2 | 7 | 2/3/0/2/0 | 2/0/0/3/0 | 0.13776830 |
| synthetic 191 | threshold | 3 | 0.5 | 7 | 4/2/0 | 0/0/0 | 0.65539780 |
| synthetic 192 | arbitrary | 2 | 10 | 7 | 4/2 | 0/2 | 0.78273085 |
| synthetic 198 | arbitrary | 5 | 1 | 3 | 0/0/0/2/1 | 1/0/0/0/1 | 0.67514304 |
| synthetic 200 | threshold | 3 | 2 | 7 | 0/2/5 | 4/2/1 | 0.29989445 |
| synthetic 201 | arbitrary | 1 | 5 | 12 | 4 | 1 | 0.18902714 |
| synthetic 203 | threshold | 4 | 1 | 4 | 3/0/0/0 | 0/1/0/0 | 0.43720745 |
| synthetic 204 | arbitrary | 5 | 2 | 6 | 0/2/0/3/0 | 0/0/0/3/0 | 0.15899354 |
| synthetic 207 | arbitrary | 4 | 5 | 10 | 0/2/0/0 | 0/0/0/0 | 0.09740348 |
| synthetic 209 | threshold | 3 | 5 | 9 | 0/2/3 | 0/0/0 | 0.28937404 |
| synthetic 212 | threshold | 1 | 0.5 | 2 | 2 | 0 | 0.42669337 |
| synthetic 213 | arbitrary | 1 | 0.5 | 11 | 3 | 1 | 0.37350304 |
| synthetic 215 | threshold | 1 | 1 | 8 | 3 | 1 | 0.14352906 |
| synthetic 218 | threshold | 4 | 2 | 5 | 0/0/2/2 | 0/0/0/0 | 0.51002164 |
| synthetic 225 | arbitrary | 3 | 10 | 3 | 0/2/0 | 0/0/0 | 0.40014117 |
| synthetic 230 | threshold | 5 | 5 | 10 | 0/0/0/2/0 | 0/0/0/0/0 | 0.14247359 |
| synthetic 233 | threshold | 4 | 2 | 3 | 2/0/0/0 | 0/0/0/0 | 0.13473140 |
| synthetic 236 | threshold | 4 | 1 | 4 | 3/0/0/0 | 0/0/0/0 | 0.17059742 |
| synthetic 240 | arbitrary | 1 | 5 | 7 | 3 | 1 | 0.36728310 |
| synthetic 243 | arbitrary | 4 | 2 | 7 | 5/2/0/0 | 1/0/0/0 | 0.21906520 |
| synthetic 245 | threshold | 4 | 10 | 7 | 0/4/3/0 | 3/4/0/0 | 0.17391356 |
| synthetic 249 | arbitrary | 4 | 5 | 8 | 2/2/1/1 | 2/0/1/1 | 0.22465957 |
| synthetic 251 | threshold | 2 | 0.5 | 3 | 1/2 | 3/0 | 0.28812588 |
| synthetic 254 | threshold | 2 | 0.5 | 12 | 3/5 | 0/0 | 0.46057499 |
| synthetic 257 | threshold | 4 | 1 | 6 | 0/3/2/0 | 0/0/0/0 | 0.37497447 |
| synthetic 260 | threshold | 3 | 0.5 | 8 | 4/0/4 | 0/1/0 | 0.33897497 |
| synthetic 263 | threshold | 3 | 5 | 3 | 0/0/2 | 0/0/0 | 0.14344233 |
| synthetic 267 | arbitrary | 4 | 0.5 | 6 | 2/3/1/0 | 2/1/1/0 | 0.04084940 |
| synthetic 269 | threshold | 5 | 0.5 | 10 | 4/0/0/2/3 | 0/0/0/0/0 | 0.96668805 |
| synthetic 272 | threshold | 5 | 0.5 | 6 | 0/2/0/4/0 | 0/0/0/0/0 | 0.64079637 |
| synthetic 275 | threshold | 5 | 2 | 8 | 0/0/0/0/4 | 0/0/0/0/0 | 0.24812136 |
| synthetic 284 | threshold | 2 | 1 | 8 | 0/5 | 0/0 | 0.22858477 |
| synthetic 285 | arbitrary | 1 | 5 | 9 | 4 | 0 | 0.58760337 |
| synthetic 288 | arbitrary | 5 | 10 | 11 | 0/0/3/5/0 | 0/0/0/0/0 | 0.70783259 |
| synthetic 290 | threshold | 3 | 10 | 3 | 2/1/0 | 1/2/0 | 0.36928383 |
| synthetic 293 | threshold | 5 | 2 | 10 | 2/0/3/0/2 | 0/0/0/0/0 | 0.50779781 |
| synthetic 296 | threshold | 3 | 5 | 5 | 0/0/2 | 0/0/0 | 0.01795681 |
| synthetic 303 | arbitrary | 2 | 1 | 3 | 0/2 | 0/0 | 0.19022644 |
| synthetic 306 | arbitrary | 5 | 10 | 8 | 0/0/1/0/2 | 1/0/1/0/0 | 0.08813119 |
| synthetic 315 | arbitrary | 3 | 0.5 | 8 | 3/1/1 | 1/1/1 | 0.35357996 |
| synthetic 317 | threshold | 2 | 2 | 10 | 3/0 | 0/0 | 0.31005831 |
| synthetic 318 | arbitrary | 4 | 1 | 3 | 0/1/2/0 | 0/1/0/0 | 0.23128534 |
| synthetic 323 | threshold | 3 | 2 | 12 | 3/5/4 | 5/5/2 | 0.00941677 |
| synthetic 326 | threshold | 4 | 5 | 4 | 0/2/0/0 | 0/0/0/0 | 0.08641126 |
| synthetic 332 | threshold | 4 | 1 | 8 | 3/2/3/0 | 0/0/0/0 | 0.67436942 |
| synthetic 338 | threshold | 4 | 2 | 7 | 2/0/0/4 | 0/0/0/0 | 0.48124402 |
| synthetic 341 | threshold | 1 | 0.5 | 7 | 5 | 0 | 0.25292001 |
| synthetic 342 | arbitrary | 3 | 1 | 5 | 2/3/0 | 0/1/0 | 0.68087443 |
| synthetic 344 | threshold | 1 | 0.5 | 11 | 5 | 0 | 0.29182068 |
| synthetic 347 | threshold | 2 | 2 | 3 | 0/3 | 0/0 | 0.14599291 |
| synthetic 348 | arbitrary | 4 | 1 | 8 | 5/1/0/0 | 1/1/0/0 | 0.00860675 |
| synthetic 350 | threshold | 5 | 2 | 2 | 2/0/0/0/0 | 0/0/0/2/0 | 0.13017206 |
| synthetic 353 | threshold | 1 | 1 | 8 | 5 | 0 | 0.42615899 |
| synthetic 354 | arbitrary | 4 | 0.5 | 3 | 0/0/3/0 | 0/0/0/0 | 0.59181070 |
| synthetic 359 | threshold | 5 | 0.5 | 8 | 0/3/3/0/2 | 5/0/1/1/1 | 0.69537521 |
| synthetic 362 | threshold | 2 | 2 | 11 | 3/5 | 0/0 | 0.21945714 |
| synthetic 363 | arbitrary | 5 | 1 | 3 | 0/0/0/3/0 | 1/0/0/1/0 | 0.17235924 |
| synthetic 365 | threshold | 2 | 1 | 10 | 4/3 | 0/0 | 0.30712931 |
| synthetic 368 | threshold | 3 | 2 | 4 | 2/0/0 | 0/0/0 | 0.29546424 |
| synthetic 369 | arbitrary | 4 | 10 | 10 | 0/0/3/0 | 0/0/0/0 | 0.21165145 |
| synthetic 371 | threshold | 4 | 0.5 | 9 | 0/3/3/3 | 0/4/0/5 | 0.16305507 |
| synthetic 372 | arbitrary | 5 | 2 | 3 | 0/0/2/1/0 | 1/0/0/1/0 | 0.07622758 |
| synthetic 377 | threshold | 3 | 2 | 9 | 0/2/3 | 0/0/0 | 0.58816469 |
| synthetic 378 | arbitrary | 5 | 0.5 | 5 | 0/0/0/4/0 | 0/0/0/0/0 | 0.08598411 |
| synthetic 380 | threshold | 5 | 1 | 9 | 0/3/0/0/4 | 0/0/0/0/0 | 0.36618377 |
| synthetic 383 | threshold | 5 | 1 | 7 | 0/0/0/2/5 | 1/4/0/0/2 | 0.36985861 |
| synthetic 384 | arbitrary | 2 | 2 | 10 | 3/0 | 1/0 | 0.15108753 |
| synthetic 387 | arbitrary | 1 | 0.5 | 4 | 2 | 0 | 0.15917577 |
| synthetic 389 | threshold | 3 | 2 | 3 | 3/0/0 | 0/0/0 | 0.06521434 |
| synthetic 390 | arbitrary | 4 | 0.5 | 11 | 0/2/0/3 | 0/0/0/1 | 0.27183944 |
| synthetic 392 | threshold | 3 | 10 | 12 | 4/4/4 | 4/3/5 | 0.31429879 |
| synthetic 393 | arbitrary | 4 | 2 | 9 | 0/0/5/0 | 0/0/1/0 | 0.17815707 |
| synthetic 396 | arbitrary | 5 | 2 | 9 | 1/3/0/2/0 | 1/0/1/0/0 | 0.58395762 |
| synthetic 399 | arbitrary | 3 | 2 | 7 | 0/1/4 | 0/1/0 | 0.04422567 |
| synthetic 402 | arbitrary | 2 | 0.5 | 4 | 2/1 | 0/1 | 0.05990790 |
| synthetic 405 | arbitrary | 2 | 1 | 12 | 5/0 | 2/0 | 0.01498800 |
| synthetic 408 | arbitrary | 4 | 2 | 11 | 1/0/1/3 | 1/0/1/1 | 0.14817505 |
| synthetic 410 | threshold | 4 | 5 | 6 | 0/2/2/2 | 0/4/2/0 | 0.32478143 |
| synthetic 411 | arbitrary | 5 | 0.5 | 6 | 0/0/2/4/0 | 0/0/3/1/1 | 0.17809898 |
| synthetic 413 | threshold | 3 | 0.5 | 10 | 5/2/2 | 0/0/0 | 0.82822452 |
| synthetic 414 | arbitrary | 2 | 1 | 11 | 0/2 | 0/0 | 0.15258672 |
| synthetic 416 | threshold | 5 | 5 | 3 | 1/0/2/0/0 | 1/0/0/0/2 | 0.17367241 |
| synthetic 419 | threshold | 3 | 10 | 11 | 2/0/2 | 0/0/0 | 0.12325292 |
| synthetic 420 | arbitrary | 5 | 2 | 12 | 3/2/0/4/1 | 1/2/0/1/1 | 0.53544508 |
| synthetic 422 | threshold | 1 | 2 | 4 | 2 | 0 | 0.21610853 |
| synthetic 423 | arbitrary | 2 | 0.5 | 11 | 2/4 | 2/1 | 0.16823350 |
| synthetic 429 | arbitrary | 5 | 0.5 | 10 | 0/0/5/2/0 | 0/0/1/0/0 | 0.69162528 |
| synthetic 431 | threshold | 5 | 2 | 10 | 2/0/0/2/2 | 0/1/0/0/0 | 0.83591310 |
| synthetic 434 | threshold | 3 | 2 | 8 | 4/0/3 | 0/0/0 | 0.43935400 |
| synthetic 447 | arbitrary | 2 | 1 | 9 | 3/0 | 1/0 | 0.09864740 |
| synthetic 450 | arbitrary | 5 | 1 | 11 | 2/2/2/2/0 | 2/2/0/2/0 | 0.35291353 |
| synthetic 455 | threshold | 3 | 10 | 3 | 2/0/0 | 0/0/0 | 0.24121052 |
| synthetic 458 | threshold | 4 | 2 | 6 | 0/4/2/0 | 1/0/0/0 | 0.49715300 |
| synthetic 459 | arbitrary | 3 | 2 | 6 | 1/4/1 | 1/0/1 | 0.31736266 |
| synthetic 461 | threshold | 3 | 0.5 | 11 | 1/5/5 | 5/5/1 | 0.01563548 |
| synthetic 462 | arbitrary | 5 | 0.5 | 11 | 1/0/4/3/0 | 1/0/0/0/0 | 0.96288682 |
| synthetic 465 | arbitrary | 3 | 2 | 9 | 1/4/0 | 1/0/0 | 0.07753727 |
| synthetic 470 | threshold | 3 | 1 | 6 | 0/3/0 | 0/0/0 | 0.23831364 |
| synthetic 471 | arbitrary | 4 | 0.5 | 10 | 0/5/3/0 | 0/0/1/0 | 0.78506728 |
| synthetic 477 | arbitrary | 1 | 1 | 6 | 4 | 2 | 0.00146466 |
| synthetic 479 | threshold | 2 | 2 | 8 | 0/2 | 0/0 | 0.40268808 |
| synthetic 486 | arbitrary | 4 | 0.5 | 5 | 2/2/0/0 | 0/2/0/0 | 0.16042416 |
| synthetic 488 | threshold | 5 | 2 | 2 | 0/0/0/2/0 | 0/0/0/0/0 | 0.43573319 |
| synthetic 489 | arbitrary | 2 | 0.5 | 5 | 0/5 | 0/1 | 0.07264973 |
| synthetic 491 | threshold | 5 | 5 | 6 | 0/3/0/0/0 | 0/0/0/0/0 | 0.13886301 |
| synthetic 492 | arbitrary | 4 | 5 | 5 | 3/0/1/0 | 1/0/1/0 | 0.05168042 |
| synthetic 498 | arbitrary | 3 | 5 | 12 | 1/0/2 | 1/0/0 | 0.38898940 |
| synthetic 500 | threshold | 3 | 0.5 | 7 | 2/5/0 | 2/0/0 | 0.38710081 |
| synthetic 501 | arbitrary | 5 | 1 | 10 | 0/1/1/4/2 | 0/1/1/0/0 | 0.98549144 |
| synthetic 506 | threshold | 5 | 1 | 3 | 0/0/2/0/0 | 0/0/0/0/0 | 0.28586849 |
| synthetic 509 | threshold | 2 | 1 | 7 | 3/4 | 2/5 | 0.48309464 |
| synthetic 513 | arbitrary | 4 | 0.5 | 8 | 0/0/5/3 | 0/0/0/0 | 0.04632751 |
| synthetic 518 | threshold | 4 | 10 | 2 | 0/2/0/0 | 2/0/0/0 | 0.36483818 |
| synthetic 521 | threshold | 2 | 2 | 7 | 5/2 | 0/0 | 0.20325733 |
| synthetic 525 | arbitrary | 4 | 5 | 7 | 1/0/0/4 | 1/0/0/1 | 0.26400345 |
| synthetic 534 | arbitrary | 3 | 10 | 9 | 5/1/3 | 0/1/0 | 0.79614623 |
| synthetic 540 | arbitrary | 5 | 5 | 8 | 3/0/0/0/0 | 0/0/0/0/0 | 0.45930246 |
| synthetic 543 | arbitrary | 1 | 2 | 5 | 4 | 0 | 0.36166777 |
| synthetic 546 | arbitrary | 2 | 0.5 | 8 | 3/5 | 1/1 | 0.33839054 |
| synthetic 548 | threshold | 2 | 5 | 9 | 2/0 | 0/0 | 0.03591978 |
| synthetic 551 | threshold | 2 | 1 | 7 | 4/3 | 1/0 | 0.64495203 |
| synthetic 552 | arbitrary | 3 | 1 | 8 | 3/2/0 | 1/0/0 | 0.33914123 |
| synthetic 560 | threshold | 4 | 2 | 11 | 1/5/0/5 | 5/0/5/1 | 0.20100874 |
| synthetic 563 | threshold | 3 | 5 | 11 | 0/2/0 | 0/0/0 | 0.04811775 |
| synthetic 566 | threshold | 2 | 5 | 3 | 2/0 | 0/0 | 0.02179874 |
| synthetic 567 | arbitrary | 5 | 2 | 5 | 2/0/1/2/0 | 3/1/1/0/0 | 0.05751107 |
| synthetic 569 | threshold | 1 | 5 | 2 | 2 | 0 | 0.07123688 |
| synthetic 572 | threshold | 3 | 2 | 7 | 0/3/0 | 0/0/0 | 0.29553444 |
| synthetic 575 | threshold | 1 | 1 | 9 | 2 | 0 | 0.32214654 |
| synthetic 579 | arbitrary | 1 | 2 | 5 | 5 | 0 | 0.13440538 |
| synthetic 581 | threshold | 1 | 1 | 9 | 2 | 0 | 0.19786584 |
| synthetic 584 | threshold | 3 | 0.5 | 4 | 3/0/1 | 1/0/3 | 0.13504031 |
| synthetic 587 | threshold | 3 | 2 | 7 | 0/2/2 | 0/0/0 | 0.50901488 |
| synthetic 588 | arbitrary | 5 | 1 | 12 | 1/0/0/2/0 | 1/0/0/0/0 | 0.55402013 |
| synthetic 590 | threshold | 5 | 2 | 5 | 0/2/0/3/0 | 0/0/0/0/0 | 0.42163428 |
| synthetic 602 | threshold | 3 | 0.5 | 7 | 5/2/0 | 0/2/0 | 0.39736644 |
| synthetic 606 | arbitrary | 3 | 2 | 12 | 0/1/2 | 0/1/0 | 0.01777008 |
| synthetic 608 | threshold | 2 | 0.5 | 8 | 3/5 | 0/0 | 0.39232900 |
| synthetic 609 | arbitrary | 4 | 0.5 | 10 | 0/2/5/0 | 0/0/0/0 | 0.36782824 |
| synthetic 612 | arbitrary | 5 | 0.5 | 3 | 0/3/0/0/0 | 0/0/1/0/0 | 0.16491821 |
| synthetic 615 | arbitrary | 3 | 0.5 | 7 | 2/1/4 | 2/1/0 | 0.29045039 |
| synthetic 617 | threshold | 2 | 5 | 3 | 0/3 | 0/0 | 0.33593579 |
| synthetic 618 | arbitrary | 4 | 1 | 9 | 0/4/2/2 | 0/0/0/0 | 0.85621263 |
| synthetic 620 | threshold | 5 | 5 | 10 | 0/0/2/0/0 | 0/0/0/0/0 | 0.12319179 |
| synthetic 621 | arbitrary | 4 | 0.5 | 10 | 5/1/2/0 | 0/1/2/0 | 0.37849886 |
| synthetic 626 | threshold | 5 | 2 | 4 | 0/0/0/0/2 | 0/0/0/0/0 | 0.40744958 |
| synthetic 627 | arbitrary | 3 | 0.5 | 6 | 0/3/3 | 0/1/0 | 0.17770777 |
| synthetic 632 | threshold | 4 | 10 | 11 | 4/2/5/0 | 5/0/1/5 | 0.56861767 |
| synthetic 633 | arbitrary | 2 | 1 | 10 | 2/5 | 0/2 | 0.22134622 |
| synthetic 636 | arbitrary | 2 | 1 | 6 | 1/3 | 1/1 | 0.04540025 |
| synthetic 638 | threshold | 3 | 1 | 9 | 3/3/2 | 0/0/0 | 0.74927576 |
| synthetic 639 | arbitrary | 4 | 0.5 | 11 | 0/1/5/3 | 0/1/3/1 | 0.51196163 |
| synthetic 641 | threshold | 2 | 10 | 5 | 3/2 | 0/5 | 0.22965750 |
| synthetic 642 | arbitrary | 2 | 5 | 5 | 2/3 | 0/1 | 0.54167392 |
| synthetic 644 | threshold | 4 | 2 | 10 | 0/5/0/2 | 0/0/0/0 | 0.44983170 |
| synthetic 647 | threshold | 4 | 0.5 | 9 | 0/4/0/2 | 0/0/0/2 | 0.32287046 |
| synthetic 648 | arbitrary | 3 | 1 | 12 | 1/2/3 | 1/2/0 | 0.39792711 |
| synthetic 650 | threshold | 3 | 1 | 11 | 3/2/4 | 0/0/0 | 0.59437023 |
| synthetic 653 | threshold | 5 | 2 | 2 | 0/0/0/2/0 | 0/0/0/0/0 | 0.26808608 |
| synthetic 654 | arbitrary | 5 | 1 | 8 | 0/4/3/0/0 | 0/2/0/0/0 | 0.51411125 |
| synthetic 656 | threshold | 3 | 5 | 12 | 5/3/4 | 5/2/5 | 0.32005871 |
| synthetic 659 | threshold | 4 | 1 | 9 | 0/4/0/4 | 0/0/0/0 | 0.54706528 |
| synthetic 660 | arbitrary | 1 | 1 | 4 | 4 | 1 | 0.17013030 |
| synthetic 662 | threshold | 5 | 2 | 5 | 0/3/0/0/0 | 0/0/0/0/0 | 0.26449505 |
| synthetic 665 | threshold | 2 | 1 | 9 | 2/5 | 0/0 | 0.18476133 |
| synthetic 666 | arbitrary | 3 | 1 | 7 | 2/1/4 | 2/1/0 | 0.26024518 |
| synthetic 668 | threshold | 4 | 5 | 7 | 0/0/0/2 | 0/0/0/0 | 0.23337878 |
| synthetic 669 | arbitrary | 5 | 2 | 7 | 0/0/2/2/3 | 0/0/0/2/1 | 0.65785323 |
| synthetic 681 | arbitrary | 2 | 2 | 2 | 0/2 | 0/0 | 0.15750007 |
| synthetic 683 | threshold | 5 | 1 | 11 | 4/2/0/2/3 | 0/2/0/2/0 | 0.42863956 |
| synthetic 689 | threshold | 5 | 5 | 12 | 3/0/2/0/0 | 0/0/0/0/0 | 0.36678330 |
| synthetic 693 | arbitrary | 2 | 0.5 | 11 | 3/3 | 1/0 | 0.37429727 |
| synthetic 695 | threshold | 2 | 1 | 11 | 5/5 | 0/1 | 0.48053345 |
| synthetic 696 | arbitrary | 1 | 0.5 | 10 | 4 | 1 | 0.33684549 |
| synthetic 701 | threshold | 2 | 2 | 10 | 0/2 | 0/0 | 0.19977278 |
| synthetic 702 | arbitrary | 2 | 1 | 6 | 0/2 | 0/0 | 0.02902253 |
| synthetic 707 | threshold | 3 | 0.5 | 7 | 0/3/4 | 0/1/0 | 0.68551229 |
| synthetic 713 | threshold | 1 | 2 | 7 | 2 | 0 | 0.22330420 |
| synthetic 716 | threshold | 5 | 1 | 3 | 2/0/0/0/0 | 0/0/0/0/0 | 0.34417969 |
| synthetic 717 | arbitrary | 4 | 5 | 9 | 1/2/5/1 | 1/0/0/1 | 0.72460083 |
| synthetic 719 | threshold | 5 | 10 | 11 | 5/0/2/4/0 | 4/0/2/5/0 | 0.34052484 |
| synthetic 720 | arbitrary | 4 | 5 | 9 | 4/1/0/3 | 2/1/0/1 | 0.30786935 |
| synthetic 728 | threshold | 3 | 1 | 9 | 4/5/0 | 0/0/0 | 0.55408125 |
| synthetic 734 | threshold | 5 | 5 | 3 | 2/0/0/0/0 | 0/0/0/0/0 | 0.18348848 |
| synthetic 735 | arbitrary | 3 | 0.5 | 10 | 1/3/5 | 1/1/0 | 0.61062169 |
| synthetic 737 | threshold | 3 | 5 | 7 | 0/4/3 | 5/0/2 | 0.28201555 |
| synthetic 738 | arbitrary | 4 | 0.5 | 7 | 3/0/0/1 | 1/0/0/1 | 0.21530277 |
| synthetic 740 | threshold | 4 | 0.5 | 11 | 3/2/3/2 | 0/0/0/0 | 1.26631668 |
| synthetic 741 | arbitrary | 5 | 2 | 12 | 0/1/1/3/4 | 0/1/1/0/0 | 0.50063442 |
| synthetic 746 | threshold | 4 | 1 | 6 | 4/0/0/0 | 0/0/0/0 | 0.18767153 |
| synthetic 749 | threshold | 3 | 0.5 | 12 | 3/4/3 | 1/0/0 | 0.75904175 |
| synthetic 750 | arbitrary | 1 | 10 | 4 | 3 | 0 | 0.72932466 |
| synthetic 753 | arbitrary | 4 | 0.5 | 6 | 0/0/4/0 | 0/0/0/0 | 0.41165442 |
| synthetic 756 | arbitrary | 1 | 2 | 7 | 5 | 0 | 0.04725038 |
| synthetic 758 | threshold | 5 | 10 | 2 | 0/0/2/0/0 | 0/0/0/0/0 | 0.10389897 |
| synthetic 759 | arbitrary | 4 | 2 | 12 | 1/1/1/4 | 1/1/1/0 | 0.19537527 |
| synthetic 761 | threshold | 5 | 5 | 7 | 0/2/2/0/2 | 0/0/0/0/0 | 0.59718586 |
| synthetic 767 | threshold | 4 | 1 | 6 | 2/2/0/0 | 0/0/0/0 | 0.81023704 |
| synthetic 770 | threshold | 4 | 2 | 4 | 2/0/0/2 | 0/0/0/0 | 0.31793042 |
| synthetic 776 | threshold | 4 | 0.5 | 2 | 0/0/2/0 | 2/0/0/0 | 0.46351838 |
| synthetic 779 | threshold | 4 | 2 | 10 | 0/0/0/3 | 0/0/0/0 | 0.17559953 |
| synthetic 780 | arbitrary | 5 | 0.5 | 4 | 3/0/1/0/0 | 0/1/1/0/0 | 0.21397443 |
| synthetic 783 | arbitrary | 4 | 1 | 10 | 3/4/3/0 | 0/0/3/0 | 0.40222589 |
| synthetic 786 | arbitrary | 5 | 0.5 | 6 | 1/3/1/1/0 | 1/0/1/1/0 | 0.53124632 |
| synthetic 791 | threshold | 3 | 0.5 | 9 | 4/0/5 | 0/1/0 | 0.47251390 |
| synthetic 792 | arbitrary | 1 | 2 | 9 | 2 | 0 | 0.22731722 |
| synthetic 797 | threshold | 5 | 2 | 7 | 0/2/3/0/0 | 0/0/0/0/0 | 0.23466892 |
| synthetic 800 | threshold | 2 | 0.5 | 9 | 3/5 | 3/0 | 0.18147074 |
| synthetic 804 | arbitrary | 2 | 10 | 9 | 0/2 | 0/0 | 0.00034458 |
| synthetic 806 | threshold | 3 | 0.5 | 5 | 0/4/0 | 0/0/0 | 0.39073549 |
| synthetic 807 | arbitrary | 1 | 1 | 10 | 5 | 0 | 0.38424064 |
| synthetic 809 | threshold | 1 | 1 | 8 | 3 | 0 | 0.18772611 |
| synthetic 810 | arbitrary | 3 | 0.5 | 5 | 0/2/3 | 0/0/1 | 0.52033060 |
| synthetic 812 | threshold | 2 | 5 | 6 | 5/1 | 2/4 | 0.10518743 |
| synthetic 818 | threshold | 4 | 0.5 | 10 | 0/4/3/3 | 1/2/1/3 | 0.36266706 |
| synthetic 821 | threshold | 5 | 1 | 10 | 0/4/0/3/0 | 0/0/0/0/0 | 0.65756550 |
| synthetic 824 | threshold | 3 | 0.5 | 12 | 5/2/5 | 0/0/0 | 0.41273412 |
| synthetic 827 | threshold | 3 | 0.5 | 3 | 3/0/0 | 0/0/3 | 0.40867739 |
| synthetic 837 | arbitrary | 5 | 0.5 | 4 | 0/2/2/0/0 | 1/0/2/0/0 | 0.28813260 |
| synthetic 840 | arbitrary | 2 | 1 | 8 | 5/0 | 1/0 | 0.17693404 |
| synthetic 842 | threshold | 4 | 1 | 12 | 5/3/3/0 | 0/0/0/0 | 1.02794714 |
| synthetic 845 | threshold | 3 | 5 | 7 | 4/0/2 | 0/0/0 | 0.55488775 |
| synthetic 846 | arbitrary | 4 | 1 | 7 | 2/1/2/2 | 0/1/2/2 | 0.05217521 |
| synthetic 848 | threshold | 5 | 2 | 5 | 2/0/0/2/0 | 0/0/0/0/0 | 0.82259713 |
| synthetic 857 | threshold | 1 | 2 | 3 | 3 | 0 | 0.05541835 |
| synthetic 866 | threshold | 5 | 2 | 4 | 0/0/2/2/0 | 0/0/0/0/0 | 0.44139817 |
| synthetic 872 | threshold | 3 | 0.5 | 7 | 1/4/2 | 1/2/4 | 0.43517140 |
| synthetic 873 | arbitrary | 2 | 1 | 5 | 3/0 | 0/0 | 0.51242736 |
| synthetic 876 | arbitrary | 1 | 10 | 2 | 2 | 0 | 0.31859065 |
| synthetic 878 | threshold | 4 | 1 | 9 | 5/0/2/2 | 1/1/5/2 | 0.45908933 |
| synthetic 879 | arbitrary | 3 | 0.5 | 5 | 2/3/0 | 0/0/0 | 0.68267907 |
| synthetic 881 | threshold | 2 | 2 | 8 | 2/0 | 0/0 | 0.12023603 |
| synthetic 891 | arbitrary | 4 | 0.5 | 3 | 2/0/0/0 | 0/0/0/0 | 0.29740012 |
| synthetic 894 | arbitrary | 5 | 5 | 9 | 3/2/2/0/2 | 0/2/0/0/3 | 0.74193448 |
| synthetic 897 | arbitrary | 3 | 2 | 12 | 0/2/1 | 0/0/1 | 0.39784852 |
| synthetic 900 | arbitrary | 2 | 0.5 | 12 | 3/2 | 1/2 | 0.31703999 |
| synthetic 903 | arbitrary | 5 | 5 | 4 | 0/0/2/1/0 | 0/0/0/1/1 | 0.14068702 |
| synthetic 908 | threshold | 2 | 0.5 | 12 | 4/4 | 0/0 | 0.45526997 |
| synthetic 909 | arbitrary | 4 | 0.5 | 8 | 0/1/0/2 | 0/1/0/0 | 0.13331118 |
| synthetic 911 | threshold | 2 | 10 | 2 | 0/2 | 0/0 | 0.28767741 |
| synthetic 915 | arbitrary | 3 | 2 | 3 | 0/2/1 | 1/1/1 | 0.03583067 |
| synthetic 917 | threshold | 2 | 1 | 7 | 5/0 | 0/0 | 0.24168079 |
| synthetic 918 | arbitrary | 5 | 2 | 6 | 1/0/3/1/0 | 1/0/1/1/0 | 0.06807031 |
| synthetic 923 | threshold | 5 | 0.5 | 12 | 0/3/2/4/2 | 0/1/0/0/0 | 1.18338376 |
| synthetic 927 | arbitrary | 4 | 2 | 10 | 0/0/3/1 | 0/0/0/1 | 0.02095230 |
| synthetic 929 | threshold | 2 | 0.5 | 10 | 5/2 | 0/0 | 0.51668068 |
| synthetic 930 | arbitrary | 2 | 1 | 8 | 5/0 | 2/0 | 0.00542496 |
| synthetic 932 | threshold | 4 | 2 | 10 | 4/5/0/1 | 2/5/1/2 | 0.42995461 |
| synthetic 938 | threshold | 5 | 0.5 | 3 | 0/0/2/1/0 | 1/1/0/1/0 | 0.30980390 |
| synthetic 941 | threshold | 4 | 2 | 12 | 3/0/0/2 | 0/0/0/0 | 0.25565713 |
| synthetic 944 | threshold | 5 | 0.5 | 9 | 0/0/0/5/4 | 0/2/0/1/0 | 0.46564911 |
| synthetic 947 | threshold | 1 | 5 | 2 | 2 | 0 | 0.08090567 |
| synthetic 948 | arbitrary | 1 | 0.5 | 8 | 5 | 0 | 0.10719482 |
| synthetic 950 | threshold | 5 | 1 | 9 | 5/0/0/4/0 | 0/0/0/0/0 | 0.31443432 |
| synthetic 951 | arbitrary | 1 | 2 | 7 | 3 | 0 | 0.32249338 |
| synthetic 956 | threshold | 3 | 2 | 3 | 0/2/0 | 0/0/0 | 0.15697588 |
| synthetic 960 | arbitrary | 4 | 2 | 10 | 0/4/0/0 | 0/1/0/0 | 0.24322367 |
| synthetic 965 | threshold | 4 | 2 | 11 | 0/5/3/3 | 1/4/5/1 | 0.74499866 |
| synthetic 968 | threshold | 4 | 5 | 12 | 0/0/0/2 | 0/0/0/0 | 0.21627643 |
| synthetic 969 | arbitrary | 5 | 0.5 | 10 | 0/2/1/4/3 | 0/2/1/2/1 | 0.50508509 |
| synthetic 974 | threshold | 2 | 0.5 | 9 | 4/4 | 1/4 | 0.32217789 |
| synthetic 977 | threshold | 3 | 1 | 9 | 3/5/0 | 0/0/0 | 0.50419158 |
| synthetic 980 | threshold | 4 | 1 | 9 | 0/3/4/0 | 0/0/0/0 | 0.51638212 |
| synthetic 983 | threshold | 3 | 0.5 | 11 | 5/0/2 | 0/1/0 | 0.80029244 |
| synthetic 987 | arbitrary | 4 | 1 | 3 | 1/0/2/0 | 1/1/0/1 | 0.01549853 |
| synthetic 989 | threshold | 5 | 1 | 12 | 3/2/0/2/0 | 0/0/0/0/0 | 0.69191974 |
| synthetic 990 | arbitrary | 1 | 1 | 7 | 4 | 1 | 0.37804752 |
| synthetic 992 | threshold | 5 | 0.5 | 7 | 0/4/0/0/3 | 0/1/2/4/0 | 0.39916746 |
| synthetic 993 | arbitrary | 5 | 0.5 | 10 | 0/0/1/1/5 | 0/0/1/1/0 | 0.12698664 |
| synthetic 995 | threshold | 5 | 10 | 11 | 2/0/0/0/0 | 0/0/0/0/0 | 0.05628629 |
| synthetic 998 | threshold | 5 | 0.5 | 11 | 2/0/0/2/5 | 2/0/1/0/0 | 0.79410593 |
| synthetic 1004 | threshold | 4 | 2 | 6 | 3/0/0/3 | 3/0/1/2 | 0.22393678 |
| synthetic 1010 | threshold | 2 | 0.5 | 7 | 2/5 | 5/2 | 0.29309463 |
| synthetic 1013 | threshold | 5 | 1 | 10 | 3/0/0/3/4 | 3/3/2/0/2 | 0.52850329 |
| synthetic 1017 | arbitrary | 1 | 5 | 10 | 4 | 2 | 0.07985363 |
| synthetic 1019 | threshold | 4 | 2 | 6 | 0/2/4/0 | 0/4/0/2 | 0.34962646 |
| synthetic 1025 | threshold | 3 | 0.5 | 11 | 3/4/4 | 3/0/0 | 0.56580538 |
| synthetic 1026 | arbitrary | 5 | 1 | 12 | 2/1/2/1/0 | 2/1/0/1/0 | 0.04348878 |
| synthetic 1034 | threshold | 3 | 1 | 6 | 5/1/0 | 2/4/0 | 0.15526902 |
| synthetic 1037 | threshold | 4 | 1 | 3 | 0/0/2/0 | 0/0/0/0 | 0.29085589 |
| synthetic 1043 | threshold | 3 | 10 | 4 | 0/0/2 | 0/0/0 | 0.02822299 |
| synthetic 1049 | threshold | 4 | 2 | 7 | 0/4/0/0 | 0/0/0/0 | 0.14952918 |
| synthetic 1055 | threshold | 3 | 10 | 5 | 3/0/0 | 0/0/0 | 0.10515234 |
| synthetic 1058 | threshold | 4 | 0.5 | 12 | 3/5/4/0 | 3/5/0/4 | 0.18224739 |
| synthetic 1061 | threshold | 4 | 10 | 11 | 5/2/4/0 | 2/4/5/0 | 0.16913916 |
| synthetic 1071 | arbitrary | 5 | 1 | 12 | 1/1/1/1/2 | 1/1/1/1/0 | 0.25593376 |
| synthetic 1073 | threshold | 3 | 0.5 | 12 | 0/5/3 | 0/0/0 | 0.55842416 |
| synthetic 1074 | arbitrary | 5 | 5 | 7 | 0/0/0/2/0 | 0/0/0/0/0 | 0.02755872 |
| synthetic 1077 | arbitrary | 3 | 2 | 7 | 2/0/0 | 0/0/0 | 0.06913817 |
| synthetic 1080 | arbitrary | 4 | 1 | 5 | 2/2/1/0 | 0/0/2/0 | 0.61634010 |
| synthetic 1086 | arbitrary | 2 | 0.5 | 6 | 4/2 | 0/0 | 0.70342323 |
| synthetic 1088 | threshold | 5 | 5 | 3 | 0/0/0/3/0 | 0/0/0/0/0 | 0.03027313 |
| synthetic 1095 | arbitrary | 4 | 1 | 9 | 1/2/2/0 | 1/0/0/0 | 0.40436114 |
| synthetic 1097 | threshold | 4 | 0.5 | 5 | 2/2/1/0 | 0/0/3/0 | 0.52786899 |
| synthetic 1098 | arbitrary | 4 | 2 | 10 | 1/4/4/0 | 1/1/0/0 | 0.75213987 |
| synthetic 1100 | threshold | 5 | 2 | 7 | 0/4/0/0/2 | 0/0/0/0/0 | 0.50838223 |
| synthetic 1101 | arbitrary | 4 | 0.5 | 7 | 4/2/0/1 | 2/2/0/1 | 0.25776425 |
| synthetic 1103 | threshold | 1 | 2 | 5 | 3 | 0 | 0.40357728 |
| synthetic 1106 | threshold | 4 | 1 | 7 | 3/3/0/0 | 0/0/0/0 | 0.68294754 |
| synthetic 1109 | threshold | 4 | 1 | 6 | 0/0/4/0 | 0/0/0/1 | 0.25559925 |
| synthetic 1116 | arbitrary | 3 | 2 | 8 | 3/0/0 | 0/0/0 | 0.04595059 |
| synthetic 1118 | threshold | 5 | 1 | 12 | 2/3/0/3/4 | 1/1/5/5/0 | 0.71281925 |
| synthetic 1124 | threshold | 2 | 2 | 5 | 3/0 | 0/0 | 0.27256358 |
| synthetic 1128 | arbitrary | 3 | 5 | 6 | 0/4/1 | 0/1/1 | 0.21117528 |
| synthetic 1130 | threshold | 4 | 5 | 3 | 0/0/2/0 | 0/0/0/0 | 0.22802922 |
| synthetic 1139 | threshold | 1 | 1 | 8 | 5 | 0 | 0.30608523 |
| synthetic 1142 | threshold | 4 | 0.5 | 7 | 3/0/0/3 | 0/1/0/1 | 0.60447609 |
| synthetic 1143 | arbitrary | 5 | 0.5 | 10 | 4/0/3/0/1 | 0/0/0/0/1 | 0.88447321 |
| synthetic 1146 | arbitrary | 4 | 2 | 10 | 0/1/5/0 | 0/1/0/0 | 0.06776425 |
| synthetic 1148 | threshold | 1 | 1 | 12 | 4 | 0 | 0.30400685 |
| synthetic 1160 | threshold | 5 | 1 | 5 | 0/2/0/0/2 | 0/0/0/0/0 | 0.53467540 |
| synthetic 1169 | threshold | 2 | 1 | 9 | 4/4 | 0/0 | 0.38628824 |
| synthetic 1170 | arbitrary | 2 | 10 | 6 | 4/0 | 0/0 | 0.16269360 |
| synthetic 1175 | threshold | 3 | 0.5 | 6 | 2/0/3 | 0/0/0 | 0.74808510 |
| synthetic 1176 | arbitrary | 3 | 0.5 | 7 | 1/3/1 | 1/0/1 | 0.42743906 |
| synthetic 1178 | threshold | 2 | 1 | 10 | 5/5 | 0/0 | 0.44844875 |
| synthetic 1181 | threshold | 3 | 0.5 | 5 | 2/3/0 | 2/1/0 | 0.29455467 |
| synthetic 1194 | arbitrary | 4 | 2 | 12 | 1/0/1/2 | 1/0/1/0 | 0.05402018 |
| synthetic 1196 | threshold | 4 | 2 | 5 | 0/0/0/3 | 0/0/0/0 | 0.12552164 |
| synthetic 1206 | arbitrary | 2 | 5 | 2 | 0/2 | 0/0 | 0.27807919 |
| synthetic 1208 | threshold | 5 | 0.5 | 11 | 0/2/3/0/5 | 0/2/1/0/0 | 0.77284235 |
| synthetic 1211 | threshold | 5 | 0.5 | 10 | 0/0/5/0/3 | 0/0/0/0/4 | 0.33130255 |
| synthetic 1214 | threshold | 5 | 2 | 7 | 0/0/2/0/3 | 0/0/0/0/0 | 0.23507432 |
| synthetic 1220 | threshold | 4 | 0.5 | 8 | 0/2/3/3 | 2/0/0/0 | 0.75246224 |
| synthetic 1221 | arbitrary | 5 | 5 | 5 | 0/2/0/0/0 | 0/0/0/0/0 | 0.08408834 |
| synthetic 1223 | threshold | 5 | 1 | 11 | 4/0/2/5/0 | 2/5/0/1/3 | 0.52860238 |
| synthetic 1226 | threshold | 5 | 1 | 10 | 0/4/4/2/0 | 0/0/0/0/0 | 0.75852562 |
| synthetic 1227 | arbitrary | 3 | 5 | 9 | 1/3/3 | 1/0/0 | 0.23469810 |
| synthetic 1229 | threshold | 5 | 2 | 5 | 1/1/0/0/3 | 4/1/0/0/0 | 0.18531181 |
| synthetic 1230 | arbitrary | 4 | 0.5 | 9 | 0/5/0/1 | 0/1/0/1 | 0.38206820 |
| synthetic 1235 | threshold | 2 | 5 | 5 | 5/0 | 3/2 | 0.35420897 |
| synthetic 1239 | arbitrary | 4 | 1 | 10 | 2/1/4/2 | 0/1/1/2 | 0.85838109 |
| synthetic 1242 | arbitrary | 3 | 2 | 11 | 3/0/1 | 1/0/1 | 0.15736196 |
| synthetic 1245 | arbitrary | 5 | 1 | 6 | 3/1/0/2/0 | 0/1/0/2/0 | 0.26775002 |
| synthetic 1251 | arbitrary | 5 | 1 | 4 | 2/1/0/0/1 | 0/1/0/0/1 | 0.22496369 |
| synthetic 1253 | threshold | 3 | 2 | 8 | 5/0/0 | 0/0/0 | 0.18649887 |
| synthetic 1254 | arbitrary | 4 | 10 | 3 | 0/0/2/1 | 0/0/0/1 | 0.11473271 |
| synthetic 1256 | threshold | 4 | 0.5 | 5 | 2/0/0/3 | 2/1/1/0 | 0.21039243 |
| synthetic 1259 | threshold | 3 | 5 | 9 | 0/0/3 | 0/0/0 | 0.04064788 |
| synthetic 1262 | threshold | 3 | 1 | 6 | 0/4/0 | 0/0/0 | 0.42426771 |
| synthetic 1266 | arbitrary | 3 | 0.5 | 6 | 2/0/4 | 3/0/2 | 0.16799238 |
| synthetic 1269 | arbitrary | 5 | 2 | 12 | 3/2/0/2/1 | 0/2/0/0/1 | 0.49670672 |
| synthetic 1272 | arbitrary | 2 | 1 | 6 | 1/3 | 1/0 | 0.20705029 |
| synthetic 1278 | arbitrary | 4 | 0.5 | 6 | 3/1/0/0 | 0/1/0/0 | 0.43804939 |
| synthetic 1280 | threshold | 4 | 10 | 11 | 5/0/5/1 | 0/5/5/1 | 0.07704730 |
| synthetic 1286 | threshold | 5 | 0.5 | 11 | 2/2/0/4/3 | 0/3/0/1/0 | 1.08705481 |
| synthetic 1293 | arbitrary | 3 | 1 | 8 | 4/3/1 | 0/1/1 | 0.44590795 |
| synthetic 1295 | threshold | 4 | 10 | 6 | 1/2/3/0 | 1/4/1/0 | 0.26758210 |
| synthetic 1301 | threshold | 4 | 0.5 | 5 | 5/0/0/0 | 0/1/1/0 | 0.43007872 |
| synthetic 1304 | threshold | 5 | 0.5 | 12 | 4/3/3/0/2 | 0/1/1/5/5 | 0.73294110 |
| synthetic 1310 | threshold | 4 | 10 | 7 | 0/2/0/0 | 0/0/0/0 | 0.06989309 |
| synthetic 1314 | arbitrary | 5 | 2 | 11 | 0/1/1/3/3 | 0/1/1/1/0 | 0.59946674 |
| synthetic 1316 | threshold | 5 | 10 | 10 | 0/0/3/0/0 | 0/0/0/0/0 | 0.02622426 |
| synthetic 1322 | threshold | 3 | 5 | 12 | 3/0/0 | 0/0/0 | 0.14641876 |
| synthetic 1323 | arbitrary | 4 | 0.5 | 10 | 0/1/5/2 | 0/1/2/0 | 0.45694710 |
| synthetic 1329 | arbitrary | 5 | 2 | 6 | 1/3/2/0/0 | 1/0/2/0/0 | 0.45241791 |
| synthetic 1331 | threshold | 5 | 2 | 12 | 1/5/3/0/3 | 2/2/3/0/5 | 0.43522998 |
| synthetic 1332 | arbitrary | 5 | 0.5 | 6 | 1/0/3/2/0 | 1/0/0/2/0 | 0.57279064 |
| synthetic 1335 | arbitrary | 1 | 5 | 8 | 5 | 2 | 0.04958868 |
| synthetic 1340 | threshold | 5 | 1 | 12 | 3/3/0/2/4 | 0/0/0/0/2 | 1.31620367 |
| synthetic 1341 | arbitrary | 3 | 2 | 9 | 4/1/4 | 1/1/1 | 0.44272016 |
| synthetic 1343 | threshold | 2 | 0.5 | 12 | 5/4 | 2/1 | 0.63351817 |
| synthetic 1344 | arbitrary | 5 | 10 | 11 | 0/0/2/0/0 | 0/0/0/0/0 | 0.02273361 |
| synthetic 1346 | threshold | 4 | 2 | 9 | 3/2/2/0 | 0/0/0/0 | 0.70292941 |
| synthetic 1347 | arbitrary | 5 | 0.5 | 9 | 0/4/1/1/0 | 0/1/1/1/1 | 0.13741388 |
| synthetic 1349 | threshold | 1 | 0.5 | 11 | 3 | 0 | 0.11782795 |
| synthetic 1356 | arbitrary | 3 | 5 | 9 | 1/2/5 | 1/2/0 | 0.28431985 |
| synthetic 1358 | threshold | 3 | 5 | 5 | 2/0/0 | 0/0/0 | 0.03050130 |
| synthetic 1359 | arbitrary | 3 | 2 | 5 | 5/0/0 | 0/1/0 | 0.22360879 |
| synthetic 1361 | threshold | 4 | 2 | 7 | 2/3/2/0 | 2/0/0/5 | 0.53098963 |
| synthetic 1364 | threshold | 3 | 2 | 9 | 0/0/5 | 0/0/0 | 0.06079173 |
| synthetic 1367 | threshold | 4 | 0.5 | 5 | 0/5/0/0 | 0/2/0/0 | 0.37015827 |
| synthetic 1371 | arbitrary | 1 | 5 | 6 | 4 | 1 | 0.05172494 |
| synthetic 1376 | threshold | 4 | 2 | 11 | 2/2/3/4 | 4/3/0/4 | 0.36269963 |
| synthetic 1379 | threshold | 3 | 2 | 10 | 0/0/5 | 0/0/0 | 0.16286392 |
| synthetic 1380 | arbitrary | 2 | 2 | 4 | 1/2 | 1/0 | 0.54246814 |
| synthetic 1382 | threshold | 2 | 0.5 | 2 | 0/2 | 0/0 | 0.43658105 |
| synthetic 1388 | threshold | 2 | 5 | 6 | 2/0 | 0/0 | 0.00202381 |
| synthetic 1391 | threshold | 2 | 5 | 4 | 3/0 | 0/0 | 0.03344433 |
| synthetic 1395 | arbitrary | 5 | 1 | 4 | 2/0/1/1/0 | 0/0/1/1/0 | 0.04353959 |
| synthetic 1398 | arbitrary | 4 | 1 | 11 | 3/2/2/1 | 0/0/0/1 | 1.18784345 |
| synthetic 1400 | threshold | 2 | 5 | 9 | 2/0 | 0/0 | 0.12485189 |
| synthetic 1403 | threshold | 5 | 0.5 | 5 | 2/3/0/0/0 | 2/0/0/0/1 | 0.40218537 |
| synthetic 1407 | arbitrary | 2 | 0.5 | 9 | 4/4 | 0/0 | 0.69738984 |
| synthetic 1409 | threshold | 2 | 5 | 5 | 0/2 | 0/0 | 0.07576512 |
| synthetic 1412 | threshold | 4 | 1 | 3 | 0/3/0/0 | 0/0/0/0 | 0.45326297 |
| synthetic 1415 | threshold | 1 | 0.5 | 9 | 3 | 0 | 0.37512575 |
| synthetic 1419 | arbitrary | 2 | 1 | 7 | 3/1 | 0/1 | 0.36143319 |
| synthetic 1421 | threshold | 3 | 0.5 | 7 | 2/0/4 | 2/0/0 | 0.38984415 |
| synthetic 1433 | threshold | 5 | 1 | 11 | 5/0/0/3/2 | 0/0/0/1/0 | 0.66061938 |
| synthetic 1436 | threshold | 4 | 2 | 5 | 0/0/0/4 | 0/0/0/0 | 0.20783338 |
| synthetic 1443 | arbitrary | 4 | 5 | 9 | 2/4/0/0 | 2/0/0/0 | 0.06817599 |
| synthetic 1449 | arbitrary | 3 | 0.5 | 3 | 0/0/3 | 0/0/1 | 0.18848981 |
| synthetic 1451 | threshold | 5 | 1 | 7 | 0/2/3/2/0 | 0/0/0/0/0 | 0.93178350 |
| synthetic 1454 | threshold | 4 | 2 | 8 | 0/0/2/2 | 0/0/0/0 | 0.30216466 |
| synthetic 1457 | threshold | 4 | 10 | 3 | 0/2/0/0 | 0/0/0/0 | 0.25236564 |
| synthetic 1461 | arbitrary | 3 | 2 | 11 | 1/2/1 | 1/0/1 | 0.52404332 |
| synthetic 1463 | threshold | 5 | 2 | 12 | 0/0/0/0/3 | 0/0/0/0/0 | 0.14365661 |
| synthetic 1467 | arbitrary | 5 | 1 | 12 | 2/0/2/0/2 | 2/0/2/0/0 | 0.21925033 |
| synthetic 1469 | threshold | 4 | 1 | 8 | 3/0/0/5 | 5/0/1/2 | 0.22052046 |
| synthetic 1479 | arbitrary | 1 | 0.5 | 9 | 3 | 0 | 0.08988465 |
| synthetic 1481 | threshold | 5 | 1 | 7 | 0/3/0/0/3 | 0/0/0/0/0 | 0.62262265 |
| synthetic 1494 | arbitrary | 1 | 2 | 3 | 2 | 0 | 0.14518388 |
| synthetic 1496 | threshold | 4 | 10 | 8 | 0/2/3/3 | 2/0/5/1 | 0.66819554 |
| synthetic 1497 | arbitrary | 4 | 0.5 | 7 | 1/1/3/0 | 1/1/0/0 | 0.12906654 |
| synthetic 1503 | arbitrary | 2 | 0.5 | 10 | 0/5 | 0/0 | 0.15587904 |
| synthetic 1506 | arbitrary | 3 | 2 | 7 | 0/2/0 | 0/0/0 | 0.32109600 |
| synthetic 1508 | threshold | 3 | 0.5 | 11 | 5/0/2 | 1/0/0 | 0.82462305 |
| synthetic 1511 | threshold | 4 | 1 | 11 | 5/0/0/0 | 0/0/0/0 | 0.11045865 |
| synthetic 1514 | threshold | 2 | 2 | 5 | 2/3 | 5/0 | 0.20019863 |
| synthetic 1520 | threshold | 3 | 1 | 12 | 2/5/4 | 2/0/5 | 0.42495422 |
| synthetic 1524 | arbitrary | 3 | 5 | 12 | 1/3/0 | 1/0/0 | 0.02182072 |
| synthetic 1526 | threshold | 5 | 0.5 | 6 | 2/3/0/0/0 | 2/1/0/0/0 | 0.31317030 |
| synthetic 1527 | arbitrary | 2 | 5 | 4 | 4/0 | 0/0 | 0.10248917 |
| synthetic 1530 | arbitrary | 5 | 2 | 12 | 1/2/0/1/0 | 1/0/0/1/0 | 0.39094302 |
| synthetic 1532 | threshold | 3 | 5 | 12 | 0/4/3 | 0/0/0 | 0.29221590 |
| synthetic 1535 | threshold | 5 | 2 | 7 | 3/2/0/2/0 | 0/0/0/0/0 | 0.46642183 |
| synthetic 1536 | arbitrary | 5 | 2 | 11 | 0/2/3/0/0 | 0/2/1/0/0 | 0.18517304 |
| synthetic 1538 | threshold | 2 | 2 | 3 | 3/0 | 0/0 | 0.04524069 |
| synthetic 1539 | arbitrary | 5 | 2 | 7 | 4/0/1/0/1 | 0/0/1/0/1 | 0.02896513 |
| synthetic 1544 | threshold | 1 | 0.5 | 12 | 5 | 0 | 0.22224939 |
| synthetic 1554 | arbitrary | 5 | 1 | 9 | 4/4/1/0/0 | 0/0/1/0/1 | 0.40155621 |
| synthetic 1556 | threshold | 4 | 0.5 | 10 | 4/2/3/1 | 0/0/5/5 | 0.62650453 |
| synthetic 1557 | arbitrary | 3 | 1 | 12 | 2/1/3 | 0/1/0 | 0.47022125 |
| synthetic 1559 | threshold | 5 | 2 | 11 | 0/0/2/0/2 | 0/0/0/0/0 | 0.51323605 |
| synthetic 1560 | arbitrary | 3 | 1 | 11 | 1/0/2 | 1/0/0 | 0.07100441 |
| synthetic 1563 | arbitrary | 2 | 0.5 | 11 | 2/2 | 2/0 | 0.07246446 |
| synthetic 1565 | threshold | 3 | 2 | 2 | 0/2/0 | 0/0/2 | 0.00807318 |
| synthetic 1568 | threshold | 2 | 2 | 2 | 2/0 | 0/0 | 0.24687023 |
| synthetic 1569 | arbitrary | 1 | 0.5 | 5 | 4 | 1 | 0.09026323 |
| synthetic 1572 | arbitrary | 5 | 1 | 6 | 2/4/0/0/0 | 0/0/0/0/0 | 0.32498071 |
| synthetic 1578 | arbitrary | 3 | 5 | 8 | 3/0/0 | 1/1/0 | 0.15124057 |
| synthetic 1580 | threshold | 5 | 2 | 6 | 2/1/0/0/3 | 0/4/0/0/2 | 0.46564563 |
| synthetic 1581 | arbitrary | 2 | 1 | 8 | 5/1 | 1/1 | 0.08221149 |
| synthetic 1584 | arbitrary | 3 | 0.5 | 4 | 0/2/1 | 0/0/1 | 0.37936701 |
| synthetic 1586 | threshold | 5 | 2 | 10 | 3/0/0/4/3 | 1/0/4/0/5 | 0.69711893 |
| synthetic 1587 | arbitrary | 2 | 5 | 11 | 3/3 | 1/0 | 0.42691775 |
| synthetic 1589 | threshold | 2 | 1 | 8 | 2/5 | 0/0 | 0.53904274 |
| synthetic 1590 | arbitrary | 4 | 1 | 11 | 0/5/5/1 | 0/2/0/1 | 0.33970295 |
| synthetic 1592 | threshold | 3 | 0.5 | 7 | 3/0/4 | 0/2/0 | 0.56734300 |
| synthetic 1593 | arbitrary | 2 | 2 | 12 | 0/5 | 0/1 | 0.05320569 |
| synthetic 1596 | arbitrary | 1 | 0.5 | 9 | 4 | 2 | 0.06844492 |
| synthetic 1598 | threshold | 5 | 1 | 8 | 5/3/0/0/0 | 0/0/0/0/0 | 0.72764667 |
| synthetic 1599 | arbitrary | 4 | 5 | 11 | 0/4/0/4 | 0/0/0/0 | 1.10343798 |
| synthetic 1605 | arbitrary | 2 | 1 | 6 | 3/1 | 0/1 | 0.30351608 |
| synthetic 1607 | threshold | 5 | 2 | 3 | 0/0/0/3/0 | 0/0/0/0/0 | 0.28554684 |
| synthetic 1608 | arbitrary | 4 | 2 | 6 | 5/0/0/1 | 0/0/1/1 | 0.14928908 |
| synthetic 1610 | threshold | 5 | 10 | 8 | 0/0/2/0/0 | 0/0/0/0/0 | 0.00190992 |
| synthetic 1611 | arbitrary | 4 | 5 | 6 | 0/2/4/0 | 0/2/1/0 | 0.12032424 |
| synthetic 1613 | threshold | 1 | 1 | 10 | 4 | 0 | 0.16840970 |
| synthetic 1620 | arbitrary | 1 | 2 | 6 | 4 | 1 | 0.09815328 |
| synthetic 1623 | arbitrary | 5 | 0.5 | 5 | 0/3/1/0/0 | 0/1/1/0/0 | 0.27821780 |
| synthetic 1625 | threshold | 1 | 2 | 7 | 4 | 0 | 0.15979449 |
| synthetic 1632 | arbitrary | 3 | 5 | 7 | 2/0/4 | 0/0/0 | 0.72278932 |
| synthetic 1637 | threshold | 3 | 0.5 | 7 | 0/5/2 | 2/2/3 | 0.29865201 |
| synthetic 1640 | threshold | 4 | 1 | 10 | 2/3/3/0 | 2/0/0/0 | 0.56699597 |
| synthetic 1641 | arbitrary | 1 | 2 | 7 | 2 | 0 | 0.23962611 |
| synthetic 1644 | arbitrary | 4 | 0.5 | 4 | 2/1/1/0 | 0/1/1/0 | 0.45696127 |
| synthetic 1646 | threshold | 5 | 2 | 10 | 0/0/3/0/2 | 0/0/0/0/0 | 0.34473914 |
| synthetic 1649 | threshold | 5 | 1 | 11 | 0/4/0/0/4 | 0/1/0/0/0 | 0.60888154 |
| synthetic 1650 | arbitrary | 4 | 0.5 | 11 | 1/0/2/1 | 1/0/0/1 | 0.08565075 |
| synthetic 1652 | threshold | 4 | 2 | 7 | 0/2/0/0 | 0/0/0/0 | 0.10118078 |
| synthetic 1656 | arbitrary | 4 | 1 | 12 | 0/4/1/3 | 0/1/1/0 | 0.39147769 |
| synthetic 1658 | threshold | 3 | 2 | 12 | 4/3/4 | 0/0/0 | 0.23833244 |
| synthetic 1662 | arbitrary | 4 | 1 | 6 | 1/2/2/0 | 1/0/2/0 | 0.32019886 |
| synthetic 1664 | threshold | 3 | 2 | 12 | 0/0/5 | 0/1/0 | 0.20876425 |
| synthetic 1667 | threshold | 1 | 0.5 | 6 | 2 | 0 | 0.32043052 |
| synthetic 1668 | arbitrary | 2 | 0.5 | 3 | 2/0 | 0/0 | 0.18929023 |
| synthetic 1679 | threshold | 2 | 1 | 2 | 2/0 | 1/1 | 0.00349521 |
| synthetic 1680 | arbitrary | 2 | 1 | 9 | 2/4 | 2/0 | 0.00152722 |
| synthetic 1689 | arbitrary | 4 | 1 | 12 | 3/1/0/1 | 1/1/0/1 | 0.18500064 |
| synthetic 1694 | threshold | 2 | 5 | 2 | 2/0 | 0/0 | 0.22055902 |
| synthetic 1697 | threshold | 3 | 2 | 4 | 0/0/2 | 0/0/0 | 0.10719790 |
| synthetic 1701 | arbitrary | 4 | 2 | 10 | 0/3/2/1 | 0/0/2/1 | 0.48748908 |
| synthetic 1706 | threshold | 4 | 10 | 6 | 4/2/0/0 | 0/4/0/2 | 0.38310596 |
| synthetic 1716 | arbitrary | 5 | 2 | 6 | 1/2/3/0/0 | 1/2/0/0/0 | 0.35963220 |
| synthetic 1721 | threshold | 3 | 10 | 9 | 0/2/0 | 0/0/0 | 0.14240472 |
| synthetic 1722 | arbitrary | 5 | 1 | 8 | 2/3/2/0/1 | 2/0/2/0/1 | 0.00057751 |
| synthetic 1725 | arbitrary | 3 | 0.5 | 2 | 0/0/2 | 1/0/1 | 0.32800728 |
| synthetic 1730 | threshold | 3 | 0.5 | 5 | 1/0/4 | 3/2/0 | 0.15275022 |
| synthetic 1734 | arbitrary | 2 | 0.5 | 11 | 3/4 | 1/0 | 0.83126598 |
| synthetic 1736 | threshold | 4 | 2 | 3 | 0/3/0/0 | 0/0/0/0 | 0.23503787 |
| synthetic 1740 | arbitrary | 5 | 0.5 | 9 | 2/2/1/4/0 | 3/0/1/0/2 | 0.49332679 |
| synthetic 1745 | threshold | 1 | 2 | 4 | 2 | 0 | 0.05677196 |
| synthetic 1746 | arbitrary | 3 | 5 | 3 | 0/0/2 | 0/0/0 | 0.14498474 |
| synthetic 1748 | threshold | 3 | 5 | 4 | 0/0/4 | 0/0/0 | 0.08983565 |
| synthetic 1751 | threshold | 5 | 2 | 12 | 0/2/3/0/0 | 0/0/0/0/0 | 0.45432032 |
| synthetic 1757 | threshold | 4 | 5 | 12 | 0/0/0/2 | 0/0/0/0 | 0.01741620 |
| synthetic 1763 | threshold | 4 | 0.5 | 8 | 4/4/0/0 | 0/0/0/0 | 0.46477747 |
| synthetic 1766 | threshold | 4 | 0.5 | 6 | 0/0/3/3 | 0/1/4/1 | 0.41257011 |
| synthetic 1769 | threshold | 3 | 1 | 11 | 5/3/2 | 2/1/0 | 0.95918700 |
| synthetic 1770 | arbitrary | 2 | 1 | 9 | 2/3 | 0/1 | 0.28861873 |
| synthetic 1772 | threshold | 1 | 2 | 10 | 5 | 0 | 0.18977651 |
| synthetic 1773 | arbitrary | 3 | 1 | 5 | 0/2/1 | 0/0/1 | 0.09330824 |
| synthetic 1776 | arbitrary | 4 | 0.5 | 8 | 0/3/2/2 | 0/0/0/2 | 0.82750631 |
| synthetic 1778 | threshold | 5 | 2 | 11 | 3/2/2/0/2 | 0/0/0/0/0 | 0.73742221 |
| synthetic 1779 | arbitrary | 5 | 0.5 | 4 | 1/1/0/0/2 | 1/3/0/0/0 | 0.03922343 |
| synthetic 1784 | threshold | 2 | 1 | 5 | 0/2 | 0/0 | 0.24838099 |
| synthetic 1787 | threshold | 3 | 1 | 9 | 2/2/4 | 0/0/0 | 0.73505488 |
| synthetic 1793 | threshold | 5 | 0.5 | 8 | 0/2/3/0/3 | 0/0/0/0/0 | 0.86670299 |
| synthetic 1796 | threshold | 4 | 0.5 | 5 | 0/0/2/3 | 0/0/0/0 | 0.66653650 |
| synthetic 1799 | threshold | 4 | 5 | 12 | 4/2/5/1 | 5/2/4/1 | 0.29192759 |
| synthetic 1800 | arbitrary | 4 | 5 | 12 | 0/0/0/3 | 0/0/0/0 | 0.24211051 |
| synthetic 1802 | threshold | 3 | 2 | 9 | 0/3/4 | 0/0/0 | 0.10427586 |
| synthetic 1803 | arbitrary | 3 | 10 | 11 | 0/0/3 | 0/1/0 | 0.05403472 |
| synthetic 1805 | threshold | 4 | 1 | 11 | 2/2/2/3 | 0/0/0/0 | 1.03741848 |
| synthetic 1809 | arbitrary | 1 | 1 | 3 | 3 | 0 | 0.44113232 |
| synthetic 1811 | threshold | 3 | 1 | 4 | 4/0/0 | 1/2/1 | 0.28202981 |
| synthetic 1814 | threshold | 1 | 1 | 8 | 5 | 0 | 0.08996307 |
| synthetic 1820 | threshold | 5 | 0.5 | 3 | 0/0/0/0/2 | 0/0/0/0/0 | 0.24693052 |
| synthetic 1824 | arbitrary | 1 | 2 | 2 | 2 | 0 | 0.19068034 |
| synthetic 1830 | arbitrary | 4 | 0.5 | 11 | 0/0/1/2 | 0/0/1/0 | 0.56978550 |
| synthetic 1832 | threshold | 1 | 2 | 7 | 3 | 0 | 0.22617854 |
| synthetic 1835 | threshold | 3 | 2 | 9 | 0/2/3 | 0/0/0 | 0.35548810 |
| synthetic 1836 | arbitrary | 2 | 0.5 | 11 | 3/3 | 1/0 | 0.72558683 |
| synthetic 1838 | threshold | 3 | 0.5 | 11 | 4/4/2 | 4/0/2 | 0.14816829 |
| synthetic 1839 | arbitrary | 4 | 5 | 10 | 0/2/2/4 | 0/2/2/0 | 0.12272076 |
| synthetic 1841 | threshold | 4 | 0.5 | 7 | 0/2/0/4 | 0/2/0/1 | 0.13678909 |
| synthetic 1842 | arbitrary | 2 | 2 | 7 | 4/1 | 1/1 | 0.05397482 |
| synthetic 1844 | threshold | 2 | 5 | 6 | 0/3 | 0/0 | 0.26100525 |
| synthetic 1845 | arbitrary | 4 | 2 | 9 | 3/0/1/0 | 0/0/1/0 | 0.33719646 |
| synthetic 1851 | arbitrary | 5 | 1 | 6 | 0/2/0/3/1 | 1/0/0/1/1 | 0.33989897 |
| synthetic 1856 | threshold | 1 | 0.5 | 9 | 2 | 0 | 0.46374601 |
| synthetic 1860 | arbitrary | 3 | 1 | 3 | 0/0/2 | 0/0/0 | 0.16352349 |
| synthetic 1862 | threshold | 3 | 0.5 | 5 | 0/4/0 | 0/1/2 | 0.26018718 |
| synthetic 1865 | threshold | 4 | 1 | 11 | 2/0/2/3 | 0/0/0/0 | 0.54707761 |
| synthetic 1868 | threshold | 4 | 1 | 12 | 3/5/1/3 | 3/4/5/0 | 0.08459236 |
| synthetic 1869 | arbitrary | 4 | 0.5 | 6 | 4/0/1/1 | 1/0/1/1 | 0.18187210 |
| synthetic 1871 | threshold | 2 | 1 | 3 | 2/0 | 0/0 | 0.33822349 |
| synthetic 1872 | arbitrary | 5 | 2 | 5 | 0/0/2/0/2 | 0/0/2/0/0 | 0.09027531 |
| synthetic 1881 | arbitrary | 1 | 0.5 | 12 | 3 | 0 | 0.03210289 |
| synthetic 1883 | threshold | 3 | 5 | 4 | 0/0/2 | 0/0/0 | 0.01115967 |
| synthetic 1884 | arbitrary | 3 | 1 | 11 | 5/1/5 | 1/1/0 | 0.16083126 |
| synthetic 1886 | threshold | 4 | 2 | 9 | 0/3/4/0 | 0/0/0/0 | 0.47766083 |
| synthetic 1887 | arbitrary | 3 | 0.5 | 6 | 2/2/2 | 0/2/0 | 0.94055580 |
| synthetic 1889 | threshold | 2 | 10 | 7 | 3/4 | 5/2 | 0.08962362 |
| synthetic 1890 | arbitrary | 2 | 5 | 4 | 2/2 | 2/0 | 0.10481674 |
| synthetic 1892 | threshold | 2 | 0.5 | 6 | 2/3 | 2/0 | 0.35802942 |
| synthetic 1901 | threshold | 5 | 5 | 10 | 0/0/3/0/2 | 0/0/0/0/0 | 0.44670201 |
| synthetic 1908 | arbitrary | 3 | 5 | 4 | 2/0/0 | 0/0/0 | 0.18426102 |
| synthetic 1911 | arbitrary | 4 | 0.5 | 11 | 0/0/2/3 | 0/0/2/1 | 0.52445110 |
| synthetic 1916 | threshold | 2 | 1 | 11 | 5/5 | 0/0 | 0.48575159 |
| synthetic 1925 | threshold | 1 | 5 | 9 | 2 | 0 | 0.08306424 |
| synthetic 1929 | arbitrary | 1 | 5 | 12 | 2 | 0 | 0.15347491 |
| synthetic 1931 | threshold | 3 | 10 | 12 | 5/3/4 | 3/4/5 | 0.01125266 |
| synthetic 1934 | threshold | 2 | 0.5 | 5 | 3/2 | 0/0 | 0.50362124 |
| synthetic 1941 | arbitrary | 4 | 1 | 9 | 3/0/2/4 | 0/0/0/0 | 0.80753147 |
| synthetic 1943 | threshold | 5 | 0.5 | 12 | 4/0/2/4/2 | 0/0/0/1/3 | 0.83786675 |
| synthetic 1946 | threshold | 3 | 0.5 | 2 | 0/0/2 | 1/0/1 | 0.30654364 |
| synthetic 1952 | threshold | 4 | 10 | 9 | 0/0/2/0 | 0/0/0/0 | 0.00132730 |
| synthetic 1953 | arbitrary | 4 | 1 | 6 | 0/2/0/4 | 1/2/0/0 | 0.23187851 |
| synthetic 1955 | threshold | 2 | 0.5 | 7 | 0/4 | 0/0 | 0.41695439 |
| synthetic 1956 | arbitrary | 5 | 0.5 | 4 | 1/2/0/0/0 | 1/0/0/0/0 | 0.23964042 |
| synthetic 1958 | threshold | 3 | 0.5 | 9 | 0/3/5 | 0/1/0 | 0.40411679 |
| synthetic 1959 | arbitrary | 2 | 0.5 | 7 | 3/1 | 1/1 | 0.14252263 |
| synthetic 1961 | threshold | 5 | 5 | 9 | 0/0/4/0/5 | 0/2/0/5/2 | 0.49884459 |
| synthetic 1962 | arbitrary | 2 | 1 | 9 | 3/4 | 0/0 | 0.66215630 |
| synthetic 1967 | threshold | 4 | 2 | 12 | 0/0/5/0 | 0/0/0/0 | 0.08004536 |
| synthetic 1974 | arbitrary | 4 | 2 | 12 | 0/4/0/5 | 0/0/0/1 | 0.33239062 |
| synthetic 1976 | threshold | 3 | 0.5 | 12 | 3/5/4 | 5/3/4 | 0.18989840 |
| synthetic 1979 | threshold | 3 | 0.5 | 6 | 3/3/0 | 0/0/0 | 0.62379426 |
| synthetic 1988 | threshold | 3 | 5 | 10 | 0/0/2 | 0/0/0 | 0.03115592 |
| synthetic 1989 | arbitrary | 3 | 1 | 7 | 2/0/2 | 0/0/2 | 0.26025013 |
| synthetic 1992 | arbitrary | 5 | 5 | 8 | 2/0/0/0/0 | 0/0/0/0/0 | 0.15991605 |
| synthetic 1994 | threshold | 4 | 0.5 | 11 | 4/2/5/0 | 5/4/2/0 | 0.40934948 |
| synthetic 2000 | threshold | 1 | 1 | 8 | 5 | 2 | 0.12995523 |
