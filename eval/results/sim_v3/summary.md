# Seven-day simulation: personas side by side (simulated data, seed 0)

Hours per day followed (each day: the on-demand plan if there was one, else the night plan).

| Day | struggling (date, total, per course) | typical (date, total, per course) | advanced (date, total, per course) |
| --- | --- | --- | --- |
| 1 | 2026-12-07, 6 h: MATH 100 0, CHEM 121 3, ECON 101 3 | 2026-12-07, 5 h: MATH 200 2, COSC 111 2, MATH 221 1 | 2026-12-07, 2 h: MATH 101 1, ECON 101 1 |
| 2 | 2026-12-08, 6 h: MATH 100 0, CHEM 121 3, ECON 101 3 | 2026-12-08, 5 h: MATH 200 2, COSC 111 2, MATH 221 1 | 2026-12-08, 2 h: MATH 101 1, ECON 101 1 |
| 3 | 2026-12-09, 6 h: MATH 100 0, CHEM 121 2, ECON 101 4 | 2026-12-09, 5 h: MATH 200 2, COSC 111 2, MATH 221 1 | 2026-12-09, 4 h: MATH 101 1, ECON 101 3 |
| 4 | 2026-12-10, 6 h: MATH 100 0, CHEM 121 3, ECON 101 3 | 2026-12-10, 5 h: MATH 200 3, COSC 111 1, MATH 221 1 | 2026-12-10, 2 h: MATH 101 1, ECON 101 1 |
| 5 | 2026-12-11, 6 h: MATH 100 0, CHEM 121 3, ECON 101 3 | 2026-12-11, 5 h: MATH 200 2, COSC 111 3, MATH 221 0 | 2026-12-11, 2 h: MATH 101 1, ECON 101 1 |
| 6 | 2026-12-12, 6 h: MATH 100 0, CHEM 121 3, ECON 101 3 | 2026-12-12, 5 h: MATH 200 0, COSC 111 1, MATH 221 4 | 2026-12-12, 4 h: MATH 101 3, ECON 101 1 |
| 7 | 2026-12-13, 2 h: MATH 100 0, CHEM 121 1, ECON 101 1 | 2026-12-13, 5 h: MATH 200 0, COSC 111 1, MATH 221 4 | 2026-12-13, 3 h: MATH 101 2, ECON 101 1 |

| Total over the week | struggling | typical | advanced |
| --- | --- | --- | --- |
| All courses (h) | 38 | 35 | 19 |
| Hours per day | 6 6 6 6 6 6 2 | 5 5 5 5 5 5 5 | 2 2 4 2 2 4 3 |
| Per course (h) | MATH 100 0, CHEM 121 18, ECON 101 20 | MATH 200 11, COSC 111 12, MATH 221 12 | MATH 101 10, ECON 101 9 |

## What the numbers show

The struggling persona studies 38 h over the week and the advanced persona 19 h (typical: 35 h), so the struggling persona studies more hours than the advanced persona. The struggling persona has 3 planned courses and the advanced persona 2; per planned course and day that is 1.81 h against 1.36 h.

Days on which the courses that were not settled by bounds get different hours: struggling: 7 of 7 days (days 1, 2, 3, 4, 5, 6, 7); typical: 7 of 7 days (days 1, 2, 3, 4, 5, 6, 7); advanced: 3 of 7 days (days 3, 6, 7).

Rest days (0 h in total) and where each came from: struggling: 0; typical: 0; advanced: 0.

Courses that get 0 h on all 7 days: struggling: MATH 100; typical: none; advanced: none.

Share of the week's hours on days 1 to 3: struggling 47%, typical 43%, advanced 42%.

Against the overview's expectation: the struggling persona front-loading study holds here (early share 47% against the advanced persona's 42%); the advanced persona resting more does not hold here (0 rest days against the struggling persona's 0). Hard modules pulling hours earlier is not tested by this simulation, which keeps each persona's difficulty fixed.

Re-planning: struggling re-planned on demand on 6 days (1, 2, 3, 4, 5, 7), changing the hours on 1; calendar requests over the week: POST 14, PATCH 2; typical re-planned on demand on 6 days (1, 2, 3, 4, 5, 7), changing the hours on 0; calendar requests over the week: POST 19; advanced re-planned on demand on 5 days (1, 3, 4, 6, 7), changing the hours on 1; calendar requests over the week: POST 14, PATCH 2; rest-week re-planned on demand on 3 days (1, 4, 7), changing the hours on 1; calendar requests over the week: POST 7, DELETE 1.

Days on which the plan used the whole hours budget H: struggling 6 of 7; typical 7 of 7; advanced 0 of 7; rest-week 3 of 7.

Greedy against the DP on the week's plans: struggling 13 of 13 runs equal (largest EU loss 0.0000); typical 13 of 13 runs equal (largest EU loss 0.0000); advanced 12 of 12 runs equal (largest EU loss 0.0000); rest-week 6 of 10 runs equal (largest EU loss 0.0008).

## Rest-week scenario (bounds)

Not a persona. The last coursework marks arrive on day 4 and settle both targets by arithmetic (ECON 101's 62% locked in, MATH 101's 75% out of reach). The rest days it produces come from the bounds, not from expected utility; they show the calendar behaviour and say nothing about the model's tendency to rest.

- Day 1: 6 h; requests, night: POST 2; on demand: no requests
- Day 2: 6 h; requests, night: POST 2
- Day 3: 6 h; requests, night: POST 2
- Day 4: 0 h, rest day from bounds, all 2 courses settled; requests, night: POST 1; on demand: DELETE 1
- Day 5: 0 h, rest day from bounds, all 2 courses settled; requests, night: no requests
- Day 6: 0 h, rest day from bounds, all 2 courses settled; requests, night: no requests
- Day 7: 0 h, rest day from bounds, all 2 courses settled; requests, night: no requests; on demand: no requests

