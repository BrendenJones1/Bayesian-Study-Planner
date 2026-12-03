# Seven-day simulation: personas side by side (simulated data, seed 0)

Hours per day followed (each day: the on-demand plan if there was one, else the night plan).

| Day | struggling (date, total, per course) | typical (date, total, per course) | advanced (date, total, per course) |
| --- | --- | --- | --- |
| 1 | 2026-12-07, 6 h: MATH 100 2, CHEM 121 2, ECON 101 2 | 2026-12-07, 5 h: MATH 200 2, COSC 111 2, MATH 221 1 | 2026-12-07, 2 h: MATH 101 1, ECON 101 1 |
| 2 | 2026-12-08, 6 h: MATH 100 2, CHEM 121 2, ECON 101 2 | 2026-12-08, 5 h: MATH 200 2, COSC 111 2, MATH 221 1 | 2026-12-08, 2 h: MATH 101 1, ECON 101 1 |
| 3 | 2026-12-09, 6 h: MATH 100 2, CHEM 121 2, ECON 101 2 | 2026-12-09, 5 h: MATH 200 2, COSC 111 2, MATH 221 1 | 2026-12-09, 4 h: MATH 101 1, ECON 101 3 |
| 4 | 2026-12-10, 6 h: MATH 100 2, CHEM 121 2, ECON 101 2 | 2026-12-10, 4 h: MATH 200 2, COSC 111 1, MATH 221 1 | 2026-12-10, 2 h: MATH 101 1, ECON 101 1 |
| 5 | 2026-12-11, 6 h: MATH 100 2, CHEM 121 1, ECON 101 3 | 2026-12-11, 5 h: MATH 200 1, COSC 111 2, MATH 221 2 | 2026-12-11, 2 h: MATH 101 1, ECON 101 1 |
| 6 | 2026-12-12, 6 h: MATH 100 1, CHEM 121 2, ECON 101 3 | 2026-12-12, 5 h: MATH 200 1, COSC 111 1, MATH 221 3 | 2026-12-12, 4 h: MATH 101 3, ECON 101 1 |
| 7 | 2026-12-13, 6 h: MATH 100 1, CHEM 121 2, ECON 101 3 | 2026-12-13, 5 h: MATH 200 2, COSC 111 1, MATH 221 2 | 2026-12-13, 3 h: MATH 101 2, ECON 101 1 |

| Total over the week | struggling | typical | advanced |
| --- | --- | --- | --- |
| All courses (h) | 42 | 34 | 19 |
| Hours per day | 6 6 6 6 6 6 6 | 5 5 5 4 5 5 5 | 2 2 4 2 2 4 3 |
| Per course (h) | MATH 100 12, CHEM 121 13, ECON 101 17 | MATH 200 12, COSC 111 11, MATH 221 11 | MATH 101 10, ECON 101 9 |

## What the numbers show (seed 0)

The struggling persona studies 42 h over the week and the advanced persona 19 h (typical: 34 h), so the struggling persona studies more hours than the advanced persona. The struggling persona has 3 planned courses and the advanced persona 2; per planned course and day that is 2.00 h against 1.36 h.

Daily profile of each persona: hours per day, the share of the week's hours on days 1 to 3 (a week with the same hours every day gives 43%) and the days at the budget ceiling H:

- struggling: hours per day 6 6 6 6 6 6 6; days 1-3 hold 43% of the hours; at the ceiling H on 7 of 7 days.
- typical: hours per day 5 5 5 4 5 5 5; days 1-3 hold 44% of the hours; at the ceiling H on 6 of 7 days.
- advanced: hours per day 2 2 4 2 2 4 3; days 1-3 hold 42% of the hours; at the ceiling H on 0 of 7 days.

Days on which the courses that were not settled by bounds get different hours: struggling: 3 of 7 days (days 5, 6, 7); typical: 7 of 7 days (days 1, 2, 3, 4, 5, 6, 7); advanced: 3 of 7 days (days 3, 6, 7).

Rest days (0 h in total) and where each came from: struggling: 0; typical: 0; advanced: 0.

Courses that get 0 h on all 7 days (seed 0): struggling: none; typical: none; advanced: none.

The overview's three expectations, one by one (seed 0):

- The struggling student front-loads study: not observed. Rule: observed when days 1-3 hold more than 48% of the week's hours (the uniform 43% plus 5 points). Struggling: 43%; hours per day 6 6 6 6 6 6 6; at the ceiling H on 7 of 7 days.
- The advanced student rests more: not observed. Rest days from expected utility: advanced 0, struggling 0.
- Hard modules pull hours earlier: not testable in this simulation. Each persona's module difficulty is fixed for the week; the difficulty scenarios test it.

Re-planning: struggling re-planned on demand on 6 days (1, 2, 3, 4, 5, 7), changing the hours on 0; calendar requests over the week: POST 21; typical re-planned on demand on 6 days (1, 2, 3, 4, 5, 7), changing the hours on 1; calendar requests over the week: POST 21, PATCH 2; advanced re-planned on demand on 5 days (1, 3, 4, 6, 7), changing the hours on 1; calendar requests over the week: POST 14, PATCH 2; rest-week re-planned on demand on 3 days (1, 4, 7), changing the hours on 1; calendar requests over the week: POST 8, DELETE 2.

Days on which the plan used the whole hours budget H: struggling 7 of 7; typical 6 of 7; advanced 0 of 7; rest-week 0 of 7.

Greedy against the DP on the week's plans: struggling 13 of 13 runs equal (largest EU loss 0.0000); typical 13 of 13 runs equal (largest EU loss 0.0000); advanced 12 of 12 runs equal (largest EU loss 0.0000); rest-week 10 of 10 runs equal (largest EU loss 0.0000).

## Across seeds 0, 1, 2

Each seed redraws the grade days and levels, taps, deadlines and whether the student follows each block. Only seed 0 has detailed outputs (the week files).

| Persona | Seed | Total hours | Rest days from expected utility | Rest days from bounds | Days at the budget ceiling | Share of hours on days 1-3 |
| --- | --- | --- | --- | --- | --- | --- |
| struggling | 0 | 42 | 0 | 0 | 7 of 7 | 43% |
| struggling | 1 | 42 | 0 | 0 | 7 of 7 | 43% |
| struggling | 2 | 42 | 0 | 0 | 7 of 7 | 43% |
| typical | 0 | 34 | 0 | 0 | 6 of 7 | 44% |
| typical | 1 | 33 | 0 | 0 | 5 of 7 | 45% |
| typical | 2 | 35 | 0 | 0 | 7 of 7 | 43% |
| advanced | 0 | 19 | 0 | 0 | 0 of 7 | 42% |
| advanced | 1 | 16 | 0 | 0 | 0 of 7 | 38% |
| advanced | 2 | 28 | 0 | 0 | 2 of 7 | 32% |

What is stable across seeds 0, 1, 2: the struggling persona studies more hours than the advanced persona in all seeds; no persona has a rest day from expected utility in any seed. The struggling persona's days 1-3 share beats the uniform 43% by more than 5 points in no seed. What varies: total hours by persona (struggling 42 h; typical 33 to 35 h; advanced 16 to 28 h) and days at the budget ceiling (struggling 7 of 7; typical 5 to 7 of 7; advanced 0 to 2 of 7).

## Rest-week scenario

Not a persona. The last coursework marks arrive on day 4 and settle both targets by arithmetic (ECON 101's 62% locked in, MATH 101's 75% out of reach), so the rest days after the marks come from the bounds. In this run the scenario has 0 rest days from expected utility (none) and 4 from bounds (4, 5, 6, 7), and sends 10 calendar requests over the week. The bounds days show the calendar behaviour; they say nothing about the model's tendency to rest.

- Day 1: 3 h; requests, night: POST 2; on demand: no requests
- Day 2: 3 h; requests, night: POST 2
- Day 3: 3 h; requests, night: POST 2
- Day 4: 0 h, rest day from bounds, all 2 courses settled; requests, night: POST 2; on demand: DELETE 2
- Day 5: 0 h, rest day from bounds, all 2 courses settled; requests, night: no requests
- Day 6: 0 h, rest day from bounds, all 2 courses settled; requests, night: no requests
- Day 7: 0 h, rest day from bounds, all 2 courses settled; requests, night: no requests; on demand: no requests

