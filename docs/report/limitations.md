# Limitations

> Spec: "demonstrate this with different concept difficulties that will result in the system taking different actions" and "The system's decision-making process must use a utility function that balances exam success against student stress." No spec sentence asks for limitations by name; this section records the assumptions behind the model and where the results fall short of these two sentences and the rest of the spec.

Two spec requirements are only partly demonstrated on the committed tables. Module difficulty changes P(final ≥ t) but not the chosen plan of any persona under the shipped tables. The utility contains both exam success and stress, but the stress term is too small to change the plan of any of the three personas at the three λ presets. The evaluation also found that more study can lower P(final ≥ t) for some evidence, that the direction of the stress effect depends on assumed weights, that the seven-day simulation shows neither front-loading nor rest days from expected utility, and that Preparation adds no measurable accuracy over coursework on held-out data. Each is stated below with its number and source. The live Google Calendar run has not been done.

## Limitations stated in the design

These are the assumptions and limitations listed in `docs/design-v3.md` (Assumptions and limitations), in the same order. The assumed numbers are listed with their sensitivity checks in `docs/design-v3.md` (Decision layer, Assumed numbers) and the results in `eval/results/sensitivity_v3.md`.

- **Difficulty may not change the action under the default tables.** Mastery and Exam standing are ranks within a class, and a rank cancels a difficulty the whole class shares, so P(Mastery | Difficulty) is nearly flat. The built #10 is tied across Exam difficulty, so the edge #8 → #10 has no effect. The evaluation confirms it: see the first finding below.
- **Transfer.** OULAD (UK distance learning) stands in for UBC students; only within-class ranks and relative difficulty transfer. StudentLife is 48 students at one US school in 2013.
- **Each OULAD assessment is a proxy for a "module".**
- **Exam standing is learned from 6 presentations of 2 modules,** the only ones in OULAD with exam scores.
- **Preparation in OULAD is proxied** by VLE clicks in the 14 days before the exam. Study so far in OULAD is thirds of clicks; in the extension it is study days per week from the timer. Matching the two is an assumption.
- **The Preparation rule is hand-built and capped.** Stronger students saturate sooner: with Study so far high, hours beyond the first (the second at 2 days or fewer) add nothing to Preparation, so the planner never gives that course more. With Study so far low, Preparation never saturates.
- **Exam % linking uses final-grade distributions,** not exam scores, pooled over five years. Small courses use the pooled table, and the smoothing is a visible share of every row.
- **Mastery is measured directly by module scores** (no measurement noise). A measurement node in the style of Bayesian Knowledge Tracing is a question for the instructor.
- **Coursework %** is spread uniformly within its bin, and ungraded coursework is assumed to follow the current average.
- **Deadlines are unweighted;** exam anticipation beyond W days is not modelled. W = 3 is a default, not a validated choice.
- **The study effect on load (θ and the cram factors) is assumed,** not learned. StudentLife has no study-hours data.
- **The stress query caps total hours at 5** and uses the nearest exam's Days left for the whole day.
- **Observational data.** The tables are learned from students who chose how much to study; using them as the effect of an action is an assumption. Interface text says "students like you", never a promise about the student's own result.
- **Re-planning is myopic** (one day ahead). The planner will not rest today to keep tomorrow free.
- **Stress does not affect grades** in the model. No dataset in hand links the two.
- **Canvas dependence.** Hidden class statistics remove the Dᵢ evidence; missing exam dates need manual entry. How often statistics are hidden in real courses is pending (issue #201).
- **Free/busy sees only Google calendars.** A schedule kept only in iCloud is invisible to the hours budget.

## Findings from the evaluation

### Module difficulty does not change the plan under the shipped tables

The same student with every module easy and with every module hard gets identical plans under the default tables, for all three personas (source: eval/results/personas_v3.md). The difficulty does move P(final ≥ t), by little and not always in the expected direction: for the typical persona's MATH 200 at 0 h it is 0.6656 with easy modules and 0.6861 (source: eval/results/personas_v3.md) with hard ones. Under the `course_relative` variant, which ranks mastery within the whole presentation, the same probability is 0.8740 with easy modules and 0.4565 (source: eval/results/personas_v3.md) with hard ones, but the plan changes for one persona only: the typical student's COSC 111 goes from 1 h with easy modules to 2 h with hard ones, and MATH 221 from 2 h to 1 h. The struggling and advanced plans stay identical under both variants. The spec's "different concept difficulties ... different actions" is therefore not demonstrated under the shipped tables, and is demonstrated for one persona and one hour under the variant. Decision pending (issue #218, Q1).

### The three λ presets give the same plan for the three personas

At λ = 0.1, 0.4 and 1.0 each persona keeps one plan: 3 of 3 (source: eval/results/personas_v3.md) personas, under both the default tables and `course_relative`. Across the five simulated students of the sensitivity sweeps, E[stress next] rises by at most 0.0134 (source: eval/results/sensitivity_v3.md) from 0 h to 5 h, and at λ = 0.4 the extra stress cost of 5 h over 0 h is at most 0.0054 (source: eval/results/sensitivity_v3.md). In the wider sweep from 0.1 to 50, outside the presets, plans change: the struggling persona's first changes at λ = 5 and becomes a rest day at λ = 10 (source: eval/results/personas_v3.md); the advanced persona's changes at λ = 10 and becomes a rest day at λ = 20 (source: eval/results/personas_v3.md); the typical persona's never changes, because its E[stress next] is flat in hours when tomorrow's load is already high. The only simulated student the presets move is far below the target: 5 h, 2 h and 0 h at the three presets. In the joint λ × θ table, at λ = 0.4 and 1.0 with θ = 0.2 and 0.3, 0 of 12 (source: eval/results/sensitivity_v3.md) cells differ from the persona's committed plan. Decision pending (issue #218, Q21).

### Expected utility alone rarely chooses a rest day

Across seeds 0, 1 and 2 of the seven-day simulation, no persona has a rest day from expected utility (source: eval/results/sim_v3/summary.md). The committed `rest-day` scenario and the rest days of the `rest-week` simulation come from bounds: the targets are already settled by arithmetic on the coursework before any inference. The rest days that expected utility does choose are the far-below student at Well-being first (λ = 1.0), the struggling persona from λ = 10 and the advanced persona from λ = 20, both outside the presets, and a student whose P(final ≥ t) is 0 at every hour (see "Bounds and the network disagree on what is reachable" below), where resting is not a trade-off at all.

### P(final ≥ t) is not monotone in hours for some evidence

On the real tables, P(final ≥ t) can fall as hours rise for some inputs, and a plan can then be 0 h because the table says study lowers P, not because of the stress trade-off. How often this happens has not been measured in a committed result (issue #218, Q24), so no count is quoted here. In the committed scenarios it does not occur: P falls with hours in 0 cases (source: eval/results/personas_v3.md) of the persona file and for 0 of 12 (source: eval/results/sensitivity_v3.md) planned courses of the sensitivity sweeps. The cause, as far as checked, is that the learned #10 is not monotone in Preparation for some Overall mastery levels: with Overall mastery low, the chance of the lowest decile, P(decile 1), is 0.277 with Preparation med and 0.284 (source: docs/report/cpt-appendix.md) with Preparation high, so more preparation raises the chance of the lowest standing. "More study never lowers P(final ≥ t)" cannot be claimed for the learned tables.

### The learned stress table is not monotone in load

More study raises Load tomorrow (#17), and table #18 then moves stress in two directions at once. With Stress now high, as Load tomorrow goes low, med, high, P(med stress next) falls from 0.3727 to 0.1829 (source: eval/results/sensitivity_v3.md) while P(low) rises from 0.1455 to 0.1951 (source: eval/results/sensitivity_v3.md) and P(high) from 0.4818 to 0.6220 (source: eval/results/sensitivity_v3.md). So whether study raises or lowers E[stress next] depends on the assumed weights on the three states, not on the data, and also on Stress now. At the committed weights 0 / 0.5 / 1 and Stress now = high, E[stress next] rises with load (0.6682, 0.7000, 0.7134 (source: eval/results/sensitivity_v3.md)). With Stress now = med it does not: the rows of table #18 in `cpt-appendix.md` (the three med rows, lines 786 to 788) give 0.4639, 0.5287 and 0.5108 at low, med and high load tomorrow (computed from `priors/tables/cpts-v3.json` and the committed weights), so more hours that move the load from med to high can lower E[stress next]. At 0 / 0.75 / 1 with Stress now = high it is also not monotone (0.7614, 0.7767, 0.7591 (source: eval/results/sensitivity_v3.md)), 5 hours lower it, and the plan changes for the advanced and far-below students for that reason. Decision pending (issue #218, Q35).

### The simulation does not show front-loading or rest days from expected utility

The design expected three behaviours in the seven days before an exam. None is shown:

- **The struggling student front-loads study:** not observed. Days 1 to 3 hold 47%, 43% and 43% (source: eval/results/sim_v3/summary.md) of the struggling persona's hours in seeds 0, 1 and 2, against 43% for an even week and a rule of more than 48%. The struggling persona is at the hours budget on 6 or 7 of 7 days, so the budget, not the model, sets its daily hours.
- **The advanced student rests more:** not observed. No persona has a rest day from expected utility in any seed.
- **Hard modules pull hours earlier:** not testable in this simulation; each persona's module difficulty is fixed for the week.

What is stable across seeds: the struggling persona studies more hours than the advanced one. In seeds 0, 1 and 2 the struggling persona studies 38, 42 and 42 hours, the advanced persona 19, 16 and 28 (source: eval/results/sim_v3/summary.md). Decision pending (issue #218, Q27): whether the report and video keep the three expectations.

### Preparation adds no measurable gain over coursework on held-out data

On 1,013 (source: eval/results/heldout_v3/README.md) held-out OULAD exam rows, Exam standing (#10) from Overall mastery and Preparation shows no clear difference from a baseline that uses Overall mastery alone: Brier difference -0.0001, se 0.0008 (source: eval/results/heldout_v3/README.md); log-loss difference -0.0036, se 0.0040 (source: eval/results/heldout_v3/README.md). Preparation is the node through which study hours reach the grade, and in OULAD it is a click-activity proxy. The held-out data therefore gives no evidence that this channel carries information beyond earlier coursework. The hand-built Preparation rule (#7), which turns hours into Preparation, is not tested by this evaluation at all.

### W is a default, not validated

The deadline window W = 3 days for Load now, Base load tomorrow and the StudentLife tables is a default. The validation that should choose W from {1, 2, 3, 5, 7} by held-out log-loss exists and is tested on synthetic data, but has not been run on real data because the raw StudentLife files are not on disk; `priors/tables/v3/studentlife_window.json` records "default, not validated on real data". The sensitivity sweep of W changes only the personas' load counting, not the learned tables. Running the validation is pending (issue #185).

### Exam standing has data for one exam-difficulty level and is tied across it

All 6 OULAD exams with scores have Exam difficulty `med`, so 18 of 27 (source: docs/v3-data-counts.md) parent combinations of the full #10 table have no data. The table is counted on Overall mastery and Preparation and copied to every Exam difficulty level, so Exam difficulty has no effect on Exam standing, and the path from module difficulty to the grade through #8 is inert. Decision pending (issue #218, Q2).

### The linking table uses final-grade distributions

Table #11 maps a class standing to a percent using UBC Grades final-grade distributions, not exam scores, pooled over 2021 to 2025. A course needs 300 students for its own table; of the 305 courses that have one, 225 of 305 (source: docs/v3-data-counts.md) are below 10 data points per free parameter. This term's exam statistics from Canvas are not used: Canvas gives a five-number summary, not counts per bin, and the extension may not estimate a table. The file has no instructor column, so "same instructor's sections" is not built, and Vancouver courses use the pooled table because the file holds Okanagan courses (issue #218, Q32). Decision pending (issue #218, Q4): a subject-level fallback for small courses.

### Bounds and the network disagree on what is reachable

Bounds assume ungraded coursework can still earn full marks; the network takes the observed Coursework % as the final coursework mark. An 80% target on 45% coursework passes the bounds check (best case 83.5% (source: eval/results/personas_v3.md)), yet the network's largest P(final ≥ t) is 0.0000 and the student rests at every λ. Decision pending (issue #218, Q26).

## Live Google Calendar run

Not done. Issue #212 (every action in A written to a test Google Calendar with `--live`, a multi-course day, a rest day, a re-plan that updates instead of duplicating, and screenshots from Google Calendar and Apple Calendar) is open and needs the project owner's Google OAuth client and test calendar.

What has been run: the Python demo pipeline in dry-run mode, which prints every Google Calendar API request it would send (one `freeBusy` query, then inserts, patches and deletes) and writes an `.ics` file; the four commands of the video sequence in `eval/README.md`; and the seven-day simulation, whose calendar requests per week are in `eval/results/sim_v3/`. The live mode's safeguards (refusing the primary calendar, token file permissions, the fallback when free/busy fails) are covered by tests that do not contact Google. In the extension, the Google Calendar code is merged, but the checks that need a real Chrome profile (the Canvas session from the background worker, a silent token after a restart, the nightly alarm after a restart) are listed for the project owner in issue #218 and have not been reported done. No screenshot exists yet; screenshots are pending (issue #212).

## Other open items

- **Courses with fewer than 3 modules get no plan in the extension.** K is at least 3, and many Canvas courses publish no modules. Decision pending (issue #218, Q33).
- **Hidden class statistics.** When Canvas hides `score_statistics`, mastery cannot be computed and the module is unobserved. Measuring how often this happens is pending (issue #201).
- **The cram factor on multi-course days** uses the nearest exam for the whole day. Decision pending (issue #218, Q5).
- **Stress tap (issue #199).** Open. The extension's planner accepts a tap as an argument, but storing the student's tap is not built, so the extension plans without Stress now as evidence. The Python demo takes it as evidence.
- **`.ics` export from the extension (issue #196).** Open. Only the Python demo writes an `.ics` file today.
- **Exams counted as deadlines for Load now and Base load tomorrow (issue #200).** The extension counts dated Canvas items worth points and every dated exam, whether it comes from a Canvas assignment, a Canvas calendar event or manual entry. An exam listed by more than one source is counted once, by the rules the Canvas loader merges by: a calendar event merges into an item with the same title or an exam on the same local day, and an exam added by hand merges into a Canvas item or calendar event with the same title or an exam on the same local day. Two exams added by hand are never merged with each other. A calendar event with a different title, on a different day from its assignment, is still counted as a separate deadline. The recount with exams as 2 deadlines exists as a separate helper for the sensitivity check; the planner does not use it.
