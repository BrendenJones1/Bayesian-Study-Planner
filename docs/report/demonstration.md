# Demonstration: simulated students

> Spec: "simulate different types of student scenarios (e.g., a struggling student vs. an advanced student) and show that the system adapts its scheduling behavior accordingly" and "demonstrate this with different concept difficulties that will result in the system taking different actions".

The three personas get different plans on the same day: 6 h, 5 h and 2 h in total for the struggling, typical and advanced students under Balanced (λ = 5). Days left changes the plan for all three students. A three-course day gives each course different hours. Different module difficulties change P(final ≥ t) for every persona and, at Balanced, the plan of every persona: on the committed `course_relative` tables (Brenden's decision on issue #218, Dec 2) the struggling and typical students' hours move between courses and the advanced student gets one more hour with hard modules. Everything here is simulated: no real student's data is used. All plans are for the planned day 2026-12-07 on the committed tables `priors/tables/cpts-v3.json`, unless the variant is named. Nothing was tuned to make a result hold.

## Personas

| Persona | Who | Plan under Balanced (λ = 5) | EU |
| --- | --- | --- | --- |
| Struggling | Mastery mostly low, little study so far, coursework near or below the target, heavy load | MATH 100 2, CHEM 121 2, ECON 101 2 (6 h) | -1.7759 |
| Typical | Medium mastery and study so far | MATH 200 2, COSC 111 2, MATH 221 1 (5 h) | -0.7576 |
| Advanced | High mastery, coursework above the target | MATH 101 1, ECON 101 1 (2 h) | -1.0595 |

Source: `eval/results/personas_v3.md`. Plans are hours per course in exam order. EU is negative at λ = 5 because the stress cost, λ times E[stress next], is larger than the sum of the probabilities. The struggling student's three courses get 2 h each at Grades first and Balanced. On the previous `within_assessment` tables its MATH 100, the course furthest below its target, got 0 h at every preset, because its first hours raised P(final ≥ t) by less than the other two courses' hours did. The advanced student's P(final ≥ t) rises from 0 h to 1 h and does not move beyond 1 h in either course, so more hours add stress cost and nothing else. The typical student's budget is 5 h, from the free/busy intervals the persona carries; the others have 6 h.

## Difficulty scenarios

The same student with every module easy and with every module hard:

| Persona | `course_relative` (committed), easy | `course_relative` (committed), hard | `within_assessment` (previous), easy | `within_assessment` (previous), hard |
| --- | --- | --- | --- | --- |
| Struggling | 2 / 2 / 2 (6 h) | 1 / 3 / 2 (6 h) | 0 / 0 / 1 (1 h) | 0 / 0 / 1 (1 h) |
| Typical | 2 / 1 / 2 (5 h) | 2 / 2 / 1 (5 h) | 2 / 2 / 1 (5 h) | 2 / 2 / 1 (5 h) |
| Advanced | 1 / 0 (1 h) | 1 / 1 (2 h) | 1 / 1 (2 h) | 1 / 1 (2 h) |

Source: `eval/results/personas_v3.md`. At Balanced (λ = 5), on the committed tables, the struggling student's MATH 100 gets 2 h with easy modules and 1 h with hard ones (CHEM 121 gets the hour), the typical student's COSC 111 gets 1 h with easy modules and 2 h with hard ones (MATH 221 the reverse), and the advanced student's ECON 101 gets 0 h with easy modules and 1 h with hard ones. On the previous tables all three plans were identical. At Grades first (λ = 1) the advanced plan does not change (1 / 1 either way), and at Well-being first (λ = 20) the struggling student studies 2 h with hard modules and rests with easy ones. The spec's requirement that different concept difficulties give different actions is therefore met for all three personas at Balanced. Part of the effect is mechanical: on the exam-proxy rows the difficulty parents come from the assessment's own class mean while the outcome is a rank in the same presentation ([limitations.md](limitations.md)), which also gives the size of the effect on P(final ≥ t).

## Days left and a multi-course day

The first course of each persona alone, with its exam 10, 5 and 2 days away (`gt7`, `d3_7`, `le2`), gives these hours under Balanced (source: `eval/results/personas_v3.md`):

| Persona | `gt7` | `d3_7` | `le2` |
| --- | --- | --- | --- |
| Struggling (MATH 100) | 5 h | 3 h | 5 h |
| Typical (MATH 200) | 3 h | 3 h | 5 h |
| Advanced (MATH 101) | 1 h | 0 h | 1 h |

The plan changes with days left for all three students under Balanced: the struggling student gets 5 h at 10 days, 3 h at 5 days and 5 h at 2 days, and the advanced student 1 h, 0 h and 1 h. A three-course day with a strong, a weak and a middling course gives MATH 101 1 h, MATH 200 2 h and CHEM 121 3 h (6 h) (source: `eval/results/personas_v3.md`).

## λ and the rest day

The three λ presets (1, 5 and 20) give the same plan for the typical persona and different plans for the other two: the struggling persona gets 6 h at Grades first, 6 h at Balanced and 0 h at Well-being first, and the advanced persona 2 h, 2 h and 0 h (source: `eval/results/personas_v3.md`). The far-below student (target 70% on coursework at 50%) gets 5 h at Grades first and 0 h at Balanced and Well-being first, rest days chosen by expected utility; in the wider λ sweep it rests from λ = 5, and on the previous `within_assessment` tables it rests at all three presets (source: `eval/results/personas_v3.md`). λ is large because StudentLife shows only a weak link between deadline load and stress: E[stress next] rises by at most 0.0134 (source: `eval/results/sensitivity_v3.md`) from 0 h to 5 h.

The `rest-day` scenario gives 0 h to both of its courses because bounds settle both targets before any inference (ECON 101's target already met, MATH 101's out of reach), not because expected utility traded grades against stress.

## Seven-day simulation

Each persona is simulated over the seven days before its first exam: each night the planner plans tomorrow from the evidence dated before that night, and on a day with new morning evidence (a grade, a stress tap, a new deadline) it re-plans the same day on demand. Grades, taps, deadlines and whether the student follows each block are drawn at random from a seed.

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

Source: `eval/results/sim_v3/summary.md`. The struggling persona studies more hours than the advanced one in every seed. Rest days from expected utility appear in 8 of the 9 runs (14 in total; the struggling persona has none in seed 2), and the struggling persona does not front-load: an even week puts 43% of the hours on days 1 to 3, and it puts 25%, 31% and 30% there. The day-by-day calendars and requests for seed 0 are in `eval/results/sim_v3/week-<persona>.md` and `.ics`. In the `rest-week` scenario, the last coursework marks arrive on day 4 and settle both targets, so days 4 to 7 are rest days from bounds. At Balanced (λ = 5) the scenario's student already rests by expected utility on days 1 to 3, so there is no block for the day-4 re-plan to delete; the scenario was not changed, and a test runs it at λ = 0.1 to keep the delete path covered.

## Video sequence

Four commands from `eval/README.md`, each printing the model's own plan for a named scenario (no flag sets or overrides a plan), show all six actions in A, a multi-course day and a rest day:

| Command | Plan | What it shows |
| --- | --- | --- |
| `python -m bsp_eval.demo --scenario days-left-struggling-le2 --out /tmp/bsp` | MATH 100 = 5 h | The intense action: a 5-hour block titled mandatory and shown as busy |
| `python -m bsp_eval.demo --scenario multi-course-mixed --out /tmp/bsp` | MATH 101 = 1 h, MATH 200 = 2 h, CHEM 121 = 3 h | The light 1-hour review, plus 2 h and 3 h, on one day with different hours per course |
| `python -m bsp_eval.demo --scenario days-left-typical-d3_7 --lambda grades --out /tmp/bsp` | MATH 200 = 4 h | The 4-hour action |
| `python -m bsp_eval.demo --scenario far-below-wellbeing --out /tmp/bsp` | 0 h | A rest day chosen by expected utility; it writes no event and no `.ics` |

Each command prints the EU table for all six actions of every course, the DP plan, the greedy plan for comparison, and the Google Calendar requests that `--live` would send. In dry-run mode nothing is sent. One live run of the typical persona (Dec 2) has written study blocks to a test Google Calendar; the recorded sequence of these commands with screenshots is pending (issue #212).
