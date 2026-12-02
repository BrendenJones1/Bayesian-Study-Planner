# Actions and utility

> Spec: "define 3+ specific actions for the system, define a utility function that expresses exam success and stress while depending on the query variables" and "compute the expected utility of each system action, take the best action, incorporate this into the calendar API".

For every course with an upcoming exam, the system chooses one of six actions per day: A = {0, 1, 2, 3, 4, 5} hours of study. The utility of a day's plan is the sum over courses of the chance of reaching each course's grade target, minus λ times the expected stress tomorrow. Both terms come from the two query variables ([inference.md](inference.md)). The plan with the highest expected utility within the day's free hours is found exactly by dynamic programming. The plan is written to Google Calendar by a client that has so far run only in dry-run mode (the live run is pending, issue #212; see [limitations.md](limitations.md)).

## Action set

**A = {0, 1, 2, 3, 4, 5} hours per course per day.** Every value is a full action: its expected utility is computed for every course, and the plan picks one value per course. None is a fallback. A day's plan is one action per course, for example MATH 100 = 3 h, COSC 121 = 0 h, STAT 230 = 2 h.

## How the spec's examples map onto A

The spec's example actions are members of A:

| Spec example | Action | Calendar result |
| --- | --- | --- |
| (i) "schedule an intense, mandatory 5-hour study block today" | 5 h for a course (called *intense*) | 5 hours of blocks titled `<COURSE>: 5 h study (mandatory)` and shown as busy |
| (ii) "schedule a light 1-hour review session" | 1 h for a course (called *light*) | One 1-hour block titled `<COURSE>: 1 h review` |
| (iii) "clear the calendar for a rest day" | 0 h for every course (called *rest*) | The planner's own blocks for that day are deleted and nothing is written |

The other three values, 2, 3 and 4 h, are actions in their own right. They let the planner give a course a middle amount of study, and they let one day's plan give different courses different amounts. Whether six hour-level actions per course meet "three or more specific actions" is one of the questions put to the instructor (issue #218, instructor question 3); the set is built as A regardless.

## Why the action is not a node

The networks contain only random variables. The action is a choice, not a random variable, so it has no node, and neither do the utility or the plan. Study hours (#4) is an ordinary root node with six states. The decision layer, outside the networks, sets it as evidence to each value of A in turn and reads the two query variables. This follows the instructor's feedback on v2, which had an Action node ([network.md](network.md)).

## Utility function

For a plan h = (h₁, …, h_n) that gives h_c hours to course c, out of n courses planned that day:

```latex
EU(h) = \sum_{c=1}^{n} p_c(h_c) \; - \; \lambda \, S\Big(\sum_c h_c\Big), \qquad \sum_c h_c \le H
```

| Symbol | Meaning |
| --- | --- |
| p_c(a) | P(Final % ≥ t_c \| evidence, hours = a): the chance that course c's final grade reaches the student's target t_c if the course gets a hours on the planned day. Between 0 and 1 |
| S(h) | E[Stress next \| evidence, hours = h], with stress states low, med, high weighted 0, 0.5, 1 and h capped at 5 in the query. Between 0 and 1 |
| λ | How much one unit of expected stress costs in units of probability of reaching a target. The student's setting |
| H | The day's hours budget |
| n | The number of courses planned that day: every course with an exam 1 to 14 days after the planned day. Decision pending (issue #218, Q13): whether to drop the 14-day limit |

For one course this is the spec's form, EU(a) = P(final ≥ t) − λ·E[stress next]. The reward depends on the query variable Final % and the cost on the query variable Stress next, so the utility depends on both query variables. The stress term depends on the plan only through the day's total hours, because tomorrow's stress is one quantity for the student, not one per course.

**The EU table** that the demo and the extension print has six rows per course: the action a, p_c(a), S(a) and EU_c(a) = p_c(a) − λ·S(a), the utility of that action on its own. The plan's EU uses the day's total hours, so the planned row is not always the row with the highest EU_c(a).

## λ, the student's setting

λ is a preference, never fitted to data. The student picks one of three presets: Grades first (λ = 0.1), Balanced (λ = 0.4) and Well-being first (λ = 1.0). Decision pending (issue #218, Q21): whether to widen the presets; this section describes the presets on main.

## Hours budget

H = min(free time, daily cap), in whole hours. Free time is read from Google Calendar free/busy for the planned day, inside the study window (default 08:00 to 22:00), counting only free blocks of at least 1 hour; the planner's own earlier blocks do not count as busy. The daily cap defaults to 6 h and is a setting. If Google is not connected or the request fails, H comes from the student's manual hours for that weekday, and the interface says which source was used.

## Solver: exact dynamic programming

Let G_k(h) be the best sum of p over the first k courses using exactly h hours:

```latex
G_0(0) = 0, \quad G_0(h > 0) = -\infty, \qquad G_k(h) = \max_{a \in A,\ a \le h} \big[\, G_{k-1}(h - a) + p_k(a) \,\big]
```

```latex
h^{*} = \arg\max_{0 \le h \le H} \big[\, G_n(h) - \lambda \, S(h) \,\big]
```

The plan is read back from the stored arg-max choices (Bellman 1957). It is exact for this utility because the stress cost depends on the plan only through the total hours. Cost: 6n grade queries and at most 6 stress queries, then O(n·H·6) additions. Ties are broken toward fewer total hours, then toward the earlier course in exam order. A course already settled by bounds (P = 0 or 1 at every action) is fixed at 0 h. Code: `solve_dp` in `eval/bsp_eval/decision.py` and `solveDp` in `extension/src/planner/dp.ts`, both held to brute-force enumeration and to each other by `shared/fixtures/decision-v3.json`.

## Greedy, as a comparison only

Greedy marginal allocation (Fox 1966) adds one hour at a time to the course whose next hour raises EU most, and stops when no single hour helps. It is exact when each course's gain per hour diminishes. P(final ≥ t) is a threshold reward, so the gain per hour need not diminish, and greedy can stop before the hour that pays. Greedy never chooses a plan; it is measured against the DP:

| Source | Greedy optimal | Optimality rate | Worst loss (EU) |
| --- | --- | --- | --- |
| Simulated runs, 4 weeks × 3 seeds | 141 of 142 | 99.3% | 0.00420782 |
| Named scenarios | 46 of 46 | 100.0% | 0 |
| Synthetic random instances (a stress test of the solver, not student behaviour) | 1317 of 2000 | 65.8% | 1.51908021 |

Source: `eval/results/greedy_vs_dp.md`. On the model's own instances greedy found the optimum on 141 of 142 (source: eval/results/greedy_vs_dp.md) simulated runs, and the worst loss was 0.41% (source: eval/results/greedy_vs_dp.md) of the DP plan's EU. On synthetic instances whose rows diminish, greedy was optimal in 100.0% (source: eval/results/greedy_vs_dp.md) of cases; on threshold-shaped rows in 40.5% (source: eval/results/greedy_vs_dp.md).

## Calendar output per action

| Action for a course | Events written | Title | Shown as | Deleted |
| --- | --- | --- | --- | --- |
| 0 h | None | — | — | That course's earlier planner blocks for the day |
| 1 h | One 1-hour block | `<COURSE>: 1 h review` | Free | Planner blocks no longer in the plan |
| 2, 3 or 4 h | h hours of blocks | `<COURSE>: <h> h study` | Free | Planner blocks no longer in the plan |
| 5 h | 5 hours of blocks | `<COURSE>: 5 h study (mandatory)` | Busy | Planner blocks no longer in the plan |
| 0 h for every course (rest day) | None, not even a marker | — | — | All of the planner's blocks for the day |

An action's hours go into one free block when one fits; otherwise they are split into whole-hour pieces of at least 1 hour, and every piece of a 5-hour action stays busy and mandatory. Titles contain the course code and hours only, never grades, probabilities or stress. The planner stores the id of every event it creates and patches or deletes only those ids; it never lists or reads other events. When Google is not connected, the popup offers a one-time `.ics` download of the last plan's study blocks, built by the same code and with the same titles as the Google blocks; it is an import, not a live sync. With no free/busy data, the blocks are placed in the day's study window, and today's blocks start no earlier than the moment of the download. A rest day gives a file with no events. The Python demo also writes an `.ics` file. Nothing is written to Canvas.

Status: these writes have been run in dry-run mode only, where every request is printed and none is sent. No event has been written to a live Google Calendar; that run is pending (issue #212), and [limitations.md](limitations.md) states what has and has not been run.

## What the results show about the trade-off

The spec asks for a utility that "balances exam success against student stress". The utility has both terms, and λ sets their exchange rate. On the committed tables the stress term is small next to the grade term, so the trade-off is only partly demonstrated:

- The three presets give the same plan for all three personas: 3 of 3 (source: eval/results/personas_v3.md).
- From 0 h to 5 h, E[stress next] rises by at most 0.0134 (source: eval/results/sensitivity_v3.md) across the five simulated students of the sensitivity sweeps, while P(final ≥ t) rises by up to 0.1070 (source: eval/results/sensitivity_v3.md) for the courses bounds do not settle. At λ = 0.4 the extra stress cost of 5 h over 0 h is at most 0.0054 (source: eval/results/sensitivity_v3.md).
- The one simulated student whose plan the presets change is far below the target (target 70%, coursework 50%): 5 h at Grades first, 5 h at Balanced and 4 h at Well-being first (source: eval/results/personas_v3.md). On the previous `within_assessment` tables it rested at Well-being first; on the committed `course_relative` tables study moves its P(final ≥ t) more, and it rests only from λ = 10 (source: eval/results/personas_v3.md).
- In a wider sweep of λ, beyond the presets, the struggling persona's plan first changes at λ = 20 (source: eval/results/personas_v3.md) and the advanced persona's at λ = 10 (source: eval/results/personas_v3.md). The typical persona's plan does not change anywhere from 0.1 to 50, because its E[stress next] is flat in hours when tomorrow's load is already high.

The plans the personas get are therefore set mostly by where P(final ≥ t) stops rising and by the hours budget, not by λ. [limitations.md](limitations.md) states this with the other findings, and [demonstration.md](demonstration.md) gives the plans.
