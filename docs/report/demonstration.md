# Demonstration: simulated students

> Spec: "simulate different types of student scenarios (e.g., a struggling student vs. an advanced student) and show that the system adapts its scheduling behavior accordingly" and "demonstrate this with different concept difficulties that will result in the system taking different actions".

The three personas get different plans on the same day: 1 h, 5 h and 2 h in total for the struggling, typical and advanced students under Balanced (λ = 5). Days left changes the plan for all three students. A three-course day gives each course different hours. Different module difficulties change P(final ≥ t) but not the plan under the shipped tables; under the `course_relative` variant they change the plan of two personas. Everything here is simulated: no real student's data is used. All plans are for the planned day 2026-12-07 on the committed tables `priors/tables/cpts-v3.json`, unless the variant is named. Nothing was tuned to make a result hold.

## Personas

| Persona | Who | Plan under Balanced (λ = 5) | EU |
| --- | --- | --- | --- |
| Struggling | Mastery mostly low, little study so far, coursework near or below the target, heavy load | MATH 100 0, CHEM 121 0, ECON 101 1 (1 h) | -1.7444 |
| Typical | Medium mastery and study so far | MATH 200 2, COSC 111 2, MATH 221 1 (5 h) | -0.7333 |
| Advanced | High mastery, coursework above the target | MATH 101 1, ECON 101 1 (2 h) | -0.9307 |

Source: `eval/results/personas_v3.md`. Plans are hours per course in exam order. EU is negative at λ = 5 because the stress cost, λ times E[stress next], is larger than the sum of the probabilities. The struggling student's MATH 100, the course furthest below its target, gets 0 h at every preset (at Grades first, λ = 1, the other two courses get 3 h each): its first hours raise P(final ≥ t) by less than the other two courses' hours do. That is the threshold-reward behaviour the design says to report. The advanced student's P(final ≥ t) stops rising after 1 h in both courses, so more hours add stress cost and nothing else. The typical student's budget is 5 h, from the free/busy intervals the persona carries; the others have 6 h.

## Difficulty scenarios

The same student with every module easy and with every module hard:

| Persona | Default tables, easy | Default tables, hard | `course_relative`, easy | `course_relative`, hard |
| --- | --- | --- | --- | --- |
| Struggling | 0 / 0 / 1 (1 h) | 0 / 0 / 1 (1 h) | 2 / 2 / 2 (6 h) | 2 / 2 / 2 (6 h) |
| Typical | 2 / 2 / 1 (5 h) | 2 / 2 / 1 (5 h) | 2 / 1 / 2 (5 h) | 2 / 2 / 1 (5 h) |
| Advanced | 1 / 1 (2 h) | 1 / 1 (2 h) | 1 / 0 (1 h) | 1 / 1 (2 h) |

Source: `eval/results/personas_v3.md`. Under the default tables the plans are identical for all three personas. Under `course_relative` the typical student's COSC 111 gets 1 h with easy modules and 2 h with hard ones, and MATH 221 the reverse, and the advanced student's ECON 101 gets 0 h with easy modules and 1 h with hard ones. The spec's requirement that different concept difficulties give different actions is met under the variant for two personas and not met under the shipped tables. Decision pending (issue #218, Q1). [limitations.md](limitations.md) gives the reason and the size of the effect on P(final ≥ t).

## Days left and a multi-course day

The first course of each persona alone, with its exam 10, 5 and 2 days away (`gt7`, `d3_7`, `le2`), gives these hours under Balanced (source: `eval/results/personas_v3.md`):

| Persona | `gt7` | `d3_7` | `le2` |
| --- | --- | --- | --- |
| Struggling (MATH 100) | 0 h | 0 h | 5 h |
| Typical (MATH 200) | 3 h | 3 h | 5 h |
| Advanced (MATH 101) | 1 h | 0 h | 1 h |

The plan changes with days left for all three students; the struggling student gets 0 h at 10 and 5 days and 5 h at 2 days, and the advanced student 0 h at 5 days. A three-course day with a strong, a weak and a middling course gives MATH 101 1 h, MATH 200 3 h and CHEM 121 2 h (6 h) (source: `eval/results/personas_v3.md`).

## λ and the rest day

The three λ presets (1, 5 and 20) give the same plan for the typical persona and different plans for the other two: the struggling persona gets 6 h at Grades first, 1 h at Balanced and 0 h at Well-being first, and the advanced persona 2 h, 2 h and 0 h (source: `eval/results/personas_v3.md`). The far-below student (target 70% on coursework at 50%) gets 0 h at all three presets under the default tables, a rest day chosen by expected utility; in the wider λ sweep it gets 5 h at λ = 0.1 and 2 h at λ = 0.4, and under `course_relative` it gets 4 h, 1 h and 0 h at the three presets (source: `eval/results/personas_v3.md`). λ is large because StudentLife shows only a weak link between deadline load and stress: E[stress next] rises by at most 0.0134 (source: `eval/results/sensitivity_v3.md`) from 0 h to 5 h.

The `rest-day` scenario gives 0 h to both of its courses because bounds settle both targets before any inference (ECON 101's target already met, MATH 101's out of reach), not because expected utility traded grades against stress.

## Seven-day simulation

Each persona is simulated over the seven days before its first exam: each night the planner plans tomorrow from the evidence dated before that night, and on a day with new morning evidence (a grade, a stress tap, a new deadline) it re-plans the same day on demand. Grades, taps, deadlines and whether the student follows each block are drawn at random from a seed.

| Persona | Seed | Total hours | Rest days from expected utility | Rest days from bounds | Days at the budget ceiling | Share of hours on days 1-3 |
| --- | --- | --- | --- | --- | --- | --- |
| struggling | 0 | 32 | 0 | 0 | 4 of 7 | 28% |
| struggling | 1 | 20 | 3 | 0 | 3 of 7 | 10% |
| struggling | 2 | 18 | 4 | 0 | 3 of 7 | 33% |
| typical | 0 | 19 | 3 | 0 | 3 of 7 | 26% |
| typical | 1 | 30 | 1 | 0 | 6 of 7 | 33% |
| typical | 2 | 25 | 2 | 0 | 5 of 7 | 20% |
| advanced | 0 | 23 | 1 | 0 | 2 of 7 | 35% |
| advanced | 1 | 12 | 1 | 0 | 0 of 7 | 33% |
| advanced | 2 | 24 | 2 | 0 | 3 of 7 | 25% |

Source: `eval/results/sim_v3/summary.md`. The struggling persona studies more hours than the advanced one in seeds 0 and 1 but not in seed 2. Rest days from expected utility appear in 8 of the 9 runs (17 in total; the struggling persona has none in seed 0), and the struggling persona does not front-load: an even week puts 43% of the hours on days 1 to 3, and it puts 28%, 10% and 33% there. The day-by-day calendars and requests for seed 0 are in `eval/results/sim_v3/week-<persona>.md` and `.ics`. In the `rest-week` scenario, the last coursework marks arrive on day 4 and settle both targets, so days 4 to 7 are rest days from bounds. At Balanced (λ = 5) the scenario's student already rests by expected utility on days 1 to 3, so there is no block for the day-4 re-plan to delete; the scenario was not changed, and a test runs it at λ = 0.1 to keep the delete path covered.

## Video sequence

Four commands from `eval/README.md`, each printing the model's own plan for a named scenario (no flag sets or overrides a plan), show all six actions in A, a multi-course day and a rest day:

| Command | Plan | What it shows |
| --- | --- | --- |
| `python -m bsp_eval.demo --scenario days-left-struggling-le2 --out /tmp/bsp` | MATH 100 = 5 h | The intense action: a 5-hour block titled mandatory and shown as busy |
| `python -m bsp_eval.demo --scenario multi-course-mixed --out /tmp/bsp` | MATH 101 = 1 h, MATH 200 = 3 h, CHEM 121 = 2 h | The light 1-hour review, plus 2 h and 3 h, on one day with different hours per course |
| `python -m bsp_eval.demo --scenario days-left-typical-d3_7 --lambda grades --out /tmp/bsp` | MATH 200 = 4 h | The 4-hour action |
| `python -m bsp_eval.demo --scenario far-below-wellbeing --out /tmp/bsp` | 0 h | A rest day chosen by expected utility; it writes no event and no `.ics` |

Each command prints the EU table for all six actions of every course, the DP plan, the greedy plan for comparison, and the Google Calendar requests that `--live` would send. In dry-run mode nothing is sent. The live run on a test Google Calendar, with screenshots, is pending (issue #212).
