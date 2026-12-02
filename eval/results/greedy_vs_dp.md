# Greedy versus the DP (v3)

Greedy (marginal allocation, Fox 1966) adds one hour at a time to the course whose next hour raises expected utility most and stops when no single hour helps; the DP (Bellman 1957) is exact. This file counts how often greedy finds the DP's optimum and how much EU it loses when it does not. Loss = DP EU minus greedy EU; a loss within 1e-09 is a tie and counts as 0. Greedy is a comparison only: it never chooses a plan (invariant 5k).

Simulated students and synthetic instances only. The three sources are reported separately and are never pooled into one rate. Regenerate with `python -m bsp_eval.greedy_report --out eval/results/greedy_vs_dp.md`; `eval/tests/test_greedy_report.py` regenerates it and compares. Nothing here changes a persona, scenario, constant or table.

## Summary

Every number below is computed from the per-instance rows further down.

| Group | Instances | Greedy optimal | Optimality rate | Average loss, all instances | Average loss, where greedy loses | Worst loss |
| --- | --- | --- | --- | --- | --- | --- |
| A: Simulated runs (night and on-demand), 4 weeks x 3 seeds | 143 | 121 | 84.6% | 0.00075652 | 0.00491739 | 0.03125359 |
| B: Named scenarios | 46 | 46 | 100.0% | 0.00000000 | 0.00000000 | 0.00000000 |
| C: Synthetic random instances (stress test of the solver, not model behaviour) | 2000 | 1317 | 65.8% | 0.11319336 | 0.33145933 | 1.51908021 |

- **Model-based sources (A and B).** Greedy found the DP's optimum on 121 of 143 simulated runs (A) and on 46 of 46 named scenarios (B). Where it lost, the largest loss was 0.03125359 EU (advanced seed 2 day 6 night); that is 2.63% of the DP plan's EU. These are the rates as found; nothing was tuned to move them.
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

advanced seed 2 day 6 night: lambda 0.4, H = 6 h. Loss 0.03125359 EU.

```
course    hours  P(final>=t)  E[stress next]       EU
MATH 101      0       0.5857          0.5295   0.3739
MATH 101      1       0.5866          0.5322   0.3737
MATH 101      2       0.5996          0.5349   0.3856
MATH 101      3       0.6086          0.5375   0.3936
MATH 101      4       0.6150          0.5384   0.3996
MATH 101      5       0.6195          0.5384   0.4041  <- chosen
ECON 101      0       0.7653          0.5295   0.5535
ECON 101      1       0.7838          0.5322   0.5709  <- chosen
ECON 101      2       0.7838          0.5349   0.5698
ECON 101      3       0.7838          0.5375   0.5687
ECON 101      4       0.7838          0.5384   0.5684
ECON 101      5       0.7838          0.5384   0.5684
plan: 6 h in total, E[stress next] 0.5384, EU 1.1878
```

- DP plan: MATH 101 5 h, ECON 101 1 h (6 h), EU 1.1878
- Greedy plan: MATH 101 0 h, ECON 101 1 h (1 h), EU 1.1566

Greedy stopped at 1 h because the best next hour, MATH 101 from 0 to 1 h, changes EU by -0.0002 (P(final>=t) +0.0009 against a stress cost of 0.0011), so no single hour looked worth taking. The DP went past it to MATH 101 5 h, ECON 101 1 h (6 h): MATH 101 from 0 h to 5 h (P(final>=t) 0.5857 to 0.6195). Its EU is 1.1878 (P sum 1.4032 less stress cost 0.2154) against greedy's 1.1566 (P sum 1.3695 less stress cost 0.2129), a gain of 0.0313 that no single one-hour step shows.

## Source C by kind of p row

Synthetic. Every course of an instance has p rows of one kind. Concave rows have gains per hour that shrink, so Fox's result says greedy is exact; threshold-shaped rows are nearly flat and then jump; arbitrary rows are random and non-monotone.

| Group | Instances | Greedy optimal | Optimality rate | Average loss, all instances | Average loss, where greedy loses | Worst loss |
| --- | --- | --- | --- | --- | --- | --- |
| concave (diminishing returns) | 667 | 667 | 100.0% | 0.00000000 | 0.00000000 | 0.00000000 |
| threshold-shaped (a late jump) | 667 | 270 | 40.5% | 0.21438349 | 0.36018586 | 1.51908021 |
| arbitrary non-monotone | 666 | 380 | 57.1% | 0.12521462 | 0.29158370 | 1.23591703 |

## Source A by simulated week

| Group | Instances | Greedy optimal | Optimality rate | Average loss, all instances | Average loss, where greedy loses | Worst loss |
| --- | --- | --- | --- | --- | --- | --- |
| struggling seed 0 | 13 | 13 | 100.0% | 0.00000000 | 0.00000000 | 0.00000000 |
| struggling seed 1 | 13 | 13 | 100.0% | 0.00000000 | 0.00000000 | 0.00000000 |
| struggling seed 2 | 12 | 7 | 58.3% | 0.00035616 | 0.00085479 | 0.00085479 |
| typical seed 0 | 13 | 13 | 100.0% | 0.00000000 | 0.00000000 | 0.00000000 |
| typical seed 1 | 13 | 13 | 100.0% | 0.00000000 | 0.00000000 | 0.00000000 |
| typical seed 2 | 11 | 9 | 81.8% | 0.00027358 | 0.00150468 | 0.00150468 |
| advanced seed 0 | 12 | 12 | 100.0% | 0.00000000 | 0.00000000 | 0.00000000 |
| advanced seed 1 | 11 | 11 | 100.0% | 0.00000000 | 0.00000000 | 0.00000000 |
| advanced seed 2 | 11 | 8 | 72.7% | 0.00794128 | 0.02911804 | 0.03125359 |
| rest-week seed 0 | 10 | 6 | 60.0% | 0.00033275 | 0.00083189 | 0.00083189 |
| rest-week seed 1 | 13 | 8 | 61.5% | 0.00056515 | 0.00146938 | 0.00197134 |
| rest-week seed 2 | 11 | 8 | 72.7% | 0.00026098 | 0.00095691 | 0.00113004 |

## Source A rows: every simulated run

| Run | Courses | lambda | H | DP hours | Greedy hours | Greedy optimal | Loss |
| --- | --- | --- | --- | --- | --- | --- | --- |
| struggling seed 0 day 1 night | MATH 100, CHEM 121, ECON 101 | 0.4 | 6 | 0/3/3 | 0/3/3 | yes | 0.00000000 |
| struggling seed 0 day 1 on-demand | MATH 100, CHEM 121, ECON 101 | 0.4 | 6 | 0/3/3 | 0/3/3 | yes | 0.00000000 |
| struggling seed 0 day 2 night | MATH 100, CHEM 121, ECON 101 | 0.4 | 6 | 0/3/3 | 0/3/3 | yes | 0.00000000 |
| struggling seed 0 day 2 on-demand | MATH 100, CHEM 121, ECON 101 | 0.4 | 6 | 0/3/3 | 0/3/3 | yes | 0.00000000 |
| struggling seed 0 day 3 night | MATH 100, CHEM 121, ECON 101 | 0.4 | 6 | 0/2/4 | 0/2/4 | yes | 0.00000000 |
| struggling seed 0 day 3 on-demand | MATH 100, CHEM 121, ECON 101 | 0.4 | 6 | 0/2/4 | 0/2/4 | yes | 0.00000000 |
| struggling seed 0 day 4 night | MATH 100, CHEM 121, ECON 101 | 0.4 | 6 | 0/3/3 | 0/3/3 | yes | 0.00000000 |
| struggling seed 0 day 4 on-demand | MATH 100, CHEM 121, ECON 101 | 0.4 | 6 | 0/3/3 | 0/3/3 | yes | 0.00000000 |
| struggling seed 0 day 5 night | MATH 100, CHEM 121, ECON 101 | 0.4 | 6 | 0/3/3 | 0/3/3 | yes | 0.00000000 |
| struggling seed 0 day 5 on-demand | MATH 100, CHEM 121, ECON 101 | 0.4 | 6 | 0/3/3 | 0/3/3 | yes | 0.00000000 |
| struggling seed 0 day 6 night | MATH 100, CHEM 121, ECON 101 | 0.4 | 6 | 0/3/3 | 0/3/3 | yes | 0.00000000 |
| struggling seed 0 day 7 night | MATH 100, CHEM 121, ECON 101 | 0.4 | 6 | 0/4/1 | 0/4/1 | yes | 0.00000000 |
| struggling seed 0 day 7 on-demand | MATH 100, CHEM 121, ECON 101 | 0.4 | 6 | 0/1/1 | 0/1/1 | yes | 0.00000000 |
| struggling seed 1 day 1 night | MATH 100, CHEM 121, ECON 101 | 0.4 | 6 | 0/3/3 | 0/3/3 | yes | 0.00000000 |
| struggling seed 1 day 1 on-demand | MATH 100, CHEM 121, ECON 101 | 0.4 | 6 | 1/3/2 | 1/3/2 | yes | 0.00000000 |
| struggling seed 1 day 2 night | MATH 100, CHEM 121, ECON 101 | 0.4 | 6 | 0/3/3 | 0/3/3 | yes | 0.00000000 |
| struggling seed 1 day 2 on-demand | MATH 100, CHEM 121, ECON 101 | 0.4 | 6 | 0/3/3 | 0/3/3 | yes | 0.00000000 |
| struggling seed 1 day 3 night | MATH 100, CHEM 121, ECON 101 | 0.4 | 6 | 0/3/3 | 0/3/3 | yes | 0.00000000 |
| struggling seed 1 day 3 on-demand | MATH 100, CHEM 121, ECON 101 | 0.4 | 6 | 0/3/3 | 0/3/3 | yes | 0.00000000 |
| struggling seed 1 day 4 night | MATH 100, CHEM 121, ECON 101 | 0.4 | 6 | 0/3/3 | 0/3/3 | yes | 0.00000000 |
| struggling seed 1 day 4 on-demand | MATH 100, CHEM 121, ECON 101 | 0.4 | 6 | 0/3/3 | 0/3/3 | yes | 0.00000000 |
| struggling seed 1 day 5 night | MATH 100, CHEM 121, ECON 101 | 0.4 | 6 | 0/3/3 | 0/3/3 | yes | 0.00000000 |
| struggling seed 1 day 5 on-demand | MATH 100, CHEM 121, ECON 101 | 0.4 | 6 | 0/3/3 | 0/3/3 | yes | 0.00000000 |
| struggling seed 1 day 6 night | MATH 100, CHEM 121, ECON 101 | 0.4 | 6 | 0/3/3 | 0/3/3 | yes | 0.00000000 |
| struggling seed 1 day 7 night | MATH 100, CHEM 121, ECON 101 | 0.4 | 6 | 0/3/3 | 0/3/3 | yes | 0.00000000 |
| struggling seed 1 day 7 on-demand | MATH 100, CHEM 121, ECON 101 | 0.4 | 6 | 0/3/3 | 0/3/3 | yes | 0.00000000 |
| struggling seed 2 day 1 night | MATH 100, CHEM 121, ECON 101 | 0.4 | 6 | 0/3/3 | 0/3/3 | yes | 0.00000000 |
| struggling seed 2 day 1 on-demand | MATH 100, CHEM 121, ECON 101 | 0.4 | 6 | 0/4/2 | 0/4/2 | yes | 0.00000000 |
| struggling seed 2 day 2 night | MATH 100, CHEM 121, ECON 101 | 0.4 | 6 | 0/3/3 | 0/3/3 | yes | 0.00000000 |
| struggling seed 2 day 3 night | MATH 100, CHEM 121, ECON 101 | 0.4 | 6 | 0/2/4 | 0/3/3 | no | 0.00085479 |
| struggling seed 2 day 3 on-demand | MATH 100, CHEM 121, ECON 101 | 0.4 | 6 | 0/2/4 | 0/3/3 | no | 0.00085479 |
| struggling seed 2 day 4 night | MATH 100, CHEM 121, ECON 101 | 0.4 | 6 | 0/2/4 | 0/3/3 | no | 0.00085479 |
| struggling seed 2 day 4 on-demand | MATH 100, CHEM 121, ECON 101 | 0.4 | 6 | 0/2/4 | 0/3/3 | no | 0.00085479 |
| struggling seed 2 day 5 night | MATH 100, CHEM 121, ECON 101 | 0.4 | 6 | 0/2/4 | 0/3/3 | no | 0.00085479 |
| struggling seed 2 day 6 night | MATH 100, CHEM 121, ECON 101 | 0.4 | 6 | 0/3/3 | 0/3/3 | yes | 0.00000000 |
| struggling seed 2 day 6 on-demand | MATH 100, CHEM 121, ECON 101 | 0.4 | 6 | 0/3/3 | 0/3/3 | yes | 0.00000000 |
| struggling seed 2 day 7 night | MATH 100, CHEM 121, ECON 101 | 0.4 | 6 | 0/3/3 | 0/3/3 | yes | 0.00000000 |
| struggling seed 2 day 7 on-demand | MATH 100, CHEM 121, ECON 101 | 0.4 | 6 | 0/3/3 | 0/3/3 | yes | 0.00000000 |
| typical seed 0 day 1 night | MATH 200, COSC 111, MATH 221 | 0.4 | 5 | 2/2/1 | 2/2/1 | yes | 0.00000000 |
| typical seed 0 day 1 on-demand | MATH 200, COSC 111, MATH 221 | 0.4 | 5 | 2/2/1 | 2/2/1 | yes | 0.00000000 |
| typical seed 0 day 2 night | MATH 200, COSC 111, MATH 221 | 0.4 | 5 | 2/2/1 | 2/2/1 | yes | 0.00000000 |
| typical seed 0 day 2 on-demand | MATH 200, COSC 111, MATH 221 | 0.4 | 5 | 2/2/1 | 2/2/1 | yes | 0.00000000 |
| typical seed 0 day 3 night | MATH 200, COSC 111, MATH 221 | 0.4 | 5 | 2/2/1 | 2/2/1 | yes | 0.00000000 |
| typical seed 0 day 3 on-demand | MATH 200, COSC 111, MATH 221 | 0.4 | 5 | 2/2/1 | 2/2/1 | yes | 0.00000000 |
| typical seed 0 day 4 night | MATH 200, COSC 111, MATH 221 | 0.4 | 5 | 3/1/1 | 3/1/1 | yes | 0.00000000 |
| typical seed 0 day 4 on-demand | MATH 200, COSC 111, MATH 221 | 0.4 | 5 | 3/1/1 | 3/1/1 | yes | 0.00000000 |
| typical seed 0 day 5 night | MATH 200, COSC 111, MATH 221 | 0.4 | 5 | 2/3/0 | 2/3/0 | yes | 0.00000000 |
| typical seed 0 day 5 on-demand | MATH 200, COSC 111, MATH 221 | 0.4 | 5 | 2/3/0 | 2/3/0 | yes | 0.00000000 |
| typical seed 0 day 6 night | MATH 200, COSC 111, MATH 221 | 0.4 | 5 | 0/1/4 | 0/1/4 | yes | 0.00000000 |
| typical seed 0 day 7 night | MATH 200, COSC 111, MATH 221 | 0.4 | 5 | 0/1/4 | 0/1/4 | yes | 0.00000000 |
| typical seed 0 day 7 on-demand | MATH 200, COSC 111, MATH 221 | 0.4 | 5 | 0/1/4 | 0/1/4 | yes | 0.00000000 |
| typical seed 1 day 1 night | MATH 200, COSC 111, MATH 221 | 0.4 | 5 | 2/2/1 | 2/2/1 | yes | 0.00000000 |
| typical seed 1 day 1 on-demand | MATH 200, COSC 111, MATH 221 | 0.4 | 5 | 2/2/1 | 2/2/1 | yes | 0.00000000 |
| typical seed 1 day 2 night | MATH 200, COSC 111, MATH 221 | 0.4 | 5 | 3/2/0 | 3/2/0 | yes | 0.00000000 |
| typical seed 1 day 2 on-demand | MATH 200, COSC 111, MATH 221 | 0.4 | 5 | 2/2/1 | 2/2/1 | yes | 0.00000000 |
| typical seed 1 day 3 night | MATH 200, COSC 111, MATH 221 | 0.4 | 5 | 2/3/0 | 2/3/0 | yes | 0.00000000 |
| typical seed 1 day 3 on-demand | MATH 200, COSC 111, MATH 221 | 0.4 | 5 | 2/3/0 | 2/3/0 | yes | 0.00000000 |
| typical seed 1 day 4 night | MATH 200, COSC 111, MATH 221 | 0.4 | 5 | 1/1/3 | 1/1/3 | yes | 0.00000000 |
| typical seed 1 day 5 night | MATH 200, COSC 111, MATH 221 | 0.4 | 5 | 1/1/3 | 1/1/3 | yes | 0.00000000 |
| typical seed 1 day 5 on-demand | MATH 200, COSC 111, MATH 221 | 0.4 | 5 | 1/1/3 | 1/1/3 | yes | 0.00000000 |
| typical seed 1 day 6 night | MATH 200, COSC 111, MATH 221 | 0.4 | 5 | 2/1/2 | 2/1/2 | yes | 0.00000000 |
| typical seed 1 day 6 on-demand | MATH 200, COSC 111, MATH 221 | 0.4 | 5 | 2/1/2 | 2/1/2 | yes | 0.00000000 |
| typical seed 1 day 7 night | MATH 200, COSC 111, MATH 221 | 0.4 | 5 | 2/1/2 | 2/1/2 | yes | 0.00000000 |
| typical seed 1 day 7 on-demand | MATH 200, COSC 111, MATH 221 | 0.4 | 5 | 2/0/3 | 2/0/3 | yes | 0.00000000 |
| typical seed 2 day 1 night | MATH 200, COSC 111, MATH 221 | 0.4 | 5 | 2/2/1 | 2/2/1 | yes | 0.00000000 |
| typical seed 2 day 1 on-demand | MATH 200, COSC 111, MATH 221 | 0.4 | 5 | 2/2/1 | 2/2/1 | yes | 0.00000000 |
| typical seed 2 day 2 night | MATH 200, COSC 111, MATH 221 | 0.4 | 5 | 3/2/0 | 3/2/0 | yes | 0.00000000 |
| typical seed 2 day 3 night | MATH 200, COSC 111, MATH 221 | 0.4 | 5 | 3/2/0 | 3/2/0 | yes | 0.00000000 |
| typical seed 2 day 3 on-demand | MATH 200, COSC 111, MATH 221 | 0.4 | 5 | 3/2/0 | 3/2/0 | yes | 0.00000000 |
| typical seed 2 day 4 night | MATH 200, COSC 111, MATH 221 | 0.4 | 5 | 3/2/0 | 3/2/0 | yes | 0.00000000 |
| typical seed 2 day 5 night | MATH 200, COSC 111, MATH 221 | 0.4 | 5 | 3/2/0 | 3/2/0 | yes | 0.00000000 |
| typical seed 2 day 5 on-demand | MATH 200, COSC 111, MATH 221 | 0.4 | 5 | 3/2/0 | 3/2/0 | yes | 0.00000000 |
| typical seed 2 day 6 night | MATH 200, COSC 111, MATH 221 | 0.4 | 5 | 0/2/3 | 0/3/2 | no | 0.00150468 |
| typical seed 2 day 7 night | MATH 200, COSC 111, MATH 221 | 0.4 | 5 | 0/2/3 | 0/3/2 | no | 0.00150468 |
| typical seed 2 day 7 on-demand | MATH 200, COSC 111, MATH 221 | 0.4 | 5 | 0/3/2 | 0/3/2 | yes | 0.00000000 |
| advanced seed 0 day 1 night | MATH 101, ECON 101 | 0.4 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| advanced seed 0 day 1 on-demand | MATH 101, ECON 101 | 0.4 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| advanced seed 0 day 2 night | MATH 101, ECON 101 | 0.4 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| advanced seed 0 day 3 night | MATH 101, ECON 101 | 0.4 | 6 | 1/3 | 1/3 | yes | 0.00000000 |
| advanced seed 0 day 3 on-demand | MATH 101, ECON 101 | 0.4 | 6 | 1/3 | 1/3 | yes | 0.00000000 |
| advanced seed 0 day 4 night | MATH 101, ECON 101 | 0.4 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| advanced seed 0 day 4 on-demand | MATH 101, ECON 101 | 0.4 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| advanced seed 0 day 5 night | MATH 101, ECON 101 | 0.4 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| advanced seed 0 day 6 night | MATH 101, ECON 101 | 0.4 | 6 | 2/1 | 2/1 | yes | 0.00000000 |
| advanced seed 0 day 6 on-demand | MATH 101, ECON 101 | 0.4 | 6 | 3/1 | 3/1 | yes | 0.00000000 |
| advanced seed 0 day 7 night | MATH 101, ECON 101 | 0.4 | 6 | 2/1 | 2/1 | yes | 0.00000000 |
| advanced seed 0 day 7 on-demand | MATH 101, ECON 101 | 0.4 | 6 | 2/1 | 2/1 | yes | 0.00000000 |
| advanced seed 1 day 1 night | MATH 101, ECON 101 | 0.4 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| advanced seed 1 day 1 on-demand | MATH 101, ECON 101 | 0.4 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| advanced seed 1 day 2 night | MATH 101, ECON 101 | 0.4 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| advanced seed 1 day 2 on-demand | MATH 101, ECON 101 | 0.4 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| advanced seed 1 day 3 night | MATH 101, ECON 101 | 0.4 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| advanced seed 1 day 4 night | MATH 101, ECON 101 | 0.4 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| advanced seed 1 day 5 night | MATH 101, ECON 101 | 0.4 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| advanced seed 1 day 5 on-demand | MATH 101, ECON 101 | 0.4 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| advanced seed 1 day 6 night | MATH 101, ECON 101 | 0.4 | 6 | 2/1 | 2/1 | yes | 0.00000000 |
| advanced seed 1 day 7 night | MATH 101, ECON 101 | 0.4 | 6 | 2/1 | 2/1 | yes | 0.00000000 |
| advanced seed 1 day 7 on-demand | MATH 101, ECON 101 | 0.4 | 6 | 2/1 | 2/1 | yes | 0.00000000 |
| advanced seed 2 day 1 night | MATH 101, ECON 101 | 0.4 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| advanced seed 2 day 1 on-demand | MATH 101, ECON 101 | 0.4 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| advanced seed 2 day 2 night | MATH 101, ECON 101 | 0.4 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| advanced seed 2 day 2 on-demand | MATH 101, ECON 101 | 0.4 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| advanced seed 2 day 3 night | MATH 101, ECON 101 | 0.4 | 6 | 4/1 | 4/1 | yes | 0.00000000 |
| advanced seed 2 day 4 night | MATH 101, ECON 101 | 0.4 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| advanced seed 2 day 5 night | MATH 101, ECON 101 | 0.4 | 6 | 4/1 | 4/1 | yes | 0.00000000 |
| advanced seed 2 day 6 night | MATH 101, ECON 101 | 0.4 | 6 | 5/1 | 0/1 | no | 0.03125359 |
| advanced seed 2 day 6 on-demand | MATH 101, ECON 101 | 0.4 | 6 | 5/1 | 5/1 | yes | 0.00000000 |
| advanced seed 2 day 7 night | MATH 101, ECON 101 | 0.4 | 6 | 5/1 | 0/1 | no | 0.03053959 |
| advanced seed 2 day 7 on-demand | MATH 101, ECON 101 | 0.4 | 6 | 5/1 | 0/1 | no | 0.02556094 |
| rest-week seed 0 day 1 night | ECON 101, MATH 101 | 0.4 | 6 | 3/3 | 0/3 | no | 0.00083189 |
| rest-week seed 0 day 1 on-demand | ECON 101, MATH 101 | 0.4 | 6 | 3/3 | 0/3 | no | 0.00083189 |
| rest-week seed 0 day 2 night | ECON 101, MATH 101 | 0.4 | 6 | 3/3 | 0/3 | no | 0.00083189 |
| rest-week seed 0 day 3 night | ECON 101, MATH 101 | 0.4 | 6 | 3/3 | 0/3 | no | 0.00083189 |
| rest-week seed 0 day 4 night | ECON 101, MATH 101 | 0.4 | 6 | 0/1 | 0/1 | yes | 0.00000000 |
| rest-week seed 0 day 4 on-demand | ECON 101, MATH 101 | 0.4 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 0 day 5 night | ECON 101, MATH 101 | 0.4 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 0 day 6 night | ECON 101, MATH 101 | 0.4 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 0 day 7 night | ECON 101, MATH 101 | 0.4 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 0 day 7 on-demand | ECON 101, MATH 101 | 0.4 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 1 day 1 night | ECON 101, MATH 101 | 0.4 | 6 | 3/3 | 0/3 | no | 0.00083189 |
| rest-week seed 1 day 1 on-demand | ECON 101, MATH 101 | 0.4 | 6 | 3/3 | 0/3 | no | 0.00174047 |
| rest-week seed 1 day 2 night | ECON 101, MATH 101 | 0.4 | 6 | 3/3 | 0/3 | no | 0.00083189 |
| rest-week seed 1 day 2 on-demand | ECON 101, MATH 101 | 0.4 | 6 | 3/3 | 1/3 | no | 0.00197134 |
| rest-week seed 1 day 3 night | ECON 101, MATH 101 | 0.4 | 6 | 3/3 | 1/3 | no | 0.00197134 |
| rest-week seed 1 day 4 night | ECON 101, MATH 101 | 0.4 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| rest-week seed 1 day 4 on-demand | ECON 101, MATH 101 | 0.4 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 1 day 5 night | ECON 101, MATH 101 | 0.4 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 1 day 5 on-demand | ECON 101, MATH 101 | 0.4 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 1 day 6 night | ECON 101, MATH 101 | 0.4 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 1 day 6 on-demand | ECON 101, MATH 101 | 0.4 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 1 day 7 night | ECON 101, MATH 101 | 0.4 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 1 day 7 on-demand | ECON 101, MATH 101 | 0.4 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 2 day 1 night | ECON 101, MATH 101 | 0.4 | 6 | 3/3 | 0/3 | no | 0.00083189 |
| rest-week seed 2 day 1 on-demand | ECON 101, MATH 101 | 0.4 | 6 | 3/3 | 3/3 | yes | 0.00000000 |
| rest-week seed 2 day 2 night | ECON 101, MATH 101 | 0.4 | 6 | 3/3 | 0/3 | no | 0.00113004 |
| rest-week seed 2 day 2 on-demand | ECON 101, MATH 101 | 0.4 | 6 | 0/3 | 0/3 | yes | 0.00000000 |
| rest-week seed 2 day 3 night | ECON 101, MATH 101 | 0.4 | 6 | 2/4 | 0/3 | no | 0.00090881 |
| rest-week seed 2 day 4 night | ECON 101, MATH 101 | 0.4 | 6 | 0/1 | 0/1 | yes | 0.00000000 |
| rest-week seed 2 day 4 on-demand | ECON 101, MATH 101 | 0.4 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 2 day 5 night | ECON 101, MATH 101 | 0.4 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 2 day 6 night | ECON 101, MATH 101 | 0.4 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 2 day 7 night | ECON 101, MATH 101 | 0.4 | 6 | 0/0 | 0/0 | yes | 0.00000000 |
| rest-week seed 2 day 7 on-demand | ECON 101, MATH 101 | 0.4 | 6 | 0/0 | 0/0 | yes | 0.00000000 |

## Source B rows: the named scenarios

| Scenario | Courses | lambda | H | DP hours | Greedy hours | Greedy optimal | Loss |
| --- | --- | --- | --- | --- | --- | --- | --- |
| persona-struggling | MATH 100, CHEM 121, ECON 101 | 0.4 | 6 | 0/3/3 | 0/3/3 | yes | 0.00000000 |
| persona-typical | MATH 200, COSC 111, MATH 221 | 0.4 | 5 | 2/2/1 | 2/2/1 | yes | 0.00000000 |
| persona-advanced | MATH 101, ECON 101 | 0.4 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| lambda-struggling-grades | MATH 100, CHEM 121, ECON 101 | 0.1 | 6 | 0/3/3 | 0/3/3 | yes | 0.00000000 |
| lambda-struggling-balanced | MATH 100, CHEM 121, ECON 101 | 0.4 | 6 | 0/3/3 | 0/3/3 | yes | 0.00000000 |
| lambda-struggling-wellbeing | MATH 100, CHEM 121, ECON 101 | 1 | 6 | 0/3/3 | 0/3/3 | yes | 0.00000000 |
| lambda-typical-grades | MATH 200, COSC 111, MATH 221 | 0.1 | 5 | 2/2/1 | 2/2/1 | yes | 0.00000000 |
| lambda-typical-balanced | MATH 200, COSC 111, MATH 221 | 0.4 | 5 | 2/2/1 | 2/2/1 | yes | 0.00000000 |
| lambda-typical-wellbeing | MATH 200, COSC 111, MATH 221 | 1 | 5 | 2/2/1 | 2/2/1 | yes | 0.00000000 |
| lambda-advanced-grades | MATH 101, ECON 101 | 0.1 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| lambda-advanced-balanced | MATH 101, ECON 101 | 0.4 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| lambda-advanced-wellbeing | MATH 101, ECON 101 | 1 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| difficulty-struggling-easy-all | MATH 100, CHEM 121, ECON 101 | 0.4 | 6 | 0/3/3 | 0/3/3 | yes | 0.00000000 |
| difficulty-struggling-easy-graded | MATH 100, CHEM 121, ECON 101 | 0.4 | 6 | 0/3/3 | 0/3/3 | yes | 0.00000000 |
| difficulty-struggling-easy-ungraded | MATH 100, CHEM 121, ECON 101 | 0.4 | 6 | 0/3/3 | 0/3/3 | yes | 0.00000000 |
| difficulty-struggling-hard-all | MATH 100, CHEM 121, ECON 101 | 0.4 | 6 | 0/3/3 | 0/3/3 | yes | 0.00000000 |
| difficulty-struggling-hard-graded | MATH 100, CHEM 121, ECON 101 | 0.4 | 6 | 0/3/3 | 0/3/3 | yes | 0.00000000 |
| difficulty-struggling-hard-ungraded | MATH 100, CHEM 121, ECON 101 | 0.4 | 6 | 0/3/3 | 0/3/3 | yes | 0.00000000 |
| difficulty-typical-easy-all | MATH 200, COSC 111, MATH 221 | 0.4 | 5 | 2/2/1 | 2/2/1 | yes | 0.00000000 |
| difficulty-typical-easy-graded | MATH 200, COSC 111, MATH 221 | 0.4 | 5 | 2/2/1 | 2/2/1 | yes | 0.00000000 |
| difficulty-typical-easy-ungraded | MATH 200, COSC 111, MATH 221 | 0.4 | 5 | 2/2/1 | 2/2/1 | yes | 0.00000000 |
| difficulty-typical-hard-all | MATH 200, COSC 111, MATH 221 | 0.4 | 5 | 2/2/1 | 2/2/1 | yes | 0.00000000 |
| difficulty-typical-hard-graded | MATH 200, COSC 111, MATH 221 | 0.4 | 5 | 2/2/1 | 2/2/1 | yes | 0.00000000 |
| difficulty-typical-hard-ungraded | MATH 200, COSC 111, MATH 221 | 0.4 | 5 | 2/2/1 | 2/2/1 | yes | 0.00000000 |
| difficulty-advanced-easy-all | MATH 101, ECON 101 | 0.4 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| difficulty-advanced-easy-graded | MATH 101, ECON 101 | 0.4 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| difficulty-advanced-easy-ungraded | MATH 101, ECON 101 | 0.4 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| difficulty-advanced-hard-all | MATH 101, ECON 101 | 0.4 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| difficulty-advanced-hard-graded | MATH 101, ECON 101 | 0.4 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| difficulty-advanced-hard-ungraded | MATH 101, ECON 101 | 0.4 | 6 | 1/1 | 1/1 | yes | 0.00000000 |
| days-left-struggling-gt7 | MATH 100 | 0.4 | 6 | 5 | 5 | yes | 0.00000000 |
| days-left-struggling-d3_7 | MATH 100 | 0.4 | 6 | 5 | 5 | yes | 0.00000000 |
| days-left-struggling-le2 | MATH 100 | 0.4 | 6 | 5 | 5 | yes | 0.00000000 |
| days-left-typical-gt7 | MATH 200 | 0.4 | 5 | 3 | 3 | yes | 0.00000000 |
| days-left-typical-d3_7 | MATH 200 | 0.4 | 5 | 4 | 4 | yes | 0.00000000 |
| days-left-typical-le2 | MATH 200 | 0.4 | 5 | 5 | 5 | yes | 0.00000000 |
| days-left-advanced-gt7 | MATH 101 | 0.4 | 6 | 1 | 1 | yes | 0.00000000 |
| days-left-advanced-d3_7 | MATH 101 | 0.4 | 6 | 1 | 1 | yes | 0.00000000 |
| days-left-advanced-le2 | MATH 101 | 0.4 | 6 | 2 | 2 | yes | 0.00000000 |
| far-below-grades | MATH 100 | 0.1 | 6 | 5 | 5 | yes | 0.00000000 |
| far-below-balanced | MATH 100 | 0.4 | 6 | 2 | 2 | yes | 0.00000000 |
| far-below-wellbeing | MATH 100 | 1 | 6 | 0 | 0 | yes | 0.00000000 |
| unreachable-in-network-grades | MATH 100 | 0.1 | 6 | 0 | 0 | yes | 0.00000000 |
| unreachable-in-network-wellbeing | MATH 100 | 1 | 6 | 0 | 0 | yes | 0.00000000 |
| multi-course-mixed | MATH 101, MATH 200, CHEM 121 | 0.4 | 6 | 1/3/2 | 1/3/2 | yes | 0.00000000 |
| rest-day | ECON 101, MATH 101 | 0.4 | 6 | 0/0 | 0/0 | yes | 0.00000000 |

## Source C rows: the synthetic instances where greedy loses

683 of 2000 instances (seed 211); the other 1317 are optimal and are not listed. Hours are in course order.

| Instance | Kind | Courses | lambda | H | DP hours | Greedy hours | Loss |
| --- | --- | --- | --- | --- | --- | --- | --- |
| synthetic 2 | threshold | 5 | 0.4 | 10 | 4/2/0/0/4 | 1/0/0/1/0 | 0.86380138 |
| synthetic 3 | arbitrary | 2 | 0.1 | 5 | 1/3 | 1/0 | 0.02829877 |
| synthetic 5 | threshold | 1 | 5 | 10 | 2 | 0 | 0.02032289 |
| synthetic 8 | threshold | 3 | 0.4 | 3 | 3/0/0 | 2/1/0 | 0.00228757 |
| synthetic 11 | threshold | 1 | 2 | 7 | 2 | 0 | 0.05501616 |
| synthetic 15 | arbitrary | 4 | 1 | 10 | 4/2/4/0 | 2/0/1/1 | 1.23591703 |
| synthetic 17 | threshold | 2 | 1 | 5 | 0/4 | 0/0 | 0.35783690 |
| synthetic 20 | threshold | 2 | 1 | 3 | 0/2 | 0/0 | 0.11289326 |
| synthetic 27 | arbitrary | 3 | 0.4 | 9 | 0/0/5 | 0/0/0 | 0.47834104 |
| synthetic 32 | threshold | 4 | 2 | 7 | 0/3/0/4 | 2/0/1/4 | 0.24031153 |
| synthetic 39 | arbitrary | 3 | 2 | 7 | 2/0/1 | 0/0/1 | 0.44546883 |
| synthetic 42 | arbitrary | 3 | 0.4 | 12 | 4/2/5 | 1/0/0 | 0.56264337 |
| synthetic 44 | threshold | 5 | 5 | 4 | 0/0/0/2/0 | 0/0/0/0/0 | 0.09811671 |
| synthetic 45 | arbitrary | 4 | 0.1 | 3 | 0/0/2/1 | 0/1/0/1 | 0.29639303 |
| synthetic 50 | threshold | 4 | 0.4 | 8 | 3/2/3/0 | 0/3/0/0 | 0.54777284 |
| synthetic 51 | arbitrary | 1 | 10 | 2 | 2 | 0 | 0.00248303 |
| synthetic 56 | threshold | 5 | 1 | 6 | 0/0/4/2/0 | 0/1/1/2/2 | 0.44176482 |
| synthetic 57 | arbitrary | 5 | 0.1 | 4 | 0/1/0/0/3 | 0/2/0/0/1 | 0.07550494 |
| synthetic 60 | arbitrary | 2 | 0.4 | 7 | 2/5 | 0/1 | 0.56965037 |
| synthetic 65 | threshold | 5 | 0.4 | 10 | 0/2/3/2/2 | 0/0/1/0/0 | 1.51908021 |
| synthetic 68 | threshold | 2 | 2 | 2 | 0/2 | 0/0 | 0.47218853 |
| synthetic 69 | arbitrary | 4 | 1 | 12 | 0/1/0/3 | 0/1/0/0 | 0.53468492 |
| synthetic 71 | threshold | 1 | 2 | 11 | 5 | 0 | 0.31047131 |
| synthetic 74 | threshold | 4 | 2 | 9 | 3/4/0/2 | 0/0/0/2 | 0.31689245 |
| synthetic 77 | threshold | 4 | 0.1 | 3 | 0/3/0/0 | 2/1/0/0 | 0.37896472 |
| synthetic 80 | threshold | 3 | 0.1 | 7 | 3/1/3 | 0/4/3 | 0.34040977 |
| synthetic 81 | arbitrary | 3 | 0.1 | 7 | 3/0/3 | 0/0/1 | 0.06668760 |
| synthetic 83 | threshold | 1 | 2 | 6 | 3 | 0 | 0.37428213 |
| synthetic 86 | threshold | 2 | 5 | 10 | 2/0 | 0/0 | 0.11983937 |
| synthetic 89 | threshold | 3 | 5 | 12 | 0/2/2 | 0/0/0 | 0.25161146 |
| synthetic 90 | arbitrary | 3 | 0.4 | 12 | 3/1/2 | 0/1/0 | 0.48557261 |
| synthetic 93 | arbitrary | 3 | 10 | 3 | 3/0/0 | 0/0/0 | 0.11087371 |
| synthetic 95 | threshold | 1 | 5 | 10 | 2 | 0 | 0.34675730 |
| synthetic 96 | arbitrary | 4 | 2 | 6 | 1/0/3/0 | 1/0/0/0 | 0.31250240 |
| synthetic 102 | arbitrary | 3 | 5 | 12 | 2/1/0 | 0/1/0 | 0.42331215 |
| synthetic 104 | threshold | 5 | 2 | 9 | 2/2/3/0/2 | 0/0/0/0/0 | 0.69172809 |
| synthetic 105 | arbitrary | 4 | 0.4 | 11 | 5/0/2/2 | 1/0/0/2 | 0.51605779 |
| synthetic 107 | threshold | 5 | 5 | 10 | 0/2/0/0/0 | 0/0/0/0/0 | 0.08944774 |
| synthetic 110 | threshold | 1 | 0.4 | 5 | 4 | 1 | 0.30379004 |
| synthetic 111 | arbitrary | 1 | 0.4 | 7 | 4 | 2 | 0.00530003 |
| synthetic 113 | threshold | 1 | 1 | 2 | 2 | 0 | 0.08131560 |
| synthetic 116 | threshold | 3 | 2 | 9 | 0/5/3 | 0/0/0 | 0.53409639 |
| synthetic 117 | arbitrary | 4 | 5 | 9 | 0/4/0/1 | 0/0/1/1 | 0.12417969 |
| synthetic 119 | threshold | 3 | 5 | 9 | 0/3/0 | 0/0/0 | 0.16877840 |
| synthetic 122 | threshold | 5 | 0.1 | 6 | 4/0/0/0/2 | 0/4/0/0/2 | 0.14385219 |
| synthetic 123 | arbitrary | 2 | 1 | 6 | 2/0 | 0/0 | 0.02588337 |
| synthetic 126 | arbitrary | 4 | 0.1 | 10 | 4/1/0/5 | 2/1/0/2 | 0.55618835 |
| synthetic 128 | threshold | 5 | 1 | 3 | 0/0/0/3/0 | 0/0/0/0/0 | 0.39938875 |
| synthetic 129 | arbitrary | 3 | 0.1 | 7 | 1/5/1 | 2/1/1 | 0.10712804 |
| synthetic 131 | threshold | 3 | 1 | 8 | 3/4/1 | 3/0/5 | 0.08077895 |
| synthetic 132 | arbitrary | 3 | 2 | 9 | 5/1/3 | 1/1/0 | 0.42630317 |
| synthetic 135 | arbitrary | 3 | 10 | 12 | 0/3/1 | 0/1/1 | 0.04530290 |
| synthetic 137 | threshold | 3 | 2 | 7 | 5/2/0 | 1/5/1 | 0.29632167 |
| synthetic 138 | arbitrary | 2 | 5 | 8 | 2/0 | 0/0 | 0.10842003 |
| synthetic 140 | threshold | 5 | 0.1 | 6 | 4/0/0/0/2 | 0/5/0/0/1 | 0.39023762 |
| synthetic 141 | arbitrary | 2 | 1 | 6 | 1/4 | 1/2 | 0.33381964 |
| synthetic 146 | threshold | 3 | 1 | 12 | 3/0/4 | 0/0/0 | 0.24284127 |
| synthetic 152 | threshold | 3 | 0.1 | 3 | 1/0/2 | 2/1/0 | 0.44447771 |
| synthetic 153 | arbitrary | 3 | 0.4 | 3 | 0/2/1 | 0/0/2 | 0.01804729 |
| synthetic 156 | arbitrary | 4 | 0.1 | 9 | 0/3/4/0 | 0/0/0/0 | 0.66054957 |
| synthetic 158 | threshold | 5 | 0.4 | 5 | 0/0/3/2/0 | 0/0/1/3/0 | 0.39324618 |
| synthetic 159 | arbitrary | 5 | 0.1 | 3 | 3/0/0/0/0 | 0/0/0/1/1 | 0.02881745 |
| synthetic 161 | threshold | 3 | 0.1 | 4 | 4/0/0 | 1/0/3 | 0.30186729 |
| synthetic 168 | arbitrary | 4 | 0.1 | 5 | 2/0/2/1 | 2/2/0/1 | 0.35257681 |
| synthetic 170 | threshold | 3 | 1 | 11 | 5/4/0 | 0/0/0 | 0.29398400 |
| synthetic 171 | arbitrary | 2 | 0.4 | 9 | 1/2 | 1/0 | 0.15945412 |
| synthetic 173 | threshold | 4 | 0.4 | 7 | 0/5/2/0 | 1/0/0/3 | 0.40352676 |
| synthetic 174 | arbitrary | 4 | 10 | 5 | 0/1/4/0 | 0/1/1/0 | 0.38883787 |
| synthetic 180 | arbitrary | 1 | 1 | 12 | 4 | 2 | 0.03984326 |
| synthetic 182 | threshold | 2 | 2 | 7 | 5/2 | 3/4 | 0.42047998 |
| synthetic 183 | arbitrary | 4 | 0.1 | 12 | 5/1/1/2 | 0/1/1/0 | 0.51635770 |
| synthetic 188 | threshold | 5 | 2 | 10 | 2/0/0/5/3 | 3/1/1/0/5 | 0.27695407 |
| synthetic 194 | threshold | 1 | 2 | 5 | 4 | 0 | 0.11804655 |
| synthetic 197 | threshold | 5 | 0.1 | 11 | 2/3/0/3/3 | 3/0/2/0/3 | 0.45156710 |
| synthetic 198 | arbitrary | 2 | 5 | 5 | 2/1 | 0/1 | 0.09857757 |
| synthetic 203 | threshold | 3 | 5 | 8 | 3/4/1 | 2/1/5 | 0.40231329 |
| synthetic 204 | arbitrary | 1 | 1 | 7 | 4 | 1 | 0.01241329 |
| synthetic 206 | threshold | 3 | 0.4 | 11 | 4/2/3 | 0/0/0 | 0.60191742 |
| synthetic 209 | threshold | 3 | 2 | 5 | 4/0/0 | 0/0/0 | 0.17329957 |
| synthetic 210 | arbitrary | 2 | 0.1 | 12 | 3/4 | 0/0 | 0.48088062 |
| synthetic 212 | threshold | 4 | 0.1 | 10 | 2/4/2/2 | 0/3/5/2 | 0.30825796 |
| synthetic 215 | threshold | 1 | 0.1 | 2 | 2 | 0 | 0.44752773 |
| synthetic 216 | arbitrary | 1 | 0.1 | 11 | 3 | 1 | 0.40199358 |
| synthetic 219 | arbitrary | 3 | 0.1 | 11 | 1/1/5 | 1/1/2 | 0.28139571 |
| synthetic 221 | threshold | 3 | 0.4 | 8 | 0/2/4 | 1/0/0 | 0.71582627 |
| synthetic 222 | arbitrary | 5 | 1 | 8 | 5/1/1/0/1 | 1/1/1/0/1 | 0.17163764 |
| synthetic 224 | threshold | 4 | 0.1 | 10 | 4/2/0/4 | 2/2/1/2 | 0.81181893 |
| synthetic 227 | threshold | 3 | 2 | 5 | 4/0/0 | 0/0/0 | 0.17110696 |
| synthetic 228 | arbitrary | 1 | 0.4 | 9 | 5 | 1 | 0.01004067 |
| synthetic 233 | threshold | 2 | 5 | 9 | 2/0 | 0/0 | 0.16639079 |
| synthetic 234 | arbitrary | 5 | 0.4 | 12 | 4/1/4/1/1 | 1/1/4/1/1 | 0.16661498 |
| synthetic 236 | threshold | 4 | 1 | 7 | 0/4/3/0 | 0/0/0/0 | 0.56549008 |
| synthetic 237 | arbitrary | 3 | 0.1 | 11 | 4/2/3 | 1/2/0 | 0.12934354 |
| synthetic 239 | threshold | 4 | 1 | 5 | 5/0/0/0 | 0/0/0/0 | 0.24431911 |
| synthetic 243 | arbitrary | 5 | 0.4 | 7 | 1/0/1/1/3 | 1/0/1/1/1 | 0.41077517 |
| synthetic 245 | threshold | 4 | 0.1 | 5 | 0/0/0/5 | 1/0/3/1 | 0.41156568 |
| synthetic 248 | threshold | 4 | 0.4 | 12 | 5/5/0/0 | 0/1/1/0 | 0.71458656 |
| synthetic 249 | arbitrary | 4 | 0.1 | 6 | 0/1/0/5 | 0/1/0/0 | 0.22965288 |
| synthetic 254 | threshold | 2 | 0.1 | 12 | 3/5 | 4/2 | 0.31983715 |
| synthetic 257 | threshold | 4 | 0.4 | 6 | 0/3/2/0 | 2/0/0/0 | 0.50045290 |
| synthetic 260 | threshold | 3 | 10 | 8 | 2/0/0 | 0/0/0 | 0.21077565 |
| synthetic 264 | arbitrary | 1 | 2 | 6 | 4 | 0 | 0.01449366 |
| synthetic 267 | arbitrary | 4 | 0.1 | 6 | 2/3/1/0 | 2/1/1/0 | 0.04084940 |
| synthetic 269 | threshold | 5 | 0.1 | 10 | 4/0/0/2/4 | 3/0/1/5/1 | 0.74444647 |
| synthetic 272 | threshold | 5 | 0.1 | 6 | 0/2/0/4/0 | 0/1/1/0/4 | 0.41246525 |
| synthetic 273 | arbitrary | 2 | 5 | 10 | 0/2 | 1/0 | 0.15341345 |
| synthetic 275 | threshold | 5 | 1 | 8 | 0/2/0/0/4 | 0/0/0/0/0 | 0.48818264 |
| synthetic 285 | arbitrary | 1 | 0.4 | 8 | 3 | 1 | 0.36147505 |
| synthetic 290 | threshold | 2 | 1 | 8 | 2/2 | 0/0 | 0.56712790 |
| synthetic 291 | arbitrary | 2 | 5 | 11 | 0/3 | 0/0 | 0.12524918 |
| synthetic 296 | threshold | 3 | 2 | 3 | 0/0/3 | 0/0/0 | 0.18253778 |
| synthetic 297 | arbitrary | 2 | 2 | 12 | 1/2 | 1/0 | 0.74308594 |
| synthetic 302 | threshold | 3 | 0.1 | 12 | 3/5/4 | 0/5/5 | 0.14788190 |
| synthetic 309 | arbitrary | 3 | 5 | 5 | 3/2/0 | 4/0/0 | 0.00421325 |
| synthetic 312 | arbitrary | 1 | 0.1 | 8 | 5 | 0 | 0.52421461 |
| synthetic 315 | arbitrary | 1 | 2 | 10 | 4 | 0 | 0.10663124 |
| synthetic 318 | arbitrary | 2 | 0.4 | 8 | 0/2 | 0/0 | 0.38392093 |
| synthetic 324 | arbitrary | 4 | 0.1 | 4 | 3/0/0/0 | 1/0/0/0 | 0.69405549 |
| synthetic 327 | arbitrary | 4 | 0.1 | 3 | 0/1/2/0 | 0/1/0/1 | 0.04224634 |
| synthetic 329 | threshold | 2 | 1 | 7 | 3/4 | 0/1 | 0.59664042 |
| synthetic 332 | threshold | 4 | 1 | 5 | 0/0/5/0 | 0/0/0/0 | 0.25395028 |
| synthetic 335 | threshold | 1 | 1 | 6 | 5 | 0 | 0.10065064 |
| synthetic 336 | arbitrary | 4 | 0.4 | 8 | 3/4/0/0 | 0/2/0/0 | 0.33099937 |
| synthetic 338 | threshold | 3 | 1 | 6 | 2/4/0 | 3/1/2 | 0.41674477 |
| synthetic 341 | threshold | 3 | 0.4 | 7 | 4/3/0 | 0/3/0 | 0.23630788 |
| synthetic 342 | arbitrary | 2 | 10 | 11 | 0/3 | 0/0 | 0.22318688 |
| synthetic 347 | threshold | 3 | 0.4 | 2 | 0/0/2 | 1/1/0 | 0.20175658 |
| synthetic 348 | arbitrary | 3 | 1 | 6 | 5/0/0 | 0/0/0 | 0.24087189 |
| synthetic 359 | threshold | 2 | 0.4 | 2 | 2/0 | 0/0 | 0.00254788 |
| synthetic 360 | arbitrary | 5 | 1 | 3 | 0/2/1/0/0 | 0/0/1/0/0 | 0.05706085 |
| synthetic 362 | threshold | 4 | 1 | 12 | 4/0/3/2 | 0/0/0/0 | 1.00022531 |
| synthetic 363 | arbitrary | 5 | 5 | 3 | 0/0/2/1/0 | 0/0/1/2/0 | 0.11723009 |
| synthetic 369 | arbitrary | 5 | 0.1 | 12 | 1/4/1/0/4 | 1/2/1/0/0 | 0.53375236 |
| synthetic 371 | threshold | 1 | 0.4 | 10 | 2 | 0 | 0.13249107 |
| synthetic 374 | threshold | 4 | 5 | 3 | 0/0/0/3 | 2/0/0/1 | 0.41016694 |
| synthetic 375 | arbitrary | 5 | 0.4 | 5 | 4/0/1/0/0 | 0/0/1/1/0 | 0.75666912 |
| synthetic 377 | threshold | 1 | 10 | 4 | 2 | 0 | 0.32405272 |
| synthetic 380 | threshold | 2 | 2 | 9 | 2/2 | 0/0 | 0.58284999 |
| synthetic 381 | arbitrary | 2 | 5 | 4 | 0/3 | 0/0 | 0.21222365 |
| synthetic 383 | threshold | 4 | 0.1 | 9 | 4/5/0/0 | 0/0/5/0 | 0.70961028 |
| synthetic 384 | arbitrary | 2 | 0.1 | 9 | 5/2 | 0/2 | 0.13208848 |
| synthetic 386 | threshold | 5 | 2 | 4 | 0/2/0/0/2 | 0/2/2/0/0 | 0.47542255 |
| synthetic 389 | threshold | 2 | 1 | 5 | 0/4 | 0/0 | 0.20674392 |
| synthetic 392 | threshold | 5 | 0.4 | 7 | 0/0/0/2/5 | 1/4/0/0/2 | 0.36985861 |
| synthetic 393 | arbitrary | 2 | 1 | 10 | 3/0 | 1/0 | 0.23480650 |
| synthetic 396 | arbitrary | 1 | 0.1 | 4 | 2 | 0 | 0.19188925 |
| synthetic 398 | threshold | 3 | 1 | 3 | 3/0/0 | 0/0/0 | 0.19182593 |
| synthetic 399 | arbitrary | 4 | 0.1 | 11 | 0/2/0/3 | 0/0/0/1 | 0.31031156 |
| synthetic 401 | threshold | 3 | 10 | 12 | 4/4/4 | 4/3/5 | 0.31429879 |
| synthetic 404 | threshold | 5 | 0.1 | 12 | 2/3/4/0/3 | 0/3/1/5/3 | 0.44236549 |
| synthetic 405 | arbitrary | 5 | 10 | 9 | 1/2/2/4/0 | 1/2/2/0/0 | 0.29830964 |
| synthetic 413 | threshold | 5 | 10 | 11 | 0/0/0/2/0 | 0/0/0/0/0 | 0.13462157 |
| synthetic 414 | arbitrary | 5 | 2 | 9 | 2/0/0/0/0 | 0/0/0/0/0 | 0.34511545 |
| synthetic 416 | threshold | 4 | 0.1 | 11 | 4/5/0/2 | 4/3/1/3 | 0.39232475 |
| synthetic 417 | arbitrary | 3 | 0.4 | 7 | 0/2/4 | 0/2/0 | 0.15105799 |
| synthetic 419 | threshold | 2 | 0.1 | 6 | 5/1 | 0/1 | 0.36623048 |
| synthetic 422 | threshold | 5 | 1 | 7 | 2/2/0/0/3 | 2/0/5/0/0 | 0.41995412 |
| synthetic 426 | arbitrary | 2 | 1 | 5 | 0/3 | 0/0 | 0.04671914 |
| synthetic 428 | threshold | 5 | 0.1 | 6 | 5/0/0/0/1 | 0/0/5/0/1 | 0.05109568 |
| synthetic 429 | arbitrary | 3 | 2 | 2 | 0/0/2 | 1/0/1 | 0.19933678 |
| synthetic 431 | threshold | 4 | 5 | 7 | 3/2/0/2 | 0/0/0/0 | 0.34114537 |
| synthetic 434 | threshold | 5 | 2 | 10 | 4/4/0/0/2 | 1/4/1/2/2 | 0.46189752 |
| synthetic 437 | threshold | 1 | 1 | 8 | 5 | 1 | 0.43495219 |
| synthetic 440 | threshold | 5 | 1 | 10 | 1/4/0/0/5 | 4/1/5/0/0 | 0.38689570 |
| synthetic 441 | arbitrary | 1 | 1 | 7 | 2 | 0 | 0.13888142 |
| synthetic 444 | arbitrary | 2 | 2 | 5 | 3/0 | 1/0 | 0.33172947 |
| synthetic 446 | threshold | 2 | 5 | 10 | 0/2 | 0/0 | 0.26559093 |
| synthetic 452 | threshold | 3 | 1 | 3 | 0/3/0 | 0/0/3 | 0.01944316 |
| synthetic 453 | arbitrary | 5 | 5 | 5 | 1/1/0/1/2 | 1/1/0/1/0 | 0.06866013 |
| synthetic 464 | threshold | 2 | 0.1 | 8 | 5/3 | 0/3 | 0.15975903 |
| synthetic 467 | threshold | 2 | 2 | 7 | 4/0 | 0/0 | 0.12226813 |
| synthetic 470 | threshold | 4 | 5 | 2 | 2/0/0/0 | 0/0/0/0 | 0.06532231 |
| synthetic 476 | threshold | 3 | 10 | 4 | 4/0/0 | 2/2/0 | 0.34117618 |
| synthetic 477 | arbitrary | 5 | 0.1 | 12 | 2/2/2/1/5 | 2/0/2/1/0 | 0.39714470 |
| synthetic 479 | threshold | 3 | 2 | 3 | 2/0/0 | 0/0/0 | 0.34843095 |
| synthetic 480 | arbitrary | 2 | 0.4 | 12 | 0/4 | 0/0 | 0.17096316 |
| synthetic 482 | threshold | 3 | 1 | 6 | 0/0/5 | 0/0/0 | 0.36517939 |
| synthetic 483 | arbitrary | 5 | 10 | 2 | 2/0/0/0/0 | 0/1/0/0/0 | 0.21317587 |
| synthetic 485 | threshold | 3 | 0.1 | 10 | 2/3/5 | 5/0/2 | 0.73416932 |
| synthetic 486 | arbitrary | 2 | 10 | 11 | 2/5 | 2/0 | 0.57563082 |
| synthetic 489 | arbitrary | 5 | 0.4 | 12 | 2/1/4/0/5 | 0/1/0/0/2 | 1.13218109 |
| synthetic 491 | threshold | 5 | 1 | 7 | 2/2/0/2/0 | 2/0/0/0/0 | 0.57850811 |
| synthetic 500 | threshold | 2 | 2 | 7 | 2/4 | 0/0 | 0.23175892 |
| synthetic 501 | arbitrary | 4 | 0.4 | 6 | 3/0/1/2 | 0/0/1/2 | 0.03110768 |
| synthetic 507 | arbitrary | 3 | 10 | 7 | 2/1/1 | 0/1/1 | 0.07440121 |
| synthetic 509 | threshold | 2 | 1 | 6 | 0/3 | 0/0 | 0.28680510 |
| synthetic 515 | threshold | 5 | 0.4 | 3 | 0/0/2/0/0 | 0/1/0/0/0 | 0.32864628 |
| synthetic 518 | threshold | 2 | 0.4 | 7 | 3/4 | 2/5 | 0.48309464 |
| synthetic 521 | threshold | 5 | 2 | 12 | 0/3/0/2/0 | 0/0/0/0/0 | 0.37812507 |
| synthetic 522 | arbitrary | 1 | 1 | 4 | 4 | 0 | 0.13914505 |
| synthetic 524 | threshold | 4 | 1 | 12 | 0/5/5/2 | 1/3/3/5 | 0.48857801 |
| synthetic 527 | threshold | 2 | 5 | 7 | 2/0 | 0/0 | 0.12248179 |
| synthetic 528 | arbitrary | 5 | 1 | 5 | 0/0/0/1/4 | 1/0/0/1/1 | 0.17813814 |
| synthetic 530 | threshold | 4 | 2 | 8 | 2/0/2/3 | 0/0/0/0 | 0.57035065 |
| synthetic 531 | arbitrary | 1 | 0.4 | 12 | 4 | 0 | 0.22558124 |
| synthetic 533 | threshold | 4 | 2 | 10 | 2/2/0/5 | 0/0/1/0 | 0.56974138 |
| synthetic 536 | threshold | 3 | 0.4 | 7 | 0/2/5 | 0/2/1 | 0.38957517 |
| synthetic 539 | threshold | 5 | 2 | 8 | 2/0/4/2/0 | 4/0/1/0/3 | 0.37744182 |
| synthetic 540 | arbitrary | 5 | 5 | 8 | 0/0/1/0/2 | 1/0/1/0/0 | 0.04531861 |
| synthetic 542 | threshold | 3 | 2 | 12 | 4/4/4 | 5/5/2 | 0.00219175 |
| synthetic 545 | threshold | 3 | 5 | 2 | 2/0/0 | 0/2/0 | 0.38637071 |
| synthetic 551 | threshold | 3 | 0.4 | 12 | 5/0/5 | 2/1/1 | 0.55313951 |
| synthetic 552 | arbitrary | 2 | 0.4 | 9 | 1/2 | 1/0 | 0.19104828 |
| synthetic 554 | threshold | 5 | 0.4 | 12 | 3/2/2/4/0 | 0/0/2/0/0 | 0.94592156 |
| synthetic 555 | arbitrary | 5 | 0.1 | 3 | 0/0/0/3/0 | 0/0/0/0/0 | 0.38756385 |
| synthetic 557 | threshold | 3 | 1 | 4 | 4/0/0 | 0/0/0 | 0.31391124 |
| synthetic 560 | threshold | 4 | 1 | 8 | 0/0/3/5 | 0/0/0/0 | 0.46884524 |
| synthetic 561 | arbitrary | 5 | 0.1 | 5 | 4/1/0/0/0 | 0/1/0/0/0 | 0.57890060 |
| synthetic 563 | threshold | 4 | 1 | 11 | 1/5/0/5 | 5/0/5/1 | 0.20100874 |
| synthetic 566 | threshold | 3 | 2 | 11 | 0/2/4 | 0/0/0 | 0.37795542 |
| synthetic 569 | threshold | 2 | 2 | 3 | 2/0 | 0/0 | 0.20932251 |
| synthetic 570 | arbitrary | 5 | 1 | 5 | 2/0/1/2/0 | 3/1/1/0/0 | 0.05751107 |
| synthetic 572 | threshold | 1 | 2 | 2 | 2 | 0 | 0.16742427 |
| synthetic 576 | arbitrary | 4 | 10 | 10 | 3/4/1/2 | 0/4/1/2 | 0.00348986 |
| synthetic 578 | threshold | 2 | 2 | 11 | 0/2 | 0/0 | 0.26171494 |
| synthetic 579 | arbitrary | 1 | 0.1 | 3 | 2 | 0 | 0.56243479 |
| synthetic 582 | arbitrary | 1 | 1 | 5 | 5 | 0 | 0.20192422 |
| synthetic 588 | arbitrary | 3 | 1 | 5 | 0/2/0 | 0/0/0 | 0.03766504 |
| synthetic 590 | threshold | 3 | 1 | 7 | 0/2/2 | 0/0/0 | 0.69758826 |
| synthetic 591 | arbitrary | 5 | 0.4 | 12 | 5/0/3/2/0 | 1/0/0/0/0 | 0.62529396 |
| synthetic 605 | threshold | 3 | 0.1 | 7 | 5/2/0 | 0/2/5 | 0.19793397 |
| synthetic 608 | threshold | 5 | 10 | 5 | 0/2/3/0/0 | 1/2/1/1/0 | 0.30687811 |
| synthetic 611 | threshold | 4 | 1 | 10 | 4/0/2/2 | 0/0/0/0 | 1.08384191 |
| synthetic 612 | arbitrary | 3 | 1 | 6 | 0/3/2 | 0/0/2 | 0.37104058 |
| synthetic 614 | threshold | 3 | 5 | 2 | 2/0/0 | 0/0/0 | 0.01635069 |
| synthetic 617 | threshold | 4 | 5 | 4 | 1/3/0/0 | 3/0/0/1 | 0.46152671 |
| synthetic 620 | threshold | 5 | 5 | 6 | 2/2/0/2/0 | 4/0/1/0/1 | 0.68341182 |
| synthetic 623 | threshold | 5 | 0.4 | 8 | 4/0/0/4/0 | 0/3/0/0/0 | 0.39954695 |
| synthetic 626 | threshold | 3 | 1 | 12 | 4/2/4 | 1/0/0 | 0.39973634 |
| synthetic 627 | arbitrary | 3 | 1 | 12 | 5/3/4 | 0/3/1 | 0.38113012 |
| synthetic 629 | threshold | 5 | 0.4 | 6 | 5/0/0/0/0 | 0/0/1/1/0 | 0.43864924 |
| synthetic 632 | threshold | 2 | 1 | 8 | 5/2 | 0/0 | 0.64507644 |
| synthetic 635 | threshold | 5 | 0.1 | 7 | 0/3/0/2/2 | 2/3/0/0/2 | 0.43546754 |
| synthetic 641 | threshold | 4 | 0.1 | 10 | 0/1/4/5 | 0/4/0/2 | 0.40723597 |
| synthetic 647 | threshold | 1 | 10 | 5 | 2 | 0 | 0.07790547 |
| synthetic 650 | threshold | 5 | 2 | 10 | 0/3/0/0/0 | 0/0/0/0/0 | 0.21722074 |
| synthetic 653 | threshold | 3 | 10 | 8 | 0/0/2 | 0/0/0 | 0.18721382 |
| synthetic 654 | arbitrary | 4 | 5 | 6 | 2/1/1/0 | 0/1/1/0 | 0.12955281 |
| synthetic 656 | threshold | 3 | 1 | 11 | 4/3/2 | 0/0/0 | 0.55959587 |
| synthetic 657 | arbitrary | 5 | 0.4 | 10 | 1/0/2/2/0 | 1/0/2/0/0 | 0.49939143 |
| synthetic 663 | arbitrary | 2 | 1 | 10 | 5/0 | 0/0 | 0.19806577 |
| synthetic 665 | threshold | 3 | 2 | 12 | 4/0/4 | 0/0/0 | 0.22448405 |
| synthetic 668 | threshold | 2 | 0.4 | 9 | 2/5 | 2/0 | 0.24758587 |
| synthetic 669 | arbitrary | 3 | 0.4 | 7 | 2/1/4 | 2/1/0 | 0.26024518 |
| synthetic 671 | threshold | 4 | 2 | 7 | 0/0/2/0 | 0/0/0/0 | 0.14925512 |
| synthetic 674 | threshold | 1 | 5 | 8 | 2 | 0 | 0.21399689 |
| synthetic 677 | threshold | 4 | 2 | 3 | 0/0/0/3 | 2/0/1/0 | 0.00444296 |
| synthetic 681 | arbitrary | 1 | 1 | 4 | 3 | 1 | 0.30492068 |
| synthetic 683 | threshold | 1 | 5 | 11 | 2 | 0 | 0.40360259 |
| synthetic 687 | arbitrary | 2 | 1 | 2 | 0/2 | 0/0 | 0.15750007 |
| synthetic 689 | threshold | 5 | 0.4 | 11 | 4/2/0/2/3 | 1/2/0/3/0 | 0.61195003 |
| synthetic 695 | threshold | 3 | 2 | 9 | 3/0/2 | 0/0/0 | 0.75089662 |
| synthetic 699 | arbitrary | 5 | 0.4 | 10 | 1/2/0/5/2 | 1/2/3/0/0 | 0.71462643 |
| synthetic 701 | threshold | 2 | 2 | 9 | 5/2 | 0/0 | 0.36713326 |
| synthetic 708 | arbitrary | 3 | 1 | 11 | 0/3/1 | 0/0/1 | 0.07509017 |
| synthetic 713 | threshold | 5 | 0.4 | 8 | 3/2/0/3/0 | 3/0/0/0/5 | 0.27784993 |
| synthetic 714 | arbitrary | 2 | 10 | 5 | 2/0 | 0/0 | 0.02191884 |
| synthetic 719 | threshold | 5 | 0.4 | 6 | 0/0/2/3/0 | 1/1/0/0/0 | 0.51619035 |
| synthetic 720 | arbitrary | 5 | 2 | 5 | 0/2/3/0/0 | 0/2/1/0/0 | 0.00550238 |
| synthetic 722 | threshold | 5 | 0.1 | 8 | 4/4/0/0/0 | 5/2/0/1/0 | 0.45793604 |
| synthetic 728 | threshold | 3 | 1 | 11 | 3/4/3 | 0/0/1 | 0.73746071 |
| synthetic 734 | threshold | 3 | 0.4 | 9 | 4/5/0 | 0/2/0 | 0.77533322 |
| synthetic 738 | arbitrary | 2 | 0.4 | 10 | 1/3 | 1/0 | 0.31591550 |
| synthetic 740 | threshold | 5 | 2 | 3 | 0/0/0/0/3 | 0/1/0/0/0 | 0.26883251 |
| synthetic 743 | threshold | 3 | 2 | 7 | 0/4/3 | 5/0/2 | 0.28201555 |
| synthetic 744 | arbitrary | 4 | 0.1 | 7 | 3/0/0/1 | 1/0/0/1 | 0.21530277 |
| synthetic 746 | threshold | 4 | 0.1 | 11 | 4/2/3/2 | 2/4/0/5 | 0.24264156 |
| synthetic 747 | arbitrary | 5 | 1 | 12 | 0/1/1/3/4 | 0/1/1/0/0 | 0.50063442 |
| synthetic 752 | threshold | 4 | 0.4 | 6 | 4/0/0/0 | 0/1/0/0 | 0.29332969 |
| synthetic 755 | threshold | 3 | 0.1 | 12 | 5/4/3 | 1/0/5 | 0.66772695 |
| synthetic 756 | arbitrary | 1 | 5 | 4 | 3 | 0 | 0.72932466 |
| synthetic 759 | arbitrary | 2 | 0.4 | 7 | 3/3 | 3/1 | 0.08681876 |
| synthetic 762 | arbitrary | 1 | 1 | 7 | 5 | 0 | 0.22955144 |
| synthetic 764 | threshold | 5 | 5 | 2 | 0/0/2/0/0 | 0/0/0/0/0 | 0.24655279 |
| synthetic 767 | threshold | 1 | 1 | 6 | 4 | 0 | 0.11804165 |
| synthetic 768 | arbitrary | 4 | 2 | 11 | 4/1/0/1 | 1/1/0/1 | 0.19107208 |
| synthetic 776 | threshold | 4 | 2 | 12 | 0/0/4/0 | 0/0/0/0 | 0.12340031 |
| synthetic 779 | threshold | 4 | 1 | 4 | 2/0/0/2 | 0/0/0/0 | 0.45759031 |
| synthetic 782 | threshold | 5 | 2 | 11 | 0/0/4/0/3 | 0/0/0/0/0 | 0.27505667 |
| synthetic 785 | threshold | 4 | 0.4 | 7 | 2/0/2/2 | 0/1/0/0 | 0.76657350 |
| synthetic 786 | arbitrary | 4 | 0.4 | 8 | 2/2/2/1 | 0/2/0/1 | 0.83025558 |
| synthetic 792 | arbitrary | 4 | 0.4 | 10 | 1/2/2/0 | 1/0/0/0 | 0.41289418 |
| synthetic 794 | threshold | 4 | 0.1 | 12 | 2/0/5/5 | 5/0/2/5 | 0.21473880 |
| synthetic 795 | arbitrary | 4 | 5 | 9 | 1/1/0/4 | 1/1/0/0 | 0.19829394 |
| synthetic 797 | threshold | 2 | 2 | 9 | 4/5 | 5/4 | 0.38452245 |
| synthetic 800 | threshold | 4 | 5 | 7 | 2/0/0/0 | 0/0/0/0 | 0.19528596 |
| synthetic 801 | arbitrary | 3 | 0.4 | 9 | 3/1/0 | 0/1/0 | 0.04877478 |
| synthetic 809 | threshold | 5 | 10 | 5 | 0/0/2/3/0 | 1/2/0/1/1 | 0.45672155 |
| synthetic 812 | threshold | 5 | 0.1 | 2 | 0/0/2/0/0 | 0/2/0/0/0 | 0.25423509 |
| synthetic 813 | arbitrary | 1 | 0.4 | 9 | 4 | 0 | 0.44871441 |
| synthetic 815 | threshold | 3 | 1 | 8 | 5/3/0 | 1/5/2 | 0.27847219 |
| synthetic 816 | arbitrary | 4 | 5 | 8 | 2/3/0/0 | 0/0/0/0 | 0.63633432 |
| synthetic 818 | threshold | 3 | 1 | 10 | 0/4/3 | 0/1/0 | 0.52255843 |
| synthetic 824 | threshold | 3 | 1 | 3 | 0/3/0 | 0/0/0 | 0.06832137 |
| synthetic 827 | threshold | 4 | 0.1 | 10 | 0/4/3/3 | 3/2/2/3 | 0.36399660 |
| synthetic 830 | threshold | 5 | 0.4 | 10 | 0/4/0/3/0 | 0/1/1/0/0 | 0.82338327 |
| synthetic 833 | threshold | 3 | 0.1 | 12 | 5/2/5 | 0/0/0 | 0.59023826 |
| synthetic 836 | threshold | 3 | 0.1 | 3 | 3/0/0 | 0/0/3 | 0.40867739 |
| synthetic 837 | arbitrary | 5 | 5 | 10 | 2/0/0/1/1 | 0/0/1/1/1 | 0.23203636 |
| synthetic 839 | threshold | 1 | 2 | 11 | 2 | 0 | 0.12049016 |
| synthetic 846 | arbitrary | 5 | 0.1 | 4 | 0/2/2/0/0 | 1/0/2/0/0 | 0.30384444 |
| synthetic 848 | threshold | 1 | 1 | 9 | 5 | 0 | 0.00722158 |
| synthetic 849 | arbitrary | 2 | 0.4 | 8 | 5/0 | 1/0 | 0.24838946 |
| synthetic 851 | threshold | 4 | 0.4 | 12 | 5/3/3/1 | 1/1/0/1 | 1.21735125 |
| synthetic 854 | threshold | 3 | 2 | 7 | 4/0/2 | 0/2/0 | 0.50783771 |
| synthetic 855 | arbitrary | 4 | 0.4 | 7 | 2/1/2/2 | 0/1/2/2 | 0.12205172 |
| synthetic 857 | threshold | 5 | 1 | 5 | 2/0/0/2/0 | 0/0/0/0/0 | 0.88311107 |
| synthetic 866 | threshold | 1 | 1 | 3 | 3 | 0 | 0.10937783 |
| synthetic 872 | threshold | 4 | 5 | 8 | 0/2/0/0 | 0/0/0/0 | 0.20140649 |
| synthetic 875 | threshold | 5 | 1 | 4 | 0/0/2/2/0 | 0/1/2/0/0 | 0.35152170 |
| synthetic 876 | arbitrary | 5 | 2 | 8 | 2/0/0/0/2 | 0/0/0/0/2 | 0.17756724 |
| synthetic 884 | threshold | 3 | 0.4 | 9 | 5/0/4 | 3/5/1 | 0.58640967 |
| synthetic 888 | arbitrary | 2 | 2 | 6 | 3/3 | 1/3 | 0.09359380 |
| synthetic 890 | threshold | 5 | 0.4 | 6 | 0/4/0/0/0 | 1/0/0/0/0 | 0.44554454 |
| synthetic 891 | arbitrary | 4 | 0.4 | 12 | 2/2/1/5 | 0/2/1/0 | 0.71730937 |
| synthetic 893 | threshold | 1 | 1 | 4 | 2 | 0 | 0.38456077 |
| synthetic 897 | arbitrary | 4 | 0.1 | 3 | 2/0/0/0 | 0/0/0/0 | 0.30603105 |
| synthetic 900 | arbitrary | 5 | 10 | 9 | 3/0/3/1/1 | 1/0/1/1/1 | 0.74705269 |
| synthetic 903 | arbitrary | 3 | 1 | 12 | 0/2/1 | 0/0/1 | 0.43625681 |
| synthetic 909 | arbitrary | 5 | 2 | 4 | 0/0/2/1/1 | 0/0/0/1/1 | 0.36358713 |
| synthetic 914 | threshold | 2 | 0.1 | 12 | 5/5 | 5/0 | 0.22978691 |
| synthetic 915 | arbitrary | 4 | 0.1 | 8 | 0/1/0/2 | 0/1/0/0 | 0.15036898 |
| synthetic 917 | threshold | 2 | 5 | 2 | 0/2 | 0/0 | 0.36838007 |
| synthetic 921 | arbitrary | 3 | 1 | 3 | 0/2/1 | 1/1/1 | 0.03583067 |
| synthetic 923 | threshold | 2 | 0.4 | 7 | 5/0 | 0/4 | 0.17235064 |
| synthetic 924 | arbitrary | 5 | 1 | 6 | 1/1/3/1/0 | 1/1/1/1/0 | 0.15687388 |
| synthetic 926 | threshold | 4 | 10 | 11 | 2/3/0/2 | 0/0/0/0 | 0.40933958 |
| synthetic 927 | arbitrary | 2 | 0.1 | 10 | 4/0 | 0/0 | 0.02314076 |
| synthetic 933 | arbitrary | 4 | 1 | 10 | 0/0/3/1 | 0/0/0/1 | 0.07397848 |
| synthetic 936 | arbitrary | 5 | 0.4 | 5 | 1/0/2/1/1 | 1/0/0/1/1 | 0.10909909 |
| synthetic 938 | threshold | 5 | 2 | 5 | 0/0/0/0/5 | 1/0/0/2/2 | 0.44923442 |
| synthetic 939 | arbitrary | 4 | 0.4 | 5 | 0/1/3/0 | 0/1/0/0 | 0.53811213 |
| synthetic 941 | threshold | 2 | 10 | 7 | 4/3 | 2/5 | 0.00261372 |
| synthetic 942 | arbitrary | 3 | 1 | 3 | 1/2/0 | 1/0/0 | 0.67585912 |
| synthetic 944 | threshold | 4 | 5 | 12 | 0/0/2/0 | 0/0/0/0 | 0.06446239 |
| synthetic 945 | arbitrary | 5 | 1 | 9 | 0/3/2/1/1 | 0/1/2/1/1 | 0.01580222 |
| synthetic 947 | threshold | 2 | 5 | 5 | 0/2 | 0/0 | 0.16311429 |
| synthetic 948 | arbitrary | 4 | 0.1 | 12 | 2/1/0/2 | 0/1/0/2 | 0.54869627 |
| synthetic 950 | threshold | 2 | 5 | 2 | 2/0 | 0/0 | 0.11478920 |
| synthetic 951 | arbitrary | 4 | 2 | 5 | 1/3/0/1 | 1/0/3/1 | 0.10828825 |
| synthetic 953 | threshold | 2 | 0.1 | 12 | 5/5 | 5/1 | 0.20780345 |
| synthetic 957 | arbitrary | 3 | 0.4 | 11 | 3/2/3 | 3/2/0 | 0.44847351 |
| synthetic 959 | threshold | 3 | 0.1 | 10 | 0/5/5 | 1/1/2 | 0.75205960 |
| synthetic 960 | arbitrary | 1 | 1 | 7 | 2 | 0 | 0.29595199 |
| synthetic 962 | threshold | 3 | 1 | 3 | 0/3/0 | 1/0/0 | 0.39517483 |
| synthetic 963 | arbitrary | 4 | 1 | 10 | 0/4/0/0 | 0/1/0/0 | 0.39582217 |
| synthetic 968 | threshold | 4 | 10 | 11 | 4/4/0/3 | 4/5/1/1 | 0.48048241 |
| synthetic 971 | threshold | 2 | 2 | 8 | 5/0 | 0/0 | 0.11075395 |
| synthetic 974 | threshold | 4 | 0.4 | 10 | 5/0/5/0 | 0/0/0/0 | 0.50686164 |
| synthetic 977 | threshold | 2 | 0.1 | 9 | 5/4 | 0/5 | 0.49298301 |
| synthetic 978 | arbitrary | 3 | 10 | 6 | 5/0/0 | 1/0/0 | 0.13375317 |
| synthetic 980 | threshold | 4 | 0.1 | 6 | 2/4/0/0 | 0/4/1/1 | 0.47966133 |
| synthetic 981 | arbitrary | 2 | 2 | 11 | 2/0 | 0/0 | 0.34559733 |
| synthetic 983 | threshold | 4 | 10 | 3 | 0/2/0/0 | 0/0/0/0 | 0.01400559 |
| synthetic 986 | threshold | 3 | 0.1 | 11 | 5/1/3 | 3/1/3 | 0.42762711 |
| synthetic 989 | threshold | 4 | 5 | 4 | 0/0/0/2 | 0/0/0/0 | 0.31931963 |
| synthetic 992 | threshold | 1 | 2 | 5 | 5 | 0 | 0.24550307 |
| synthetic 993 | arbitrary | 5 | 10 | 5 | 0/1/1/0/2 | 0/1/1/1/0 | 0.17388674 |
| synthetic 995 | threshold | 3 | 5 | 12 | 5/4/3 | 5/5/2 | 0.34980011 |
| synthetic 996 | arbitrary | 5 | 0.1 | 10 | 0/0/1/1/5 | 0/0/1/1/0 | 0.19515775 |
| synthetic 998 | threshold | 5 | 5 | 11 | 0/4/0/0/0 | 0/0/0/0/0 | 0.15363035 |
| synthetic 1001 | threshold | 5 | 0.1 | 11 | 2/0/0/4/5 | 3/2/1/5/0 | 0.46329175 |
| synthetic 1007 | threshold | 4 | 1 | 6 | 3/0/0/3 | 3/0/1/2 | 0.22393678 |
| synthetic 1013 | threshold | 2 | 2 | 5 | 3/0 | 0/0 | 0.06161326 |
| synthetic 1014 | arbitrary | 5 | 0.4 | 8 | 2/1/4/0/0 | 0/1/0/0/0 | 0.65249251 |
| synthetic 1016 | threshold | 1 | 0.4 | 4 | 3 | 1 | 0.19783178 |
| synthetic 1020 | arbitrary | 3 | 5 | 7 | 0/2/3 | 0/2/0 | 0.12339777 |
| synthetic 1022 | threshold | 2 | 0.4 | 5 | 2/3 | 2/0 | 0.31130738 |
| synthetic 1023 | arbitrary | 1 | 0.4 | 12 | 3 | 0 | 0.10664149 |
| synthetic 1025 | threshold | 5 | 1 | 7 | 0/4/0/2/0 | 0/0/0/2/0 | 0.43885545 |
| synthetic 1028 | threshold | 4 | 0.1 | 3 | 3/0/0/0 | 0/0/2/1 | 0.16648855 |
| synthetic 1029 | arbitrary | 3 | 0.1 | 11 | 2/2/0 | 2/0/0 | 0.10730559 |
| synthetic 1031 | threshold | 2 | 1 | 9 | 2/2 | 0/2 | 0.28098398 |
| synthetic 1034 | threshold | 4 | 2 | 11 | 3/0/4/0 | 0/0/0/1 | 0.51460801 |
| synthetic 1037 | threshold | 3 | 0.1 | 8 | 5/2/1 | 2/2/4 | 0.07557954 |
| synthetic 1038 | arbitrary | 1 | 0.1 | 7 | 3 | 0 | 0.06779247 |
| synthetic 1040 | threshold | 1 | 5 | 7 | 2 | 0 | 0.00111319 |
| synthetic 1043 | threshold | 3 | 0.4 | 11 | 2/3/4 | 0/3/0 | 0.27709714 |
| synthetic 1046 | threshold | 5 | 0.1 | 8 | 0/4/4/0/0 | 0/1/1/3/3 | 0.58658423 |
| synthetic 1047 | arbitrary | 3 | 0.4 | 7 | 0/0/5 | 0/0/0 | 0.40546698 |
| synthetic 1050 | arbitrary | 5 | 1 | 6 | 0/1/4/0/1 | 0/1/2/1/1 | 0.13031986 |
| synthetic 1052 | threshold | 2 | 2 | 7 | 3/4 | 4/3 | 0.26662073 |
| synthetic 1053 | arbitrary | 5 | 0.1 | 7 | 0/1/5/1/0 | 0/1/0/1/0 | 0.61488661 |
| synthetic 1058 | threshold | 5 | 2 | 6 | 4/2/0/0/0 | 0/0/0/0/0 | 0.17391228 |
| synthetic 1061 | threshold | 3 | 5 | 5 | 3/0/0 | 0/0/0 | 0.31210668 |
| synthetic 1064 | threshold | 4 | 0.1 | 12 | 3/5/4/0 | 3/5/0/4 | 0.18224739 |
| synthetic 1067 | threshold | 4 | 5 | 11 | 5/2/4/0 | 2/4/5/0 | 0.16913916 |
| synthetic 1071 | arbitrary | 3 | 2 | 9 | 0/5/3 | 0/1/3 | 0.01273342 |
| synthetic 1073 | threshold | 3 | 0.1 | 7 | 3/1/3 | 0/5/0 | 0.17052874 |
| synthetic 1077 | arbitrary | 4 | 2 | 10 | 0/2/2/1 | 0/0/2/1 | 0.11653942 |
| synthetic 1080 | arbitrary | 4 | 5 | 6 | 1/2/1/1 | 1/0/1/1 | 0.05860305 |
| synthetic 1082 | threshold | 5 | 1 | 10 | 0/3/1/2/4 | 1/5/2/0/2 | 0.57487178 |
| synthetic 1088 | threshold | 5 | 5 | 10 | 0/0/2/0/0 | 0/0/0/0/0 | 0.11900877 |
| synthetic 1089 | arbitrary | 2 | 0.1 | 6 | 4/2 | 0/0 | 0.81679927 |
| synthetic 1094 | threshold | 4 | 5 | 7 | 0/0/2/5 | 0/1/5/1 | 0.16892154 |
| synthetic 1097 | threshold | 3 | 2 | 9 | 0/5/0 | 0/0/0 | 0.19577898 |
| synthetic 1098 | arbitrary | 5 | 1 | 3 | 0/0/0/2/1 | 0/0/1/1/1 | 0.19352669 |
| synthetic 1103 | threshold | 3 | 0.4 | 12 | 2/2/4 | 0/3/0 | 0.40948377 |
| synthetic 1106 | threshold | 4 | 0.1 | 7 | 2/2/1/2 | 0/0/5/2 | 0.43661078 |
| synthetic 1109 | threshold | 4 | 2 | 3 | 0/3/0/0 | 0/0/0/0 | 0.30226309 |
| synthetic 1112 | threshold | 4 | 10 | 6 | 3/0/0/0 | 0/0/0/0 | 0.14111718 |
| synthetic 1113 | arbitrary | 1 | 0.1 | 5 | 4 | 0 | 0.13467680 |
| synthetic 1115 | threshold | 4 | 1 | 4 | 4/0/0/0 | 0/4/0/0 | 0.31515682 |
| synthetic 1118 | threshold | 5 | 0.1 | 2 | 0/0/0/2/0 | 0/0/1/1/0 | 0.34136657 |
| synthetic 1127 | threshold | 3 | 1 | 8 | 2/2/2 | 2/0/0 | 0.49230120 |
| synthetic 1133 | threshold | 4 | 2 | 3 | 0/0/2/0 | 0/0/0/0 | 0.31978863 |
| synthetic 1142 | threshold | 1 | 0.4 | 8 | 5 | 0 | 0.39910917 |
| synthetic 1148 | threshold | 2 | 10 | 9 | 4/5 | 5/4 | 0.22190515 |
| synthetic 1151 | threshold | 2 | 0.4 | 5 | 1/4 | 5/0 | 0.12037681 |
| synthetic 1155 | arbitrary | 1 | 0.4 | 3 | 3 | 0 | 0.21808121 |
| synthetic 1166 | threshold | 3 | 1 | 8 | 3/2/3 | 3/3/2 | 0.23243234 |
| synthetic 1170 | arbitrary | 4 | 1 | 7 | 2/2/1/1 | 2/0/1/1 | 0.01400910 |
| synthetic 1175 | threshold | 4 | 0.4 | 12 | 4/4/0/2 | 0/0/0/0 | 0.72913345 |
| synthetic 1179 | arbitrary | 4 | 10 | 5 | 0/1/3/0 | 0/1/0/0 | 0.65459076 |
| synthetic 1182 | arbitrary | 3 | 1 | 11 | 4/0/2 | 0/0/2 | 0.23160678 |
| synthetic 1184 | threshold | 2 | 0.1 | 3 | 3/0 | 0/1 | 0.01274815 |
| synthetic 1185 | arbitrary | 5 | 0.4 | 9 | 0/3/0/3/1 | 0/0/0/1/1 | 0.12953208 |
| synthetic 1187 | threshold | 5 | 0.1 | 6 | 2/0/3/0/1 | 3/0/0/0/3 | 0.11949686 |
| synthetic 1190 | threshold | 1 | 0.4 | 8 | 2 | 0 | 0.29239557 |
| synthetic 1191 | arbitrary | 5 | 0.1 | 3 | 0/0/1/2/0 | 0/0/1/0/0 | 0.04412618 |
| synthetic 1196 | threshold | 3 | 2 | 10 | 3/2/0 | 0/0/0 | 0.25101669 |
| synthetic 1202 | threshold | 3 | 0.4 | 12 | 3/4/2 | 0/0/5 | 0.77159390 |
| synthetic 1203 | arbitrary | 3 | 1 | 6 | 0/1/3 | 0/1/0 | 0.45763130 |
| synthetic 1205 | threshold | 3 | 0.4 | 10 | 4/4/2 | 5/0/0 | 0.66206890 |
| synthetic 1206 | arbitrary | 5 | 5 | 2 | 0/0/0/2/0 | 0/1/0/1/0 | 0.00574303 |
| synthetic 1208 | threshold | 5 | 1 | 5 | 0/0/3/2/0 | 1/1/1/2/0 | 0.32973575 |
| synthetic 1209 | arbitrary | 4 | 10 | 8 | 0/1/0/5 | 0/1/0/3 | 0.32454367 |
| synthetic 1211 | threshold | 5 | 0.1 | 10 | 2/0/0/5/3 | 3/0/4/1/1 | 0.59768663 |
| synthetic 1214 | threshold | 1 | 5 | 9 | 5 | 0 | 0.01248527 |
| synthetic 1215 | arbitrary | 3 | 10 | 12 | 1/2/3 | 1/2/1 | 0.32974214 |
| synthetic 1217 | threshold | 5 | 2 | 11 | 0/3/3/0/4 | 0/0/0/0/0 | 0.67276489 |
| synthetic 1221 | arbitrary | 1 | 0.4 | 6 | 2 | 0 | 0.18406901 |
| synthetic 1223 | threshold | 4 | 0.4 | 3 | 0/3/0/0 | 0/0/2/1 | 0.25651149 |
| synthetic 1230 | arbitrary | 3 | 2 | 4 | 0/3/1 | 0/1/1 | 0.03488578 |
| synthetic 1232 | threshold | 4 | 1 | 5 | 2/3/0/0 | 0/0/0/2 | 0.38790227 |
| synthetic 1239 | arbitrary | 3 | 5 | 4 | 0/2/2 | 0/0/2 | 0.12274786 |
| synthetic 1244 | threshold | 5 | 2 | 12 | 3/3/3/3/0 | 0/0/0/0/0 | 0.85472414 |
| synthetic 1248 | arbitrary | 3 | 5 | 6 | 0/0/2 | 0/0/0 | 0.09061823 |
| synthetic 1250 | threshold | 3 | 0.4 | 3 | 3/0/0 | 0/1/1 | 0.33851727 |
| synthetic 1251 | arbitrary | 2 | 2 | 10 | 3/0 | 0/0 | 0.11958380 |
| synthetic 1253 | threshold | 2 | 2 | 6 | 0/5 | 0/0 | 0.17163779 |
| synthetic 1254 | arbitrary | 4 | 0.4 | 7 | 1/3/1/0 | 1/1/1/0 | 0.12045024 |
| synthetic 1259 | threshold | 5 | 2 | 8 | 4/4/0/0/0 | 1/1/4/0/2 | 0.59964902 |
| synthetic 1262 | threshold | 5 | 0.4 | 3 | 1/0/2/0/0 | 3/0/0/0/0 | 0.19287970 |
| synthetic 1265 | threshold | 3 | 1 | 7 | 2/2/0 | 2/0/0 | 0.18151049 |
| synthetic 1266 | arbitrary | 2 | 1 | 5 | 5/0 | 2/0 | 0.00314340 |
| synthetic 1271 | threshold | 4 | 10 | 12 | 2/5/2/3 | 3/5/3/1 | 0.13385088 |
| synthetic 1275 | arbitrary | 1 | 2 | 8 | 3 | 0 | 0.10304850 |
| synthetic 1278 | arbitrary | 5 | 0.4 | 6 | 0/2/2/0/0 | 0/2/0/0/0 | 0.13405143 |
| synthetic 1280 | threshold | 4 | 1 | 10 | 0/0/5/2 | 0/1/0/0 | 0.61623613 |
| synthetic 1281 | arbitrary | 4 | 2 | 12 | 2/0/0/0 | 0/0/0/0 | 0.19062328 |
| synthetic 1286 | threshold | 5 | 5 | 8 | 0/2/0/0/0 | 0/0/0/0/0 | 0.09886359 |
| synthetic 1292 | threshold | 1 | 5 | 11 | 2 | 0 | 0.26098614 |
| synthetic 1295 | threshold | 5 | 1 | 4 | 0/0/0/0/4 | 1/0/0/1/2 | 0.43611331 |
| synthetic 1298 | threshold | 5 | 0.4 | 11 | 2/3/0/2/4 | 0/4/1/5/0 | 0.39891155 |
| synthetic 1302 | arbitrary | 5 | 0.4 | 10 | 5/2/0/1/2 | 0/2/0/2/0 | 0.51814428 |
| synthetic 1307 | threshold | 1 | 1 | 7 | 4 | 0 | 0.18596183 |
| synthetic 1311 | arbitrary | 5 | 0.4 | 10 | 3/0/2/0/5 | 1/0/2/0/2 | 0.39742355 |
| synthetic 1322 | threshold | 5 | 1 | 11 | 0/2/4/0/2 | 0/0/0/0/0 | 0.65246278 |
| synthetic 1326 | arbitrary | 4 | 0.4 | 10 | 5/0/0/2 | 0/0/0/0 | 0.52630706 |
| synthetic 1328 | threshold | 2 | 0.1 | 7 | 2/5 | 5/2 | 0.42187961 |
| synthetic 1331 | threshold | 2 | 2 | 10 | 0/3 | 0/0 | 0.13901719 |
| synthetic 1334 | threshold | 5 | 1 | 5 | 3/0/1/1/0 | 0/0/4/1/0 | 0.43614728 |
| synthetic 1337 | threshold | 3 | 0.4 | 11 | 3/3/4 | 1/1/0 | 0.94449232 |
| synthetic 1344 | arbitrary | 4 | 2 | 4 | 0/1/2/0 | 0/1/0/0 | 0.01420325 |
| synthetic 1347 | arbitrary | 5 | 0.4 | 8 | 0/1/2/4/1 | 0/1/3/1/1 | 0.27220815 |
| synthetic 1349 | threshold | 3 | 10 | 4 | 0/2/2 | 0/0/4 | 0.33695772 |
| synthetic 1352 | threshold | 3 | 5 | 3 | 0/2/0 | 0/0/0 | 0.15769691 |
| synthetic 1353 | arbitrary | 2 | 1 | 6 | 3/1 | 1/1 | 0.09477010 |
| synthetic 1356 | arbitrary | 3 | 1 | 11 | 0/1/5 | 0/1/2 | 0.28040169 |
| synthetic 1362 | arbitrary | 4 | 10 | 8 | 2/2/0/4 | 2/2/0/1 | 0.40089778 |
| synthetic 1367 | threshold | 4 | 1 | 5 | 0/2/2/0 | 1/0/0/0 | 0.36322046 |
| synthetic 1368 | arbitrary | 3 | 1 | 5 | 5/0/0 | 0/1/0 | 0.22360879 |
| synthetic 1370 | threshold | 4 | 1 | 7 | 2/3/2/0 | 2/0/0/5 | 0.53098963 |
| synthetic 1373 | threshold | 3 | 1 | 9 | 4/0/5 | 0/0/0 | 0.27119890 |
| synthetic 1374 | arbitrary | 1 | 1 | 6 | 3 | 0 | 0.06657961 |
| synthetic 1376 | threshold | 4 | 0.1 | 5 | 0/5/0/0 | 0/2/0/3 | 0.23110558 |
| synthetic 1383 | arbitrary | 1 | 2 | 7 | 3 | 0 | 0.09485773 |
| synthetic 1385 | threshold | 4 | 1 | 8 | 3/0/0/5 | 1/5/0/2 | 0.55681790 |
| synthetic 1388 | threshold | 3 | 10 | 10 | 0/0/2 | 0/0/0 | 0.17158924 |
| synthetic 1389 | arbitrary | 2 | 1 | 4 | 1/2 | 1/0 | 0.64357850 |
| synthetic 1397 | threshold | 2 | 2 | 6 | 2/0 | 0/0 | 0.19428550 |
| synthetic 1400 | threshold | 2 | 2 | 4 | 3/0 | 0/0 | 0.26864773 |
| synthetic 1404 | arbitrary | 5 | 0.4 | 4 | 2/0/1/1/0 | 0/0/1/1/0 | 0.04353959 |
| synthetic 1407 | arbitrary | 4 | 0.4 | 11 | 3/2/4/1 | 0/2/0/1 | 0.77282856 |
| synthetic 1409 | threshold | 2 | 2 | 9 | 2/3 | 0/0 | 0.58934073 |
| synthetic 1410 | arbitrary | 4 | 1 | 5 | 3/0/1/1 | 0/0/1/1 | 0.06475371 |
| synthetic 1413 | arbitrary | 2 | 2 | 8 | 3/2 | 1/0 | 0.50174402 |
| synthetic 1421 | threshold | 1 | 0.1 | 5 | 5 | 0 | 0.21523492 |
| synthetic 1424 | threshold | 4 | 0.4 | 3 | 0/3/0/0 | 0/0/0/3 | 0.46786331 |
| synthetic 1431 | arbitrary | 1 | 0.1 | 4 | 2 | 0 | 0.33154439 |
| synthetic 1440 | arbitrary | 4 | 0.1 | 6 | 1/0/0/5 | 1/0/0/2 | 0.02707007 |
| synthetic 1442 | threshold | 1 | 0.1 | 10 | 5 | 1 | 0.17434769 |
| synthetic 1451 | threshold | 2 | 0.4 | 10 | 5/3 | 1/0 | 0.64636848 |
| synthetic 1452 | arbitrary | 5 | 0.1 | 4 | 1/0/0/3/0 | 1/0/0/1/0 | 0.31438594 |
| synthetic 1457 | threshold | 2 | 2 | 8 | 3/0 | 0/0 | 0.29893564 |
| synthetic 1458 | arbitrary | 2 | 0.4 | 3 | 0/3 | 0/1 | 0.12436714 |
| synthetic 1460 | threshold | 1 | 0.4 | 12 | 4 | 2 | 0.26484000 |
| synthetic 1463 | threshold | 4 | 0.4 | 9 | 2/2/4/0 | 2/2/0/0 | 0.30214236 |
| synthetic 1466 | threshold | 3 | 0.1 | 7 | 4/3/0 | 2/5/0 | 0.44392584 |
| synthetic 1467 | arbitrary | 5 | 1 | 9 | 5/0/0/3/0 | 0/0/0/3/0 | 0.44531585 |
| synthetic 1469 | threshold | 3 | 2 | 2 | 2/0/0 | 0/1/1 | 0.13385581 |
| synthetic 1476 | arbitrary | 2 | 0.4 | 6 | 1/3 | 1/0 | 0.38108909 |
| synthetic 1485 | arbitrary | 5 | 0.4 | 11 | 1/4/1/0/5 | 2/1/1/0/0 | 0.33489399 |
| synthetic 1490 | threshold | 5 | 1 | 4 | 0/4/0/0/0 | 1/1/1/1/0 | 0.42354201 |
| synthetic 1496 | threshold | 5 | 1 | 5 | 0/0/4/0/1 | 0/0/0/0/1 | 0.40604385 |
| synthetic 1497 | arbitrary | 4 | 2 | 3 | 0/0/2/1 | 1/0/1/1 | 0.05581310 |
| synthetic 1499 | threshold | 4 | 10 | 10 | 0/2/5/3 | 0/5/5/0 | 0.20269551 |
| synthetic 1500 | arbitrary | 5 | 1 | 12 | 1/3/3/3/2 | 1/0/0/1/0 | 0.74360973 |
| synthetic 1502 | threshold | 5 | 1 | 7 | 0/2/2/2/0 | 0/0/2/0/0 | 0.58427908 |
| synthetic 1503 | arbitrary | 3 | 1 | 12 | 3/2/0 | 0/2/0 | 0.24071704 |
| synthetic 1508 | threshold | 3 | 5 | 6 | 2/0/4 | 5/1/0 | 0.27073315 |
| synthetic 1509 | arbitrary | 3 | 0.1 | 8 | 1/3/1 | 1/0/1 | 0.17844602 |
| synthetic 1517 | threshold | 2 | 5 | 7 | 2/0 | 0/0 | 0.02815310 |
| synthetic 1518 | arbitrary | 3 | 0.4 | 12 | 1/4/5 | 1/0/0 | 0.56094842 |
| synthetic 1526 | threshold | 1 | 2 | 6 | 3 | 0 | 0.26030997 |
| synthetic 1532 | threshold | 4 | 0.1 | 3 | 3/0/0/0 | 0/3/0/0 | 0.32779337 |
| synthetic 1535 | threshold | 3 | 0.4 | 5 | 2/3/0 | 0/0/0 | 0.55882584 |
| synthetic 1536 | arbitrary | 3 | 1 | 10 | 5/4/1 | 0/1/1 | 0.19638785 |
| synthetic 1544 | threshold | 2 | 2 | 4 | 3/0 | 0/0 | 0.10009518 |
| synthetic 1547 | threshold | 3 | 0.4 | 10 | 5/0/5 | 1/5/4 | 0.47646455 |
| synthetic 1548 | arbitrary | 4 | 1 | 10 | 4/2/0/0 | 0/2/0/0 | 0.10631668 |
| synthetic 1553 | threshold | 4 | 0.4 | 11 | 3/0/4/4 | 3/1/5/2 | 0.34490469 |
| synthetic 1557 | arbitrary | 3 | 2 | 3 | 1/0/2 | 1/0/0 | 0.09746415 |
| synthetic 1559 | threshold | 3 | 0.4 | 2 | 2/0/0 | 0/0/1 | 0.47070998 |
| synthetic 1560 | arbitrary | 5 | 1 | 7 | 4/0/1/0/1 | 0/0/1/0/1 | 0.16127480 |
| synthetic 1575 | arbitrary | 5 | 0.4 | 9 | 4/4/1/0/0 | 1/0/1/0/1 | 0.72213417 |
| synthetic 1577 | threshold | 4 | 0.1 | 10 | 4/2/3/1 | 0/0/5/5 | 0.62650453 |
| synthetic 1578 | arbitrary | 3 | 0.4 | 12 | 2/1/3 | 0/1/0 | 0.47022125 |
| synthetic 1580 | threshold | 5 | 1 | 11 | 4/0/2/0/2 | 1/0/0/0/0 | 0.80171613 |
| synthetic 1581 | arbitrary | 3 | 10 | 11 | 2/1/3 | 0/1/1 | 0.45038585 |
| synthetic 1583 | threshold | 5 | 0.4 | 8 | 0/2/2/3/0 | 0/0/0/1/0 | 1.28105236 |
| synthetic 1586 | threshold | 5 | 0.4 | 12 | 2/0/5/0/5 | 5/0/0/5/2 | 0.48810393 |
| synthetic 1589 | threshold | 4 | 2 | 11 | 2/2/0/3 | 0/0/0/0 | 0.92750412 |
| synthetic 1592 | threshold | 4 | 5 | 11 | 0/0/2/0 | 0/0/0/0 | 0.16318453 |
| synthetic 1593 | arbitrary | 4 | 0.4 | 4 | 3/1/0/0 | 1/1/0/0 | 0.59028740 |
| synthetic 1598 | threshold | 5 | 1 | 6 | 2/1/0/0/3 | 0/4/0/0/2 | 0.46564563 |
| synthetic 1599 | arbitrary | 2 | 10 | 8 | 0/5 | 0/0 | 0.13701277 |
| synthetic 1601 | threshold | 2 | 0.4 | 6 | 0/5 | 2/0 | 0.14691723 |
| synthetic 1602 | arbitrary | 5 | 0.1 | 7 | 2/1/0/3/0 | 0/1/0/3/0 | 0.26778590 |
| synthetic 1604 | threshold | 3 | 2 | 2 | 0/0/2 | 0/0/0 | 0.05868286 |
| synthetic 1607 | threshold | 4 | 5 | 6 | 4/2/0/0 | 5/1/0/0 | 0.21407567 |
| synthetic 1610 | threshold | 3 | 2 | 8 | 3/5/0 | 0/3/5 | 0.36782741 |
| synthetic 1614 | arbitrary | 1 | 0.1 | 9 | 4 | 2 | 0.10030333 |
| synthetic 1616 | threshold | 5 | 0.4 | 8 | 5/3/0/0/0 | 2/0/0/0/0 | 0.93021189 |
| synthetic 1617 | arbitrary | 4 | 2 | 11 | 0/4/0/4 | 0/0/0/0 | 1.10343798 |
| synthetic 1622 | threshold | 5 | 5 | 6 | 0/0/2/0/0 | 0/0/0/0/0 | 0.10868098 |
| synthetic 1625 | threshold | 4 | 0.1 | 11 | 4/4/0/3 | 5/2/1/3 | 0.21852615 |
| synthetic 1626 | arbitrary | 2 | 0.1 | 9 | 5/3 | 0/0 | 0.40949955 |
| synthetic 1628 | threshold | 5 | 0.1 | 5 | 0/0/3/2/0 | 2/0/3/0/0 | 0.17742760 |
| synthetic 1632 | arbitrary | 5 | 2 | 12 | 1/0/0/2/2 | 1/0/0/0/0 | 0.17783985 |
| synthetic 1634 | threshold | 4 | 2 | 7 | 0/0/2/3 | 0/0/0/0 | 0.63254509 |
| synthetic 1635 | arbitrary | 3 | 0.1 | 6 | 2/3/1 | 0/0/1 | 0.68965834 |
| synthetic 1641 | arbitrary | 4 | 0.1 | 10 | 5/2/0/0 | 1/2/0/0 | 0.10939460 |
| synthetic 1649 | threshold | 4 | 1 | 7 | 2/3/0/0 | 0/0/1/0 | 0.58700213 |
| synthetic 1650 | arbitrary | 2 | 1 | 9 | 0/5 | 1/0 | 0.40048896 |
| synthetic 1652 | threshold | 3 | 2 | 9 | 0/0/4 | 0/0/0 | 0.17662860 |
| synthetic 1653 | arbitrary | 3 | 2 | 7 | 2/0/4 | 0/0/0 | 0.72278932 |
| synthetic 1658 | threshold | 3 | 10 | 7 | 2/3/2 | 0/0/0 | 0.55143949 |
| synthetic 1659 | arbitrary | 4 | 2 | 8 | 0/1/1/5 | 0/1/1/0 | 0.12301879 |
| synthetic 1664 | threshold | 5 | 0.4 | 10 | 2/0/3/0/5 | 0/0/0/2/0 | 0.78084012 |
| synthetic 1667 | threshold | 5 | 1 | 6 | 0/2/0/0/3 | 0/0/0/0/0 | 0.73782078 |
| synthetic 1674 | arbitrary | 1 | 5 | 11 | 4 | 0 | 0.40489809 |
| synthetic 1676 | threshold | 1 | 2 | 7 | 2 | 0 | 0.24437327 |
| synthetic 1680 | arbitrary | 4 | 0.4 | 12 | 4/4/1/3 | 1/1/1/0 | 0.56942011 |
| synthetic 1682 | threshold | 3 | 1 | 12 | 4/3/4 | 0/0/0 | 0.60803127 |
| synthetic 1685 | threshold | 5 | 5 | 12 | 0/0/0/2/0 | 0/0/0/0/0 | 0.15711978 |
| synthetic 1691 | threshold | 5 | 0.4 | 11 | 4/2/3/0/0 | 0/0/0/3/0 | 0.89797142 |
| synthetic 1694 | threshold | 4 | 0.1 | 8 | 0/1/3/4 | 0/1/0/5 | 0.44586729 |
| synthetic 1700 | threshold | 3 | 2 | 11 | 2/2/2 | 0/0/0 | 0.88023047 |
| synthetic 1703 | threshold | 3 | 1 | 2 | 0/2/0 | 0/0/0 | 0.33530238 |
| synthetic 1704 | arbitrary | 3 | 2 | 3 | 1/2/0 | 1/0/0 | 0.08678719 |
| synthetic 1706 | threshold | 4 | 2 | 10 | 2/0/5/0 | 0/0/0/0 | 0.48568752 |
| synthetic 1707 | arbitrary | 3 | 2 | 3 | 3/0/0 | 0/0/0 | 0.43071049 |
| synthetic 1709 | threshold | 2 | 1 | 10 | 3/4 | 0/0 | 0.26109823 |
| synthetic 1710 | arbitrary | 2 | 0.4 | 9 | 2/0 | 0/0 | 0.20262586 |
| synthetic 1712 | threshold | 2 | 0.1 | 11 | 5/5 | 5/3 | 0.31459007 |
| synthetic 1715 | threshold | 2 | 1 | 3 | 2/0 | 0/0 | 0.22225538 |
| synthetic 1716 | arbitrary | 4 | 0.4 | 10 | 0/2/0/4 | 0/0/0/1 | 0.40326183 |
| synthetic 1718 | threshold | 2 | 1 | 6 | 0/3 | 0/0 | 0.18632578 |
| synthetic 1721 | threshold | 3 | 5 | 10 | 3/3/4 | 4/1/5 | 0.42811200 |
| synthetic 1722 | arbitrary | 5 | 10 | 8 | 3/0/2/2/1 | 0/0/2/0/1 | 0.78447992 |
| synthetic 1725 | arbitrary | 3 | 0.1 | 12 | 3/5/2 | 1/2/0 | 0.83481914 |
| synthetic 1730 | threshold | 3 | 1 | 3 | 0/0/2 | 0/0/0 | 0.36268305 |
| synthetic 1734 | arbitrary | 4 | 0.1 | 10 | 2/0/0/3 | 0/0/0/0 | 0.85609839 |
| synthetic 1736 | threshold | 5 | 2 | 7 | 2/2/0/2/0 | 0/2/0/0/0 | 0.40057678 |
| synthetic 1737 | arbitrary | 3 | 1 | 10 | 5/0/2 | 1/0/0 | 0.27874204 |
| synthetic 1742 | threshold | 5 | 1 | 7 | 3/0/0/2/2 | 1/1/0/3/2 | 0.41565492 |
| synthetic 1743 | arbitrary | 4 | 0.4 | 8 | 3/2/0/2 | 0/2/0/0 | 0.28456139 |
| synthetic 1745 | threshold | 2 | 0.4 | 9 | 4/5 | 5/4 | 0.00012042 |
| synthetic 1748 | threshold | 3 | 0.1 | 5 | 1/0/4 | 3/2/0 | 0.15275022 |
| synthetic 1752 | arbitrary | 2 | 0.1 | 11 | 3/4 | 1/0 | 0.83126598 |
| synthetic 1754 | threshold | 4 | 1 | 3 | 0/3/0/0 | 0/0/0/0 | 0.32624316 |
| synthetic 1758 | arbitrary | 3 | 5 | 12 | 0/2/2 | 0/0/2 | 0.12814777 |
| synthetic 1760 | threshold | 2 | 1 | 3 | 3/0 | 0/0 | 0.42054363 |
| synthetic 1766 | threshold | 5 | 2 | 8 | 0/3/0/2/0 | 0/0/0/0/0 | 0.31843675 |
| synthetic 1767 | arbitrary | 2 | 0.4 | 9 | 4/0 | 1/0 | 0.02144544 |
| synthetic 1770 | arbitrary | 2 | 2 | 12 | 0/4 | 0/0 | 0.14919578 |
| synthetic 1772 | threshold | 2 | 5 | 3 | 0/3 | 0/0 | 0.00052041 |
| synthetic 1775 | threshold | 5 | 1 | 8 | 3/2/2/0/0 | 0/0/0/0/0 | 0.42320419 |
| synthetic 1781 | threshold | 2 | 1 | 5 | 4/0 | 0/0 | 0.25751944 |
| synthetic 1785 | arbitrary | 5 | 0.1 | 11 | 1/3/2/0/0 | 1/3/0/0/0 | 0.18372327 |
| synthetic 1787 | threshold | 5 | 2 | 12 | 5/0/0/0/0 | 0/0/0/0/0 | 0.13765160 |
| synthetic 1788 | arbitrary | 2 | 2 | 12 | 2/0 | 0/0 | 0.08802742 |
| synthetic 1790 | threshold | 4 | 0.4 | 6 | 0/2/4/0 | 1/3/0/2 | 0.37226350 |
| synthetic 1794 | arbitrary | 4 | 2 | 5 | 1/1/0/2 | 1/1/0/0 | 0.17221881 |
| synthetic 1796 | threshold | 5 | 10 | 3 | 2/0/0/1/0 | 0/0/0/2/1 | 0.15147199 |
| synthetic 1800 | arbitrary | 4 | 1 | 11 | 5/4/0/1 | 1/0/0/1 | 0.19749090 |
| synthetic 1802 | threshold | 2 | 0.4 | 5 | 5/0 | 0/2 | 0.02629253 |
| synthetic 1805 | threshold | 3 | 0.4 | 9 | 2/2/4 | 0/2/1 | 0.67018619 |
| synthetic 1811 | threshold | 5 | 5 | 8 | 2/0/0/0/0 | 0/0/0/0/0 | 0.02260745 |
| synthetic 1817 | threshold | 4 | 10 | 11 | 0/2/0/0 | 0/0/0/0 | 0.10718310 |
| synthetic 1818 | arbitrary | 5 | 1 | 9 | 5/0/3/0/1 | 0/0/3/0/1 | 0.12501238 |
| synthetic 1821 | arbitrary | 1 | 0.4 | 5 | 5 | 0 | 0.06427107 |
| synthetic 1823 | threshold | 4 | 2 | 7 | 2/0/0/0 | 0/0/0/0 | 0.30127985 |
| synthetic 1824 | arbitrary | 4 | 0.4 | 4 | 1/0/3/0 | 1/0/1/0 | 0.13501879 |
| synthetic 1827 | arbitrary | 5 | 2 | 7 | 1/4/2/0/0 | 1/1/0/0/0 | 0.37455047 |
| synthetic 1829 | threshold | 2 | 1 | 9 | 2/5 | 0/0 | 0.68180998 |
| synthetic 1833 | arbitrary | 3 | 1 | 12 | 2/2/1 | 2/0/1 | 0.24581186 |
| synthetic 1838 | threshold | 4 | 0.1 | 9 | 3/3/0/3 | 0/5/0/0 | 0.72746455 |
| synthetic 1839 | arbitrary | 4 | 2 | 5 | 1/3/0/0 | 1/0/1/1 | 0.35912597 |
| synthetic 1841 | threshold | 1 | 0.1 | 3 | 3 | 0 | 0.00111114 |
| synthetic 1844 | threshold | 3 | 2 | 12 | 0/2/2 | 0/0/0 | 0.42139883 |
| synthetic 1848 | arbitrary | 5 | 5 | 12 | 0/5/0/1/3 | 0/2/0/1/3 | 0.03979124 |
| synthetic 1850 | threshold | 5 | 1 | 7 | 3/4/0/0/0 | 1/0/0/0/0 | 0.57925033 |
| synthetic 1851 | arbitrary | 1 | 0.1 | 7 | 3 | 0 | 0.20390763 |
| synthetic 1853 | threshold | 2 | 2 | 12 | 0/2 | 0/0 | 0.10432092 |
| synthetic 1854 | arbitrary | 3 | 1 | 4 | 2/1/0 | 0/1/0 | 0.15743701 |
| synthetic 1856 | threshold | 4 | 5 | 11 | 0/3/4/4 | 3/3/5/0 | 0.24629935 |
| synthetic 1857 | arbitrary | 3 | 10 | 9 | 0/3/0 | 0/1/0 | 0.06153237 |
| synthetic 1859 | threshold | 5 | 5 | 11 | 3/0/0/0/0 | 0/0/0/0/0 | 0.06968205 |
| synthetic 1860 | arbitrary | 5 | 0.1 | 9 | 1/0/3/2/0 | 1/0/0/0/0 | 0.72648152 |
| synthetic 1863 | arbitrary | 5 | 2 | 5 | 0/2/2/1/0 | 0/0/0/1/0 | 0.73395335 |
| synthetic 1865 | threshold | 1 | 1 | 9 | 2 | 0 | 0.43202477 |
| synthetic 1866 | arbitrary | 2 | 0.1 | 8 | 3/5 | 0/1 | 0.51851591 |
| synthetic 1868 | threshold | 5 | 0.1 | 6 | 2/0/0/1/3 | 2/0/3/1/0 | 0.15745020 |
| synthetic 1871 | threshold | 3 | 1 | 6 | 3/0/3 | 3/3/0 | 0.02304658 |
| synthetic 1874 | threshold | 2 | 1 | 3 | 0/3 | 0/0 | 0.09518801 |
| synthetic 1877 | threshold | 4 | 0.1 | 11 | 5/4/2/0 | 5/0/0/0 | 0.82275827 |
| synthetic 1880 | threshold | 4 | 0.1 | 3 | 0/0/2/1 | 2/0/0/1 | 0.41558214 |
| synthetic 1881 | arbitrary | 1 | 0.1 | 12 | 5 | 1 | 0.25069835 |
| synthetic 1883 | threshold | 2 | 2 | 4 | 0/3 | 0/0 | 0.24709150 |
| synthetic 1887 | arbitrary | 4 | 1 | 12 | 0/5/1/0 | 0/0/1/0 | 0.18760384 |
| synthetic 1889 | threshold | 2 | 0.4 | 11 | 5/2 | 0/0 | 0.51542751 |
| synthetic 1892 | threshold | 2 | 1 | 9 | 2/0 | 0/0 | 0.38289085 |
| synthetic 1893 | arbitrary | 2 | 0.4 | 12 | 3/2 | 0/0 | 0.65234753 |
| synthetic 1896 | arbitrary | 3 | 10 | 6 | 3/1/2 | 1/1/2 | 0.07907539 |
| synthetic 1899 | arbitrary | 5 | 2 | 9 | 2/1/1/1/2 | 0/1/1/1/0 | 0.65068925 |
| synthetic 1905 | arbitrary | 4 | 0.4 | 9 | 4/0/1/0 | 0/0/1/0 | 0.30016463 |
| synthetic 1907 | threshold | 5 | 1 | 4 | 2/0/2/0/0 | 0/0/0/0/0 | 0.48910306 |
| synthetic 1908 | arbitrary | 4 | 5 | 9 | 1/0/2/0 | 1/0/0/0 | 0.14588549 |
| synthetic 1910 | threshold | 1 | 0.4 | 10 | 3 | 1 | 0.30436564 |
| synthetic 1916 | threshold | 1 | 2 | 8 | 2 | 0 | 0.18978212 |
| synthetic 1917 | arbitrary | 4 | 2 | 7 | 2/4/1/0 | 0/0/1/0 | 0.82210861 |
| synthetic 1922 | threshold | 5 | 2 | 8 | 0/3/2/2/0 | 0/0/0/0/0 | 0.58292849 |
| synthetic 1923 | arbitrary | 5 | 5 | 3 | 0/0/1/0/2 | 0/0/1/1/1 | 0.01470816 |
| synthetic 1925 | threshold | 4 | 0.1 | 8 | 2/0/3/3 | 0/1/0/1 | 1.06244343 |
| synthetic 1929 | arbitrary | 1 | 0.4 | 4 | 3 | 1 | 0.04314073 |
| synthetic 1931 | threshold | 4 | 5 | 4 | 0/0/1/3 | 0/0/3/1 | 0.02849938 |
| synthetic 1932 | arbitrary | 1 | 2 | 3 | 3 | 1 | 0.17838914 |
| synthetic 1934 | threshold | 5 | 10 | 2 | 2/0/0/0/0 | 0/0/0/0/0 | 0.27052981 |
| synthetic 1940 | threshold | 2 | 1 | 10 | 4/0 | 0/0 | 0.32879221 |
| synthetic 1941 | arbitrary | 2 | 0.4 | 4 | 4/0 | 0/1 | 0.20598369 |
| synthetic 1947 | arbitrary | 2 | 5 | 4 | 3/0 | 0/0 | 0.35499275 |
| synthetic 1950 | arbitrary | 1 | 2 | 12 | 2 | 0 | 0.31774492 |
| synthetic 1952 | threshold | 3 | 5 | 12 | 5/3/4 | 3/4/5 | 0.01125266 |
| synthetic 1955 | threshold | 2 | 0.1 | 5 | 3/2 | 5/0 | 0.13328422 |
| synthetic 1956 | arbitrary | 4 | 5 | 6 | 1/0/2/2 | 1/0/0/2 | 0.08356813 |
| synthetic 1962 | arbitrary | 4 | 0.4 | 9 | 3/0/2/4 | 0/0/0/0 | 0.80753147 |
| synthetic 1964 | threshold | 5 | 0.1 | 12 | 4/0/2/4/2 | 0/0/4/1/5 | 0.52158264 |
| synthetic 1967 | threshold | 1 | 0.4 | 4 | 2 | 0 | 0.45896565 |
| synthetic 1974 | arbitrary | 2 | 0.1 | 11 | 1/5 | 1/1 | 0.42210316 |
| synthetic 1976 | threshold | 3 | 1 | 10 | 5/0/5 | 5/4/1 | 0.08432891 |
| synthetic 1979 | threshold | 2 | 0.1 | 7 | 3/4 | 3/1 | 0.47366433 |
| synthetic 1980 | arbitrary | 5 | 0.1 | 4 | 1/2/0/0/0 | 1/0/0/0/0 | 0.26959949 |
| synthetic 1983 | arbitrary | 2 | 0.1 | 7 | 3/1 | 1/1 | 0.16466438 |
| synthetic 1985 | threshold | 5 | 2 | 9 | 0/0/4/0/5 | 0/2/0/5/2 | 0.49884459 |
| synthetic 1986 | arbitrary | 2 | 10 | 9 | 4/5 | 0/0 | 0.17415179 |
| synthetic 1988 | threshold | 4 | 0.4 | 2 | 0/0/0/2 | 0/1/0/0 | 0.45215856 |
| synthetic 1989 | arbitrary | 2 | 10 | 10 | 3/1 | 0/1 | 0.23667321 |
| synthetic 1991 | threshold | 5 | 0.1 | 9 | 2/2/0/0/5 | 2/2/1/1/3 | 0.44820353 |
| synthetic 1992 | arbitrary | 4 | 5 | 3 | 0/0/0/2 | 0/0/0/0 | 0.23096447 |
| synthetic 1995 | arbitrary | 4 | 0.1 | 6 | 2/2/0/1 | 0/0/0/1 | 0.88968255 |
