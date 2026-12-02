# Demonstration: simulated students

> Spec: "simulate different types of student scenarios (e.g., a struggling student vs. an advanced student) and show that the system adapts its scheduling behavior accordingly" and "demonstrate this with different concept difficulties that will result in the system taking different actions".

The three personas get different plans on the same day: 6 h, 5 h and 2 h in total for the struggling, typical and advanced students under Balanced (λ = 1). Days left changes the plan for the typical and advanced students. A three-course day gives each course different hours. Different module difficulties change P(final ≥ t) for every persona and, at Balanced, the plan of the struggling and typical personas: on the committed `course_relative` tables (Brenden's decision on issue #218, Dec 2) their hours move between courses; the advanced student's plan is the same either way. Everything here is simulated: no real student's data is used. All plans are for the planned day 2026-12-07 on the committed tables `priors/tables/cpts-v3.json`, unless the variant is named. Nothing was tuned to make a result hold.

## Personas

| Persona | Who | Plan under Balanced (λ = 1) | EU |
| --- | --- | --- | --- |
| Struggling | Mastery mostly low, little study so far, coursework near or below the target, heavy load | MATH 100 2, CHEM 121 2, ECON 101 2 (6 h) | 1.0778 |
| Typical | Medium mastery and study so far | MATH 200 2, COSC 111 2, MATH 221 1 (5 h) | 1.3960 |
| Advanced | High mastery, coursework above the target | MATH 101 1, ECON 101 1 (2 h) | 0.9829 |

Source: `eval/results/personas_v3.md`. Plans are hours per course in exam order. EU is the sum of the probabilities minus λ times E[stress next]. Each persona's plan is the same at all three presets (0.5, 1 and 2). The struggling student's three courses get 2 h each. On the previous `within_assessment` tables its MATH 100, the course furthest below its target, gets 0 h and the other two courses 3 h each, because its first hours raise P(final ≥ t) by less than the other two courses' hours do. The advanced student's P(final ≥ t) rises from 0 h to 1 h and does not move beyond 1 h in either course, so more hours add stress cost and nothing else. The typical student's budget is 5 h, from the free/busy intervals the persona carries; the others have 6 h.

## Difficulty scenarios

The same student with every module easy and with every module hard:

| Persona | `course_relative` (committed), easy | `course_relative` (committed), hard | `within_assessment` (previous), easy | `within_assessment` (previous), hard |
| --- | --- | --- | --- | --- |
| Struggling | 2 / 2 / 2 (6 h) | 1 / 3 / 2 (6 h) | 0 / 3 / 3 (6 h) | 0 / 3 / 3 (6 h) |
| Typical | 2 / 1 / 2 (5 h) | 2 / 2 / 1 (5 h) | 2 / 2 / 1 (5 h) | 2 / 2 / 1 (5 h) |
| Advanced | 1 / 1 (2 h) | 1 / 1 (2 h) | 1 / 1 (2 h) | 1 / 1 (2 h) |

Source: `eval/results/personas_v3.md`. At Balanced (λ = 1), on the committed tables, the struggling student's MATH 100 gets 2 h with easy modules and 1 h with hard ones (CHEM 121 gets the hour), and the typical student's COSC 111 gets 1 h with easy modules and 2 h with hard ones (MATH 221 the reverse). The advanced student's plan is 1 / 1 either way: its P(final ≥ t) rises from 0 h to 1 h and not beyond, so difficulty can change its plan only through the first hour, and at λ = 1 the first hour pays with easy and with hard modules. On the previous tables all three plans are identical. The spec's requirement that different concept difficulties give different actions is therefore met for two of the three personas at Balanced. Part of the effect is mechanical: on the exam-proxy rows the difficulty parents come from the assessment's own class mean while the outcome is a rank in the same presentation ([limitations.md](limitations.md)), which also gives the size of the effect on P(final ≥ t).

## Days left and a multi-course day

The first course of each persona alone, with its exam 10, 5 and 2 days away (`gt7`, `d3_7`, `le2`), gives these hours under Balanced (source: `eval/results/personas_v3.md`):

| Persona | `gt7` | `d3_7` | `le2` |
| --- | --- | --- | --- |
| Struggling (MATH 100) | 5 h | 5 h | 5 h |
| Typical (MATH 200) | 3 h | 4 h | 5 h |
| Advanced (MATH 101) | 1 h | 1 h | 2 h |

The plan changes with days left for the typical and advanced students under Balanced: the typical student gets 3 h at 10 days, 4 h at 5 days and 5 h at 2 days, and the advanced student 1 h, 1 h and 2 h. The struggling student's MATH 100 gets 5 h at all three. A three-course day with a strong, a weak and a middling course gives MATH 101 1 h, MATH 200 2 h and CHEM 121 3 h (6 h) (source: `eval/results/personas_v3.md`).

## λ and the rest day

The three λ presets (0.5, 1 and 2) give the same plan for all three personas: the struggling persona gets 6 h, the typical 5 h and the advanced 2 h at Grades first, Balanced and Well-being first (source: `eval/results/personas_v3.md`). Their tomorrow's load is med or high, where E[stress next] rises by at most 0.0134 (source: `eval/results/sensitivity_v3.md`) from 0 h to 5 h, so a λ of 2 or less does not outweigh their grade gains; in the wider sweep the advanced persona's plan first changes at λ = 10 and the struggling persona's at λ = 20 (source: `eval/results/personas_v3.md`). The presets are small because E[stress next] rises with study mainly when tomorrow's load is light: over every stress-evidence cell, the 0 h to 5 h rise has a median of 0.0397 (source: `eval/results/sensitivity_v3.md`) when Base load tomorrow is low and 0.0095 (source: `eval/results/sensitivity_v3.md`) when it is med. The far-below student (target 70% on coursework at 50%) gets 5 h at Grades first, 5 h at Balanced and 3 h at Well-being first; in the wider λ sweep it rests from λ = 5, and on the previous `within_assessment` tables it gets 1 h at Grades first and rests at Balanced and Well-being first (source: `eval/results/personas_v3.md`).

The `rest-day` scenario gives 0 h to both of its courses because bounds settle both targets before any inference (ECON 101's target already met, MATH 101's out of reach), not because expected utility traded grades against stress.

## Seven-day simulation

Each persona is simulated over the seven days before its first exam: each night the planner plans tomorrow from the evidence dated before that night, and on a day with new morning evidence (a grade, a stress tap, a new deadline) it re-plans the same day on demand. Grades, taps, deadlines and whether the student follows each block are drawn at random from a seed.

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

Source: `eval/results/sim_v3/summary.md`. The struggling persona studies more hours than the advanced one in every seed (42 h in each seed, against 19, 16 and 28 h). No persona has a rest day from expected utility in any seed, and the struggling persona does not front-load: an even week puts 43% of the hours on days 1 to 3, and it puts 43% there in each seed, at the hours budget on 7 of 7 days. The day-by-day calendars and requests for seed 0 are in `eval/results/sim_v3/week-<persona>.md` and `.ics`. In the `rest-week` scenario, the last coursework marks arrive on day 4 and settle both targets, so days 4 to 7 are rest days from bounds. At Balanced (λ = 1) the scenario's student studies 3 h on each of days 1 to 3, and the day-4 re-plan deletes the two blocks stored for that day (source: `eval/results/sim_v3/summary.md`).

## Video sequence

Four commands from `eval/README.md`, each printing the model's own plan for a named scenario (no flag sets or overrides a plan), show all six actions in A, a multi-course day and a rest day:

| Command | Plan | What it shows |
| --- | --- | --- |
| `python -m bsp_eval.demo --scenario days-left-struggling-le2 --out /tmp/bsp` | MATH 100 = 5 h | The intense action: a 5-hour block titled mandatory and shown as busy |
| `python -m bsp_eval.demo --scenario multi-course-mixed --out /tmp/bsp` | MATH 101 = 1 h, MATH 200 = 2 h, CHEM 121 = 3 h | The light 1-hour review, plus 2 h and 3 h, on one day with different hours per course |
| `python -m bsp_eval.demo --scenario days-left-typical-d3_7 --out /tmp/bsp` | MATH 200 = 4 h | The 4-hour action |
| `python -m bsp_eval.demo --scenario rest-day --out /tmp/bsp` | 0 h | A rest day, both courses settled by bounds; it writes no event and no `.ics`, and deletes the blocks stored for the day |

Each command prints the EU table for all six actions of every course, the DP plan, the greedy plan for comparison, and the Google Calendar requests that `--live` would send. In dry-run mode nothing is sent. One live run of the typical persona (Dec 2) has written study blocks to a test Google Calendar; the recorded sequence of these commands with screenshots is pending (issue #212).
