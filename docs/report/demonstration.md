# Demonstration: simulated students

> Spec: "simulate different types of student scenarios (e.g., a struggling student vs. an advanced student) and show that the system adapts its scheduling behavior accordingly" and "demonstrate this with different concept difficulties that will result in the system taking different actions".

The three personas get different plans on the same day: 6 h, 5 h and 2 h in total for the struggling, typical and advanced students under Balanced. Days left changes the plan for the typical and advanced students. A three-course day gives each course different hours. Different module difficulties change P(final ≥ t) for every persona and the plan of one persona: on the committed `course_relative` tables (Brenden's decision on issue #218, Dec 2) the typical student's hours move between its courses. Everything here is simulated: no real student's data is used. All plans are for the planned day 2026-12-07 on the committed tables `priors/tables/cpts-v3.json`, unless the variant is named. Nothing was tuned to make a result hold.

## Personas

| Persona | Who | Plan under Balanced (λ = 0.4) | EU |
| --- | --- | --- | --- |
| Struggling | Mastery mostly low, little study so far, coursework near or below the target, heavy load | MATH 100 2, CHEM 121 2, ECON 101 2 (6 h) | 1.5708 |
| Typical | Medium mastery and study so far | MATH 200 2, COSC 111 2, MATH 221 1 (5 h) | 1.7623 |
| Advanced | High mastery, coursework above the target | MATH 101 1, ECON 101 1 (2 h) | 1.3175 |

Source: `eval/results/personas_v3.md`. Plans are hours per course in exam order. The struggling student's three courses get 2 h each. On the previous `within_assessment` tables its MATH 100, the course furthest below its target, got 0 h, because its first hours raised P(final ≥ t) by less than the other two courses' third hours did. The advanced student's P(final ≥ t) stops rising after 1 h in both courses, so more hours add stress cost and nothing else. The typical student's budget is 5 h, from the free/busy intervals the persona carries; the others have 6 h.

## Difficulty scenarios

The same student with every module easy and with every module hard:

| Persona | `course_relative` (committed), easy | `course_relative` (committed), hard | `within_assessment` (previous), easy | `within_assessment` (previous), hard |
| --- | --- | --- | --- | --- |
| Struggling | 2 / 2 / 2 (6 h) | 2 / 2 / 2 (6 h) | 0 / 3 / 3 (6 h) | 0 / 3 / 3 (6 h) |
| Typical | 2 / 1 / 2 (5 h) | 2 / 2 / 1 (5 h) | 2 / 2 / 1 (5 h) | 2 / 2 / 1 (5 h) |
| Advanced | 1 / 1 (2 h) | 1 / 1 (2 h) | 1 / 1 (2 h) | 1 / 1 (2 h) |

Source: `eval/results/personas_v3.md`. On the committed tables the typical student's COSC 111 gets 1 h with easy modules and 2 h with hard ones, and MATH 221 the reverse; the same happens with only the graded or only the ungraded modules changed. The struggling and advanced plans are identical, and on the previous tables all three were. The spec's requirement that different concept difficulties give different actions is therefore met for one persona of three, by one hour moved between courses, and the test records the other two as expected failures. [limitations.md](limitations.md) gives the reason and the size of the effect on P(final ≥ t).

## Days left and a multi-course day

The first course of each persona alone, with its exam 10, 5 and 2 days away (`gt7`, `d3_7`, `le2`), gives these hours under Balanced (source: `eval/results/personas_v3.md`):

| Persona | `gt7` | `d3_7` | `le2` |
| --- | --- | --- | --- |
| Struggling (MATH 100) | 5 h | 5 h | 5 h |
| Typical (MATH 200) | 3 h | 4 h | 5 h |
| Advanced (MATH 101) | 1 h | 1 h | 2 h |

The plan changes with days left for the typical and advanced students, and not for the struggling student, who gets 5 h at every distance. A three-course day with a strong, a weak and a middling course gives MATH 101 1 h, MATH 200 2 h and CHEM 121 3 h (6 h) (source: `eval/results/personas_v3.md`).

## λ and the rest day

The three λ presets give the same plan for each of the three personas. The one simulated student they move is far below the target (target 70% on coursework at 50%): 5 h at Grades first (λ = 0.1), 5 h at Balanced (λ = 0.4) and 4 h at Well-being first (λ = 1.0) (source: `eval/results/personas_v3.md`). On the previous `within_assessment` tables it was given 0 h at Well-being first, a rest day chosen by expected utility; on the committed tables it rests only from λ = 10. Widening the presets is issue #218 Q21, decided Dec 2 and built separately.

The `rest-day` scenario gives 0 h to both of its courses because bounds settle both targets before any inference (ECON 101's target already met, MATH 101's out of reach), not because expected utility traded grades against stress.

## Seven-day simulation

Each persona is simulated over the seven days before its first exam: each night the planner plans tomorrow from the evidence dated before that night, and on a day with new morning evidence (a grade, a stress tap, a new deadline) it re-plans the same day on demand. Grades, taps, deadlines and whether the student follows each block are drawn at random from a seed.

| Persona | Seed | Total hours | Rest days from expected utility | Rest days from bounds | Days at the budget ceiling | Share of hours on days 1-3 |
| --- | --- | --- | --- | --- | --- | --- |
| struggling | 0 | 42 | 0 | 0 | 7 of 7 | 43% |
| struggling | 1 | 42 | 0 | 0 | 7 of 7 | 43% |
| struggling | 2 | 42 | 0 | 0 | 7 of 7 | 43% |
| typical | 0 | 35 | 0 | 0 | 7 of 7 | 43% |
| typical | 1 | 33 | 0 | 0 | 5 of 7 | 45% |
| typical | 2 | 35 | 0 | 0 | 7 of 7 | 43% |
| advanced | 0 | 19 | 0 | 0 | 0 of 7 | 42% |
| advanced | 1 | 16 | 0 | 0 | 0 of 7 | 38% |
| advanced | 2 | 28 | 0 | 0 | 2 of 7 | 32% |

Source: `eval/results/sim_v3/summary.md`. In every seed the struggling persona studies more hours than the advanced one. No persona has a rest day from expected utility in any seed, and the struggling persona does not front-load: an even week puts 43% of the hours on days 1 to 3. The day-by-day calendars and requests for seed 0 are in `eval/results/sim_v3/week-<persona>.md` and `.ics`. In the `rest-week` scenario, the last coursework marks arrive on day 4 and settle both targets, so days 4 to 7 are rest days from bounds; the re-plan on day 4 deletes the block written the night before.

## Video sequence

Four commands from `eval/README.md`, each printing the model's own plan for a named scenario (no flag sets or overrides a plan), show all six actions in A, a multi-course day and a rest day:

| Command | Plan | What it shows |
| --- | --- | --- |
| `python -m bsp_eval.demo --scenario far-below-grades --out /tmp/bsp` | MATH 100 = 5 h | The intense action: a 5-hour block titled mandatory and shown as busy |
| `python -m bsp_eval.demo --scenario multi-course-mixed --out /tmp/bsp` | MATH 101 = 1 h, MATH 200 = 2 h, CHEM 121 = 3 h | The light 1-hour review, plus 2 h and 3 h, on one day with different hours per course |
| `python -m bsp_eval.demo --scenario days-left-typical-d3_7 --out /tmp/bsp` | MATH 200 = 4 h | The 4-hour action |
| `python -m bsp_eval.demo --scenario rest-day --out /tmp/bsp` | 0 h | A rest day, both targets settled by bounds; it writes no event and no `.ics` |

Each command prints the EU table for all six actions of every course, the DP plan, the greedy plan for comparison, and the Google Calendar requests that `--live` would send. In dry-run mode nothing is sent. The live run on a test Google Calendar, with screenshots, is pending (issue #212).
