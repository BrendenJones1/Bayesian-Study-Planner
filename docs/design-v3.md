# Bayesian Study Planner — System Design v3

Dec 1, 2026 · @Brenden

This is the working design for v3. [`overview-v3.md`](overview-v3.md) is the approved summary and wins on any conflict. [`design-v2.md`](design-v2.md) is history. Where the data forced a choice that Brenden has not yet confirmed, the text says what is built now and marks the alternative with **Pending question**.

## Overview

Each night for tomorrow, and on demand for today, the planner picks how many hours to study for every course with an upcoming exam. The choice per course per day is one of six actions, A = {0, 1, 2, 3, 4, 5} hours, made by comparing expected utility: the chance of reaching a grade target, minus a stress cost. Two discrete Bayesian networks supply the two numbers. A decision layer outside the networks computes the expected utility of all six actions for every course, searches plans within the day's free hours, and writes the result to Google Calendar.

- **Users:** UBCO students, through a Chrome extension on Canvas. The same model also runs as a Python demo pipeline on simulated students, which is the graded path for "built-in inference algorithm".
- **Rubric:** the 2-person option, done solo: an expanded network, 5 tables learned from CSVs with Laplace smoothing, hand-built tables with explanations, inference with pgmpy's variable elimination, six actions, a utility over exam success and stress, calendar output, and simulated student scenarios.
- **Network size:** 22 random variables for an exam covering K = 3 modules (16 + 2K in general, 32 at K = 8). This follows the 2-person option's "expanded network". The 1-person cap of about 10 variables does not apply, and the report says so.

**How v3 meets the project spec** (reproduced from the overview):

| Spec requirement | v3 |
| --- | --- |
| Use a calendar API | Google Calendar API, both directions: free/busy sets the hours budget H; the chosen action is written as events. Used by the extension and by the Python demo pipeline (below) |
| Takes upcoming exam dates as input | From Canvas (assignments and calendar events) with **manual entry as a fallback**, since many courses don't post exam dates in Canvas. Exam dates give Days left |
| Dynamically schedules study sessions | Re-plans nightly for tomorrow and **on demand for today** (using today's remaining free time). New evidence (grades, timer, taps, deadlines) changes the next plan. Planner-written events are updated or deleted on re-plan |
| Schedule from the student's mastery of course concepts | Mastery Mᵢ per module, measured by module scores, predicted for modules not yet graded |
| Difficulty of 3+ concepts | Difficulty Dᵢ per module (plate, K ≥ 3) |
| Current stress level | Stress now (inferred from load, or set by the student's tap) |
| Days remaining | Days left (affects preparation and cramming stress) |
| Utility balancing exam success and stress; minimize last-minute cramming stress | EU(a) = P(final ≥ t) − λ·E[stress next]. Cramming (≤2 days left) raises tomorrow's load through the cram factor |
| 3+ specific actions | **Six actions per course per day: A = {0, 1, 2, 3, 4, 5} hours.** All six are full actions with their own EU; none is a fallback. The spec's three examples are members of A: 5 h = an intense, mandatory block (event marked busy, labelled mandatory), 1 h = a light review block, and 0 h for every course = a rest day that clears the calendar (the planner's blocks for that day are deleted and nothing is written) |
| Handcraft variables and CPTs with an explanation of the parameters | CPT appendix in the report: every table printed (deterministic tables as their rule plus an excerpt), each with what its parameters mean and where they come from |
| Identify the inference task and the query variables (documented) | Inference task: P(Final % ≥ t \| evidence, hours = a) and E[Stress next \| evidence, hours = a]. Query variables: **Final %** (reward) and **Stress next** (cost). A dedicated report section |
| Built-in inference algorithm; EU of each action; take the best; incorporate into the calendar API | **Python demo pipeline** (pgmpy `VariableElimination` → EU table per action → DP plan → Google Calendar API). The extension runs a TypeScript port of the same inference, held to pgmpy by the parity tests |
| Expanded network, 4+ tables learned from data, CSV, simple learning, Laplace smoothing | 5 learned tables (#5, #6, #10, #16, #18), one CSV each, counting with α = 1; the linking table #11 is also smoothed |
| Document data sources; >10 data points per learned parameter | OULAD, StudentLife, UBC Grades, documented in `docs/data-licences.md`; counts per parameter reported for every learned table |
| Simulate student types and show the schedule adapts; different concept difficulties give different actions | Personas (struggling, typical, advanced) and difficulty scenarios (easy vs hard modules), each with expected actions as tests, plus a **multi-day simulation** per persona (the week before an exam, re-planned nightly) whose calendar output is shown in the report and video |

**What changed from v2, and why.** Instructor feedback on v2 (Nov 20, 2026) made three points:

1. **No action inside the network.** v2 had an Action node. In v3 the networks hold only random variables; Study hours is an ordinary root that the decision layer sets as evidence, and the action, the expected utility and the plan search sit outside.
2. **Model what causes each variable, then find data for each table.** v2's nodes followed the datasets (Perf thirds, Timeliness, Graded so far, Item weight, Final standing). v3's grade network follows the causal story instead: course difficulty → module difficulty → mastery → exam standing → exam % → final %, with study and preparation as the levers.
3. **Narrow the scope.** Less weight on OULAD back-testing. The personal offset is parked.

Kept from v2: Laplace-smoothed learning from CSVs, pgmpy and TypeScript parity, the privacy rules, Google Calendar, and the nightly re-plan. The stretch goal "hours 0–5 per course" from v2's future work is now the action set.

## Architecture

```mermaid
flowchart TD
  subgraph SHARED["Shared roots, always known"]
    n3["3 Days left"]
    n4["4 Study hours"]:::hand
  end
  subgraph GRADE["Grade network"]
    n1["1 Course difficulty"]
    n2["2 Study so far"]
    n13["13 Coursework %"]
    subgraph PLATE["per module, i = 1…K (3 to 8)"]
      n5["5 Difficulty D_i"]:::learned
      n6["6 Mastery M_i"]:::learned
    end
    n7["7 Preparation"]:::hand
    n8["8 Exam difficulty"]:::det
    n9["9 Overall mastery"]:::det
    n10["10 Exam standing"]:::learned
    n11["11 Exam %"]:::linking
    n12["12 Final % (query)"]:::detQuery
  end
  subgraph STRESS["Stress network"]
    n14["14 Load now"]
    n15["15 Base load tomorrow"]
    n16["16 Stress now"]:::learned
    n17["17 Load tomorrow"]:::hand
    n18["18 Stress next (query)"]:::learnedQuery
  end
  n1 --> n5
  n2 --> n6
  n5 --> n6
  n2 --> n7
  n4 --> n7
  n3 --> n7
  n5 --> n8
  n6 --> n9
  n9 --> n10
  n7 --> n10
  n8 --> n10
  n10 --> n11
  n13 --> n12
  n11 --> n12
  n14 --> n16
  n15 --> n17
  n4 --> n17
  n3 --> n17
  n16 --> n18
  n17 --> n18
  classDef learned fill:#cfe8ff,stroke:#1f6feb,color:#111111
  classDef linking fill:#e5d4ff,stroke:#8250df,color:#111111
  classDef hand fill:#fff1c2,stroke:#9a6700,color:#111111
  classDef det fill:#e6e6e6,stroke:#57606a,color:#111111
  classDef learnedQuery fill:#cfe8ff,stroke:#cf222e,stroke-width:4px,color:#111111
  classDef detQuery fill:#e6e6e6,stroke:#cf222e,stroke-width:4px,color:#111111
```

Legend: blue = learned from data (#5, #6, #10, #16, #18); purple = linking table (#11); yellow = hand-built (#4, #7, #17); grey = deterministic (#8, #9, #12); unshaded = root with a prior (#3, #13, #14 and #15 are always observed; #1 and #2 may be unobserved); thick red border = query variable (Final %, Stress next).

Two Bayesian networks and a decision layer outside them.

- **Grade network** (#1–#13) predicts the final course grade. **Stress network** (#14–#18) predicts tomorrow's stress. They share two roots, Days left and Study hours.
- **Decision layer:** for each course and each of the six hours options it queries both networks, computes the expected utility, and searches plans across courses within the hours budget. There is no action, utility or plan node.
- **Stress never changes P(grade)** (invariant 5e). There is no stress → exam edge: no dataset in hand supports one.

Learning happens once, offline, in Python. Inference happens in the browser on the student's own data, and in Python for the demo. No student data leaves the device, except free/busy queries to the student's own Google Calendar and the study blocks written back to it.

1. **Build CSVs** (`priors/`, pandas). One CSV per learned table under `priors/tables/v3/`.
2. **Learn the tables.** Laplace-smoothed counts, plus the hand-built tables and the constants, written to `priors/tables/cpts-v3.json`.
3. **pgmpy networks and decision layer** (`eval/`). Build both networks from `cpts-v3.json`, query them with `VariableElimination`, compute the EU table, solve the plan. This is the rubric's built-in inference, and the source of the golden vectors.
4. **Python demo pipeline** (`eval/bsp_eval/demo/`). Persona → inference → EU table → plan → Google Calendar API, dry-run by default.
5. **Extension** (TypeScript). Reads Canvas (GET only), the timer and the bundled `cpts-v3.json`. Runs the same queries with an exact port, held to pgmpy by `shared/fixtures/`.
6. **Nightly and on demand, on the device.** `chrome.alarms` plans tomorrow each night; a button plans today. Each run reads the free hours, re-runs both networks, solves the plan and updates the planner's own calendar blocks.

**Where things live.** v3 never edits a v2 artefact in place while the extension still reads it.

| Area | v3 location |
| --- | --- |
| CSV builders, learning, hand-built and deterministic generators, constants | `priors/bsp_priors/`: `oulad_v3.py`, `studentlife_v3.py`, `linking_v3.py`, `hand_built_v3.py`, `constants_v3.py`, `publish_v3.py`, `counts_report.py`, `cpt_appendix.py` |
| CSVs and published tables | `priors/tables/v3/*.csv`, `priors/tables/cpts-v3.json` |
| Networks, decision layer, personas, simulation, demo | `eval/bsp_eval/`: `network_v3.py`, `decision.py`, `personas.py`, `scenarios.py`, `simulate.py`, `demo/` |
| Extension inference, planner, calendar | `extension/src/model/v3/`, `extension/src/planner/` (EU, DP, greedy), `extension/src/calendar/` (free/busy, events, `.ics`; the only code allowed to call Google) |
| Golden vectors | `shared/fixtures/inference-v3.json`, `shared/fixtures/decision-v3.json` |

The v2 files (`priors/tables/cpts.json`, `shared/fixtures/inference.json`, `eval/bsp_eval/network.py`, the v2 model and planner code) are off the active path (issue #216) and are not deleted; see Out of scope and future work. CI installs only the `priors` and `eval` packages, so there is no new top-level package.

## Data sources

| Source | What it is | Feeds | Caveats |
| --- | --- | --- | --- |
| [OULAD](https://archive.ics.uci.edu/ml/datasets/Open+University+Learning+Analytics+Dataset) | 30,000+ students in 22 presentations of 7 Open University (UK) modules: assessment scores and dates, daily VLE clicks, final results. CC BY 4.0 | Learned tables #5, #6, #10; priors of #1 and #2 | Distance learners, not UBC. Clicks stand in for study. Only within-class ranks and relative difficulty transfer. Exam scores exist for 6 presentations of 2 modules only. Missing values are written `?` |
| [StudentLife](https://studentlife.cs.dartmouth.edu/dataset.html) | 48 Dartmouth students, one 10-week term (2013): stress self-reports, deadline counts per student per day | Learned tables #16, #18 | Small, one US school, self-reported. Row-level data may not be committed (`docs/data-licences.md`). The raw download is not on disk at the time of writing |
| [UBC Grades (PAIR)](https://github.com/DonneyF/ubc-pair-grade-data) | UBCO winter section grade distributions 2021–2025 in 11 percent bins (`priors/tables/ubc_grade_bins.csv`, 1,418 courses) | Linking table #11; evidence for #1 | Aggregates only. Final grades, not exam scores. Median course has about 86 students over the five years |
| Canvas (the student) | Grades, class statistics, due dates, assignment groups and weights, modules, calendar events | Evidence for Dᵢ, Mᵢ, Coursework %, Days left, Load now, Base load tomorrow; exam weight w | Read-only. Instructors can hide class statistics. Many courses don't post exam dates |
| Google Calendar (the student) | Free/busy times only; the planner's own study blocks | Hours budget H; calendar output | Optional, after Connect. Sees only Google calendars |
| Start-studying timer, manual inputs | Minutes per course per day; Study so far override; stress tap; exam dates and coverage; weekly hours; λ; grade target | Study so far, Stress now, Days left, K, H, utility | All optional except an exam date and a target |

Licences and attribution are in [`data-licences.md`](data-licences.md). Raw OULAD and PAIR files and all row-level StudentLife data stay out of the repo.

## Grade network

**Plate notation.** Nodes #5 and #6 repeat once per module the exam covers, i = 1…K. K is the number of modules on that exam, minimum 3, capped at 8 (decided by Brenden). **Parameter tying:** every Dᵢ uses the same table P(D | Course difficulty), and every Mᵢ uses the same table P(M | Study so far, D). The two tables are learned once and copied K times.

States are listed in index order (index 0 first). Three-level nodes have levels 0, 1, 2; for difficulty, level 2 is hard.

| # | Node | States (index order) | Parents | Table | Evidence in use |
| --- | --- | --- | --- | --- | --- |
| 1 | Course difficulty | `easy`, `med`, `hard` | — | Prior (OULAD thirds, α = 1) | Observed: the course's historical average vs its department's, UBC Grades 2021–2025. Unobserved for a course not in the file |
| 2 | Study so far | `low`, `med`, `high` | — | Prior (OULAD thirds, α = 1) | Override, then timer, then unobserved and inferred (Inputs and evidence) |
| 3 | Days left | `le2`, `d3_7`, `gt7` | — | Uniform prior, unused | Always observed, from the exam date |
| 4 | Study hours | `0`, `1`, `2`, `3`, `4`, `5` | — | Hand-built uniform prior, unused | Always set, by the decision layer, to each option in turn |
| 5 | Difficulty Dᵢ | `easy`, `med`, `hard` | #1 | **Learned, OULAD** | Observed when module i has a graded item with visible class statistics: class mean vs course mean, ±5 points. Otherwise predicted from #1 |
| 6 | Mastery Mᵢ | `low`, `med`, `high` | #2, #5 | **Learned, OULAD.** One shared table; each OULAD assessment stands in for a module; the score is ranked among all the presentation's non-exam scores | Observed: thirds of the student's module score ranked against the whole course's score distribution (Inputs and evidence). Predicted when not graded or when the statistics are hidden |
| 7 | Preparation | `low`, `med`, `high` | #2, #4, #3 | Hand-built rule | Never observed |
| 8 | Exam difficulty | `easy`, `med`, `hard` | D₁…D_K | Deterministic: mean of levels, rounded half up | Never observed |
| 9 | Overall mastery | `low`, `med`, `high` | M₁…M_K | Deterministic: coverage-weighted mean of levels, rounded half up | Never observed |
| 10 | Exam standing | deciles `1`…`10` (1 = lowest) | #9, #7, #8 | **Learned, OULAD**, every assessment as an exam proxy, all 27 parent combinations | Never observed |
| 11 | Exam % | `<50`, `50-54`, `55-59`, `60-63`, `64-67`, `68-71`, `72-75`, `76-79`, `80-84`, `85-89`, `90-100` | #10 | **Empirical linking**, UBC Grades, smoothed | Never observed |
| 12 | Final % | the same 11 bins | #13, #11 (and the constant w) | Deterministic: (1 − w)·coursework + w·exam | **Query variable:** P(final ≥ t) |
| 13 | Coursework % | the same 11 bins | — | Uniform prior, unused | Observed from Canvas |

Constants, not nodes: the exam's weight w (syllabus or assignment-group weight), the coverage weights of the K modules, and the course's linking table (input to #11). The percent bins are UBC Grades' bins exactly as `priors/tables/ubc_grade_bins.csv` names them; each is a half-open interval ([0, 50), [50, 55), …), the last closed at 100.

**How inference flows.** A graded module's Mᵢ is evidence. It updates Study so far (backward, through table #6), and the updated Study so far predicts the ungraded modules' Mⱼ (forward) and feeds Preparation. This is how the planner works for a student who never logs study time. When a graded module's statistics are hidden, its Dᵢ is unobserved and is updated too, since Mᵢ is a common effect of Study so far and Dᵢ.

**When one module's difficulty informs another's.** When Course difficulty is observed and before any module is graded, evidence on Dᵢ changes nothing about another module's Dⱼ: the fork at #1 is blocked, and every other path runs through an unobserved common effect. This stops holding once masteries are observed. The path Dᵢ → Mᵢ ← Study so far → Mⱼ ← Dⱼ is open when Mᵢ and Mⱼ are both observed and Study so far is not, which is the case for a graded module j whose class statistics are hidden. With Mᵢ observed, evidence on Dᵢ also moves Study so far (explaining away) and, through it, the predicted mastery of the ungraded modules. The overview's sentence reads "graded modules' Dᵢ update nothing about other modules when Course difficulty is observed and before any module is graded" (Brenden, issue #218, Q12, Dec 2); without the last clause it is true only in the no-mastery case.

**Coursework % feeds only Final %.** It never enters mastery, so a module's score is not counted twice.

**Why the two branches can be queried separately.** The grade branch is {#1, #2, #5–#13}; the stress branch is {#14–#18}. No edge joins them. The only nodes with children in both are #3 and #4, both roots, so every path between the branches passes through #3 or #4 as a fork (for example #7 ← #4 → #17). A fork is blocked when its middle node is observed, and #3 and #4 are in the evidence of every query. So the branches are d-separated given the evidence: a stress tap or a deadline cannot change P(final ≥ t), and a grade cannot change E[stress next]. Strictly this is one DAG. It is built as separate pgmpy models, one grade network per course and one stress network per day, because a multi-course day gives the two queries different values of #3 and #4 (Inference).

**How difficulty reaches the action.** Through #6 (a hard module lowers predicted mastery, since mastery is ranked against the whole presentation) and through #8 → #10 (Exam standing is counted on all 27 parent combinations). Both paths are active in the `course_relative` tables, the default since issue #270 (Brenden, issue #218 Q1 and Q2, Dec 2). How much they change the plan is measured in `eval/results/personas_v3.md`; see Assumptions and limitations.

**Removed from v2:** the Action node, Study before the exam, Timeliness, Graded so far, Item weight, Perf thirds (replaced by mastery), Final standing, the Grade | Final standing table, and the deciles bridge between OULAD and UBC final standings. **Parked:** the personal offset (Out of scope and future work).

## Stress network

| # | Node | States (index order) | Parents | Table | Evidence in use |
| --- | --- | --- | --- | --- | --- |
| 14 | Load now | `low`, `med`, `high` | — | Uniform prior, unused | Always observed: deadlines in [today, today + W − 1]; 0 is low, 1 is med, 2 or more is high |
| 15 | Base load tomorrow | `low`, `med`, `high` | — | Uniform prior, unused | Always observed: the same window shifted one day, [tomorrow, tomorrow + W − 1] |
| 16 | Stress now | `low`, `med`, `high` | #14 | **Learned, StudentLife:** responses paired with that day's load | Set as evidence when the student taps a level today |
| 17 | Load tomorrow | `low`, `med`, `high` | #15, #4, #3 | Hand-built: study hours move the load up one level with a chance that grows with hours and with cramming | Never observed |
| 18 | Stress next | `low`, `med`, `high` | #16, #17 | **Learned, StudentLife:** consecutive responses | **Query variable:** E[stress next], weights 0 / 0.5 / 1 |

- **Window W.** Load now and Base load tomorrow always use the same W. The default is 3 days. The validation that is meant to choose it has not been run on real data yet (Learning the tables).
- **Deadlines are counted unweighted,** to match how the StudentLife tables were learned. Exams count as deadlines. Limitation: an exam probably carries more stress than an assignment. Sensitivity check: recount with exams as 2 deadlines, and by grade weight, and report whether any chosen action changes.
- **Exam anticipation beyond the W-day window is not modelled.** It shifts every option's cost about equally, so it has little effect on which action wins.
- **A tap is direct evidence** on #16 (the simple version). A noisy self-report node is an open question for the instructor.
- **The one bridge from action to stress is #17.** StudentLife has no study-hours data, so the effect of study on tomorrow's load is assumed (θ and the cram factors), not learned.
- **Day convention.** "Now" is the day the plan is computed; "tomorrow" and "next" are the day after. The same network serves the nightly run (hours planned for tomorrow) and the on-demand run (hours planned for the rest of today).

## Learning the tables

Every learned table is a count of rows in a CSV, smoothed with Laplace (add-one) smoothing:

```latex
\hat P(X = x \mid \text{pa} = u) = \frac{N(x, u) + 1}{N(u) + |X|}
```

N(x, u) counts the train rows with child state x and parent combination u; |X| is the number of child states. No learned or linking table has a zero entry. The counting code is the existing `smooth` and `cpt` in `priors/bsp_priors/fit.py`. Only `priors/` turns counts into probabilities (CLAUDE.md rule 4).

**The variables of interest for learning** (the spec's term) are #5, #6, #10, #16 and #18. The linking table #11 is also built from counts and smoothed, but it is not one of the five.

| # | Table | CSV in `priors/tables/v3/` | One data point | Free parameters | Data points (measured so far) |
| --- | --- | --- | --- | --- | --- |
| 5 | P(Dᵢ \| Course difficulty) | `oulad_module_difficulty.csv` | One scored non-exam assessment of one presentation | 3 × 2 = 6 | 182 assessments, about 30 per parameter |
| 6 | P(Mᵢ \| Study so far, Dᵢ) | `oulad_mastery.csv` (column `mastery_course`) | One student's score on one non-exam assessment | 9 × 2 = 18 | 155,758 rows, 124,729 in train: about 6,929 per parameter |
| 10 | P(Exam standing \| Overall mastery, Preparation, Exam difficulty) | `oulad_exam_standing_proxy.csv` | One student's score on one non-exam assessment, treated as an exam | 27 × 9 = 243 | 134,583 rows, 107,775 in train: about 444 per parameter; smallest parent combination 208 |
| 16 | P(Stress now \| Load now) | `studentlife_stress_now_counts.csv` | One stress response | 3 × 2 = 6 | 1,611 train responses at W = 3 |
| 18 | P(Stress next \| Stress now, Load tomorrow) | `studentlife_stress_next_counts.csv` | One pair of consecutive responses of one student | 9 × 2 = 18 | 895 train pairs at W = 3; smallest parent row 63 |
| 11 | P(Exam % \| Exam standing), per course | `ubc_linking_counts.csv` | One student's final grade in a UBCO course | 10 × 10 = 100 per course | 305 of 1,418 courses have 300+ students |

**The counts check.** `python -m bsp_priors.counts_report` writes `docs/v3-data-counts.md`: for every learned table and the linking table, the rows in the CSV, the free parameters (parent combinations × (child states − 1)), the data points per free parameter, and the smallest count in any parent combination. A table passes with at least 10 train data points per free parameter. The report flags any table below that and any parent combination with no data. A flagged table is coarsened or raised as a question, never silently patched. The figures in the table above are the report's (`docs/v3-data-counts.md`, regenerated by the command). It flags one thing as a question: the per-course #11 tables, of which 225 of 305 are below 10 data points per parameter (the pooled table has about 3,500). Counted on the six real exams, #10 had 18 of its 27 parent combinations empty; the exam-proxy table it is now counted on (issue #270) has data in all 27.

**Rules common to the OULAD CSVs** (`python -m bsp_priors.oulad_v3 --raw <dir> --out priors/tables/v3`):

- **Reading.** Raw OULAD writes missing values as `?` (11 exam dates, 173 scores); the builder reads with `na_values="?"`. A missing exam date is the presentation's last day (`module_presentation_length`). A missing score gives no row.
- **Withdrawals excluded** (invariant 5h): students with `final_result = Withdrawn` appear in no CSV.
- **Ranks within the class** (invariant 5c): thirds and deciles are mid-rank percentiles within one module presentation, over all its non-withdrawn students (`bucket` in `ingest_oulad.py`; ties share a bucket). Nothing is pooled across presentations.
- **No leakage** (invariant 5b): a student-level parent column (`study_so_far`, `preparation`, `overall_mastery`) uses only that student's data dated strictly before the row's assessment. The outcome column uses that assessment only. Difficulty labels are properties of the class, the same for every student. The real exams' Exam difficulty is built only from the non-exam class means dated before the exam. The #5 labels (the difficulty parent of every #6 row) and the proxy rows' Exam difficulty (#10) are not: they are computed from all of the presentation's non-exam class means, later assessments included, so they are a class-level departure from this rule (see Assumptions and limitations; issue #218, Q42; issue #279).
- **Split by student:** 80/20 train/test with a fixed seed (`split_students`), never by row. Every student-level CSV has a `split` column. Tables are counted on `train`; `test` is for the held-out evaluation.
- **No raw score, click count or student id** is written to any CSV.

**#5 Module difficulty — `oulad_module_difficulty.csv`.** One row per scored non-exam assessment (TMA or CMA) of a presentation; a row is a class, not a student, so there is no `split` column.

- `code_module`, `code_presentation`, `id_assessment`, `assessment_type`: identifiers.
- `module_difficulty` (child): the assessment's class mean minus the mean of the class means of the presentation's scored non-exam assessments of the same type. More than +5 points is `easy`, less than −5 is `hard`, otherwise `med`. The comparison within type mirrors `conceptDifficulty` in the extension.
- `course_difficulty` (parent): the presentation's mean class mean over its non-exam assessments, ranked into thirds across the 22 presentations. The lowest-scoring third is `hard`.
- Limitations: only 22 presentations define the parent. A label measured against its own presentation's mean averages out within each presentation, so Course difficulty can change the spread of Dᵢ more than its centre.

**#6 Mastery — `oulad_mastery.csv`.** One row per non-withdrawn student per scored non-exam assessment.

- `code_module`, `code_presentation`, `id_assessment`, `split`.
- `mastery_course` (child, published): the third of the score's rank among all non-exam assessment scores of the presentation, so a hard assessment lowers it.
- `mastery` (child of the `within_assessment` variant, the default before issue #270): the third of the score's rank within that assessment of that presentation.
- `study_so_far` (parent): the third, within the presentation, of the student's total VLE clicks dated strictly before the assessment date. Students with no clicks count as zero.
- `module_difficulty` (parent): the assessment's label from the #5 CSV.
- Which child is counted is the constant `MASTERY_RANK_SCOPE`, which names the `publish_v3` variant: `"course_relative"` (the default and the committed `cpts-v3.json`) counts `mastery_course`; `"within_assessment"` counts `mastery`.
- **Decided (Brenden, issue #218 Q1, Dec 2; built in issue #270).** With mastery ranked inside one assessment, P(M | D) is nearly flat by construction: a rank within the class cancels a difficulty the whole class shares, and D acts only through its interaction with Study so far. The published table therefore counts `mastery_course`, where a hard assessment lowers mastery (on the train rows, before smoothing, P(low mastery) is 0.144 for an easy assessment and 0.452 for a hard one). The previous default stays reproducible with `python -m bsp_priors.publish_v3 --variant within_assessment --out <file>` and is never the committed file.
- **Canvas evidence.** The extension ranks the student's module score against a course-wide score distribution: the equal-weight mixture, over the course's graded non-exam items with visible `score_statistics` dated before now, of each item's piecewise-linear CDF through (min, lower quartile, median, upper quartile, max), on percent scores; then thirds. See Inputs and evidence.

**#10 Exam standing — `oulad_exam_standing_proxy.csv` (published) and `oulad_exam_standing.csv` (the real exams).** The real-exam CSV has one row per non-withdrawn student per final exam with a score. Only 6 presentations have exam scores (CCC 2014B and 2014J, DDD 2013B, 2013J, 2014B and 2014J).

- `code_module`, `code_presentation`, `id_assessment`, `split`.
- `exam_standing` (child): the decile, 1 to 10, of the exam score's rank within the presentation.
- `overall_mastery` (parent): the mean of the student's `mastery` levels over the non-exam assessments dated before the exam that the student has a score for, rounded half up. A student with none has no row.
- `exam_difficulty` (parent): the mean of the `module_difficulty` levels of those assessments, rounded half up.
- `preparation` (parent): the third, within the presentation, of the student's VLE clicks in the `PREP_WINDOW_DAYS` = 14 days before the exam date. This is a proxy: OULAD has no study hours. Sensitivity check: 7 and 28 days.
- `overall_mastery_course` (not counted): Overall mastery from presentation-wide ranks known before the exam (each earlier score ranked among the presentation's non-exam scores dated before the exam). It is the evidence the published tables see on a real exam, used by the held-out evaluation only.
- **What is built, and why (Brenden, issue #218 Q2, Dec 2; built in issue #270).** All 6 real exams come out as `exam_difficulty = med`, so 18 of the 27 parent combinations would have no data. The published table is counted from `oulad_exam_standing_proxy.csv`, also written by the builder: one row per student per scored non-exam assessment, treating every assessment as an exam proxy. `exam_difficulty` is that assessment's own `module_difficulty`, `exam_standing` is the decile of its score among all non-exam scores of the presentation, and the other parents are computed as above relative to its date. Overall mastery there ranks each of the student's earlier scores among the presentation's non-exam scores dated strictly before the row (invariant 5b; issue #270 review), not against the whole presentation as `mastery_course` does; on the real exams `overall_mastery_course` is built the same way. All 27 parent combinations have data (smallest 208 train rows), so the edge #8 → #10 is active. **Limitation:** exam behaviour is approximated by assessment behaviour; on the real exams' held-out rows the proxy table is less accurate than a coursework-only predictor learned on the real exams (`eval/results/heldout_v3/README.md`).
- The previous build, counted on the real exams on (`overall_mastery`, `preparation`) only and copied to every Exam difficulty level, stays reproducible with `publish_v3 --variant within_assessment`.

**#16 and #18 Stress — `studentlife_stress_now_counts.csv`, `studentlife_stress_next_counts.csv`.** Row-level StudentLife data may not be committed, so the committed CSVs hold counts: one row per (`load_now`, `stress_now`) with the train `count`, and one row per (`stress_now`, `load_tomorrow`, `stress_next`) with the train `count`. No student id, response text or time finer than a day is written. The row-level rule behind the counts is `build_rows(responses, deadlines, W)` in `studentlife_v3.py`:

- **Stress level.** The EMA stress answer is recoded: Feeling great or Feeling good → `low`; A little stressed → `med`; Definitely stressed or Stressed out → `high`. The labels are checked against `EMA_definition.json` at build time (`check_labels`).
- **Load.** The unweighted count of that student's deadlines in [day, day + W − 1], cut at 0 / 1 / 2+. `load_tomorrow` is the same window shifted one day.
- **#16:** every response, paired with the load of its local day (America/New_York).
- **#18:** responses are reduced to the last one per student per day; a data point is two consecutive response days of the same student. `stress_now` is the earlier day's level, `stress_next` the later day's, `load_tomorrow` the load on the later day. Two students are never paired.
- Split by student, 80/20, as for OULAD.

**Window W: built at 3, not yet validated.** The procedure is `validate_window(responses, deadlines, windows=(1, 2, 3, 5, 7))`: for each W, build the load, learn P(stress | load) on train students with α = 1, and score the held-out log-loss on test students. The W with the lowest log-loss wins, and both tables are rebuilt with it. The function exists and is tested on synthetic data. It has not been run on the real data, because the raw StudentLife files are not on disk; only tables derived with a 3-day window are. So the committed count CSVs use W = 3, and `priors/tables/v3/studentlife_window.json` records `"default, not validated on real data"`. Running the validation is a separate task that needs the dataset downloaded again. Nothing may claim a validated window before then.

**#11 Linking — `ubc_linking_counts.csv`** (`python -m bsp_priors.linking_v3 --bins priors/tables/ubc_grade_bins.csv --out priors/tables/v3/ubc_linking_counts.csv`). Equipercentile linking (Kolen & Brennan): a class standing in OULAD is matched to the grade that the same standing earns in this UBCO course. Raw scores never cross datasets.

- Per course, the students in each of the 11 bins are summed over the years in the file (2021–2025).
- Students are ordered by bin and cut into ten equal-rank deciles of N/10 students. A bin that straddles a decile boundary is split in proportion. This gives n(decile, bin), a 10 × 11 matrix whose rows each sum to N/10 and whose columns sum to the bin counts.
- Smoothed: P(bin | decile) = (n + 1) / (N/10 + 11).
- CSV columns: `course` (a course code, or `pooled`), `decile`, `bin`, `count`.
- **What is built.** A course gets its own table only with at least 300 students in the pooled years (`LINKING_MIN_STUDENTS`, 30 per decile); otherwise it uses the pooled table of all courses. The builder prints how many courses qualify, and the counts report lists it. Reason: with 11 pseudo-counts per decile, the median course (about 86 students, 9 per decile) would be more than half smoothing. At 300 students the smoothing share is 11/41, about 27%.
- **Counts.** A per-course table has 100 free parameters, so 10 data points per parameter would need 1,000 students, which about 80 courses have. The count is reported for #11, but the spec's requirement is argued on the five variables of interest.
- **Kept as built (issue #218, Q4, Dec 2).** There is no subject-level or difficulty-tier fallback between the course table and the pooled table. The overview's other source, this term's exam statistics from Canvas, is not built: Canvas gives a five-number summary, not counts per bin, and the extension may not estimate a table (rule 4). The file has no instructor column, so "same instructor's sections" is not built either.
- **Course difficulty labels (#1 evidence)** are written by the same module: a course's student-weighted average minus its department's (subject code) average over the same years, ranked into thirds across all courses. They are published under `courses` in `cpts-v3.json`.

**Priors on roots.** #1 and #2 are thirds by construction in OULAD, so their priors are close to uniform; they are counted from the #5 and #6 CSVs with α = 1. The prior on #2 matters whenever Study so far is unobserved. #3, #13, #14 and #15 are always observed and #4 is always set; their priors are uniform and never affect an answer.

**Hand-built tables.** Generated by `priors/bsp_priors/hand_built_v3.py` from the constants in `constants_v3.py`. They may contain zeros. Each parameter is explained in the CPT appendix.

- **#4 Study hours prior:** 1/6 for each of the six states. It is always set as evidence.
- **#7 Preparation | Study so far, Study hours, Days left.** A latent score, then a split between the two nearest levels:

  ```latex
  z = b \cdot s + G \cdot m(\text{days}) \cdot \frac{1 - \rho^{h}}{1 - \rho^{5}}, \qquad z \leftarrow \min(2, \max(0, z))
  ```

  s ∈ {0, 1, 2} is the Study so far level and h ∈ {0, …, 5} the hours. `PREP_BASE` b = 0.75: each level of Study so far is worth three quarters of a Preparation level, so Study so far alone never makes Preparation certainly high and every student's Preparation responds to hours. `PREP_GAIN` G = 1.5 levels is what 5 hours add at the reference spacing. `PREP_DIMINISH` ρ = 0.7: each extra hour adds 70% of what the previous hour added. `PREP_SPACING` m = 0.6 / 1.0 / 1.2 for `le2` / `d3_7` / `gt7`: the same hours help more when there are days left to space them. With ⌊z⌋ = k, P(level k) = 1 − (z − k) and P(level k + 1) = z − k.

  Worked examples:

  - s = 0, h = 3, `d3_7`: z = 1.185, so P(med) = 0.815 and P(high) = 0.185.
  - s = 2, h = 0, any Days left: z = 1.5, so P(med) = 0.5 and P(high) = 0.5.
  - s = 1, h = 4, `d3_7`: z = 0.75 + 1.370 = 2.120, capped at 2, so P(high) = 1.

  The table is monotone in s and h, the gain per hour never grows, and for the same hours it is higher with more days left. Because z is capped at 2, stronger students saturate sooner. The fewest hours at which Preparation is certainly high (more hours then add nothing), with the largest z reached where it never is:

  | Study so far | `le2` | `d3_7` | `gt7` |
  | --- | --- | --- | --- |
  | `low` (s = 0) | never (z = 0.900 at 5 h) | never (z = 1.500 at 5 h) | never (z = 1.800 at 5 h) |
  | `med` (s = 1) | never (z = 1.650 at 5 h) | 4 h | 3 h |
  | `high` (s = 2) | 2 h | 1 h | 1 h |
- **#17 Load tomorrow | Base load tomorrow, Study hours, Days left.** The load moves up one level with probability p = min(1, θ · hours · cram) and stays otherwise; `high` stays `high`; 0 hours changes nothing. `THETA` θ = 0.2: five hours at cram 1 are certain to add one level, about one deadline's worth. `CRAM` = 1.5 / 1.0 / 0.5 for `le2` / `d3_7` / `gt7`: the same hours cost more the night before an exam.

**Deterministic tables.** Generated by code on both sides, from K, the coverage weights and w. They are exempt from the no-zeros rule and are not stored in `cpts-v3.json`.

- **#8 Exam difficulty** = ⌊mean of the levels of D₁…D_K + 0.5⌋ (round half up). Never Python's `round()`, which rounds half to even. `exam_difficulty_table(K)` has 3^K parent combinations.
- **#9 Overall mastery** = ⌊coverage-weighted mean of the levels of M₁…M_K + 0.5⌋; equal weights when coverage is unknown. `overall_mastery_table(K, weights=None)`. Coverage weights are whole numbers (default 1 each), so the half-way test can be done in integer arithmetic, 2·Σuᵢ·levelᵢ + Σuᵢ ≥ 2·k·Σuᵢ, and both languages agree exactly.
- **#12 Final %.** `final_pct_table(w)` gives P(final bin | coursework bin, exam bin). Coursework and exam are each spread uniformly over their bin's interval and are independent; the final is (1 − w)·C + w·E. With g(u) = max(0, u)²/2, and [a₁, b₁], [a₂, b₂] the two scaled intervals, the closed form is

  ```latex
  P\big((1-w)C + wE \le x\big) = \frac{g(x - a_1 - a_2) - g(x - b_1 - a_2) - g(x - a_1 - b_2) + g(x - b_1 - b_2)}{(b_1 - a_1)(b_2 - a_2)}
  ```

  and each final bin's probability is the difference at its edges. w = 0 returns the coursework bin, w = 1 the exam bin. `p_at_least(dist, t)` sums the bins at or above t and spreads the bin containing t uniformly. The same formula is used in both languages; fixtures pin it.

**`cpts-v3.json` schema** (`python -m bsp_priors.publish_v3 --out priors/tables/cpts-v3.json`; the default variant is `course_relative`, and `--variant within_assessment` builds the previous default for comparison):

```
{ "model_version": "3.0.0", "built_at": "...", "alpha": 1.0, "variant": "course_relative",
  "constants": { every assumed number, mirrored from constants_v3.py },
  "cut_points": { "load_deadlines_window_days": 3, "load": {"low_max": 0, "med_max": 1},
                  "module_difficulty_points": 5, "study_spacing_days_per_week": {"low_max": 2, "med_max": 4} },
  "courses": { "<course code>": {"course_difficulty": "easy"|"med"|"hard", "students": N} },
  "deterministic": { "exam_difficulty": rule, "overall_mastery": rule, "final_pct": rule },
  "tables": {
    "<name>": { "node": 5, "kind": "learned"|"linking"|"hand_built"|"prior",
                "parents": [names], "parent_states": {name: [states]}, "states": [states],
                "values": nested list indexed by parents in order, then state,
                "counts": same shape, raw N(x,u) before smoothing (learned and linking only),
                "source": "OULAD"|"StudentLife"|"UBC Grades"|"hand-built",
                "explanation": one paragraph: what the parameters mean and where they come from } } }
```

Table names: `course_difficulty` (#1), `study_so_far` (#2), `days_left` (#3), `study_hours` (#4), `module_difficulty` (#5), `mastery` (#6), `preparation` (#7), `exam_standing` (#10), `exam_pct` (#11: the pooled table as `values`, per-course tables under `by_course`), `coursework_pct` (#13), `load_now` (#14), `base_load_tomorrow` (#15), `stress_now` (#16), `load_tomorrow` (#17), `stress_next` (#18). The committed file is the output of the command on the committed CSVs; a test rebuilds it and compares everything except `built_at`.

## Inference

**The inference task.** For each course c and each action a ∈ A, and for each total h of hours in the day, compute two posterior quantities given the evidence e:

```latex
p_c(a) = P(\text{Final \%} \ge t_c \mid e_c, \ \text{Study hours} = a), \qquad
S(h) = \mathbb{E}[\tilde s(\text{Stress next}) \mid e_s, \ \text{Study hours} = \min(h, 5)], \quad \tilde s \in \{0, 0.5, 1\}
```

**Query variables:** Final % (#12) in the grade network and Stress next (#18) in the stress network. The grade query returns the 11-bin posterior of Final %, and `p_at_least` turns it into P(final ≥ t). The stress query returns the 3-state posterior of Stress next, and S = 0·P(low) + 0.5·P(med) + 1·P(high).

Written out, with the sum taken over every unobserved node:

```latex
P(F \mid e, a) \propto \sum P(C)\, P(S)\, \prod_{i=1}^{K} P(D_i \mid C)\, P(M_i \mid S, D_i)\; P(\bar D \mid D_1, \dots, D_K)\; P(\bar M \mid M_1, \dots, M_K)\; P(\text{Prep} \mid S, a, \text{days})\; P(X \mid \bar M, \text{Prep}, \bar D)\; P(E \mid X)\; P(F \mid cw, E; w)
```

C is Course difficulty (#1) and S is Study so far (#2); P(C) and P(S) are their priors. An observed node is fixed at its value instead of summed, so P(C) drops out as a constant when the course is in the UBC file. D̄ is Exam difficulty (#8) and M̄ is Overall mastery (#9); their factors are the deterministic tables, 1 on the rounded mean and 0 elsewhere. The priors of #3, #4 and #13 are constants, because those nodes are always in the evidence.

```latex
P(S' \mid e, h) = \sum_{s,\, l'} P(s \mid \text{load now})\; P(l' \mid \text{base load}, h, \text{days})\; P(S' \mid s, l')
```

**Evidence sets.**

| Query | Always in the evidence | When available |
| --- | --- | --- |
| Grade (per course) | Days left, Study hours (the action), Coursework % | Course difficulty (course in the UBC file); Mᵢ for graded modules; Dᵢ for graded modules with visible class statistics; Study so far (override or timer) |
| Stress (per day) | Days left (nearest exam), Study hours (total, capped at 5), Load now, Base load tomorrow | Stress now (a tap dated today) |

**Algorithm.** pgmpy's `VariableElimination` (exact), in `eval/bsp_eval/network_v3.py`: `build_grade_network(cpts, K, w, coverage=None, course=None)` gives one model per course with that course's K, coverage weights, w and linking table; `build_stress_network(cpts)` gives the stress model. `query_final`, `p_final_at_least` and `expected_stress_next` run the queries. No probability is typed in `eval/`; every table comes from `cpts-v3.json` or the generators.

**The TypeScript port** (`extension/src/model/v3/`) is exact and must reproduce pgmpy on every vector in `shared/fixtures/inference-v3.json` within 1e-9. It reads the learned and linking tables from `cpts-v3.json` and regenerates the deterministic and hand-built tables from constants that mirror `constants_v3.py`; a test compares every constant with the JSON. It may exploit structure, since plain enumeration over 2K unobserved module nodes is 3^(2K) terms: given Study so far, the modules are independent, so the distributions of the level sums behind #8 and #9 can be built by convolution.

**Golden vectors.** `eval/make_fixtures_v3.py` writes `shared/fixtures/inference-v3.json` from pgmpy; a pytest regenerates it and fails on any difference beyond 1e-12. Coverage: K = 3, 4 and 6; all six hours values in every case; all, some and no modules graded; module difficulty observed and unobserved; Study so far observed and unobserved; every Days left state; coverage weights given and absent; stress vectors for hours 0 to 5 and total hours 6 (evaluated at 5), with and without a tap. `shared/fixtures/decision-v3.json` does the same for the decision layer.

**Multi-course days.** The stress cost depends on the day's total hours h = Σ h_c, but node #4 has states 0 to 5. The stress query therefore uses min(h, 5). With θ = 0.2 this is exact whenever the cram factor is at least 1, because p already reaches 1 at 5 hours. When every exam is more than 7 days away it understates the cost of hours beyond 5 (p stays at 0.5 where 6 hours would give 0.6). Days left in the stress query is the nearest dated exam across all of the student's courses, planned or not (Brenden's decision on issue #218, Q34, Dec 2), whatever hours each receives, so S(h) is one curve for the day. An exam more than 14 days away, or one in a course that cannot be planned, still sets it. Brenden kept this as built (issue #218, Q5, Dec 2): the cram factor does not follow each course's own Days left.

**Bounds first** (invariant 5g). Before any inference, plain arithmetic on the current weighted score c, the graded weight G and the remaining weight R = 1 − G (existing `courseStanding` and `bound`):

```latex
c \, G + 1.00 \cdot R < t \;\Rightarrow\; P(\text{final} \ge t) = 0, \qquad c \, G + 0 \cdot R \ge t \;\Rightarrow\; P(\text{final} \ge t) = 1
```

Such a course gets P = 0 or 1 for every action, with the reason shown, and is fixed at 0 hours in the solve (`fixed` in `solve_dp`), whatever the shape of the stress curve.

## Decision layer

Everything here is outside the networks: plain arithmetic on the numbers the two queries return.

- **Action set per course per day: A = {0, 1, 2, 3, 4, 5} hours.** Every value is a first-class action. The EU is computed for all six for every course, and the plan picks one per course. The set is never reduced to three anywhere: model, planner, UI, tests or report. For the report, 0, 1 and 5 h are also called rest, light and intense, matching the spec's examples. A day's plan is one action per course, e.g. MATH 100 = 3 h, COSC 121 = 0 h, STAT 230 = 2 h.
- **Which courses.** Built now (kept from v2): every course with an exam dated 1 to 14 days after the planned day. Brenden kept the 14-day limit as built (issue #218, Q13, Dec 2), although the overview says "every course with an upcoming exam", with no limit on how far away the exam is.
- **Utility.** For a plan h = (h₁, …, h_n):

  ```latex
  EU(h) = \sum_{c=1}^{n} p_c(h_c) \; - \; \lambda \, S\Big(\sum_c h_c\Big), \qquad \sum_c h_c \le H
  ```

  Each p_c and S lies in [0, 1]. λ is the student's setting (Grades first 0.5, Balanced 1, Well-being first 2), a preference, never fitted (Brenden, Dec 2, #286, replacing the 1 / 5 / 20 of #269). The presets are set by where E[stress next] actually rises with study: mainly when tomorrow's load is light. Over every stress-evidence cell, the rise from 0 to 5 h has a median of 0.0397 when Base load tomorrow is low, 0.0095 when med and 0 when high (`eval/results/sensitivity_v3.md`). The previous presets were set on the three personas, whose tomorrow's load is med or high and whose curve rises by at most 0.0134 over 0 to 5 h (same file), where it is nearly flat; on real Canvas data, Balanced = 5 planned 0 h for every course on every day (#286). At 0.5 / 1 / 2 the three personas keep one plan each, and the far-below student plans 5 h at λ = 0.5 and λ = 1, 3 h at λ = 2, and rests from λ = 5 on the committed tables (`eval/results/personas_v3.md`; decided in #218, Q21; set in #286). For one course this is the overview's EU(a) = P(final ≥ t) − λ·E[stress next].
- **The EU table** has six rows per course: the action a, p_c(a), S(a), and EU_c(a) = p_c(a) − λ·S(a), the utility of taking that action alone. It is what the popup and the demo print. The plan's EU uses the total hours.
- **Hours already studied today.** An action is the course's total study hours for the day, so A = {0, 1, 2, 3, 4, 5} stays the set of totals. In Plan today, the planner's own stored blocks for a course that started before now count as done, d hours (the whole length of each block, a block in progress included, capped at 5). They are kept: the re-plan never moves, patches or deletes them. That course's options today are the totals d, …, 5; a course with nothing started keeps 0, …, 5. Both networks are evaluated at totals: p_c(a) for a total a, and S at the sum of the courses' totals. New blocks are written only for the extra hours, a − d, placed from now, and H budgets only the extra hours (the solve's budget on totals is H + Σ d). The EU table still shows all six totals. The nightly plan for tomorrow has no started blocks, so it is unchanged. `solveDp` takes the floors as an optional `lo` (default 0, so the Python fixtures are unaffected). If the study window has already closed, H is 0, Google is not asked, and the popup says the study window is closed instead of naming a source.
- **Hours budget.** H = min(free time, daily cap), in whole hours. Free time comes from Google Calendar free/busy (Calendar). The cap defaults to 6 h and is a setting. Manual weekly hours (`availableHours` in `extension/src/planner/availability.ts`) are the fallback.

**Solver: exact dynamic programming.** Let G_k(h) be the best grade sum for the first k courses using exactly h hours:

```latex
G_0(0) = 0, \quad G_0(h > 0) = -\infty, \qquad G_k(h) = \max_{a \in A,\ a \le h} \big[\, G_{k-1}(h - a) + p_k(a) \,\big]
```

```latex
h^{*} = \arg\max_{0 \le h \le H} \big[\, G_n(h) - \lambda \, S(h) \,\big]
```

The plan is read back from the stored arg-max choices. Cost: 6n grade queries and at most 6 stress queries, then O(n·H·6) additions. This is exact for the model because the stress cost depends on the plan only through the total hours. `solve_dp` in `eval/bsp_eval/decision.py`, `solveDp` in `extension/src/planner/`; both are held to brute-force enumeration and to each other by `decision-v3.json`.

- **Ties.** The rule is the one in `eval/bsp_eval/decision.py`, shared by both solvers and by the TypeScript port. Two EUs are tied when they differ by at most `TIE_TOL` = 1e-9, so sums that are equal on paper but differ in the last floating-point bit are still ties. Among tied plans the one with fewer total hours wins. Among tied plans with the same total, the hours go to the earlier course: the plan that is lexicographically largest when read in course order wins, e.g. (1, 0) beats (0, 1) and (2, 0, 0) beats (1, 1, 0). The DP applies the same comparison to the grade sums in every cell G_k(h), so the EU it returns is within n · `TIE_TOL` of the maximum. Course order is the order the caller passes the courses in: exam date, then course code.
- **Greedy is a comparison only** (invariant 5k). Marginal allocation (Fox 1966): add one hour at a time to the course with the largest gain in EU, and stop when no single hour improves it. It is optimal when each course's return is concave in hours. It can fail here because P(final ≥ t) is a threshold reward: the first hours may move the chance very little and a later hour a lot. Example: p(0…3) = 0.30, 0.31, 0.33, 0.60 with a stress cost of 0.04 per hour. The first hour changes EU by −0.03, so greedy stops at 0 h; the DP finds 3 h, worth +0.18. The report gives greedy's optimality rate and its average and worst loss.
- **Known behaviour to report.** With a threshold reward, a student far below the target may be told to study less, or to rest, at higher λ, because no affordable amount of study moves P(final ≥ t) enough. On the committed tables the far-below student gets 5 h, 5 h and 3 h at the three presets and rests from λ = 5, outside them; on the previous `within_assessment` tables it gets 1 h at Grades first and rests at Balanced and Well-being first (`eval/results/personas_v3.md`).
- **No lookahead.** Each run plans one day (receding horizon). It will not rest today to keep tomorrow free.

**Assumed numbers.** Each lives in `priors/bsp_priors/constants_v3.py`, is mirrored in the extension's constants module and in `cpts-v3.json`, and has a sensitivity check (invariant 5f). None is fitted.

| Name | Value | Where used | Sensitivity check |
| --- | --- | --- | --- |
| `THETA` θ | 0.2 per hour | #17: chance that study raises tomorrow's load | 0, 0.1, 0.2, 0.3 |
| `CRAM` | 1.5 / 1.0 / 0.5 for `le2` / `d3_7` / `gt7` | #17: multiplies θ | All 1.0; each ±0.5 |
| `PREP_BASE` b | 0.75 levels | #7: what one level of Study so far is worth | 0.5, 1.0 |
| `PREP_GAIN` G | 1.5 levels | #7: gain from 5 hours | 1.0, 2.0 |
| `PREP_DIMINISH` ρ | 0.7 | #7: each extra hour adds 70% of the last | 0.5, 0.9 |
| `PREP_SPACING` m | 0.6 / 1.0 / 1.2 | #7: more benefit with more days left | All 1.0 |
| `PREP_WINDOW_DAYS` | 14 days | #10: OULAD proxy for Preparation | 7, 28 |
| `LAMBDA_PRESETS` | 0.5 / 1 / 2 | Utility | All three; the λ at which each persona's plan changes (`eval/results/sensitivity_v3.md`, `eval/results/personas_v3.md`) |
| `DAILY_CAP_HOURS` | 6 h | Hours budget | 4, 8 |
| `LOAD_WINDOW_DAYS` W | 3 (default, not validated) | #14, #15, #16, #18 | 1, 2, 3, 5, 7 |
| Load cut points | 0 / 1 / 2+ deadlines | #14, #15 | Exams as 2 deadlines; by grade weight |
| `STRESS_WEIGHTS` | 0 / 0.5 / 1 | E[stress next] | 0 / 0.25 / 1 and 0 / 0.75 / 1 |
| `MODULE_DIFFICULTY_POINTS` | ±5 points | #5 and its evidence | ±3, ±8 |
| `STUDY_SPACING_CUTS` | 2 and 4 study days per week (decided: kept as built, issue #218 Q7, Dec 2) | #2 timer evidence | Each ±1 |
| `LINKING_MIN_STUDENTS` | 300 | #11: own table or pooled | 100, 1,000 |
| `MASTERY_RANK_SCOPE` | `"course_relative"` | #6 child column and #10's rows (the `publish_v3` variant) | `within_assessment` variant |

## Calendar

**Provider: Google Calendar API only.** No Apple or iCloud code, no CalDAV. In the extension, only `extension/src/calendar/` may call Google, and only after the student clicks Connect. Scopes: `calendar.freebusy` and `calendar.events`. Privacy rule 1 is unchanged.

**Free/busy → H.** One `freeBusy` query for the planned day inside the study window (default 08:00–22:00, a setting; v2's code default is 09:00). Busy intervals that coincide with the planner's own stored blocks are removed first, so a re-plan can reuse its own slots. Free blocks shorter than 1 hour are ignored. H = min(whole free hours in the remaining blocks, daily cap). For today, the window starts now. The query returns busy intervals only; event titles and details are never read. If Google is not connected or the request fails, H is the manual hours for that weekday, and the UI says which source was used.

**Events per action.**

| Action for a course | Events written | Title | Shown as | Deleted |
| --- | --- | --- | --- | --- |
| 0 h | None | — | — | That course's stored planner blocks for the day |
| 1 h | One 1-hour block | `<COURSE>: 1 h review` | Free (`transparency: transparent`) | Stored blocks no longer in the plan |
| 2, 3 or 4 h | h hours of blocks | `<COURSE>: <h> h study` | Free (`transparent`) | Stored blocks no longer in the plan |
| 5 h | 5 hours of blocks | `<COURSE>: 5 h study (mandatory)` | Busy (`transparency: opaque`) | Stored blocks no longer in the plan |
| 0 h for every course (rest day) | None, not even a marker | — | — | All of the planner's stored blocks for the day |

- **Split rule.** An action's hours go into one free block when one fits. Otherwise they are split across free blocks: each piece is whole hours and at least 1 hour, its title states the piece's hours (`MATH 100: 2 h study`), and every piece of a 5-hour action keeps `(mandatory)` and is busy. Courses are placed in plan order into the earliest free time; blocks never overlap.
- **Titles** contain the course code and hours only, never grades, probabilities or stress.
- **Own-event tracking.** The planner stores the id, day, course, start and end of every event it creates (extension: local storage; Python demo: its state file). It patches and deletes only those ids. It never lists or reads events (`events.list` and `events.get` are never called), so it cannot touch anything it did not write.
- **Re-plan.** `sync_requests(plan, free, date, stored)` returns the requests that move the calendar from the stored state to the new plan: insert for new blocks, patch for blocks whose time or hours changed, delete for blocks no longer in the plan. An unchanged plan produces no request. A stored id that Google no longer knows (the student deleted the block) is dropped from the store.
- **When.** Nightly for tomorrow, and on demand for today using today's remaining free time.
- **`.ics` export** when Google is not connected: one VEVENT per block (UID, DTSTART, DTEND, SUMMARY, TRANSP), same titles; a rest day gives a calendar with no events. With no free/busy data the blocks are placed from the start of the study window. It is a one-time import, not a live sync. Nothing is ever written to Canvas (rule 2).
- **Apple Calendar users,** Brenden included, see the planner's blocks and their updates by adding their Google account to Apple Calendar (macOS System Settings → Internet Accounts; iOS Settings → Calendar → Accounts). Limitation: free/busy sees only Google calendars, so a schedule that lives only in iCloud should be kept in Google, or manual hours used instead. The README and the settings page explain this.

## Inputs and evidence

- **Exam dates.** Read from Canvas assignments and Canvas calendar events (GET only). The student can add an exam by hand (course, date, covered modules) or correct a date; a correction wins until cleared. Days left is counted in whole local days from the planned day to the exam: 1–2 is `le2`, 3–7 is `d3_7`, 8 or more is `gt7`. A course whose exam is on the planned day or earlier is not planned.
- **Modules on the exam (K).** The covered modules come from `extension/src/canvas/coverage.ts` (modules released since the previous exam) or the student's saved choice, which wins. K is 3 to 8. More than 8 is capped at the 8 most recently released, with a message. A saved choice of fewer than 3 is refused with a message asking for at least 3. **Fewer than 3 modules found in Canvas and no saved choice** (Brenden's decision on issue #218, Q33, Dec 2): the exam is planned with K = 3 modules of equal weight, none observed: each Dᵢ is predicted from Course difficulty (#1) and each Mᵢ from Study so far and Dᵢ, and the popup says the modules were not found in Canvas. Many UBC Canvas courses publish no modules, so without this rule they would get no plan. The network structure is unchanged.
- **Mastery Mᵢ** (issue #270, matching the `course_relative` #6). The student's module score (the weighted mean of their scores on module i's graded items, as a fraction of points) ranked against the course's score distribution, then cut into thirds (`level`: below 1/3 low, below 2/3 med, else high). The distribution is approximated from Canvas `score_statistics` as the equal-weight mixture, over the course's non-exam items (not an exam or midterm) dated before now (an undated item at its grading time) with all five statistics visible, of each item's piecewise-linear CDF through (min, lower quartile, median, upper quartile, max), on percent scores (`courseScoreCdf` and `moduleScore` in `extension/src/model/v3/evidence.ts`). Ungraded modules are unobserved, and so is a module none of whose graded items has visible statistics, or any module of a course with none visible. Only levels leave the course; raw scores never cross datasets (5c).
- **Difficulty Dᵢ and hidden statistics.** Canvas returns `score_statistics` only if the instructor enables it and enough students are graded. When a module has a graded item with a visible class mean, Dᵢ is observed: class mean vs course mean within item type, ±5 points (`conceptDifficulty`). Otherwise Dᵢ is unobserved and predicted from Course difficulty. How often statistics are hidden in the available courses is measured and reported.
- **Undated graded items** (Brenden's decision on issue #218, Q30, Dec 2). A graded item with no due date counts at the time Canvas graded it (the submission's `graded_at`, read from the same GET response as the score; no other call is made), for coursework %, bounds, mastery and the course-wide score distribution. With no grading time either it stays unused. No leakage (5b): an item counts only if that date is before the time of the query, as for every other item.
- **Coursework % and w.** Coursework % is the bin of the student's current Canvas grade excluding the exam. w is the exam's share of the course grade, from assignment-group weights or manual entry. Ungraded coursework is assumed to follow the current average.
- **Study so far evidence order** (per course, invariant 5j):
  1. **Override.** A level the student sets by hand. It wins until their next timer session for that course, or until they clear it.
  2. **Timer.** Built now: the spacing count, Σ over days of min(1, minutes/30), over the days since the course's last exam (or the course start), divided by the weeks elapsed (at least one). At most 2 study days per week is `low`, at most 4 is `med`, more is `high`. The cut points are an assumed number stored in `cpts-v3.json` (`cut_points.study_spacing_days_per_week`). **Decided** (Brenden, issue #218, Q7 and the Study so far details, Dec 2): kept as built, with weeks elapsed fractional and cut points at 2 and 4 study days per week; the alternative, a fixed window of low ≤ 2, med 3 to 5, high ≥ 6 spaced days in the last 14, is not built. The rule is implemented in `extension/src/planner/studySoFar.ts`; `encodeStudy`, which used v2's hours-per-week and active-day cut points, is now only in the parked v2 code (`model/encode.ts`, `model/query.ts`). The OULAD side is thirds of VLE clicks, so matching the two is an assumption.
  3. **Unobserved.** The network infers Study so far backward from the graded modules' mastery. This includes a course whose timer sessions all fall before its counting period (for example all before its last exam): the count has nothing to measure, so the level is unobserved, not low (Brenden's decision on issue #218, Q38, Dec 2).
- **Stress tap.** The student taps low, med or high; a tap dated today is evidence on Stress now. A tap from an earlier day is not used. Without a tap, Stress now is inferred from Load now. The tap is stored locally and never sent anywhere.
- **Load windows.** Load now counts dated Canvas items worth points, across all courses, in [today, today + W − 1] (`loadCount` in `extension/src/model/v3/load.ts`); Base load tomorrow counts [tomorrow, tomorrow + W − 1]. Exams count as deadlines whether they come from a Canvas assignment, a Canvas calendar event or manual entry; an exam and its assignment are counted once. The count merges exactly what the next Canvas load would merge: a calendar event merges into an item with the same title, or into an exam on the same local day as the date Canvas gave it (`applyExamEvents`); an exam added by hand merges into a Canvas item or calendar event with the same title, or into an exam on the same local day as its date in use (`mergeAddedExams`). Two exams added by hand never merge with each other, and two Canvas items never merge. W and the cut points are read from `cpts-v3.json`.
- **Settings.** Grade target t per course (any UBC letter boundary from 50 to 90; default 72), λ preset, daily cap, study window, manual weekly hours.

## Python demo pipeline

The graded path from "built-in inference algorithm" to "calendar API", on simulated students only. Package `eval/bsp_eval/demo/`; commands are documented in `eval/README.md`.

**Stages.**

1. **Persona** (`personas.py`): courses, exam dates, K, evidence, targets, λ, busy intervals or manual hours.
2. **Bounds, then inference** (`network_v3.py`): for every course, pgmpy `VariableElimination` for all six actions; the stress curve S(h).
3. **Decision** (`decision.py`): `eu_table`, `solve_dp`, and `solve_greedy` for comparison.
4. **Calendar** (`demo/calendar.py`, `demo/ics.py`): `free_blocks`, `budget_hours`, `plan_to_events`, `sync_requests`, `to_ics`.

**CLI.** `python -m bsp_eval.demo --persona struggling|typical|advanced` runs with no credentials and no network; dry-run is the default.

| Flag or variable | Meaning |
| --- | --- |
| `--persona` | Which simulated student |
| `--hours N` | Manual hours budget, used when there is no free/busy data |
| `--busy <json>` | Busy intervals to compute H from, in place of a live free/busy query |
| `--out <dir>` | Where the `.ics` is written |
| `--live` | Send the requests to Google. Refuses to run unless both variables below are set |
| `BSP_GOOGLE_CLIENT_SECRETS` | Path to the OAuth client JSON |
| `BSP_GOOGLE_CALENDAR_ID` | The dedicated test calendar. `primary` is refused |
| `BSP_GOOGLE_ACCOUNT_EMAIL` | Optional. The account's email address; a calendar id equal to it (the primary calendar's other name) is refused |

**What it prints.** The EU table for every course and every action (hours, P(final ≥ t), E[stress next], EU, the chosen action marked); the DP plan as hours per course; the greedy plan and the EU difference; then each Google Calendar API request as method, URL and JSON body: one `freeBusy` query, then the inserts, patches and deletes.

**Dry-run vs live.** Dry-run sends nothing and writes an `.ics` of the plan. `--live` sends the same requests with scopes `calendar.freebusy` and `calendar.events`. The OAuth token is cached at `~/.config/bsp/token.json`. The ids of created events are kept in a state file that is git-ignored or outside the repo, and only those ids are patched or deleted. The Google client libraries are an optional extra (`pip install -e "eval[calendar]"`), imported lazily, so dry-run and CI need none. Credentials are never committed. Brenden's OAuth client and test calendar are in place (issue #212, Dec 2); the recorded run is pending.

## Evaluation and demonstration

Expected actions are written as tests. They assert relations (more than, differs from), not exact hours, unless this document fixes a number. If a relation fails with the real tables, that is a finding to report, not a reason to adjust a persona until it passes.

| What | How | Output |
| --- | --- | --- |
| **Personas** | Struggling (mastery mostly low, little study so far, coursework near the target or below, heavy load), typical (med), advanced (high, coursework above the target). Tests: the three plans are not all the same under Balanced; the struggling student gets at least as many hours as the advanced one under Grades first; Grades first never gives fewer total hours than Well-being first; a student far below the target is told to rest at Well-being first | `eval/results/personas_v3.md` |
| **Difficulty scenarios** | The same student with easy modules and with hard modules. The chosen actions are recorded under the committed `course_relative` tables and under the previous `within_assessment` tables. The test asserts they differ under the committed tables, per persona, with an expected failure (and the measured plans) for each persona where they do not; the results say so in the first line | Same file |
| **Days-left and multi-course scenarios** | The same student at `gt7`, `d3_7` and `le2`: at least two of the three actions differ. A three-course day gives different hours to at least two courses | Same file |
| **Multi-day simulation** | `simulate(persona, days=7, seed)`: the 7 days before an exam, re-planned each night, revealing simulated grades, timer sessions, deadlines and stress taps along the way. Each night uses only evidence dated before it. Calendar requests come from `sync_requests`, so re-planned days patch or delete earlier blocks. At least one persona has three courses | `python -m bsp_eval.simulate --persona all --out eval/results/sim_v3`: day-by-day tables, one `.ics` per persona, `summary.md` with the three weeks side by side |
| **Held-out calibration** | OULAD test students (split by student). #6 and #10: multi-class Brier score and log-loss against the marginal. End to end, in class-standing terms: P(exam standing in the top five deciles) and P(top three deciles) on the real exams' test rows, not P(final ≥ t) at two targets, because OULAD cannot score a percent target (it has no UBC percent, and the datasets connect only through class standing; Brenden, issue #218, Q39, Dec 2). Brier score, log-loss and a 10-bin calibration plot, against a baseline that uses coursework only. These come from the same CSV as the Exam standing evaluation, so they are not an independent check. Preparation is set from the OULAD proxy, so the hand-built #7 plays no part | `eval/results/heldout_v3/` |
| **Sensitivity sweeps** | Every row of the assumed-numbers table, one at a time, over the personas: which chosen actions change | `eval/results/sensitivity_v3.md` |
| **Greedy vs DP** | `compare` over every simulated day plus random instances: optimality rate, average and worst loss, the worst case's EU table | `eval/results/greedy_vs_dp.md` |
| **Calendar demo** | The pipeline with `--live` writing every action in A to the test calendar: blocks of 1 to 5 h, the 5 h block busy and mandatory, a multi-course day, a rest day, a re-plan that updates instead of duplicating. The extension doing the same for a real course | Screenshots (Google Calendar, and Apple Calendar through the Google account) for the report and video |

What the simulation is expected to show: the struggling student front-loads study, the advanced student rests more, and hard modules pull hours earlier. The last of these is not testable in the simulation, where each persona's module difficulty is fixed; the difficulty scenarios test it.

## Report map

Drafts live under `docs/report/`. Numbers are quoted from committed results files, never invented.

| Report section the spec names | Design section | Artefact that feeds it |
| --- | --- | --- |
| The inference task and the query variables | Inference | `docs/report/inference.md`; `eval/bsp_eval/network_v3.py`; `shared/fixtures/inference-v3.json` |
| The network (variables, structure, size) | Grade network, Stress network, Architecture | `docs/report/network.md`; the diagram above |
| The actions (3+ specific actions) | Decision layer, Calendar | `docs/report/actions-and-utility.md`; the EU tables printed by the demo |
| The utility function | Decision layer | `docs/report/actions-and-utility.md`; `eval/bsp_eval/decision.py` |
| Variables of interest for learning, with data sources, CSVs and smoothing | Learning the tables, Data sources | `docs/report/learning.md`; `priors/tables/v3/*.csv`; `docs/v3-data-counts.md`; `docs/data-licences.md` |
| CPT appendix (every table, with an explanation of its parameters) | Learning the tables | `docs/report/cpt-appendix.md`, generated by `python -m bsp_priors.cpt_appendix` from `cpts-v3.json` |
| Built-in inference, EU of each action, best action, calendar API | Python demo pipeline, Calendar | Demo output, `.ics` files, calendar screenshots |
| Simulated students; different difficulties, different actions | Evaluation and demonstration | `eval/results/personas_v3.md`, `eval/results/sim_v3/` |
| Limitations | Assumptions and limitations | `docs/report/limitations.md` |

## Assumptions and limitations

The assumed numbers are listed in one table under Decision layer, each with its sensitivity check.

- **Difficulty changes the action, and part of the effect is mechanical.** Mastery and Exam standing are ranked against the whole presentation (the `course_relative` tables, Brenden's decision on issue #218, Dec 2), so a hard module lowers predicted mastery and Exam difficulty reaches Exam standing. With every module easy against every module hard, at Balanced, the struggling and typical personas' plans change and the advanced persona's does not (`eval/results/personas_v3.md`); ranked within one assessment, the previous default, none does. On the exam-proxy rows the difficulty parents come from the assessment's own class mean while the outcome is a rank in the same presentation, so part of the difficulty effect is by construction.
- **Difficulty labels use the whole presentation's class means.** #5 Module difficulty compares an assessment's class mean with the mean of all the presentation's class means of the same type, later assessments included, and the proxy rows of #10 take their Exam difficulty from that same label, so a #10 parent comes from the class's scores on the outcome assessment itself. This is a class-level departure from the no-leakage rule (invariant 5b): it uses later class averages, not a student's own later scores. Part of the difficulty effect is mechanical (see the first limitation). Whether to build the labels from earlier class averages only is open (issue #218, Q42; issue #279).
- **Exam behaviour is approximated by assessment behaviour.** #10 is counted on every non-exam assessment treated as an exam, because only six OULAD presentations have exam scores, all of one difficulty. On the real exams' held-out rows this table is less accurate than a coursework-only predictor learned on the real exams.
- **Transfer.** OULAD (UK distance learning) stands in for UBC students; only within-class ranks and relative difficulty transfer. StudentLife is 48 students at one US school in 2013.
- **Each OULAD assessment is a proxy for a "module".**
- **Exam standing is checked against 6 presentations of 2 modules,** the only ones with exam scores.
- **The end-to-end held-out check is in standing terms.** It scores P(exam standing in the top five deciles) and P(top three deciles) on the real exams, not P(final ≥ t) at two targets, because OULAD cannot score a percent target: it has no UBC percent, and the datasets connect only through class standing. These come from the same CSV as the Exam standing evaluation, so they are not an independent check.
- **Preparation in OULAD is proxied** by VLE clicks in the 14 days before the exam. Study so far in OULAD is thirds of clicks; in the extension it is study days per week from the timer.
- **The Preparation rule is hand-built and capped.** Stronger students saturate sooner: with Study so far high, hours beyond the first (the second at 2 days or fewer) add nothing to Preparation, so the planner never gives that course more. With Study so far low, Preparation never saturates.
- **Exam % linking uses final-grade distributions,** not exam scores, pooled over five years; small courses use the pooled table, and the smoothing is a visible share of every row.
- **Mastery is measured directly by module scores** (no measurement noise).
- **Coursework %** is spread uniformly within its bin, and ungraded coursework is assumed to follow the current average.
- **Deadlines are unweighted;** exam anticipation beyond W days is not modelled. W = 3 is a default, not a validated choice.
- **The study effect on load (θ and the cram factors) is assumed,** not learned.
- **The stress query caps total hours at 5** and uses the nearest dated exam's Days left, of any course, for the whole day.
- **Observational data.** The tables are learned from students who chose how much to study; using them as the effect of an action is an assumption. UI copy says "students like you", never a promise about the student's own result.
- **Re-planning is myopic** (one day ahead).
- **Stress does not affect grades** in the model.
- **Canvas dependence.** Hidden class statistics remove the Dᵢ evidence; missing exam dates need manual entry.
- **Free/busy sees only Google calendars.**

## Out of scope and future work

- **Personal offset (parked).** v2's offset model, its residual rule (CLAUDE.md "Parked v2 rules") and its back-test are not part of v3. The code (`priors/bsp_priors/offset.py`) and its tests stay in the repo, off the active path.
- **Parked v2 nodes:** Action, Study before the exam, Timeliness, Graded so far, Item weight, Perf thirds, Final standing, Grade | Final standing, the deciles bridge. The v2 files are kept, not deleted.
- **Where the parked v2 code lives** (issue #216). Each file starts with a `Parked (v2)` header comment and keeps its tests; none is reachable from the popup or the background worker (`extension/src/parked.test.ts`, `eval/tests/test_parked_v2.py`). Extension, `extension/src/`: `model/infer.ts`, `model/query.ts`, `model/encode.ts`, `model/stress.ts`, `model/bounds.ts`, `model/constants.ts` (with the three-value `ACTION_HOURS`), `planner/plan.ts`, `planner/utility.ts`, `priors/cpts.ts`. Data: `priors/tables/cpts.json`, `shared/fixtures/inference.json`. Python: `priors/bsp_priors/offset.py`, `publish.py`, `hand_built.py`, `eval/bsp_eval/network.py`, `eval/make_fixtures.py`. Helpers v3 reuses (`localDay`, `deadlineCount`, `loadState`, `courseStanding`, `bound`) moved to `model/shared.ts`. **Brenden decided to delete the parked code after the video** (issue #218, Q9, Dec 2; issue #267); until then nothing is deleted.
- **Open questions for the instructor.** v3 builds the simpler version of each; each is a contained change.
  1. Mastery as an unobserved node with the module score as a separate measurement node (Bayesian Knowledge Tracing style). Built: mastery observed directly.
  2. The stress tap as a noisy self-report node. Built: the tap is direct evidence.
- **Decided by Brenden (issue #218, instructor question 3, Dec 2):** six hour-level actions per course are acceptable as "three or more specific actions". Built.
- **Apple Calendar and CalDAV.** No iCloud integration; Apple Calendar users go through their Google account.
- **Canvas exam statistics for linking.** Turning this term's five-number summary into a smoothed Exam % table needs a different construction and a ruling on rule 4.
- **Instructor-specific linking,** a subject-level fallback for small courses, and a validated W.
- **Lookahead** beyond one day; a stress effect on grades if a dataset linking the two appears.
- **From v1 and v2:** on-device quizzes, the continuous ability model, attendance. See `design.md` and `design-v2.md`.

## Sources

- [OULAD, UCI Machine Learning Repository](https://archive.ics.uci.edu/ml/datasets/Open+University+Learning+Analytics+Dataset); Kuzilek, Hlosta & Zdrahal (2017), "Open University Learning Analytics dataset", *Scientific Data* 4:170171
- [UBC PAIR grade data (UBCO 2021–2025)](https://github.com/DonneyF/ubc-pair-grade-data)
- [StudentLife dataset](https://studentlife.cs.dartmouth.edu/dataset.html); [Wang et al. 2014, StudentLife (UbiComp)](https://www.cs.columbia.edu/~xia/publication/ubicomp14-studentlife/ubicomp14-studentlife.pdf)
- Kolen & Brennan, *Test Equating, Scaling, and Linking* (Springer): equipercentile linking
- Fox (1966), "Discrete optimization via marginal analysis", *Management Science* 13(3): greedy marginal allocation
- Bellman (1957), *Dynamic Programming* (Princeton University Press): the allocation recurrence
- Koller & Friedman (2009), *Probabilistic Graphical Models* (MIT Press): d-separation, variable elimination, parameter estimation
- Manning, Raghavan & Schütze (2008), *Introduction to Information Retrieval*, ch. 13: add-one smoothing
- [pgmpy](https://pgmpy.org/); Ankan & Panda (2015), "pgmpy: Probabilistic graphical models using Python", *Proceedings of the 14th Python in Science Conference*
- Corbett & Anderson (1995), "Knowledge tracing", *User Modeling and User-Adapted Interaction* 4: the measurement-node alternative for mastery
- [Google Calendar API reference](https://developers.google.com/calendar/api/v3/reference): `freeBusy.query`, `events.insert`, `events.patch`, `events.delete`
- [Canvas LMS REST API: Assignments](https://canvas.instructure.com/doc/api/assignments.html): `score_statistics`
