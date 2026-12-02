# Greedy versus the DP (v3)

Greedy (marginal allocation, Fox 1966) adds one hour at a time to the course whose next hour raises expected utility most and stops when no single hour helps; the DP (Bellman 1957) is exact. This file counts how often greedy finds the DP's optimum and how much EU it loses when it does not. Loss = DP EU minus greedy EU; a loss within 1e-09 is a tie and counts as 0. Greedy is a comparison only: it never chooses a plan (invariant 5k).

Simulated students and synthetic instances only. The three sources are reported separately and are never pooled into one rate. Regenerate with `python -m bsp_eval.greedy_report --out eval/results/greedy_vs_dp.md`; `eval/tests/test_greedy_report.py` regenerates it and compares. Nothing here changes a persona, scenario, constant or table.

## Summary

Every number below is computed from the per-instance rows further down.

| Group | Instances | Greedy optimal | Optimality rate | Average loss, all instances | Average loss, where greedy loses | Worst loss |
| --- | --- | --- | --- | --- | --- | --- |
| A: Simulated runs (night and on-demand), 4 weeks x 3 seeds | 145 | 143 | 98.6% | 0.00008661 | 0.00627941 | 0.01091258 |
| B: Named scenarios | 46 | 46 | 100.0% | 0.00000000 | 0.00000000 | 0.00000000 |
| C: Synthetic random instances (stress test of the solver, not model behaviour) | 2000 | 1519 | 75.9% | 0.07530249 | 0.31310805 | 1.15626574 |

- **Model-based sources (A and B).** Greedy found the DP's optimum on 143 of 145 simulated runs (A) and on 46 of 46 named scenarios (B). Where it lost, the largest loss was 0.01091258 EU (advanced seed 0 day 7 on-demand); that is -1.00% of the DP plan's EU. These are the rates as found; nothing was tuned to move them.
- **Synthetic stress test (C).** The failure rate here depends on how the random instances were built (a third of them have threshold rows, a third arbitrary rows), so it is not a rate for students. What it shows is where greedy is exact and where it is not: see the table by kind of p row.

## Why greedy can fail here

Greedy is exact when each course's return per hour diminishes (Fox 1966). The reward here is P(final >= t), the chance of crossing a threshold, and that need not diminish: the first hours can move the chance very little while a later hour moves it a lot. A greedy step looks one hour ahead, sees an EU change of (small gain in P) minus (stress cost of one more hour), and stops when that is not positive, before it reaches the hour where P jumps. The DP looks at every allocation, so it takes the hours together. The worked example and the failures below show it.

In the worst model-based case (advanced seed 0 day 7 on-demand), ECON 101's successive hours raise P(final>=t) by +0.0229, +0.0095, +0.0066, +0.0016, +0.0000: the gains diminish here, so the shortfall comes from how the hours are split between courses.

## The design's own example, reproduced

p(0..3 h) = 0.30, 0.31, 0.33, 0.60 (0.60 at 4 and 5 h), one course, lambda 1 and E[stress next] = 0.04 per hour, H = 5 h. The first hour changes EU by 0.01 - 0.04 = -0.03, so greedy stops at 0 h.

- Greedy: 0 h, EU 0.30
- DP: 3 h, EU 0.48
- Loss: 0.18 EU

## Worst case in the model-based sources (A and B)

advanced seed 0 day 7 on-demand: lambda 5, H = 6 h. Loss 0.01091258 EU.

```
course    hours  P(final>=t)  E[stress next]       EU
MATH 101      0       0.6445          0.5295  -2.0032
MATH 101      1       0.6646          0.5322  -1.9964
MATH 101      2       0.6755          0.5349  -1.9988  <- chosen
MATH 101      3       0.6755          0.5375  -2.0121
MATH 101      4       0.6755          0.5384  -2.0166
MATH 101      5       0.6755          0.5384  -2.0166
ECON 101      0       0.8857          0.5295  -1.7620
ECON 101      1       0.9086          0.5322  -1.7524
ECON 101      2       0.9181          0.5349  -1.7562
ECON 101      3       0.9248          0.5375  -1.7628
ECON 101      4       0.9264          0.5384  -1.7656  <- chosen
ECON 101      5       0.9264          0.5384  -1.7656
plan: 6 h in total, E[stress next] 0.5384, EU -1.0902
```

- DP plan: MATH 101 2 h, ECON 101 4 h (6 h), EU -1.0902
- Greedy plan: MATH 101 1 h, ECON 101 1 h (2 h), EU -1.1011

Greedy stopped at 2 h because the best next hour, MATH 101 from 1 to 2 h, changes EU by -0.0024 (P(final>=t) +0.0109 against a stress cost of 0.0133), so no single hour looked worth taking. The DP went past it to MATH 101 2 h, ECON 101 4 h (6 h): MATH 101 from 1 h to 2 h (P(final>=t) 0.6646 to 0.6755); ECON 101 from 1 h to 4 h (P(final>=t) 0.9086 to 0.9264). Its EU is -1.0902 (P sum 1.6019 less stress cost 2.6920) against greedy's -1.1011 (P sum 1.5732 less stress cost 2.6743), a gain of 0.0109 that no single one-hour step shows.

## Source C by kind of p row

Synthetic. Every course of an instance has p rows of one kind. Concave rows have gains per hour that shrink, so Fox's result says greedy is exact; threshold-shaped rows are nearly flat and then jump; arbitrary rows are random and non-monotone.

| Group | Instances | Greedy optimal | Optimality rate | Average loss, all instances | Average loss, where greedy loses | Worst loss |
| --- | --- | --- | --- | --- | --- | --- |
| concave (diminishing returns) | 667 | 667 | 100.0% | 0.00000000 | 0.00000000 | 0.00000000 |
| threshold-shaped (a late jump) | 667 | 395 | 59.2% | 0.13377879 | 0.32805314 | 1.15626574 |
| arbitrary non-monotone | 666 | 457 | 68.6% | 0.09215393 | 0.29365798 | 1.10343798 |

## Source A by simulated week

| Group | Instances | Greedy optimal | Optimality rate | Average loss, all instances | Average loss, where greedy loses | Worst loss |
| --- | --- | --- | --- | --- | --- | --- |
| struggling seed 0 | 13 | 13 | 100.0% | 0.00000000 | 0.00000000 | 0.00000000 |
| struggling seed 1 | 14 | 14 | 100.0% | 0.00000000 | 0.00000000 | 0.00000000 |
| struggling seed 2 | 12 | 12 | 100.0% | 0.00000000 | 0.00000000 | 0.00000000 |
| typical seed 0 | 13 | 13 | 100.0% | 0.00000000 | 0.00000000 | 0.00000000 |
| typical seed 1 | 13 | 13 | 100.0% | 0.00000000 | 0.00000000 | 0.00000000 |
| typical seed 2 | 12 | 12 | 100.0% | 0.00000000 | 0.00000000 | 0.00000000 |
| advanced seed 0 | 11 | 10 | 90.9% | 0.00099205 | 0.01091258 | 0.01091258 |
| advanced seed 1 | 12 | 12 | 100.0% | 0.00000000 | 0.00000000 | 0.00000000 |
| advanced seed 2 | 10 | 10 | 100.0% | 0.00000000 | 0.00000000 | 0.00000000 |
| rest-week seed 0 | 11 | 11 | 100.0% | 0.00000000 | 0.00000000 | 0.00000000 |
| rest-week seed 1 | 12 | 11 | 91.7% | 0.00013719 | 0.00164623 | 0.00164623 |
| rest-week seed 2 | 12 | 12 | 100.0% | 0.00000000 | 0.00000000 | 0.00000000 |

## Source A rows: every simulated run

| Run | Courses | lambda | H | DP hours | Greedy hours | Greedy optimal | Loss |
| --- | --- | --- | --- | --- | --- | --- | --- |
| struggling seed 0 day 1 night | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 2/2/2 | 2/2/2 | yes | 0.00000000 |
| struggling seed 0 day 1 on-demand | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 2/2/2 | 2/2/2 | yes | 0.00000000 |
| struggling seed 0 day 2 night | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 0/0/0 | 0/0/0 | yes | 0.00000000 |
| struggling seed 0 day 2 on-demand | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 0/0/0 | 0/0/0 | yes | 0.00000000 |
| struggling seed 0 day 3 night | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 0/0/0 | 0/0/0 | yes | 0.00000000 |
| struggling seed 0 day 3 on-demand | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 0/0/0 | 0/0/0 | yes | 0.00000000 |
| struggling seed 0 day 4 night | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 0/0/0 | 0/0/0 | yes | 0.00000000 |
| struggling seed 0 day 4 on-demand | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 0/0/0 | 0/0/0 | yes | 0.00000000 |
| struggling seed 0 day 5 night | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 2/2/2 | 2/2/2 | yes | 0.00000000 |
| struggling seed 0 day 5 on-demand | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 2/2/2 | 2/2/2 | yes | 0.00000000 |
| struggling seed 0 day 6 night | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 2/2/2 | 2/2/2 | yes | 0.00000000 |
| struggling seed 0 day 7 night | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 2/2/2 | 2/2/2 | yes | 0.00000000 |
| struggling seed 0 day 7 on-demand | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 2/2/2 | 2/2/2 | yes | 0.00000000 |
| struggling seed 1 day 1 night | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 2/2/2 | 2/2/2 | yes | 0.00000000 |
| struggling seed 1 day 1 on-demand | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 2/2/2 | 2/2/2 | yes | 0.00000000 |
| struggling seed 1 day 2 night | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 0/0/1 | 0/0/1 | yes | 0.00000000 |
| struggling seed 1 day 2 on-demand | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 0/0/1 | 0/0/1 | yes | 0.00000000 |
| struggling seed 1 day 3 night | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 0/0/1 | 0/0/1 | yes | 0.00000000 |
| struggling seed 1 day 3 on-demand | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 0/0/1 | 0/0/1 | yes | 0.00000000 |
| struggling seed 1 day 4 night | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 0/0/0 | 0/0/0 | yes | 0.00000000 |
| struggling seed 1 day 4 on-demand | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 0/0/0 | 0/0/0 | yes | 0.00000000 |
| struggling seed 1 day 5 night | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 2/2/2 | 2/2/2 | yes | 0.00000000 |
| struggling seed 1 day 5 on-demand | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 2/2/2 | 2/2/2 | yes | 0.00000000 |
| struggling seed 1 day 6 night | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 2/2/2 | 2/2/2 | yes | 0.00000000 |
| struggling seed 1 day 6 on-demand | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 2/2/2 | 2/2/2 | yes | 0.00000000 |
| struggling seed 1 day 7 night | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 2/3/1 | 2/3/1 | yes | 0.00000000 |
| struggling seed 1 day 7 on-demand | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 2/3/1 | 2/3/1 | yes | 0.00000000 |
| struggling seed 2 day 1 night | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 2/2/2 | 2/2/2 | yes | 0.00000000 |
| struggling seed 2 day 1 on-demand | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 2/2/2 | 2/2/2 | yes | 0.00000000 |
| struggling seed 2 day 2 night | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 0/0/1 | 0/0/1 | yes | 0.00000000 |
| struggling seed 2 day 3 night | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 0/0/1 | 0/0/1 | yes | 0.00000000 |
| struggling seed 2 day 3 on-demand | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 0/0/1 | 0/0/1 | yes | 0.00000000 |
| struggling seed 2 day 4 night | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 0/0/1 | 0/0/1 | yes | 0.00000000 |
| struggling seed 2 day 4 on-demand | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 0/0/1 | 0/0/1 | yes | 0.00000000 |
| struggling seed 2 day 5 night | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 2/2/2 | 2/2/2 | yes | 0.00000000 |
| struggling seed 2 day 6 night | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 1/2/3 | 1/2/3 | yes | 0.00000000 |
| struggling seed 2 day 6 on-demand | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 1/2/3 | 1/2/3 | yes | 0.00000000 |
| struggling seed 2 day 7 night | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 2/3/1 | 2/3/1 | yes | 0.00000000 |
| struggling seed 2 day 7 on-demand | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 2/3/1 | 2/3/1 | yes | 0.00000000 |
| typical seed 0 day 1 night | MATH 200, COSC 111, MATH 221 | 5 | 5 | 2/2/1 | 2/2/1 | yes | 0.00000000 |
| typical seed 0 day 1 on-demand | MATH 200, COSC 111, MATH 221 | 5 | 5 | 2/2/1 | 2/2/1 | yes | 0.00000000 |
| typical seed 0 day 2 night | MATH 200, COSC 111, MATH 221 | 5 | 5 | 0/0/0 | 0/0/0 | yes | 0.00000000 |
| typical seed 0 day 2 on-demand | MATH 200, COSC 111, MATH 221 | 5 | 5 | 0/0/0 | 0/0/0 | yes | 0.00000000 |
| typical seed 0 day 3 night | MATH 200, COSC 111, MATH 221 | 5 | 5 | 0/0/0 | 0/0/0 | yes | 0.00000000 |
| typical seed 0 day 3 on-demand | MATH 200, COSC 111, MATH 221 | 5 | 5 | 0/0/0 | 0/0/0 | yes | 0.00000000 |
| typical seed 0 day 4 night | MATH 200, COSC 111, MATH 221 | 5 | 5 | 0/0/0 | 0/0/0 | yes | 0.00000000 |
| typical seed 0 day 4 on-demand | MATH 200, COSC 111, MATH 221 | 5 | 5 | 0/0/0 | 0/0/0 | yes | 0.00000000 |
| typical seed 0 day 5 night | MATH 200, COSC 111, MATH 221 | 5 | 5 | 2/2/1 | 2/2/1 | yes | 0.00000000 |
| typical seed 0 day 5 on-demand | MATH 200, COSC 111, MATH 221 | 5 | 5 | 2/2/1 | 2/2/1 | yes | 0.00000000 |
| typical seed 0 day 6 night | MATH 200, COSC 111, MATH 221 | 5 | 5 | 1/2/2 | 1/2/2 | yes | 0.00000000 |
| typical seed 0 day 7 night | MATH 200, COSC 111, MATH 221 | 5 | 5 | 1/2/2 | 1/2/2 | yes | 0.00000000 |
| typical seed 0 day 7 on-demand | MATH 200, COSC 111, MATH 221 | 5 | 5 | 1/2/2 | 1/2/2 | yes | 0.00000000 |
| typical seed 1 day 1 night | MATH 200, COSC 111, MATH 221 | 5 | 5 | 2/2/1 | 2/2/1 | yes | 0.00000000 |
| typical seed 1 day 1 on-demand | MATH 200, COSC 111, MATH 221 | 5 | 5 | 1/2/2 | 1/2/2 | yes | 0.00000000 |
| typical seed 1 day 2 night | MATH 200, COSC 111, MATH 221 | 5 | 5 | 0/0/0 | 0/0/0 | yes | 0.00000000 |
| typical seed 1 day 2 on-demand | MATH 200, COSC 111, MATH 221 | 5 | 5 | 0/0/0 | 0/0/0 | yes | 0.00000000 |
| typical seed 1 day 3 night | MATH 200, COSC 111, MATH 221 | 5 | 5 | 0/0/0 | 0/0/0 | yes | 0.00000000 |
| typical seed 1 day 3 on-demand | MATH 200, COSC 111, MATH 221 | 5 | 5 | 1/2/2 | 1/2/2 | yes | 0.00000000 |
| typical seed 1 day 4 night | MATH 200, COSC 111, MATH 221 | 5 | 5 | 0/0/0 | 0/0/0 | yes | 0.00000000 |
| typical seed 1 day 4 on-demand | MATH 200, COSC 111, MATH 221 | 5 | 5 | 1/2/2 | 1/2/2 | yes | 0.00000000 |
| typical seed 1 day 5 night | MATH 200, COSC 111, MATH 221 | 5 | 5 | 1/2/2 | 1/2/2 | yes | 0.00000000 |
| typical seed 1 day 5 on-demand | MATH 200, COSC 111, MATH 221 | 5 | 5 | 1/2/2 | 1/2/2 | yes | 0.00000000 |
| typical seed 1 day 6 night | MATH 200, COSC 111, MATH 221 | 5 | 5 | 0/3/2 | 0/3/2 | yes | 0.00000000 |
| typical seed 1 day 7 night | MATH 200, COSC 111, MATH 221 | 5 | 5 | 1/3/1 | 1/3/1 | yes | 0.00000000 |
| typical seed 1 day 7 on-demand | MATH 200, COSC 111, MATH 221 | 5 | 5 | 1/3/1 | 1/3/1 | yes | 0.00000000 |
| typical seed 2 day 1 night | MATH 200, COSC 111, MATH 221 | 5 | 5 | 2/2/1 | 2/2/1 | yes | 0.00000000 |
| typical seed 2 day 1 on-demand | MATH 200, COSC 111, MATH 221 | 5 | 5 | 2/2/1 | 2/2/1 | yes | 0.00000000 |
| typical seed 2 day 2 night | MATH 200, COSC 111, MATH 221 | 5 | 5 | 0/0/0 | 0/0/0 | yes | 0.00000000 |
| typical seed 2 day 3 night | MATH 200, COSC 111, MATH 221 | 5 | 5 | 0/0/0 | 0/0/0 | yes | 0.00000000 |
| typical seed 2 day 3 on-demand | MATH 200, COSC 111, MATH 221 | 5 | 5 | 0/0/0 | 0/0/0 | yes | 0.00000000 |
| typical seed 2 day 4 night | MATH 200, COSC 111, MATH 221 | 5 | 5 | 0/0/0 | 0/0/0 | yes | 0.00000000 |
| typical seed 2 day 4 on-demand | MATH 200, COSC 111, MATH 221 | 5 | 5 | 1/2/2 | 1/2/2 | yes | 0.00000000 |
| typical seed 2 day 5 night | MATH 200, COSC 111, MATH 221 | 5 | 5 | 1/2/2 | 1/2/2 | yes | 0.00000000 |
| typical seed 2 day 6 night | MATH 200, COSC 111, MATH 221 | 5 | 5 | 1/2/2 | 1/2/2 | yes | 0.00000000 |
| typical seed 2 day 6 on-demand | MATH 200, COSC 111, MATH 221 | 5 | 5 | 1/2/2 | 1/2/2 | yes | 0.00000000 |
| typical seed 2 day 7 night | MATH 200, COSC 111, MATH 221 | 5 | 5 | 1/2/2 | 1/2/2 | yes | 0.00000000 |
| typical seed 2 day 7 on-demand | MATH 200, COSC 111, MATH 221 | 5 | 5 | 1/3/1 | 1/3/1 | yes | 0.00000000 |
| advanced seed 0 day 1 night | MATH 101, ECON 101 | 5 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| advanced seed 0 day 1 on-demand | MATH 101, ECON 101 | 5 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| advanced seed 0 day 2 night | MATH 101, ECON 101 | 5 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| advanced seed 0 day 3 night | MATH 101, ECON 101 | 5 | 6 | 1/2 | 1/2 | yes | 0.00000000 |
| advanced seed 0 day 3 on-demand | MATH 101, ECON 101 | 5 | 6 | 1/3 | 1/3 | yes | 0.00000000 |
| advanced seed 0 day 4 night | MATH 101, ECON 101 | 5 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| advanced seed 0 day 4 on-demand | MATH 101, ECON 101 | 5 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| advanced seed 0 day 5 night | MATH 101, ECON 101 | 5 | 6 | 1/2 | 1/2 | yes | 0.00000000 |
| advanced seed 0 day 6 night | MATH 101, ECON 101 | 5 | 6 | 2/4 | 2/4 | yes | 0.00000000 |
| advanced seed 0 day 7 night | MATH 101, ECON 101 | 5 | 6 | 2/4 | 2/4 | yes | 0.00000000 |
| advanced seed 0 day 7 on-demand | MATH 101, ECON 101 | 5 | 6 | 2/4 | 1/1 | no | 0.01091258 |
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
| advanced seed 2 day 6 night | MATH 101, ECON 101 | 5 | 6 | 3/3 | 3/3 | yes | 0.00000000 |
| advanced seed 2 day 7 night | MATH 101, ECON 101 | 5 | 6 | 3/3 | 3/3 | yes | 0.00000000 |
| advanced seed 2 day 7 on-demand | MATH 101, ECON 101 | 5 | 6 | 3/3 | 3/3 | yes | 0.00000000 |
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
| rest-week seed 1 day 2 on-demand | ECON 101, MATH 101 | 5 | 6 | 1/2 | 1/2 | yes | 0.00000000 |
| rest-week seed 1 day 3 night | ECON 101, MATH 101 | 5 | 6 | 3/3 | 1/2 | no | 0.00164623 |
| rest-week seed 1 day 4 night | ECON 101, MATH 101 | 5 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 1 day 4 on-demand | ECON 101, MATH 101 | 5 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 1 day 5 night | ECON 101, MATH 101 | 5 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 1 day 5 on-demand | ECON 101, MATH 101 | 5 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 1 day 6 night | ECON 101, MATH 101 | 5 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 1 day 7 night | ECON 101, MATH 101 | 5 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 1 day 7 on-demand | ECON 101, MATH 101 | 5 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 2 day 1 night | ECON 101, MATH 101 | 5 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 2 day 1 on-demand | ECON 101, MATH 101 | 5 | 6 | 1/2 | 1/2 | yes | 0.00000000 |
| rest-week seed 2 day 2 night | ECON 101, MATH 101 | 5 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 2 day 2 on-demand | ECON 101, MATH 101 | 5 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 2 day 3 night | ECON 101, MATH 101 | 5 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 2 day 4 night | ECON 101, MATH 101 | 5 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 2 day 4 on-demand | ECON 101, MATH 101 | 5 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 2 day 5 night | ECON 101, MATH 101 | 5 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 2 day 5 on-demand | ECON 101, MATH 101 | 5 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 2 day 6 night | ECON 101, MATH 101 | 5 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 2 day 7 night | ECON 101, MATH 101 | 5 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 2 day 7 on-demand | ECON 101, MATH 101 | 5 | 6 | 0/0 | 0/0 | yes | 0.00000000 |

## Source B rows: the named scenarios

| Scenario | Courses | lambda | H | DP hours | Greedy hours | Greedy optimal | Loss |
| --- | --- | --- | --- | --- | --- | --- | --- |
| persona-struggling | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 2/2/2 | 2/2/2 | yes | 0.00000000 |
| persona-typical | MATH 200, COSC 111, MATH 221 | 5 | 5 | 2/2/1 | 2/2/1 | yes | 0.00000000 |
| persona-advanced | MATH 101, ECON 101 | 5 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| lambda-struggling-grades | MATH 100, CHEM 121, ECON 101 | 1 | 6 | 2/2/2 | 2/2/2 | yes | 0.00000000 |
| lambda-struggling-balanced | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 2/2/2 | 2/2/2 | yes | 0.00000000 |
| lambda-struggling-wellbeing | MATH 100, CHEM 121, ECON 101 | 20 | 6 | 0/0/0 | 0/0/0 | yes | 0.00000000 |
| lambda-typical-grades | MATH 200, COSC 111, MATH 221 | 1 | 5 | 2/2/1 | 2/2/1 | yes | 0.00000000 |
| lambda-typical-balanced | MATH 200, COSC 111, MATH 221 | 5 | 5 | 2/2/1 | 2/2/1 | yes | 0.00000000 |
| lambda-typical-wellbeing | MATH 200, COSC 111, MATH 221 | 20 | 5 | 2/2/1 | 2/2/1 | yes | 0.00000000 |
| lambda-advanced-grades | MATH 101, ECON 101 | 1 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| lambda-advanced-balanced | MATH 101, ECON 101 | 5 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| lambda-advanced-wellbeing | MATH 101, ECON 101 | 20 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| difficulty-struggling-easy-all | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 2/2/2 | 2/2/2 | yes | 0.00000000 |
| difficulty-struggling-easy-graded | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 2/2/2 | 2/2/2 | yes | 0.00000000 |
| difficulty-struggling-easy-ungraded | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 2/2/2 | 2/2/2 | yes | 0.00000000 |
| difficulty-struggling-hard-all | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 1/3/2 | 1/3/2 | yes | 0.00000000 |
| difficulty-struggling-hard-graded | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 2/2/2 | 2/2/2 | yes | 0.00000000 |
| difficulty-struggling-hard-ungraded | MATH 100, CHEM 121, ECON 101 | 5 | 6 | 2/2/2 | 2/2/2 | yes | 0.00000000 |
| difficulty-typical-easy-all | MATH 200, COSC 111, MATH 221 | 5 | 5 | 2/1/2 | 2/1/2 | yes | 0.00000000 |
| difficulty-typical-easy-graded | MATH 200, COSC 111, MATH 221 | 5 | 5 | 1/2/2 | 1/2/2 | yes | 0.00000000 |
| difficulty-typical-easy-ungraded | MATH 200, COSC 111, MATH 221 | 5 | 5 | 2/2/1 | 2/2/1 | yes | 0.00000000 |
| difficulty-typical-hard-all | MATH 200, COSC 111, MATH 221 | 5 | 5 | 2/2/1 | 2/2/1 | yes | 0.00000000 |
| difficulty-typical-hard-graded | MATH 200, COSC 111, MATH 221 | 5 | 5 | 2/2/1 | 2/2/1 | yes | 0.00000000 |
| difficulty-typical-hard-ungraded | MATH 200, COSC 111, MATH 221 | 5 | 5 | 1/2/2 | 1/2/2 | yes | 0.00000000 |
| difficulty-advanced-easy-all | MATH 101, ECON 101 | 5 | 6 | 1/0 | 1/0 | yes | 0.00000000 |
| difficulty-advanced-easy-graded | MATH 101, ECON 101 | 5 | 6 | 1/0 | 1/0 | yes | 0.00000000 |
| difficulty-advanced-easy-ungraded | MATH 101, ECON 101 | 5 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| difficulty-advanced-hard-all | MATH 101, ECON 101 | 5 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| difficulty-advanced-hard-graded | MATH 101, ECON 101 | 5 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| difficulty-advanced-hard-ungraded | MATH 101, ECON 101 | 5 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| days-left-struggling-gt7 | MATH 100 | 5 | 6 | 5 | 5 | yes | 0.00000000 |
| days-left-struggling-d3_7 | MATH 100 | 5 | 6 | 3 | 3 | yes | 0.00000000 |
| days-left-struggling-le2 | MATH 100 | 5 | 6 | 5 | 5 | yes | 0.00000000 |
| days-left-typical-gt7 | MATH 200 | 5 | 5 | 3 | 3 | yes | 0.00000000 |
| days-left-typical-d3_7 | MATH 200 | 5 | 5 | 3 | 3 | yes | 0.00000000 |
| days-left-typical-le2 | MATH 200 | 5 | 5 | 5 | 5 | yes | 0.00000000 |
| days-left-advanced-gt7 | MATH 101 | 5 | 6 | 1 | 1 | yes | 0.00000000 |
| days-left-advanced-d3_7 | MATH 101 | 5 | 6 | 0 | 0 | yes | 0.00000000 |
| days-left-advanced-le2 | MATH 101 | 5 | 6 | 1 | 1 | yes | 0.00000000 |
| far-below-grades | MATH 100 | 1 | 6 | 5 | 5 | yes | 0.00000000 |
| far-below-balanced | MATH 100 | 5 | 6 | 0 | 0 | yes | 0.00000000 |
| far-below-wellbeing | MATH 100 | 20 | 6 | 0 | 0 | yes | 0.00000000 |
| unreachable-in-network-grades | MATH 100 | 1 | 6 | 0 | 0 | yes | 0.00000000 |
| unreachable-in-network-wellbeing | MATH 100 | 20 | 6 | 0 | 0 | yes | 0.00000000 |
| multi-course-mixed | MATH 101, MATH 200, CHEM 121 | 5 | 6 | 1/2/3 | 1/2/3 | yes | 0.00000000 |
| rest-day | ECON 101, MATH 101 | 5 | 6 | 0/0 | 0/0 | yes | 0.00000000 |

## Source C rows: the synthetic instances where greedy loses

481 of 2000 instances (seed 211); the other 1519 are optimal and are not listed. Hours are in course order.

| Instance | Kind | Courses | lambda | H | DP hours | Greedy hours | Loss |
| --- | --- | --- | --- | --- | --- | --- | --- |
| synthetic 3 | arbitrary | 2 | 2 | 9 | 1/5 | 2/0 | 0.18166424 |
| synthetic 5 | threshold | 4 | 2 | 9 | 4/0/0/5 | 0/0/0/0 | 0.49967669 |
| synthetic 8 | threshold | 2 | 10 | 3 | 2/0 | 0/0 | 0.01766362 |
| synthetic 14 | threshold | 3 | 5 | 3 | 3/0/0 | 0/0/0 | 0.05735552 |
| synthetic 15 | arbitrary | 5 | 1 | 7 | 0/0/3/1/3 | 1/0/1/1/0 | 0.43646831 |
| synthetic 17 | threshold | 5 | 10 | 6 | 0/2/0/0/0 | 0/0/0/0/0 | 0.19952639 |
| synthetic 20 | threshold | 2 | 2 | 12 | 3/0 | 0/0 | 0.20523676 |
| synthetic 24 | arbitrary | 5 | 10 | 8 | 1/0/0/2/4 | 1/0/0/0/0 | 0.45671876 |
| synthetic 27 | arbitrary | 5 | 2 | 3 | 0/0/0/1/2 | 0/0/0/1/0 | 0.12786143 |
| synthetic 29 | threshold | 1 | 2 | 7 | 4 | 0 | 0.07569895 |
| synthetic 32 | threshold | 4 | 2 | 8 | 2/2/2/0 | 0/0/0/0 | 0.80761108 |
| synthetic 33 | arbitrary | 2 | 5 | 12 | 4/4 | 0/1 | 0.22645950 |
| synthetic 39 | arbitrary | 3 | 20 | 10 | 4/5/1 | 0/0/1 | 0.53648029 |
| synthetic 41 | threshold | 4 | 1 | 10 | 3/3/4/0 | 4/5/0/1 | 0.32380825 |
| synthetic 42 | arbitrary | 5 | 5 | 12 | 2/4/5/0/1 | 0/1/0/0/1 | 0.39012372 |
| synthetic 47 | threshold | 4 | 5 | 8 | 0/2/0/0 | 0/0/0/0 | 0.12125334 |
| synthetic 53 | threshold | 5 | 20 | 6 | 0/0/4/2/0 | 0/1/1/2/2 | 0.44176482 |
| synthetic 54 | arbitrary | 5 | 1 | 4 | 0/1/0/0/3 | 0/2/0/0/1 | 0.05206148 |
| synthetic 56 | threshold | 1 | 1 | 5 | 3 | 1 | 0.30899170 |
| synthetic 57 | arbitrary | 2 | 5 | 7 | 2/5 | 0/1 | 0.56965037 |
| synthetic 65 | threshold | 3 | 5 | 7 | 0/0/3 | 0/0/0 | 0.19133156 |
| synthetic 66 | arbitrary | 4 | 2 | 3 | 1/0/2/0 | 1/1/0/1 | 0.10648206 |
| synthetic 68 | threshold | 4 | 1 | 12 | 5/3/4/0 | 3/4/4/1 | 0.20130535 |
| synthetic 71 | threshold | 4 | 1 | 12 | 5/0/0/4 | 1/0/1/0 | 0.59528801 |
| synthetic 74 | threshold | 4 | 10 | 5 | 0/5/0/0 | 0/3/0/2 | 0.42492823 |
| synthetic 77 | threshold | 3 | 1 | 7 | 3/0/2 | 0/0/0 | 0.56559479 |
| synthetic 78 | arbitrary | 3 | 1 | 7 | 3/0/3 | 0/0/1 | 0.06668760 |
| synthetic 80 | threshold | 1 | 2 | 6 | 3 | 0 | 0.37428213 |
| synthetic 84 | arbitrary | 4 | 10 | 4 | 0/4/0/0 | 0/0/0/0 | 0.34647794 |
| synthetic 86 | threshold | 3 | 10 | 12 | 0/0/2 | 0/0/0 | 0.09279244 |
| synthetic 87 | arbitrary | 3 | 5 | 12 | 3/0/0 | 0/1/0 | 0.23321576 |
| synthetic 92 | threshold | 4 | 10 | 5 | 0/0/5/0 | 1/0/2/2 | 0.40498699 |
| synthetic 105 | arbitrary | 1 | 1 | 7 | 5 | 1 | 0.13009119 |
| synthetic 110 | threshold | 5 | 20 | 10 | 2/2/2/4/0 | 0/2/3/0/5 | 0.33525970 |
| synthetic 125 | threshold | 4 | 1 | 10 | 2/3/0/0 | 0/0/0/1 | 0.66703736 |
| synthetic 128 | threshold | 3 | 1 | 7 | 0/4/0 | 0/0/1 | 0.42231770 |
| synthetic 131 | threshold | 5 | 2 | 3 | 0/0/0/0/2 | 0/0/0/0/0 | 0.37934878 |
| synthetic 137 | threshold | 3 | 2 | 3 | 2/0/0 | 0/0/0 | 0.28913256 |
| synthetic 140 | threshold | 4 | 2 | 5 | 2/3/0/0 | 0/1/3/1 | 0.38151808 |
| synthetic 141 | arbitrary | 3 | 1 | 12 | 4/3/5 | 1/1/3 | 0.35633069 |
| synthetic 144 | arbitrary | 3 | 2 | 7 | 3/0/3 | 1/0/3 | 0.35886457 |
| synthetic 149 | threshold | 2 | 20 | 8 | 5/3 | 3/5 | 0.06101178 |
| synthetic 150 | arbitrary | 1 | 10 | 3 | 3 | 0 | 0.30820873 |
| synthetic 152 | threshold | 4 | 1 | 6 | 2/3/0/0 | 0/0/0/0 | 0.62164386 |
| synthetic 159 | arbitrary | 5 | 2 | 9 | 0/2/4/0/3 | 1/0/0/0/3 | 0.42138180 |
| synthetic 162 | arbitrary | 4 | 1 | 12 | 0/0/2/3 | 0/0/2/1 | 0.03446936 |
| synthetic 167 | threshold | 3 | 2 | 8 | 3/5/0 | 5/1/2 | 0.34099500 |
| synthetic 168 | arbitrary | 4 | 1 | 5 | 2/0/2/1 | 2/2/0/1 | 0.35257681 |
| synthetic 173 | threshold | 4 | 5 | 7 | 0/0/2/0 | 0/0/0/0 | 0.29923511 |
| synthetic 183 | arbitrary | 5 | 5 | 5 | 1/3/0/0/1 | 1/0/0/0/1 | 0.08036470 |
| synthetic 185 | threshold | 3 | 5 | 10 | 0/0/2 | 0/0/0 | 0.04546391 |
| synthetic 186 | arbitrary | 5 | 1 | 11 | 4/0/5/0/1 | 0/0/1/0/1 | 0.35160723 |
| synthetic 188 | threshold | 3 | 2 | 8 | 2/3/3 | 4/1/0 | 0.64727170 |
| synthetic 191 | threshold | 3 | 1 | 7 | 4/2/0 | 0/0/0 | 0.49395604 |
| synthetic 192 | arbitrary | 2 | 10 | 7 | 4/2 | 0/2 | 0.78273085 |
| synthetic 198 | arbitrary | 5 | 5 | 3 | 0/0/0/2/1 | 0/0/0/0/1 | 0.47742765 |
| synthetic 200 | threshold | 3 | 20 | 7 | 0/2/5 | 4/2/1 | 0.29989445 |
| synthetic 201 | arbitrary | 1 | 2 | 12 | 4 | 1 | 0.27061887 |
| synthetic 203 | threshold | 4 | 5 | 4 | 3/0/0/0 | 0/0/0/0 | 0.22285506 |
| synthetic 207 | arbitrary | 4 | 2 | 10 | 0/2/3/0 | 0/2/0/0 | 0.27373505 |
| synthetic 209 | threshold | 3 | 2 | 9 | 0/2/3 | 0/0/0 | 0.53273642 |
| synthetic 212 | threshold | 1 | 1 | 2 | 2 | 0 | 0.40065041 |
| synthetic 213 | arbitrary | 1 | 1 | 11 | 3 | 1 | 0.33788987 |
| synthetic 225 | arbitrary | 3 | 10 | 3 | 0/2/0 | 0/0/0 | 0.40014117 |
| synthetic 230 | threshold | 5 | 2 | 10 | 0/2/2/2/2 | 0/0/0/0/0 | 0.58466399 |
| synthetic 240 | arbitrary | 1 | 2 | 7 | 3 | 1 | 0.36728310 |
| synthetic 243 | arbitrary | 4 | 20 | 7 | 5/2/0/0 | 1/0/0/0 | 0.21906520 |
| synthetic 245 | threshold | 4 | 10 | 7 | 0/4/3/0 | 3/4/0/0 | 0.17391356 |
| synthetic 249 | arbitrary | 4 | 2 | 8 | 4/2/1/1 | 2/0/1/1 | 0.36622743 |
| synthetic 251 | threshold | 2 | 1 | 3 | 1/2 | 3/0 | 0.28812588 |
| synthetic 254 | threshold | 2 | 1 | 12 | 3/5 | 0/0 | 0.25364730 |
| synthetic 260 | threshold | 3 | 1 | 8 | 0/0/4 | 0/0/0 | 0.16932452 |
| synthetic 263 | threshold | 3 | 2 | 3 | 0/0/2 | 0/0/0 | 0.34941671 |
| synthetic 264 | arbitrary | 1 | 2 | 6 | 4 | 0 | 0.01449366 |
| synthetic 267 | arbitrary | 4 | 1 | 6 | 2/3/1/0 | 2/1/1/0 | 0.04084940 |
| synthetic 269 | threshold | 5 | 1 | 10 | 4/0/0/2/3 | 0/0/0/0/0 | 0.78940563 |
| synthetic 272 | threshold | 5 | 1 | 6 | 0/2/0/4/0 | 0/0/0/0/0 | 0.50078168 |
| synthetic 285 | arbitrary | 1 | 2 | 9 | 4 | 0 | 0.58760337 |
| synthetic 288 | arbitrary | 5 | 10 | 11 | 0/0/3/5/0 | 0/0/0/0/0 | 0.70783259 |
| synthetic 290 | threshold | 3 | 10 | 3 | 2/1/0 | 1/2/0 | 0.36928383 |
| synthetic 296 | threshold | 3 | 2 | 5 | 0/3/2 | 0/0/0 | 0.20244920 |
| synthetic 306 | arbitrary | 5 | 10 | 8 | 0/0/1/0/2 | 1/0/1/0/0 | 0.08813119 |
| synthetic 315 | arbitrary | 3 | 1 | 8 | 3/1/1 | 1/1/1 | 0.30615152 |
| synthetic 318 | arbitrary | 4 | 5 | 3 | 0/1/2/0 | 0/1/0/0 | 0.23128534 |
| synthetic 323 | threshold | 3 | 20 | 12 | 3/5/4 | 5/5/2 | 0.00941677 |
| synthetic 326 | threshold | 4 | 2 | 4 | 0/2/0/0 | 0/0/0/0 | 0.22005622 |
| synthetic 332 | threshold | 4 | 5 | 8 | 0/2/0/0 | 0/0/0/0 | 0.16685252 |
| synthetic 341 | threshold | 1 | 1 | 7 | 5 | 0 | 0.12404547 |
| synthetic 342 | arbitrary | 3 | 5 | 5 | 2/1/0 | 0/1/0 | 0.25517940 |
| synthetic 344 | threshold | 1 | 1 | 11 | 5 | 0 | 0.19982751 |
| synthetic 350 | threshold | 5 | 20 | 2 | 2/0/0/0/0 | 0/0/0/2/0 | 0.13017206 |
| synthetic 353 | threshold | 1 | 5 | 8 | 4 | 0 | 0.23308243 |
| synthetic 354 | arbitrary | 4 | 1 | 3 | 0/0/3/0 | 0/0/0/0 | 0.56057932 |
| synthetic 357 | arbitrary | 4 | 2 | 10 | 0/0/4/0 | 0/0/1/0 | 0.15964225 |
| synthetic 359 | threshold | 5 | 1 | 8 | 0/3/3/0/2 | 5/0/1/1/1 | 0.69537521 |
| synthetic 363 | arbitrary | 5 | 5 | 3 | 0/0/0/3/0 | 0/0/0/1/0 | 0.01899361 |
| synthetic 366 | arbitrary | 3 | 2 | 3 | 0/3/0 | 0/0/2 | 0.08098305 |
| synthetic 369 | arbitrary | 4 | 10 | 10 | 0/0/3/0 | 0/0/0/0 | 0.21165145 |
| synthetic 371 | threshold | 4 | 1 | 9 | 0/3/3/3 | 0/4/0/5 | 0.16305507 |
| synthetic 378 | arbitrary | 5 | 1 | 5 | 0/0/0/4/0 | 0/0/0/0/0 | 0.02234996 |
| synthetic 383 | threshold | 5 | 5 | 7 | 0/0/0/2/5 | 1/4/0/0/2 | 0.36985861 |
| synthetic 387 | arbitrary | 1 | 1 | 4 | 2 | 0 | 0.11828393 |
| synthetic 390 | arbitrary | 4 | 1 | 11 | 0/2/0/0 | 0/0/0/1 | 0.23118579 |
| synthetic 392 | threshold | 3 | 10 | 12 | 4/4/4 | 4/3/5 | 0.31429879 |
| synthetic 402 | arbitrary | 2 | 1 | 4 | 2/1 | 0/1 | 0.01570356 |
| synthetic 410 | threshold | 4 | 2 | 6 | 0/2/2/2 | 0/4/2/0 | 0.32478143 |
| synthetic 411 | arbitrary | 5 | 1 | 6 | 0/0/2/4/0 | 0/0/3/1/0 | 0.15130055 |
| synthetic 413 | threshold | 3 | 1 | 10 | 0/2/2 | 0/0/0 | 0.69052481 |
| synthetic 416 | threshold | 5 | 2 | 3 | 1/0/2/0/0 | 1/0/0/0/2 | 0.17367241 |
| synthetic 419 | threshold | 3 | 10 | 11 | 2/0/2 | 0/0/0 | 0.12325292 |
| synthetic 423 | arbitrary | 2 | 1 | 11 | 2/4 | 2/1 | 0.10864548 |
| synthetic 429 | arbitrary | 5 | 1 | 10 | 0/0/5/2/0 | 0/0/1/0/0 | 0.56422076 |
| synthetic 431 | threshold | 5 | 20 | 10 | 0/0/0/2/0 | 0/0/0/0/0 | 0.09391145 |
| synthetic 449 | threshold | 3 | 2 | 11 | 2/3/0 | 0/0/0 | 0.30936342 |
| synthetic 452 | threshold | 1 | 2 | 4 | 3 | 0 | 0.15979418 |
| synthetic 455 | threshold | 3 | 10 | 3 | 2/0/0 | 0/0/0 | 0.24121052 |
| synthetic 458 | threshold | 4 | 20 | 6 | 0/0/2/0 | 0/0/0/0 | 0.05730906 |
| synthetic 461 | threshold | 3 | 1 | 11 | 1/5/5 | 5/5/1 | 0.01563548 |
| synthetic 462 | arbitrary | 5 | 1 | 11 | 1/0/4/3/0 | 1/0/0/0/0 | 0.82642325 |
| synthetic 471 | arbitrary | 4 | 1 | 10 | 0/5/3/0 | 0/0/1/0 | 0.78506728 |
| synthetic 477 | arbitrary | 1 | 5 | 6 | 4 | 2 | 0.00146466 |
| synthetic 486 | arbitrary | 4 | 1 | 5 | 2/2/0/0 | 0/2/0/0 | 0.11764873 |
| synthetic 491 | threshold | 5 | 2 | 6 | 0/3/0/3/0 | 0/0/0/0/0 | 0.42635886 |
| synthetic 492 | arbitrary | 4 | 2 | 5 | 3/0/2/0 | 1/0/2/0 | 0.19432900 |
| synthetic 500 | threshold | 3 | 1 | 7 | 2/5/0 | 2/0/0 | 0.27011406 |
| synthetic 501 | arbitrary | 5 | 5 | 10 | 0/1/1/0/2 | 0/1/1/0/0 | 0.19963100 |
| synthetic 509 | threshold | 2 | 5 | 7 | 3/4 | 2/5 | 0.48309464 |
| synthetic 518 | threshold | 4 | 10 | 2 | 0/2/0/0 | 2/0/0/0 | 0.36483818 |
| synthetic 525 | arbitrary | 4 | 2 | 7 | 1/2/0/4 | 1/0/0/1 | 0.44660118 |
| synthetic 531 | arbitrary | 4 | 5 | 11 | 3/0/1/0 | 1/0/1/0 | 0.02436341 |
| synthetic 534 | arbitrary | 3 | 10 | 9 | 5/1/3 | 0/1/0 | 0.79614623 |
| synthetic 540 | arbitrary | 5 | 2 | 8 | 3/4/0/0/0 | 3/0/0/0/0 | 0.24959918 |
| synthetic 542 | threshold | 4 | 2 | 2 | 0/0/2/0 | 0/0/0/0 | 0.09489841 |
| synthetic 546 | arbitrary | 2 | 1 | 8 | 3/5 | 1/1 | 0.16965245 |
| synthetic 548 | threshold | 2 | 2 | 9 | 2/2 | 0/0 | 0.27597817 |
| synthetic 551 | threshold | 2 | 5 | 7 | 0/3 | 0/0 | 0.15590504 |
| synthetic 560 | threshold | 4 | 20 | 11 | 1/5/0/5 | 5/0/5/1 | 0.20100874 |
| synthetic 563 | threshold | 3 | 2 | 11 | 0/2/4 | 0/0/0 | 0.37795542 |
| synthetic 566 | threshold | 2 | 2 | 3 | 2/0 | 0/0 | 0.20932251 |
| synthetic 569 | threshold | 1 | 2 | 2 | 2 | 0 | 0.16742427 |
| synthetic 573 | arbitrary | 2 | 5 | 6 | 1/2 | 1/0 | 0.18098414 |
| synthetic 575 | threshold | 1 | 5 | 9 | 2 | 0 | 0.05486847 |
| synthetic 581 | threshold | 1 | 5 | 9 | 2 | 0 | 0.07474506 |
| synthetic 584 | threshold | 3 | 1 | 4 | 3/0/1 | 1/0/3 | 0.13504031 |
| synthetic 588 | arbitrary | 5 | 5 | 12 | 1/0/0/2/0 | 1/0/0/0/0 | 0.34158787 |
| synthetic 602 | threshold | 3 | 1 | 7 | 5/2/0 | 0/2/0 | 0.30556122 |
| synthetic 608 | threshold | 2 | 1 | 8 | 3/5 | 0/0 | 0.31016467 |
| synthetic 609 | arbitrary | 4 | 1 | 10 | 0/2/5/0 | 0/0/0/0 | 0.25954153 |
| synthetic 612 | arbitrary | 5 | 1 | 3 | 0/3/0/0/0 | 0/0/1/0/0 | 0.14460208 |
| synthetic 615 | arbitrary | 3 | 1 | 7 | 2/1/4 | 2/1/0 | 0.29045039 |
| synthetic 617 | threshold | 2 | 2 | 3 | 0/3 | 0/0 | 0.42954251 |
| synthetic 618 | arbitrary | 4 | 5 | 9 | 0/4/2/2 | 0/0/0/0 | 0.85621263 |
| synthetic 620 | threshold | 5 | 2 | 10 | 0/2/2/2/0 | 0/0/0/0/0 | 0.61383265 |
| synthetic 621 | arbitrary | 4 | 1 | 10 | 2/1/2/0 | 0/1/2/0 | 0.32788956 |
| synthetic 627 | arbitrary | 3 | 1 | 6 | 0/3/3 | 0/1/0 | 0.09534438 |
| synthetic 632 | threshold | 4 | 10 | 11 | 4/2/5/0 | 5/0/1/5 | 0.56861767 |
| synthetic 636 | arbitrary | 2 | 5 | 6 | 1/3 | 1/1 | 0.04540025 |
| synthetic 638 | threshold | 3 | 5 | 9 | 3/0/0 | 0/0/0 | 0.08464811 |
| synthetic 639 | arbitrary | 4 | 1 | 11 | 0/1/5/3 | 0/1/3/1 | 0.51196163 |
| synthetic 641 | threshold | 2 | 10 | 5 | 3/2 | 0/5 | 0.22965750 |
| synthetic 642 | arbitrary | 2 | 2 | 5 | 2/3 | 0/1 | 0.54167392 |
| synthetic 647 | threshold | 4 | 1 | 9 | 0/4/0/2 | 0/0/0/0 | 0.46902402 |
| synthetic 650 | threshold | 3 | 5 | 11 | 0/2/0 | 0/0/0 | 0.04129868 |
| synthetic 654 | arbitrary | 5 | 5 | 8 | 0/4/0/0/0 | 0/1/0/0/0 | 0.17433371 |
| synthetic 656 | threshold | 3 | 2 | 12 | 5/3/4 | 5/2/5 | 0.32005871 |
| synthetic 666 | arbitrary | 3 | 5 | 7 | 2/1/4 | 2/1/0 | 0.26024518 |
| synthetic 668 | threshold | 4 | 2 | 7 | 4/0/0/2 | 0/0/0/0 | 0.50093420 |
| synthetic 681 | arbitrary | 2 | 20 | 2 | 0/2 | 0/0 | 0.15750007 |
| synthetic 683 | threshold | 5 | 5 | 11 | 0/2/0/2/0 | 0/0/0/0/0 | 0.35327539 |
| synthetic 689 | threshold | 5 | 2 | 12 | 3/0/2/0/0 | 0/0/0/0/0 | 0.69383376 |
| synthetic 692 | threshold | 2 | 2 | 9 | 0/3 | 0/0 | 0.19154379 |
| synthetic 693 | arbitrary | 2 | 1 | 11 | 3/3 | 1/0 | 0.37429727 |
| synthetic 696 | arbitrary | 1 | 1 | 10 | 4 | 1 | 0.30384383 |
| synthetic 707 | threshold | 3 | 1 | 7 | 0/3/4 | 0/0/0 | 0.51606391 |
| synthetic 716 | threshold | 5 | 5 | 3 | 2/0/0/0/0 | 0/0/0/0/0 | 0.14867095 |
| synthetic 717 | arbitrary | 4 | 2 | 9 | 1/2/5/1 | 1/0/0/1 | 0.72460083 |
| synthetic 719 | threshold | 5 | 10 | 11 | 5/0/2/4/0 | 4/0/2/5/0 | 0.34052484 |
| synthetic 720 | arbitrary | 4 | 2 | 9 | 4/1/0/3 | 2/1/0/1 | 0.30786935 |
| synthetic 734 | threshold | 5 | 2 | 3 | 0/0/0/0/3 | 0/1/0/0/0 | 0.26883251 |
| synthetic 735 | arbitrary | 3 | 1 | 10 | 1/1/5 | 1/1/0 | 0.48771420 |
| synthetic 737 | threshold | 3 | 2 | 7 | 0/4/3 | 5/0/2 | 0.28201555 |
| synthetic 738 | arbitrary | 4 | 1 | 7 | 3/0/0/1 | 1/0/0/1 | 0.21530277 |
| synthetic 740 | threshold | 4 | 1 | 11 | 2/2/3/2 | 0/0/0/0 | 1.14594439 |
| synthetic 741 | arbitrary | 5 | 20 | 12 | 0/1/1/3/4 | 0/1/1/0/0 | 0.50063442 |
| synthetic 749 | threshold | 3 | 1 | 12 | 3/4/3 | 0/0/0 | 0.57455384 |
| synthetic 750 | arbitrary | 1 | 10 | 4 | 3 | 0 | 0.72932466 |
| synthetic 753 | arbitrary | 4 | 1 | 6 | 0/0/4/0 | 0/0/0/0 | 0.34787398 |
| synthetic 758 | threshold | 5 | 10 | 2 | 0/0/2/0/0 | 0/0/0/0/0 | 0.10389897 |
| synthetic 761 | threshold | 5 | 2 | 7 | 0/2/2/0/2 | 0/0/0/0/0 | 1.03037439 |
| synthetic 765 | arbitrary | 4 | 2 | 12 | 0/3/0/0 | 0/0/0/0 | 0.29517332 |
| synthetic 767 | threshold | 4 | 5 | 6 | 0/2/0/0 | 0/0/0/0 | 0.11605695 |
| synthetic 773 | threshold | 5 | 2 | 11 | 0/0/4/0/3 | 0/0/0/0/0 | 0.27505667 |
| synthetic 776 | threshold | 4 | 1 | 2 | 0/0/2/0 | 2/0/0/0 | 0.46351838 |
| synthetic 780 | arbitrary | 5 | 1 | 4 | 3/0/1/0/0 | 0/1/1/0/0 | 0.21397443 |
| synthetic 783 | arbitrary | 4 | 5 | 10 | 3/0/1/0 | 0/0/1/0 | 0.17891062 |
| synthetic 786 | arbitrary | 5 | 1 | 6 | 1/3/1/1/0 | 1/0/1/1/0 | 0.53124632 |
| synthetic 791 | threshold | 3 | 1 | 9 | 4/0/5 | 0/0/0 | 0.23233757 |
| synthetic 800 | threshold | 2 | 1 | 9 | 3/5 | 0/0 | 0.41390932 |
| synthetic 804 | arbitrary | 2 | 10 | 9 | 0/2 | 0/0 | 0.00034458 |
| synthetic 806 | threshold | 3 | 1 | 5 | 0/4/0 | 0/0/0 | 0.30682055 |
| synthetic 810 | arbitrary | 3 | 1 | 5 | 0/2/3 | 0/0/1 | 0.48095871 |
| synthetic 812 | threshold | 2 | 2 | 6 | 5/1 | 2/4 | 0.10518743 |
| synthetic 818 | threshold | 4 | 1 | 10 | 0/2/3/2 | 0/0/1/2 | 0.76335011 |
| synthetic 821 | threshold | 5 | 5 | 10 | 0/0/0/3/0 | 0/0/0/0/0 | 0.03777618 |
| synthetic 824 | threshold | 3 | 1 | 12 | 0/2/5 | 0/0/0 | 0.19399251 |
| synthetic 827 | threshold | 3 | 1 | 3 | 3/0/0 | 0/0/1 | 0.39326816 |
| synthetic 830 | threshold | 1 | 2 | 11 | 2 | 0 | 0.12049016 |
| synthetic 837 | arbitrary | 5 | 1 | 4 | 0/2/2/0/0 | 1/0/2/0/0 | 0.26849279 |
| synthetic 842 | threshold | 4 | 5 | 12 | 0/0/3/0 | 0/0/0/0 | 0.07993072 |
| synthetic 845 | threshold | 3 | 2 | 7 | 4/0/2 | 0/2/0 | 0.50783771 |
| synthetic 846 | arbitrary | 4 | 5 | 7 | 0/1/1/2 | 0/1/2/0 | 0.15177573 |
| synthetic 867 | arbitrary | 5 | 2 | 8 | 2/0/0/0/2 | 0/0/0/0/2 | 0.17756724 |
| synthetic 872 | threshold | 3 | 1 | 7 | 1/4/2 | 1/2/4 | 0.43517140 |
| synthetic 873 | arbitrary | 2 | 5 | 5 | 3/0 | 0/0 | 0.31497363 |
| synthetic 876 | arbitrary | 1 | 10 | 2 | 2 | 0 | 0.31859065 |
| synthetic 878 | threshold | 4 | 5 | 9 | 5/0/2/2 | 1/1/5/2 | 0.45908933 |
| synthetic 879 | arbitrary | 3 | 1 | 5 | 2/3/0 | 0/0/0 | 0.68267907 |
| synthetic 891 | arbitrary | 4 | 1 | 3 | 2/0/0/0 | 0/0/0/0 | 0.28661147 |
| synthetic 894 | arbitrary | 5 | 2 | 9 | 3/2/2/0/2 | 0/2/0/0/3 | 0.74193448 |
| synthetic 900 | arbitrary | 2 | 1 | 12 | 3/2 | 1/2 | 0.27349686 |
| synthetic 903 | arbitrary | 5 | 2 | 4 | 0/0/2/1/1 | 0/0/0/1/1 | 0.36358713 |
| synthetic 908 | threshold | 2 | 1 | 12 | 3/2 | 0/0 | 0.40569375 |
| synthetic 909 | arbitrary | 4 | 1 | 8 | 0/1/0/2 | 0/1/0/0 | 0.11198893 |
| synthetic 911 | threshold | 2 | 10 | 2 | 0/2 | 0/0 | 0.28767741 |
| synthetic 915 | arbitrary | 3 | 20 | 3 | 0/2/1 | 1/1/1 | 0.03583067 |
| synthetic 920 | threshold | 4 | 1 | 11 | 5/2/0/2 | 0/2/1/3 | 0.19660675 |
| synthetic 923 | threshold | 5 | 1 | 12 | 2/3/2/0/2 | 0/0/0/0/0 | 0.96654571 |
| synthetic 929 | threshold | 2 | 1 | 10 | 5/2 | 0/0 | 0.32039482 |
| synthetic 932 | threshold | 4 | 20 | 10 | 4/5/0/1 | 2/5/1/2 | 0.42995461 |
| synthetic 938 | threshold | 5 | 1 | 3 | 0/0/2/1/0 | 0/1/0/1/0 | 0.30700304 |
| synthetic 944 | threshold | 5 | 1 | 9 | 0/2/0/0/4 | 0/0/0/0/0 | 0.60897222 |
| synthetic 947 | threshold | 1 | 2 | 2 | 2 | 0 | 0.25030631 |
| synthetic 948 | arbitrary | 1 | 1 | 8 | 5 | 0 | 0.00347732 |
| synthetic 965 | threshold | 4 | 20 | 11 | 0/5/3/3 | 1/4/5/1 | 0.74499866 |
| synthetic 968 | threshold | 4 | 2 | 12 | 4/2/0/2 | 0/0/0/0 | 0.54925916 |
| synthetic 969 | arbitrary | 5 | 1 | 10 | 0/1/1/4/3 | 0/2/1/2/1 | 0.43426886 |
| synthetic 974 | threshold | 2 | 1 | 9 | 3/3 | 1/3 | 0.30852213 |
| synthetic 975 | arbitrary | 4 | 2 | 7 | 0/3/1/0 | 0/1/1/0 | 0.06969448 |
| synthetic 980 | threshold | 4 | 5 | 9 | 0/3/0/0 | 0/0/0/0 | 0.00077418 |
| synthetic 983 | threshold | 3 | 1 | 11 | 5/0/2 | 0/0/0 | 0.61860336 |
| synthetic 984 | arbitrary | 5 | 2 | 10 | 0/4/0/0/2 | 0/0/0/0/0 | 0.45877087 |
| synthetic 987 | arbitrary | 4 | 5 | 3 | 1/0/2/0 | 1/1/0/1 | 0.01549853 |
| synthetic 989 | threshold | 5 | 5 | 12 | 0/0/0/2/0 | 0/0/0/0/0 | 0.03914123 |
| synthetic 990 | arbitrary | 1 | 5 | 7 | 4 | 1 | 0.37804752 |
| synthetic 992 | threshold | 5 | 1 | 7 | 0/4/0/0/3 | 0/1/2/4/0 | 0.39916746 |
| synthetic 993 | arbitrary | 5 | 1 | 10 | 0/0/1/1/3 | 0/0/1/1/0 | 0.07297723 |
| synthetic 995 | threshold | 5 | 10 | 11 | 2/0/0/0/0 | 0/0/0/0/0 | 0.05628629 |
| synthetic 998 | threshold | 5 | 1 | 11 | 2/0/0/2/5 | 2/0/0/0/0 | 0.68230742 |
| synthetic 1004 | threshold | 4 | 20 | 6 | 3/0/0/3 | 3/0/1/2 | 0.22393678 |
| synthetic 1010 | threshold | 2 | 1 | 7 | 2/5 | 5/2 | 0.29309463 |
| synthetic 1011 | arbitrary | 5 | 2 | 11 | 4/0/0/0/1 | 0/0/0/0/1 | 0.05735990 |
| synthetic 1013 | threshold | 5 | 5 | 10 | 3/0/0/3/4 | 3/3/2/0/2 | 0.52850329 |
| synthetic 1017 | arbitrary | 1 | 2 | 10 | 4 | 2 | 0.19187771 |
| synthetic 1019 | threshold | 4 | 20 | 6 | 0/2/4/0 | 0/4/0/2 | 0.34962646 |
| synthetic 1025 | threshold | 3 | 1 | 11 | 3/4/4 | 0/0/0 | 0.57916699 |
| synthetic 1034 | threshold | 3 | 5 | 6 | 5/1/0 | 2/4/0 | 0.15526902 |
| synthetic 1043 | threshold | 3 | 10 | 4 | 0/0/2 | 0/0/0 | 0.02822299 |
| synthetic 1052 | threshold | 5 | 2 | 6 | 4/2/0/0/0 | 0/0/0/0/0 | 0.17391228 |
| synthetic 1055 | threshold | 3 | 10 | 5 | 3/0/0 | 0/0/0 | 0.10515234 |
| synthetic 1058 | threshold | 4 | 1 | 12 | 3/5/4/0 | 3/5/0/3 | 0.18033624 |
| synthetic 1061 | threshold | 4 | 10 | 11 | 5/2/4/0 | 2/4/5/0 | 0.16913916 |
| synthetic 1065 | arbitrary | 3 | 2 | 9 | 0/5/3 | 0/1/3 | 0.01273342 |
| synthetic 1071 | arbitrary | 5 | 5 | 12 | 0/1/0/0/2 | 0/1/0/0/0 | 0.01058421 |
| synthetic 1073 | threshold | 3 | 1 | 12 | 0/5/3 | 0/0/0 | 0.37548207 |
| synthetic 1074 | arbitrary | 5 | 2 | 7 | 0/0/0/2/0 | 0/0/0/0/0 | 0.19114659 |
| synthetic 1076 | threshold | 2 | 2 | 9 | 0/2 | 0/0 | 0.17240406 |
| synthetic 1080 | arbitrary | 4 | 5 | 5 | 0/2/0/0 | 0/0/0/0 | 0.10723253 |
| synthetic 1086 | arbitrary | 2 | 1 | 6 | 4/2 | 0/0 | 0.56170318 |
| synthetic 1088 | threshold | 5 | 2 | 3 | 0/0/0/3/0 | 0/0/0/0/0 | 0.30890784 |
| synthetic 1095 | arbitrary | 4 | 5 | 9 | 1/0/2/0 | 1/0/0/0 | 0.09867423 |
| synthetic 1097 | threshold | 4 | 1 | 5 | 2/2/0/0 | 0/0/1/0 | 0.87558396 |
| synthetic 1098 | arbitrary | 4 | 20 | 10 | 1/4/4/0 | 1/1/0/0 | 0.75213987 |
| synthetic 1101 | arbitrary | 4 | 1 | 7 | 4/2/0/1 | 2/2/0/1 | 0.25776425 |
| synthetic 1106 | threshold | 4 | 5 | 7 | 0/3/0/0 | 0/0/0/0 | 0.00766899 |
| synthetic 1116 | arbitrary | 3 | 20 | 8 | 3/0/0 | 0/0/0 | 0.04595059 |
| synthetic 1118 | threshold | 5 | 5 | 12 | 2/3/0/3/4 | 1/1/5/5/0 | 0.71281925 |
| synthetic 1128 | arbitrary | 3 | 2 | 6 | 0/4/1 | 0/1/1 | 0.21117528 |
| synthetic 1130 | threshold | 4 | 2 | 3 | 0/0/2/0 | 0/0/0/0 | 0.31978863 |
| synthetic 1142 | threshold | 4 | 1 | 7 | 3/0/0/3 | 0/0/0/0 | 0.46050386 |
| synthetic 1143 | arbitrary | 5 | 1 | 10 | 4/0/3/0/1 | 0/0/0/0/1 | 0.71534256 |
| synthetic 1160 | threshold | 5 | 5 | 5 | 0/0/0/0/2 | 0/0/0/0/0 | 0.15981784 |
| synthetic 1170 | arbitrary | 2 | 10 | 6 | 4/0 | 0/0 | 0.16269360 |
| synthetic 1175 | threshold | 3 | 1 | 6 | 2/0/3 | 0/0/0 | 0.67526267 |
| synthetic 1176 | arbitrary | 3 | 1 | 7 | 1/3/1 | 1/0/1 | 0.35864938 |
| synthetic 1181 | threshold | 3 | 1 | 5 | 2/3/0 | 0/0/0 | 0.54807091 |
| synthetic 1206 | arbitrary | 2 | 2 | 2 | 0/2 | 0/0 | 0.42721870 |
| synthetic 1208 | threshold | 5 | 1 | 11 | 0/2/3/0/5 | 0/0/1/0/0 | 0.91762263 |
| synthetic 1211 | threshold | 5 | 1 | 10 | 0/0/4/0/3 | 0/0/0/0/0 | 0.58028886 |
| synthetic 1220 | threshold | 4 | 1 | 8 | 0/2/3/3 | 0/0/0/0 | 0.54655652 |
| synthetic 1221 | arbitrary | 5 | 2 | 5 | 0/2/0/3/0 | 0/2/0/0/0 | 0.21458662 |
| synthetic 1223 | threshold | 5 | 5 | 11 | 4/0/2/5/0 | 2/5/0/1/3 | 0.52860238 |
| synthetic 1226 | threshold | 5 | 5 | 10 | 0/0/0/2/0 | 0/0/0/0/0 | 0.22041402 |
| synthetic 1227 | arbitrary | 3 | 2 | 9 | 1/3/3 | 1/0/0 | 0.53002328 |
| synthetic 1229 | threshold | 5 | 20 | 5 | 1/1/0/0/3 | 4/1/0/0/0 | 0.18531181 |
| synthetic 1230 | arbitrary | 4 | 1 | 9 | 0/5/0/1 | 0/1/0/1 | 0.26799789 |
| synthetic 1235 | threshold | 2 | 2 | 5 | 5/0 | 3/2 | 0.35420897 |
| synthetic 1236 | arbitrary | 3 | 5 | 8 | 1/2/0 | 1/0/0 | 0.40013485 |
| synthetic 1238 | threshold | 2 | 2 | 12 | 0/3 | 0/0 | 0.03796336 |
| synthetic 1239 | arbitrary | 4 | 5 | 10 | 2/1/4/2 | 0/1/1/2 | 0.85838109 |
| synthetic 1244 | threshold | 2 | 2 | 7 | 0/4 | 0/0 | 0.09824455 |
| synthetic 1245 | arbitrary | 5 | 5 | 6 | 0/1/0/2/0 | 0/1/0/0/0 | 0.00249676 |
| synthetic 1251 | arbitrary | 5 | 5 | 4 | 2/1/0/0/1 | 0/1/0/0/1 | 0.22496369 |
| synthetic 1254 | arbitrary | 4 | 10 | 3 | 0/0/2/1 | 0/0/0/1 | 0.11473271 |
| synthetic 1256 | threshold | 4 | 1 | 5 | 2/0/0/3 | 0/0/0/0 | 0.50365525 |
| synthetic 1259 | threshold | 3 | 2 | 9 | 5/0/0 | 0/0/0 | 0.32495377 |
| synthetic 1262 | threshold | 3 | 5 | 6 | 0/4/0 | 0/0/0 | 0.10026227 |
| synthetic 1266 | arbitrary | 3 | 1 | 6 | 2/0/4 | 3/0/2 | 0.16799238 |
| synthetic 1274 | threshold | 2 | 2 | 10 | 0/5 | 0/0 | 0.06198776 |
| synthetic 1278 | arbitrary | 4 | 1 | 6 | 3/1/0/0 | 0/1/0/0 | 0.43804939 |
| synthetic 1280 | threshold | 4 | 10 | 11 | 5/0/5/1 | 0/5/5/1 | 0.07704730 |
| synthetic 1286 | threshold | 5 | 1 | 11 | 2/2/0/4/3 | 0/0/0/0/0 | 1.15626574 |
| synthetic 1293 | arbitrary | 3 | 5 | 8 | 4/3/1 | 0/1/1 | 0.44590795 |
| synthetic 1295 | threshold | 4 | 10 | 6 | 1/2/3/0 | 1/4/1/0 | 0.26758210 |
| synthetic 1301 | threshold | 4 | 1 | 5 | 5/0/0/0 | 0/0/0/0 | 0.37647453 |
| synthetic 1304 | threshold | 5 | 1 | 12 | 4/3/3/0/2 | 0/1/1/5/5 | 0.73294110 |
| synthetic 1310 | threshold | 4 | 10 | 7 | 0/2/0/0 | 0/0/0/0 | 0.06989309 |
| synthetic 1316 | threshold | 5 | 10 | 10 | 0/0/3/0/0 | 0/0/0/0/0 | 0.02622426 |
| synthetic 1322 | threshold | 3 | 2 | 12 | 3/0/5 | 0/0/0 | 0.48769602 |
| synthetic 1323 | arbitrary | 4 | 1 | 10 | 0/1/5/2 | 0/1/1/0 | 0.27991905 |
| synthetic 1329 | arbitrary | 5 | 20 | 6 | 1/3/2/0/0 | 1/0/2/0/0 | 0.45241791 |
| synthetic 1331 | threshold | 5 | 20 | 12 | 1/5/3/0/3 | 2/2/3/0/5 | 0.43522998 |
| synthetic 1332 | arbitrary | 5 | 1 | 6 | 1/0/3/2/0 | 1/0/0/2/0 | 0.52511523 |
| synthetic 1335 | arbitrary | 1 | 2 | 8 | 5 | 2 | 0.04958868 |
| synthetic 1340 | threshold | 5 | 5 | 12 | 3/3/0/2/0 | 0/0/0/0/0 | 0.64050008 |
| synthetic 1341 | arbitrary | 3 | 20 | 9 | 4/1/4 | 1/1/1 | 0.44272016 |
| synthetic 1343 | threshold | 2 | 1 | 12 | 4/3 | 0/0 | 0.54995572 |
| synthetic 1344 | arbitrary | 5 | 10 | 11 | 0/0/2/0/0 | 0/0/0/0/0 | 0.02273361 |
| synthetic 1347 | arbitrary | 5 | 1 | 9 | 0/4/1/1/0 | 0/1/1/1/0 | 0.10670631 |
| synthetic 1349 | threshold | 1 | 1 | 11 | 3 | 0 | 0.05625493 |
| synthetic 1356 | arbitrary | 3 | 2 | 9 | 1/2/5 | 1/2/0 | 0.28431985 |
| synthetic 1358 | threshold | 3 | 2 | 5 | 2/2/0 | 0/0/0 | 0.23729356 |
| synthetic 1359 | arbitrary | 3 | 20 | 5 | 5/0/0 | 0/1/0 | 0.22360879 |
| synthetic 1361 | threshold | 4 | 20 | 7 | 2/3/2/0 | 2/0/0/5 | 0.53098963 |
| synthetic 1367 | threshold | 4 | 1 | 5 | 0/5/0/0 | 0/0/0/0 | 0.32849837 |
| synthetic 1368 | arbitrary | 4 | 2 | 7 | 2/0/3/2 | 2/0/1/2 | 0.10856759 |
| synthetic 1371 | arbitrary | 1 | 2 | 6 | 4 | 1 | 0.05172494 |
| synthetic 1376 | threshold | 4 | 20 | 11 | 2/2/3/4 | 4/3/0/4 | 0.36269963 |
| synthetic 1382 | threshold | 2 | 1 | 2 | 0/2 | 0/0 | 0.39461833 |
| synthetic 1388 | threshold | 2 | 2 | 6 | 2/0 | 0/0 | 0.19428550 |
| synthetic 1391 | threshold | 2 | 2 | 4 | 3/0 | 0/0 | 0.26864773 |
| synthetic 1395 | arbitrary | 5 | 5 | 4 | 2/0/1/1/0 | 0/0/1/1/0 | 0.04353959 |
| synthetic 1398 | arbitrary | 4 | 5 | 11 | 3/2/0/1 | 0/0/0/1 | 0.47935158 |
| synthetic 1400 | threshold | 2 | 2 | 9 | 2/3 | 0/0 | 0.58934073 |
| synthetic 1403 | threshold | 5 | 1 | 5 | 2/3/0/0/0 | 0/0/0/0/1 | 0.73421452 |
| synthetic 1407 | arbitrary | 2 | 1 | 9 | 4/4 | 0/0 | 0.69738984 |
| synthetic 1409 | threshold | 2 | 2 | 5 | 0/2 | 0/0 | 0.15608444 |
| synthetic 1412 | threshold | 4 | 5 | 3 | 0/3/0/0 | 0/0/0/0 | 0.24271821 |
| synthetic 1415 | threshold | 1 | 1 | 9 | 3 | 0 | 0.30872223 |
| synthetic 1421 | threshold | 3 | 1 | 7 | 2/0/4 | 0/0/0 | 0.52685630 |
| synthetic 1433 | threshold | 5 | 5 | 11 | 0/0/0/0/2 | 0/0/0/0/0 | 0.10277610 |
| synthetic 1439 | threshold | 1 | 2 | 8 | 4 | 0 | 0.13779978 |
| synthetic 1443 | arbitrary | 4 | 2 | 9 | 2/4/0/0 | 2/0/0/0 | 0.06817599 |
| synthetic 1449 | arbitrary | 3 | 1 | 3 | 0/0/3 | 0/0/1 | 0.14806667 |
| synthetic 1451 | threshold | 5 | 5 | 7 | 0/2/0/2/0 | 0/0/0/0/0 | 0.21329371 |
| synthetic 1457 | threshold | 4 | 10 | 3 | 0/2/0/0 | 0/0/0/0 | 0.25236564 |
| synthetic 1458 | arbitrary | 5 | 2 | 9 | 0/1/0/2/1 | 0/1/0/0/1 | 0.03444375 |
| synthetic 1467 | arbitrary | 5 | 5 | 12 | 2/0/2/0/2 | 2/0/0/0/0 | 0.41087833 |
| synthetic 1469 | threshold | 4 | 5 | 8 | 3/0/0/5 | 5/0/1/2 | 0.22052046 |
| synthetic 1479 | arbitrary | 1 | 1 | 9 | 3 | 0 | 0.05446511 |
| synthetic 1481 | threshold | 5 | 5 | 7 | 0/3/0/0/0 | 0/0/0/0/0 | 0.03344956 |
| synthetic 1487 | threshold | 1 | 2 | 4 | 3 | 0 | 0.10197224 |
| synthetic 1490 | threshold | 1 | 2 | 11 | 5 | 0 | 0.16278622 |
| synthetic 1496 | threshold | 4 | 10 | 8 | 0/2/3/3 | 2/0/5/1 | 0.66819554 |
| synthetic 1497 | arbitrary | 4 | 1 | 7 | 1/1/3/0 | 1/1/0/0 | 0.03701097 |
| synthetic 1503 | arbitrary | 2 | 1 | 10 | 0/5 | 0/0 | 0.15587904 |
| synthetic 1508 | threshold | 3 | 1 | 11 | 5/0/2 | 0/0/0 | 0.67361493 |
| synthetic 1509 | arbitrary | 2 | 2 | 3 | 3/0 | 0/0 | 0.17236313 |
| synthetic 1514 | threshold | 2 | 20 | 5 | 2/3 | 5/0 | 0.20019863 |
| synthetic 1520 | threshold | 3 | 5 | 12 | 2/5/4 | 0/0/0 | 0.50234843 |
| synthetic 1524 | arbitrary | 3 | 2 | 12 | 1/3/0 | 1/0/0 | 0.47393120 |
| synthetic 1526 | threshold | 5 | 1 | 6 | 2/3/0/0/0 | 2/0/0/0/0 | 0.26202895 |
| synthetic 1527 | arbitrary | 2 | 2 | 4 | 4/0 | 0/0 | 0.10248917 |
| synthetic 1532 | threshold | 3 | 2 | 12 | 5/4/3 | 0/0/0 | 0.70483391 |
| synthetic 1544 | threshold | 1 | 1 | 12 | 5 | 0 | 0.12830565 |
| synthetic 1556 | threshold | 4 | 1 | 10 | 4/2/3/1 | 0/0/5/5 | 0.62650453 |
| synthetic 1557 | arbitrary | 3 | 5 | 12 | 2/1/3 | 0/1/0 | 0.47022125 |
| synthetic 1563 | arbitrary | 2 | 1 | 11 | 2/2 | 2/0 | 0.04793022 |
| synthetic 1565 | threshold | 3 | 20 | 2 | 0/2/0 | 0/0/2 | 0.00807318 |
| synthetic 1569 | arbitrary | 1 | 1 | 5 | 4 | 1 | 0.04226028 |
| synthetic 1572 | arbitrary | 5 | 5 | 6 | 2/0/0/0/0 | 0/0/0/0/0 | 0.03289661 |
| synthetic 1578 | arbitrary | 3 | 2 | 8 | 3/3/1 | 1/1/1 | 0.39654661 |
| synthetic 1580 | threshold | 5 | 20 | 6 | 2/1/0/0/3 | 0/4/0/0/2 | 0.46564563 |
| synthetic 1581 | arbitrary | 2 | 5 | 8 | 5/1 | 1/1 | 0.08221149 |
| synthetic 1584 | arbitrary | 3 | 1 | 4 | 0/2/1 | 0/0/1 | 0.37936701 |
| synthetic 1586 | threshold | 5 | 20 | 10 | 3/0/0/4/3 | 1/0/4/0/5 | 0.69711893 |
| synthetic 1587 | arbitrary | 2 | 2 | 11 | 3/3 | 1/0 | 0.42691775 |
| synthetic 1589 | threshold | 2 | 5 | 8 | 2/0 | 0/0 | 0.07550743 |
| synthetic 1590 | arbitrary | 4 | 5 | 11 | 0/5/5/1 | 0/2/0/1 | 0.33970295 |
| synthetic 1592 | threshold | 3 | 1 | 7 | 3/0/4 | 0/0/0 | 0.58888191 |
| synthetic 1596 | arbitrary | 1 | 1 | 9 | 4 | 1 | 0.02784925 |
| synthetic 1599 | arbitrary | 4 | 2 | 11 | 0/4/0/4 | 0/0/0/0 | 1.10343798 |
| synthetic 1605 | arbitrary | 2 | 5 | 6 | 3/1 | 0/1 | 0.01258032 |
| synthetic 1610 | threshold | 5 | 10 | 8 | 0/0/2/0/0 | 0/0/0/0/0 | 0.00190992 |
| synthetic 1611 | arbitrary | 4 | 2 | 6 | 0/2/4/0 | 0/2/1/0 | 0.12032424 |
| synthetic 1620 | arbitrary | 1 | 20 | 6 | 4 | 1 | 0.09815328 |
| synthetic 1623 | arbitrary | 5 | 1 | 5 | 0/3/1/0/0 | 0/1/1/0/0 | 0.24238285 |
| synthetic 1631 | threshold | 3 | 2 | 9 | 0/0/4 | 0/0/0 | 0.17662860 |
| synthetic 1632 | arbitrary | 3 | 2 | 7 | 2/0/4 | 0/0/0 | 0.72278932 |
| synthetic 1637 | threshold | 3 | 1 | 7 | 0/5/2 | 2/2/3 | 0.29865201 |
| synthetic 1638 | arbitrary | 4 | 2 | 8 | 0/1/1/5 | 0/1/1/0 | 0.12301879 |
| synthetic 1640 | threshold | 4 | 5 | 10 | 0/3/0/0 | 0/0/0/0 | 0.11611802 |
| synthetic 1641 | arbitrary | 1 | 20 | 7 | 2 | 0 | 0.23962611 |
| synthetic 1644 | arbitrary | 4 | 1 | 4 | 2/1/1/0 | 0/1/1/0 | 0.45696127 |
| synthetic 1650 | arbitrary | 4 | 1 | 11 | 1/0/2/1 | 1/0/0/1 | 0.04370505 |
| synthetic 1662 | arbitrary | 4 | 5 | 6 | 1/2/2/0 | 1/0/2/0 | 0.20731998 |
| synthetic 1667 | threshold | 1 | 1 | 6 | 2 | 0 | 0.29775527 |
| synthetic 1668 | arbitrary | 2 | 1 | 3 | 2/0 | 0/0 | 0.15395613 |
| synthetic 1679 | threshold | 2 | 5 | 2 | 2/0 | 1/1 | 0.00349521 |
| synthetic 1694 | threshold | 2 | 2 | 2 | 2/0 | 0/0 | 0.39279190 |
| synthetic 1701 | arbitrary | 4 | 20 | 10 | 0/3/2/1 | 0/0/2/1 | 0.48748908 |
| synthetic 1703 | threshold | 1 | 2 | 6 | 5 | 0 | 0.14623283 |
| synthetic 1706 | threshold | 4 | 10 | 6 | 4/2/0/0 | 0/4/0/2 | 0.38310596 |
| synthetic 1718 | threshold | 1 | 2 | 11 | 5 | 0 | 0.12896333 |
| synthetic 1721 | threshold | 3 | 10 | 9 | 0/2/0 | 0/0/0 | 0.14240472 |
| synthetic 1725 | arbitrary | 3 | 1 | 2 | 0/0/2 | 1/0/1 | 0.32800728 |
| synthetic 1730 | threshold | 3 | 1 | 5 | 1/0/4 | 3/2/0 | 0.15275022 |
| synthetic 1734 | arbitrary | 2 | 1 | 11 | 3/4 | 1/0 | 0.83126598 |
| synthetic 1740 | arbitrary | 5 | 1 | 9 | 2/2/1/4/0 | 3/0/1/0/2 | 0.40337496 |
| synthetic 1746 | arbitrary | 3 | 2 | 3 | 0/0/2 | 0/0/0 | 0.34207365 |
| synthetic 1748 | threshold | 3 | 2 | 4 | 0/0/4 | 0/0/0 | 0.33158958 |
| synthetic 1757 | threshold | 4 | 2 | 12 | 0/3/0/2 | 0/0/0/0 | 0.36060195 |
| synthetic 1763 | threshold | 4 | 1 | 8 | 0/4/0/2 | 0/0/0/0 | 0.27418197 |
| synthetic 1766 | threshold | 4 | 1 | 6 | 0/0/3/3 | 0/1/4/1 | 0.41257011 |
| synthetic 1769 | threshold | 3 | 5 | 11 | 0/3/2 | 0/0/0 | 0.51189846 |
| synthetic 1770 | arbitrary | 2 | 5 | 9 | 2/0 | 0/0 | 0.10917183 |
| synthetic 1776 | arbitrary | 4 | 1 | 8 | 0/3/2/2 | 0/0/0/2 | 0.73591453 |
| synthetic 1779 | arbitrary | 5 | 1 | 4 | 1/1/0/0/2 | 1/3/0/0/0 | 0.03922343 |
| synthetic 1784 | threshold | 2 | 5 | 5 | 0/2 | 0/0 | 0.06746844 |
| synthetic 1787 | threshold | 3 | 5 | 9 | 2/0/0 | 0/0/0 | 0.05720095 |
| synthetic 1793 | threshold | 5 | 1 | 8 | 0/2/3/0/3 | 0/0/0/0/0 | 0.69587871 |
| synthetic 1796 | threshold | 4 | 1 | 5 | 0/0/2/3 | 0/0/0/0 | 0.56294834 |
| synthetic 1799 | threshold | 4 | 2 | 12 | 4/2/5/1 | 5/2/4/1 | 0.29192759 |
| synthetic 1803 | arbitrary | 3 | 10 | 11 | 0/0/3 | 0/1/0 | 0.05403472 |
| synthetic 1805 | threshold | 4 | 5 | 11 | 2/2/0/0 | 0/0/0/0 | 0.18226600 |
| synthetic 1809 | arbitrary | 1 | 5 | 3 | 3 | 0 | 0.10922718 |
| synthetic 1811 | threshold | 3 | 5 | 4 | 4/0/0 | 1/2/1 | 0.28202981 |
| synthetic 1820 | threshold | 5 | 1 | 3 | 0/0/0/0/2 | 0/0/0/0/0 | 0.20695298 |
| synthetic 1829 | threshold | 2 | 5 | 2 | 0/2 | 0/0 | 0.28957003 |
| synthetic 1830 | arbitrary | 4 | 1 | 11 | 0/0/1/2 | 0/0/1/0 | 0.51948459 |
| synthetic 1836 | arbitrary | 2 | 1 | 11 | 3/3 | 1/0 | 0.61749800 |
| synthetic 1838 | threshold | 3 | 1 | 11 | 4/4/2 | 0/0/2 | 0.46295049 |
| synthetic 1839 | arbitrary | 4 | 2 | 10 | 0/2/2/4 | 0/2/2/0 | 0.12272076 |
| synthetic 1841 | threshold | 4 | 1 | 7 | 0/2/2/0 | 0/0/0/0 | 0.25535579 |
| synthetic 1844 | threshold | 2 | 2 | 6 | 0/3 | 0/0 | 0.38335383 |
| synthetic 1853 | threshold | 3 | 2 | 8 | 0/3/0 | 0/0/0 | 0.18177665 |
| synthetic 1856 | threshold | 1 | 1 | 9 | 2 | 0 | 0.43604539 |
| synthetic 1860 | arbitrary | 3 | 5 | 3 | 0/0/2 | 0/0/0 | 0.16352349 |
| synthetic 1862 | threshold | 3 | 1 | 5 | 0/4/0 | 0/1/0 | 0.42497983 |
| synthetic 1868 | threshold | 4 | 5 | 12 | 3/5/1/3 | 3/4/5/0 | 0.08459236 |
| synthetic 1869 | arbitrary | 4 | 1 | 6 | 4/0/1/1 | 1/0/1/1 | 0.10242294 |
| synthetic 1871 | threshold | 2 | 5 | 3 | 2/0 | 0/0 | 0.04377105 |
| synthetic 1883 | threshold | 3 | 2 | 4 | 0/0/2 | 0/0/0 | 0.13606845 |
| synthetic 1884 | arbitrary | 3 | 5 | 11 | 5/1/5 | 1/1/0 | 0.16083126 |
| synthetic 1887 | arbitrary | 3 | 1 | 6 | 2/2/2 | 0/2/0 | 0.85125209 |
| synthetic 1889 | threshold | 2 | 10 | 7 | 3/4 | 5/2 | 0.08962362 |
| synthetic 1890 | arbitrary | 2 | 2 | 4 | 2/2 | 2/0 | 0.33395990 |
| synthetic 1892 | threshold | 2 | 1 | 6 | 2/3 | 0/0 | 0.68222949 |
| synthetic 1895 | threshold | 4 | 2 | 5 | 0/0/0/3 | 0/0/0/0 | 0.13132472 |
| synthetic 1901 | threshold | 5 | 2 | 10 | 4/0/3/0/2 | 0/0/0/2/0 | 0.77037009 |
| synthetic 1908 | arbitrary | 3 | 2 | 4 | 2/0/2 | 2/0/0 | 0.13009750 |
| synthetic 1911 | arbitrary | 4 | 1 | 11 | 0/0/2/3 | 0/0/2/1 | 0.50741069 |
| synthetic 1916 | threshold | 2 | 5 | 11 | 5/0 | 0/0 | 0.00024143 |
| synthetic 1922 | threshold | 3 | 2 | 9 | 3/5/0 | 0/0/0 | 0.14404319 |
| synthetic 1929 | arbitrary | 1 | 2 | 12 | 2 | 0 | 0.31774492 |
| synthetic 1931 | threshold | 3 | 10 | 12 | 5/3/4 | 3/4/5 | 0.01125266 |
| synthetic 1934 | threshold | 2 | 1 | 5 | 3/2 | 0/0 | 0.41724027 |
| synthetic 1941 | arbitrary | 4 | 5 | 9 | 3/0/2/4 | 0/0/0/0 | 0.80753147 |
| synthetic 1943 | threshold | 5 | 1 | 12 | 4/0/2/4/2 | 0/0/0/1/0 | 1.02114159 |
| synthetic 1946 | threshold | 3 | 1 | 2 | 0/0/2 | 1/0/1 | 0.30654364 |
| synthetic 1952 | threshold | 4 | 10 | 9 | 0/0/2/0 | 0/0/0/0 | 0.00132730 |
| synthetic 1955 | threshold | 2 | 1 | 7 | 0/4 | 0/0 | 0.32803540 |
| synthetic 1956 | arbitrary | 5 | 1 | 4 | 1/2/0/0/0 | 1/0/0/0/0 | 0.20219159 |
| synthetic 1958 | threshold | 3 | 1 | 9 | 0/3/5 | 0/0/0 | 0.18044703 |
| synthetic 1959 | arbitrary | 2 | 1 | 7 | 3/1 | 1/1 | 0.11484545 |
| synthetic 1961 | threshold | 5 | 2 | 9 | 0/0/4/0/5 | 0/2/0/5/2 | 0.49884459 |
| synthetic 1962 | arbitrary | 2 | 5 | 9 | 3/4 | 0/0 | 0.66215630 |
| synthetic 1976 | threshold | 3 | 1 | 12 | 3/5/4 | 5/3/4 | 0.18989840 |
| synthetic 1979 | threshold | 3 | 1 | 6 | 3/3/0 | 0/0/0 | 0.48645528 |
| synthetic 1988 | threshold | 3 | 2 | 10 | 0/4/2 | 0/0/0 | 0.20893480 |
| synthetic 1992 | arbitrary | 5 | 2 | 8 | 2/0/0/0/0 | 0/0/0/0/0 | 0.35256790 |
| synthetic 1994 | threshold | 4 | 1 | 11 | 4/2/5/0 | 5/4/2/0 | 0.40934948 |
