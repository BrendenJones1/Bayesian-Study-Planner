# Seven-day simulation: personas side by side (simulated data, seed 0)

Hours per day followed (each day: the on-demand plan if there was one, else the night plan).

| Day | struggling (date, total, per course) | typical (date, total, per course) | advanced (date, total, per course) |
| --- | --- | --- | --- |
| 1 | 2026-12-07, 6 h: MATH 100 2, CHEM 121 2, ECON 101 2 | 2026-12-07, 5 h: MATH 200 2, COSC 111 2, MATH 221 1 | 2026-12-07, 2 h: MATH 101 1, ECON 101 1 |
| 2 | 2026-12-08, 0 h: MATH 100 0, CHEM 121 0, ECON 101 0 | 2026-12-08, 0 h: MATH 200 0, COSC 111 0, MATH 221 0 | 2026-12-08, 2 h: MATH 101 1, ECON 101 1 |
| 3 | 2026-12-09, 0 h: MATH 100 0, CHEM 121 0, ECON 101 0 | 2026-12-09, 0 h: MATH 200 0, COSC 111 0, MATH 221 0 | 2026-12-09, 4 h: MATH 101 1, ECON 101 3 |
| 4 | 2026-12-10, 0 h: MATH 100 0, CHEM 121 0, ECON 101 0 | 2026-12-10, 0 h: MATH 200 0, COSC 111 0, MATH 221 0 | 2026-12-10, 0 h: MATH 101 0, ECON 101 0 |
| 5 | 2026-12-11, 6 h: MATH 100 2, CHEM 121 2, ECON 101 2 | 2026-12-11, 5 h: MATH 200 2, COSC 111 2, MATH 221 1 | 2026-12-11, 3 h: MATH 101 1, ECON 101 2 |
| 6 | 2026-12-12, 6 h: MATH 100 2, CHEM 121 2, ECON 101 2 | 2026-12-12, 5 h: MATH 200 1, COSC 111 2, MATH 221 2 | 2026-12-12, 6 h: MATH 101 2, ECON 101 4 |
| 7 | 2026-12-13, 6 h: MATH 100 2, CHEM 121 2, ECON 101 2 | 2026-12-13, 5 h: MATH 200 1, COSC 111 2, MATH 221 2 | 2026-12-13, 6 h: MATH 101 2, ECON 101 4 |

| Total over the week | struggling | typical | advanced |
| --- | --- | --- | --- |
| All courses (h) | 24 | 20 | 23 |
| Hours per day | 6 0 0 0 6 6 6 | 5 0 0 0 5 5 5 | 2 2 4 0 3 6 6 |
| Per course (h) | MATH 100 8, CHEM 121 8, ECON 101 8 | MATH 200 6, COSC 111 8, MATH 221 6 | MATH 101 8, ECON 101 15 |

## What the numbers show (seed 0)

The struggling persona studies 24 h over the week and the advanced persona 23 h (typical: 20 h), so the struggling persona studies more hours than the advanced persona. The struggling persona has 3 planned courses and the advanced persona 2; per planned course and day that is 1.14 h against 1.64 h.

Daily profile of each persona: hours per day, the share of the week's hours on days 1 to 3 (a week with the same hours every day gives 43%) and the days at the budget ceiling H:

- struggling: hours per day 6 0 0 0 6 6 6; days 1-3 hold 25% of the hours; at the ceiling H on 4 of 7 days.
- typical: hours per day 5 0 0 0 5 5 5; days 1-3 hold 25% of the hours; at the ceiling H on 4 of 7 days.
- advanced: hours per day 2 2 4 0 3 6 6; days 1-3 hold 35% of the hours; at the ceiling H on 2 of 7 days.

Days on which the courses that were not settled by bounds get different hours: struggling: 0 of 7 days; typical: 4 of 7 days (days 1, 5, 6, 7); advanced: 4 of 7 days (days 3, 5, 6, 7).

Rest days (0 h in total) and where each came from: struggling: 3 (day 2: expected utility, day 3: expected utility, day 4: expected utility); typical: 3 (day 2: expected utility, day 3: expected utility, day 4: expected utility); advanced: 1 (day 4: expected utility).

Courses that get 0 h on all 7 days (seed 0): struggling: none; typical: none; advanced: none.

The overview's three expectations, one by one (seed 0):

- The struggling student front-loads study: not observed. Rule: observed when days 1-3 hold more than 48% of the week's hours (the uniform 43% plus 5 points). Struggling: 25%; hours per day 6 0 0 0 6 6 6; at the ceiling H on 4 of 7 days.
- The advanced student rests more: not observed. Rest days from expected utility: advanced 1, struggling 3.
- Hard modules pull hours earlier: not testable in this simulation. Each persona's module difficulty is fixed for the week; the difficulty scenarios test it.

Re-planning: struggling re-planned on demand on 6 days (1, 2, 3, 4, 5, 7), changing the hours on 0; calendar requests over the week: POST 12; typical re-planned on demand on 6 days (1, 2, 3, 4, 5, 7), changing the hours on 0; calendar requests over the week: POST 12; advanced re-planned on demand on 4 days (1, 3, 4, 7), changing the hours on 2; calendar requests over the week: POST 12, PATCH 1; rest-week re-planned on demand on 4 days (1, 4, 5, 7), changing the hours on 0; calendar requests over the week: none.

Days on which the plan used the whole hours budget H: struggling 4 of 7; typical 4 of 7; advanced 2 of 7; rest-week 0 of 7.

Greedy against the DP on the week's plans: struggling 13 of 13 runs equal (largest EU loss 0.0000); typical 13 of 13 runs equal (largest EU loss 0.0000); advanced 10 of 11 runs equal (largest EU loss 0.0109); rest-week 11 of 11 runs equal (largest EU loss 0.0000).

## Across seeds 0, 1, 2

Each seed redraws the grade days and levels, taps, deadlines and whether the student follows each block. Only seed 0 has detailed outputs (the week files).

| Persona | Seed | Total hours | Rest days from expected utility | Rest days from bounds | Days at the budget ceiling | Share of hours on days 1-3 |
| --- | --- | --- | --- | --- | --- | --- |
| struggling | 0 | 24 | 3 | 0 | 4 of 7 | 25% |
| struggling | 1 | 26 | 1 | 0 | 4 of 7 | 31% |
| struggling | 2 | 27 | 0 | 0 | 4 of 7 | 30% |
| typical | 0 | 20 | 3 | 0 | 4 of 7 | 25% |
| typical | 1 | 30 | 1 | 0 | 6 of 7 | 33% |
| typical | 2 | 25 | 2 | 0 | 5 of 7 | 20% |
| advanced | 0 | 23 | 1 | 0 | 2 of 7 | 35% |
| advanced | 1 | 12 | 1 | 0 | 0 of 7 | 33% |
| advanced | 2 | 24 | 2 | 0 | 3 of 7 | 25% |

What is stable across seeds 0, 1, 2: the struggling persona studies more hours than the advanced persona in all seeds; rest days from expected utility appear (14 in total over the seeds and personas). The struggling persona's days 1-3 share beats the uniform 43% by more than 5 points in no seed. What varies: total hours by persona (struggling 24 to 27 h; typical 20 to 30 h; advanced 12 to 24 h) and days at the budget ceiling (struggling 4 of 7; typical 4 to 6 of 7; advanced 0 to 3 of 7).

## Rest-week scenario

Not a persona. The last coursework marks arrive on day 4 and settle both targets by arithmetic (ECON 101's 62% locked in, MATH 101's 75% out of reach), so the rest days after the marks come from the bounds. In this run the scenario has 3 rest days from expected utility (1, 2, 3) and 4 from bounds (4, 5, 6, 7), and sends 0 calendar requests over the week. Because expected utility already rests before the marks arrive, no block exists for the bounds to delete, so the scenario does not show the calendar delete path at this lambda.

- Day 1: 0 h, rest day from expected utility; requests, night: no requests; on demand: no requests
- Day 2: 0 h, rest day from expected utility; requests, night: no requests
- Day 3: 0 h, rest day from expected utility; requests, night: no requests
- Day 4: 0 h, rest day from bounds, all 2 courses settled; requests, night: no requests; on demand: no requests
- Day 5: 0 h, rest day from bounds, all 2 courses settled; requests, night: no requests; on demand: no requests
- Day 6: 0 h, rest day from bounds, all 2 courses settled; requests, night: no requests
- Day 7: 0 h, rest day from bounds, all 2 courses settled; requests, night: no requests; on demand: no requests

