# Bayesian Study Planner

A local-first Chrome extension for UBC Canvas that decides how many hours to study for each course with an upcoming exam. Each night it plans tomorrow, and on request it plans today. For every course it chooses one of six actions, 0, 1, 2, 3, 4 or 5 hours, by comparing expected utility: the chance of reaching a grade target, minus a stress cost. Two discrete Bayesian networks, one for the grade and one for stress, compute those two numbers. A decision layer outside the networks picks the best plan for the day's free time and writes it to Google Calendar or to an `.ics` file.

The network tables are learned by counting, with Laplace smoothing, from three public datasets: OULAD, StudentLife and UBC Grades. The student's own Canvas data is the evidence. The same model also runs in Python on simulated students. That version is used for the demonstration, the evaluation and the reported results.

**Latest release: [v0.3.1](https://github.com/BrendenJones1/Bayesian-Study-Planner/releases/tag/v0.3.1)**, the final release: v0.3.0's redesigned interface shown below, with the repository cleaned up. Download `bayesian-study-planner-v0.3.1.zip` from the release page; installation steps are under [Install](#install).

| Today (light) | Today (dark) | Courses | Timer |
| --- | --- | --- | --- |
| ![Today view of the popup, light theme](docs/screenshots/popup-today.png) | ![Today view of the popup, dark theme](docs/screenshots/popup-today-dark.png) | ![Courses view](docs/screenshots/popup-courses.png) | ![Timer view](docs/screenshots/popup-timer.png) |

![Insights view in a full tab: final-grade distribution per course, course map, chance against stress, what each planned hour adds, study rhythm](docs/screenshots/insights-page.png)

*Screenshots of v0.3.0 running on sample data: the preview page described in [Install](#install), option 3. The courses, grades and timer sessions are made up. More views are in [`docs/screenshots/`](docs/screenshots/).*

## Contents

1. [Project status](#project-status)
2. [Features: planned and completed](#features-planned-and-completed)
3. [The Bayesian network](#the-bayesian-network) (how it works)
4. [Install](#install) (how to run and reproduce it yourself)
5. [Testing](#testing)
6. [Training: learning the tables](#training-learning-the-tables)
7. [Results](#results)
8. [Discussion](#discussion)
9. [File structure](#file-structure)
10. [Privacy model](#privacy-model), [Calendar](#calendar) and [Architecture](#architecture)
11. [Rebuild the CSVs and `cpts.json`](#rebuild-the-csvs-and-cptsjson)
12. [Releases](#releases)
13. [Data attribution](#data-attribution)
14. [AI usage](#ai-usage)

Further documents: the full design and the reasons behind each choice are in [`docs/design-v3.md`](docs/design-v3.md), with a summary in [`docs/overview-v3.md`](docs/overview-v3.md). The report sections are in [`docs/report/`](docs/report/). The older v2 design, [`docs/design-v2.md`](docs/design-v2.md), is kept as history.

## Project status

**Complete and released (v0.3.1, December 14, 2026; final release).** The v3 model, planner, extension and Python demo all work, and all tests pass (see [Testing](#testing)). This is the version the popup and the nightly job run.

| Area | Status |
| --- | --- |
| Grade and stress Bayesian networks (pgmpy and TypeScript) | Done. The TypeScript inference matches pgmpy on all 166 golden vectors |
| Learned tables (5 learned and 1 linking table, Laplace smoothing) | Done. Every learned table has at least 10 data points per free parameter |
| Decision layer (EU for all six actions, exact DP, greedy for comparison) | Done. The TypeScript planner matches Python on all 74 decision cases |
| Chrome extension: Canvas loader, timer, stress tap, popup, Insights page | Done. v0.3.0 adds the redesigned popup with Today, Timer, Courses and Settings tabs, a full-tab Insights view, and a System / Light / Dark theme |
| Google Calendar (free/busy and writing study blocks) and `.ics` export | Done in code, with tests that mock the Google requests. The OAuth client is configured (#285). A live Python demo run wrote study blocks to a test calendar on Dec 2, and the project owner has confirmed the live calendar path works in the Python demo and the extension (#212) |
| Simulated students, held-out evaluation, sensitivity checks | Done. Results are in [`eval/results/`](eval/results/) and summarised under [Results](#results) |
| Parked v2 model (three actions, personal offset) | Kept in the tree as history and future work, off the active path, and marked `Parked (v2)` |

**Known bugs and open issues.** None of these blocks running the extension or reproducing the results.

- **Calendar sees only Google.** Free/busy reads only Google calendars. A schedule kept only in iCloud is invisible to the hours budget, so use manual hours.
- **P(final ≥ t) is not always monotone in hours.** On the committed tables it falls slightly as hours rise in 11 of 729 grid cases, by at most 0.000371. This comes from the learned exam-standing table, not from a code bug (see [Discussion](#discussion)).
- **Class-level leakage in the difficulty labels (#279).** Module-difficulty labels use the whole presentation's class means, including later assessments. This is open and needs the owner's decision.
- **Load window W = 3 is not validated (#185).** The validation code exists and is tested, but it has not been run on the raw StudentLife files.
- **Hidden Canvas statistics (#201).** When a course hides score statistics, mastery for that module is unobserved and is predicted instead. How often this happens in real courses has not been measured.

The full list of limitations and findings is in [`docs/report/limitations.md`](docs/report/limitations.md).

## Features: planned and completed

The project spec (UBC course project, 2-person option, done solo) asked for the features below. Each row gives the feature, whether it is done, where it lives in the repo, and how it is tested. The spec is quoted in full in [`docs/overview-v3.md`](docs/overview-v3.md).

| # | Planned feature (from the spec and design) | Status | Where in the repo | How it is shown to work |
| --- | --- | --- | --- | --- |
| 1 | Bayesian network with concept difficulty, stress and days left | Done: grade network with 3 to 8 modules, plus a stress network | `eval/bsp_eval/network_v3.py`, `extension/src/model/v3/` | `eval/tests/test_network_v3*.py`, and `extension/src/model/v3/*.test.ts` against `shared/fixtures/inference-v3.json` |
| 2 | Identify the inference task and the query variables | Done: P(Final % ≥ target) and E[Stress next] | `docs/report/inference.md` | Golden vectors from pgmpy `VariableElimination` |
| 3 | Learn 4 or more CPTs from data, as CSVs, with Laplace smoothing | Done: 5 learned tables plus 1 linking table | `priors/bsp_priors/` (code), `priors/tables/v3/*.csv` (data), `priors/tables/cpts-v3.json` (output) | `priors/tests/test_*_v3.py`, `test_fit.py`; counts in `docs/v3-data-counts.md` |
| 4 | Three or more actions | Done: six actions, A = {0, 1, 2, 3, 4, 5} hours | `eval/bsp_eval/decision.py`, `extension/src/planner/` | `eval/tests/test_decision.py`, `extension/src/planner/*.test.ts` |
| 5 | Utility that balances exam success against stress | Done: EU = P(final ≥ t) − λ · E[stress next], with λ presets 0.5 / 1 / 2 | `docs/report/actions-and-utility.md`, constants in `priors/bsp_priors/constants_v3.py` | Sensitivity sweeps (`eval/tests/test_sensitivity_v3.py`) |
| 6 | Compute the EU of every action and take the best | Done: EU table for all six actions per course, then an exact dynamic program over total hours | `decision.py`, `extension/src/planner/dp.ts` | `shared/fixtures/decision-v3.json` (74 cases), greedy-versus-DP report |
| 7 | Use a calendar API | Done: Google Calendar free/busy sets the hours budget, and study blocks are created, updated and deleted. `.ics` export as a fallback | `extension/src/calendar/`, `eval/bsp_eval/demo/` | `extension/src/calendar/*.test.ts`, `eval/tests/test_demo_calendar.py` (mocked); one live Python run |
| 8 | Upcoming exam dates as input | Done: from Canvas assignments and calendar events, with manual entry | `extension/src/canvas/`, `extension/src/ui/AddExam.tsx` | `extension/src/canvas/*.test.ts` |
| 9 | Show that different students and difficulties get different actions | Done: struggling, typical and advanced personas, difficulty scenarios, and a 7-day simulation | `eval/bsp_eval/personas.py`, `scenarios.py`, `simulate.py` | `eval/tests/test_personas_v3.py`, `test_simulate_v3.py`; `eval/results/personas_v3.md` |
| 10 | Study tracking and a stress self-report as evidence | Done: study timer (Study so far) and a one-tap stress level (Stress now) | `extension/src/timer/`, `extension/src/ui/StressToday.tsx` | `studySoFar.test.tsx`, `stressTap.test.tsx` |
| 11 | A user interface | Done, redesigned in v0.3.0: popup tabs, the Insights page and themes | `extension/src/ui/` | `shell.test.tsx`, `insights.test.tsx`, `tonight.test.tsx` and more |
| 12 | Held-out evaluation of the learned tables | Done: train/test split by student on OULAD | `eval/bsp_eval/heldout_v3.py` | `eval/tests/test_heldout_v3.py`; `eval/results/heldout_v3/` |
| — | Personal offset per student (v2 idea) | Parked, by instructor feedback (scope narrowed) | `Parked (v2)` files | Its old tests still run |
| — | On-device quizzes (v1 idea) | Out of scope | — | — |

## The Bayesian network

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

**The decision.** The action is not a node. The networks hold only random variables, and Study hours is an ordinary root. For each course, a decision layer outside the networks sets Study hours to each of 0, 1, 2, 3, 4 and 5 h in turn and asks two questions:

- From the grade network: the chance that the final grade reaches the target, P(final ≥ t).
- From the stress network: the expected stress tomorrow, E[stress next], with stress levels low, med and high weighted 0, 0.5 and 1.

The expected utility of an action is EU = P(final ≥ t) − λ · E[stress next]. λ is the student's priority setting: Grades first is 0.5, Balanced is 1, and Wellbeing first is 2. An exact dynamic program then chooses the hours for every course together, so that total EU is highest within the day's free hours (at most 6). A greedy allocator is also implemented, as a comparison only.

Two rules apply before and around the networks:

- **Bounds first.** A target already out of reach, or already guaranteed by the coursework so far, gets P = 0 or P = 1 with the reason shown, before any inference.
- **Stress never changes the grade.** Stress affects only which action is chosen. P(grade) is the same with or without a stress tap.

Node tables, the learned tables and their data are described in [`docs/design-v3.md`](docs/design-v3.md) and printed in full in [`docs/report/cpt-appendix.md`](docs/report/cpt-appendix.md).

## Install

There are four ways to run the project, depending on what you want to check. To run every check CI runs, use `scripts/ci-local.sh` from the repo root (see [Testing](#testing)). Requirements: Chrome, Node 20 or later (CI uses 22), and Python 3.12.

```bash
git clone https://github.com/BrendenJones1/Bayesian-Study-Planner.git
cd Bayesian-Study-Planner
```

### 1. Install the released extension (v0.3.1)

1. Download `bayesian-study-planner-v0.3.1.zip` from the [v0.3.1 release](https://github.com/BrendenJones1/Bayesian-Study-Planner/releases/tag/v0.3.1).
2. Unzip it into a new folder.
3. Open `chrome://extensions` and turn on **Developer mode** (top right).
4. Click **Load unpacked** and pick the unzipped folder.
5. Sign in to `canvas.ubc.ca` in the same browser, then click the extension's icon.

The zip contains the bundled tables (`cpts-v3.json`), so it works offline on first install. Without a UBC Canvas account, use option 3 instead, which shows the same interface on sample data.

### 2. Build the extension from source

```bash
cd extension
npm ci
npm run build
```

Then load `extension/dist` with **Load unpacked** as in option 1. The `key` field in `extension/public/manifest.json` fixes the extension ID to `cfinhkcojoecemeekoblphkdolbkicmi` wherever it is loaded from. Google Calendar Connect uses an OAuth client registered to that ID, so changing the key breaks Connect.

### 3. Reproduce the screenshots (no Canvas account needed)

The preview page renders the real popup with sample courses, grades and timer sessions, and contacts no Canvas or Google host.

```bash
cd extension
npm ci
npm run dev
```

Then open these addresses in Chrome:

| View | Address |
| --- | --- |
| Today (popup) | <http://localhost:5173/preview.html> |
| Timer, Courses or Settings | <http://localhost:5173/preview.html?tab=timer> (or `?tab=courses`, `?tab=settings`) |
| Full-tab view with Insights | <http://localhost:5173/preview.html?view=page>, then click **Insights** |

To match the screenshots, set the window to 420 px wide for the popup views (the popup's own width) and about 1280 px for the full-tab view. For the dark screenshots, set your operating system to dark mode, or choose **Dark** under Settings → Theme. The sample exam dates are relative to today, so the dates and days-left numbers on your screen will differ from the screenshots. The preview page is for development only and is not part of the build.

### 4. Run the model and planner in Python (simulated students)

```bash
pip install -e priors -e eval
python -m bsp_eval.demo --persona typical
```

This runs the whole pipeline on a simulated student: pgmpy inference, the expected-utility table for all six actions, the DP plan, the greedy plan for comparison, and the Google Calendar requests. It runs dry by default: it prints each request, writes an `.ics` when `--out` is given, and needs no credentials and no network. Other runs:

```bash
python -m bsp_eval.demo --persona struggling       # or: advanced
python -m bsp_eval.demo --list-scenarios           # every named scenario
python -m bsp_eval.demo --scenario days-left-struggling-le2 --out /tmp/bsp  # MATH 100 = 5 h, the "mandatory" block
python -m bsp_eval.demo --scenario multi-course-mixed --out /tmp/bsp        # 1 h, 2 h and 3 h on one day
python -m bsp_eval.demo --scenario days-left-typical-d3_7 --out /tmp/bsp    # MATH 200 = 4 h
python -m bsp_eval.demo --scenario rest-day --out /tmp/bsp                  # a rest day: deletes only
```

To write to a real Google Calendar, see the `--live` instructions in [`eval/README.md`](eval/README.md). Live mode needs your own OAuth client and a dedicated test calendar; it refuses `primary`.

### Reproduce the results

Each command regenerates a results file under `eval/results/`. The tests compare the committed files with what these commands produce, so a passing test run means the committed numbers are reproducible.

```bash
python -m bsp_eval.heldout_v3 --tables priors/tables/v3 --out eval/results/heldout_v3   # held-out calibration
python -m bsp_eval.greedy_report --out eval/results/greedy_vs_dp.md                     # greedy versus DP
python -m bsp_priors.counts_report                                                      # data points per parameter
```

To rebuild the learned tables themselves, see [Rebuild the CSVs and `cpts.json`](#rebuild-the-csvs-and-cptsjson).

## Testing

### Testing criteria

A feature counts as working when all of these hold. All of them hold on the v0.3.1 commit.

1. **Unit and integration tests pass.** That is every Vitest test in `extension/` and every pytest test in `priors/` and `eval/`. Lint (ESLint and ruff) and the production build also pass.
2. **Inference parity.** The TypeScript inference reproduces pgmpy `VariableElimination` to within 1e-9 on every golden vector: 58 grade-network vectors (K = 3, 4 and 6, every Days left state, all six hours) and 108 stress-network vectors.
3. **Decision parity.** The TypeScript planner reproduces the Python decision layer on all 74 cases in `shared/fixtures/decision-v3.json`: the plans match exactly and the EUs to within 1e-9.
4. **Learning checks.** Every learned and linking table is Laplace-smoothed (α = 1) and has no zero entry. Each learned table has at least 10 data points per free parameter. Train and test students are split by student, never by row.
5. **Behaviour checks.** The personas and scenarios get the plans asserted in `eval/tests/test_personas_v3.py`. No scenario gets more total hours at a higher λ.
6. **Model quality.** The learned tables are scored on held-out students with Brier score and log-loss, against baselines, with standard errors (see [Results](#results)).
7. **Reproducible results.** The tests regenerate the committed results files and fail if they differ.

### Running the tests

From the repo root, `scripts/ci-local.sh` runs exactly what CI runs: the extension's `npm ci`, lint, tests and build, then the Python install, ruff and pytest. Or run the two halves by hand:

```bash
cd extension && npm ci && npm run lint && npm test && npm run build && cd ..
pip install -r requirements-dev.txt -e priors -e eval && ruff check . && pytest -q
```

Result on the v0.3.1 commit (December 14, 2026), from `scripts/ci-local.sh`: all steps passed.

| Suite | Result |
| --- | --- |
| Extension: ESLint, `tsc` and Vite build | Pass |
| Extension: Vitest (56 test files) | 1,842 passed, 0 failed |
| Python: ruff | Pass |
| Python: pytest (`priors/`, `eval/`, `shared/tests/`) | 668 passed, 0 failed, 6 expected failures, 1 skipped |

- **The 6 expected failures** are marked `xfail` on purpose. Each records a behaviour the design hoped for that the model does not show at the λ presets 0.5 / 1 / 2. For example, the advanced student's plan does not change between easy and hard modules, and Wellbeing first does not give any persona fewer hours than Grades first. They are kept as tests so that a future table or preset change that fixes them is noticed. They are explained under [Discussion](#discussion).
- **The 1 skip** is the held-out calibration plot, which needs `matplotlib`. The numbers it plots are still checked.

Test names follow the acceptance criterion they check (for example `test_criterion_8_every_edge_is_a_design_parent_relation_and_none_is_missing`), so each test can be traced back to its issue.

### Test data

| Data | Where | Used for |
| --- | --- | --- |
| Golden vectors for inference | [`shared/fixtures/inference-v3.json`](shared/fixtures/inference-v3.json) | TypeScript inference parity with pgmpy |
| Golden cases for the decision layer | [`shared/fixtures/decision-v3.json`](shared/fixtures/decision-v3.json) | Planner parity between Python and TypeScript |
| Percent-bin edge cases | [`shared/fixtures/pct-bin-edges.json`](shared/fixtures/pct-bin-edges.json) | Evidence encoding on both sides |
| Learning CSVs (OULAD, StudentLife aggregates, UBC Grades) | [`priors/tables/v3/`](priors/tables/v3/) | Learning the tables and the held-out evaluation |
| Published tables | [`priors/tables/cpts-v3.json`](priors/tables/cpts-v3.json) | All inference, in Python and in the extension |
| Simulated personas and scenarios | [`eval/bsp_eval/personas.py`](eval/bsp_eval/personas.py), [`scenarios.py`](eval/bsp_eval/scenarios.py) | Demonstration, simulation and behaviour tests |
| Expected outputs | [`eval/tests/expected/`](eval/tests/expected/), [`eval/results/`](eval/results/) | Regression checks of the reported results |
| Canvas fixtures (made up) | `extension/src/planner/planDay.fixture.ts` and the `*.test.ts` files | Extension tests and the preview page |

No real student's data is in the repository or in any test.

## Training: learning the tables

Learning happens once, offline, in Python (`priors/`). Five tables are learned from data, and the linking table is counted the same way:

| Table | Learned from | Rows counted | Data points per free parameter |
| --- | --- | --- | --- |
| #5 Module difficulty given course difficulty | OULAD | 182 | 30.3 |
| #6 Mastery given study so far and module difficulty | OULAD | 124,729 | 6,929.4 |
| #10 Exam standing given overall mastery, preparation and exam difficulty | OULAD | 107,775 | 443.5 |
| #16 Stress now given load now | StudentLife | 1,611 | 268.5 |
| #18 Stress next given stress now and load tomorrow | StudentLife | 895 | 49.7 |
| #11 Exam % given exam standing (linking, pooled) | UBC Grades (PAIR) | 349,993 | 3,499.9 |

The steps are:

1. **Build one CSV per table.** Each source is discretised into one CSV, so every table can be shown as data.
   - Thirds and deciles are ranks within one class, never pooled across classes.
   - Withdrawn students are excluded.
   - A student's inputs use only data dated before the assessment being predicted.
   - Students are split 80/20 into train and test by student, with a fixed seed.
2. **Count and smooth.** Each table entry is (N(x, u) + 1) / (N(u) + |X|), which is Laplace smoothing with α = 1. N(x, u) is the number of training rows with child state x and parent states u, and |X| is the number of child states. No learned table has a zero entry.
3. **Link datasets by class standing.** OULAD is UK distance learning, so its raw scores are never used for UBC. The linking table maps a class standing (decile) to a UBC percent by equipercentile linking (Kolen & Brennan) over UBCO final-grade distributions.
4. **Publish.** The hand-built tables (#4, #7, #17), the deterministic tables (#8, #9, #12) and the assumed constants (λ presets, stress weights θ) are generated from one constants module and written to `priors/tables/cpts-v3.json` with the learned tables.

There is no gradient training and no fitted utility. λ and θ are settings or stated assumptions, each with a sensitivity check. The full method, table by table, is in [`docs/report/learning.md`](docs/report/learning.md).

## Results

All results use simulated students or held-out public data; no real student's data is used. Sources are the files under [`eval/results/`](eval/results/) and the report in [`docs/report/`](docs/report/).

**The plan adapts to the student.** On the same day under Balanced (λ = 1):

| Persona | Plan | Total |
| --- | --- | --- |
| Struggling (low mastery, coursework near the target, heavy load) | MATH 100 2 h, CHEM 121 2 h, ECON 101 2 h | 6 h |
| Typical | MATH 200 2 h, COSC 111 2 h, MATH 221 1 h | 5 h |
| Advanced (high mastery, above the target) | MATH 101 1 h, ECON 101 1 h | 2 h |

**Days left changes the plan.** With one course alone, the typical student gets 3 h with 10 days left, 4 h with 5 days left and 5 h with 2 days left. The advanced student gets 1 h, 1 h and 2 h.

**Module difficulty changes the plan for two of the three personas.** With every module easy, the typical student's MATH 200 has P(final ≥ t) = 0.876 at 0 h. With every module hard, it is 0.483. Hours move between courses as a result. The advanced student's plan stays the same.

**All six actions appear.** The demo scenarios produce 0 h (a rest day), 1 h, 2 h, 3 h, 4 h and 5 h (the "mandatory" block).

**Seven-day simulation.** Over three random seeds, the struggling student studies 42 h in each, against 16 to 28 h for the advanced student.

**Held-out accuracy (OULAD, test students only).**

| Table | Test rows | Brier difference against baseline (lower is better) | Verdict |
| --- | --- | --- | --- |
| Mastery #6 vs. study-so-far only | 31,029 | −0.0181 (se 0.0008) | Model clearly better |
| Exam standing #10 vs. coursework only, on assessments used as exam stand-ins | 26,808 | −0.0124 (se 0.0005) | Model clearly better |
| Exam standing #10 vs. coursework only, on real final exams | 1,013 | +0.0161 (se 0.0030) | Model clearly worse |

**Planner.** Greedy found the DP's optimum on 141 of 142 simulated planning runs and on 46 of 46 named scenarios. On 2,000 random synthetic instances it found the optimum on only 68.4%.

**Parity.** The extension reproduces pgmpy on all 166 inference vectors and the Python planner on all 74 decision cases.

## Discussion

**What matched expectations.**

- The plan adapts the way the spec asks: weaker students and closer exams get more hours, and a stronger student gets fewer.
- Learning by counting worked well where the data matches the question. Mastery and exam standing beat their baselines on held-out students, and every learned table has far more than 10 data points per free parameter.
- Exact inference on small discrete networks is cheap enough to run in the browser. Writing it twice, once in pgmpy and once in TypeScript, and checking the two against each other caught drift early.

**What was unexpected, and why.**

1. **The λ presets rarely change the plan.** At λ = 0.5, 1 and 2, all three personas get the same plan. The learned stress table explains this. E[stress next] rises with study mainly when tomorrow's load is light: the median rise from 0 h to 5 h is 0.040 when the load is low, 0.0095 when it is medium, and 0 when it is high. The personas all have medium or high load, so the stress cost is tiny next to the grade gains. An earlier preset of λ = 5, tuned on these flat cases, planned 0 h for every course on real Canvas data (#286). That is why the presets were lowered. The utility trades grades against stress as designed; the stress signal in StudentLife is just weak. It comes from 48 students and is conditioned only on deadline counts.
2. **No front-loading in the week before an exam.** The struggling student hits the 6-hour budget every day, so the budget, not the model, sets the daily hours. The planner also looks only one day ahead (a myopic policy), so it never rests today to keep tomorrow free.
3. **More study can lower P(final ≥ t), very slightly.** This happens in 11 of 729 grid cases, by at most 0.04 percentage points, always at a high target in the table's upper tail. The tables are observational: OULAD students who prepared more are not a random sample. The dip is therefore a property of who chose to prepare in those courses, not evidence that study hurts. Each upper-tail cell is also estimated from fewer rows, so sampling noise contributes.
4. **The exam-standing table is worse than coursework alone on real exams.** Only 6 OULAD presentations have exam scores, all of one difficulty. So the table was learned from ordinary assessments standing in for exams, which fills all 27 parent combinations. That helps on the assessments it was trained on, but it costs accuracy on real exams (Brier +0.016). This is a bias-variance trade: the proxy rows give more data but measure a different thing.
5. **Part of the difficulty effect is built in.** A hard module lowers predicted mastery partly because the module's difficulty label and its outcome rank come from the same class's scores. That is a class-level form of leakage. Rebuilding the labels from earlier class means only is open (#279).

**Scope changes.**

- **On-device quizzes (v1 idea) were dropped from scope.** The v1 design generated practice quizzes on the device (Chrome's Prompt API, with a WebLLM fallback) and used the answers to measure mastery. Mastery is now observed from graded Canvas work instead. As a future addition, quizzes would measure mastery for modules that have nothing graded yet, which today are predicted rather than observed, and they would do it without any data leaving the browser.
- **The personal offset (v2 idea) was dropped after instructor feedback to keep the model simpler.** v2 learned a per-student offset from how the student's past grades compared with the population model's predictions, and shifted exam standing by it. The code is kept in the tree as `Parked (v2)`, with its tests. As a future addition it would let the plan adapt to a student who consistently scores above or below students like them with the same evidence, which the population tables alone cannot capture.

**How the results could be improved.**

- **Parameter settings.** Replace α = 1 with a Dirichlet prior fitted per table (Bayesian parameter estimation), or use a larger α for the sparse upper-tail cells of #10 and #18. Validate the load window W on the real StudentLife data instead of using the default of 3 (#185).
- **Model structure.** Add monotonicity constraints so that more Preparation cannot lower standing, for example isotonic regression over the counts or a noisy-max parameterisation. Add a measurement node between module score and mastery, in the style of Bayesian Knowledge Tracing, so one noisy grade moves mastery less.
- **Utility.** Use a smooth reward such as expected grade points instead of the threshold P(final ≥ t). The threshold is flat for students far above or far below the target, which is why they rest. A stress cost learned from the student's own taps would make λ matter at realistic loads.
- **Decision process.** Plan over the whole period until the exam as a finite-horizon MDP, or a POMDP over mastery, rather than one day at a time. That would allow front-loading and rest days chosen for later benefit.
- **Data.** Use real exam scores with more than one difficulty, and a stress dataset with study hours, so that the hand-built tables #7 and #17 can be learned instead of assumed. A dynamic Bayesian network over days would also let the model use the timer and stress taps as a time series.

## File structure

Each folder is mapped to the features it implements. Numbers in brackets refer to the rows of the [features table](#features-planned-and-completed).

```text
Bayesian-Study-Planner/
├── extension/                  Chrome MV3 extension (TypeScript, Vite, React) [1, 4–8, 10, 11]
│   ├── public/manifest.json    permissions, hosts, OAuth client, fixed extension key
│   ├── popup.html, page.html   popup entry and full-tab (Insights) entry
│   ├── preview.html            sample-data preview for development (not shipped)
│   └── src/
│       ├── canvas/             Canvas API client, GET only: courses, grades, exam dates [8]
│       ├── model/v3/           exact inference for the grade and stress networks, evidence
│       │                       encoding, and the loader for the bundled cpts-v3.json [1, 2]
│       ├── planner/            EU table, exact DP, greedy comparison, hours budget [4–6]
│       ├── calendar/           Google free/busy, study-block sync, .ics export [7]
│       ├── timer/              study timer, giving Study so far evidence [10]
│       ├── storage/            IndexedDB stores (all data stays in the browser)
│       ├── ui/                 React popup: Today, Timer, Courses, Settings, Insights [11]
│       └── background.ts       nightly alarm that plans tomorrow
├── priors/                     package bsp_priors (Python): learning the tables [3]
│   ├── bsp_priors/             CSV builders (oulad_v3, studentlife_v3, linking_v3), Laplace
│   │                           counting (fit), constants, hand-built tables, publish_v3
│   └── tables/                 learning CSVs (v3/) and published cpts-v3.json
├── eval/                       package bsp_eval (Python): model, decisions, evaluation [1, 2, 4–7, 9, 12]
│   ├── bsp_eval/               pgmpy networks (network_v3), decision layer, personas,
│   │                           scenarios, simulation, held-out and sensitivity checks
│   ├── bsp_eval/demo/          demo pipeline: persona → pgmpy → EU → DP → Google Calendar
│   ├── results/                committed results quoted under Results
│   └── tests/                  pytest suite
├── shared/fixtures/            golden vectors that keep TypeScript and pgmpy in step [2, 6]
├── docs/
│   ├── design-v3.md            full design, assumptions and limitations
│   ├── overview-v3.md          approved summary, and how v3 meets the spec
│   ├── report/                 report: network, inference, learning, actions and utility,
│   │                           demonstration, limitations, CPT appendix
│   ├── screenshots/            v0.3.0 screenshots used in this README
│   └── release.md              how a release is cut
├── github-setup/               issue plans (issues-v2.yaml, issues-v3.yaml) and create_issues.py
├── mockups/                    the Daylight mockups chosen for the v0.3.0 redesign, and Insights as built
├── video/                      presentation video: script and Manim animation source (renders not committed)
├── scripts/ci-local.sh         runs exactly what CI runs
└── .github/workflows/          CI, tagged release build, review automation
```

The parked v2 files (`cpts.json`, `inference.json`, `network.py`, and the v2 model and planner) are still in the tree, each marked `Parked (v2)` at the top. Nothing on the active path imports them; `extension/src/parked.test.ts` checks this.

## Privacy model

No student data leaves the browser, with one exception: the student's own Google Calendar, and only after they click Connect.

- Canvas is read-only: the extension only sends GET requests to `canvas.ubc.ca/api/v1/...`.
- The population tables (`cpts-v3.json`, which hold no student data) are bundled with the extension. The popup and the nightly job fetch no tables file.
- The Google Calendar exception covers two things: free/busy queries (scope `calendar.freebusy`), and creating, updating and deleting the study blocks the planner itself wrote (scope `calendar.events`). Event titles and details are never read. Study-block titles carry only a course code and hours, never grades, probabilities or stress.
- No other host is contacted.

## Calendar

**Google Calendar.** Nothing is sent to Google until you click **Connect** and sign in.

- Free/busy gives the busy times inside your study window, which set the hours budget.
- The planner writes one or more blocks per course, titled with the course code and hours only, for example `MATH 100: 3 h study`.
  - A 1-hour action is titled `review`.
  - A 5-hour action is titled `(mandatory)` and marked busy.
  - A course planned at 0 h has that day's earlier blocks deleted.
  - On a rest day, every block the planner wrote for that day is deleted.
- Without Google, the planner uses the weekly hours you set by hand.

**Apple Calendar.** To see the blocks there, add your Google account to Apple Calendar: System Settings → Internet Accounts on macOS, or Settings → Calendar → Accounts on iOS.

**`.ics` fallback.** Without Google, you can download the plan as an `.ics` file and import it into any calendar. It is a one-time import, so later re-plans do not update it.

## Architecture

Learning happens once, offline, in Python. Inference happens in the browser, on the student's own data, and in Python for the demo on simulated students.

1. **Build CSVs** (Python, pandas): discretize OULAD, StudentLife and UBC Grades into one CSV per learned table.
2. **Learn CPTs**: Laplace-smoothed counts, plus the hand-built tables and the constants, written to `cpts-v3.json` (v2: `cpts.json`).
3. **Graded notebook** (pgmpy): builds the grade and stress networks from the tables and runs `VariableElimination` for every query. The same code drives the personas, the evaluation and the Python demo pipeline.
4. **Publish**: the tables file holds population tables only, no student data. It is committed and bundled with the extension (`cpts-v3.json`; the parked v2 `cpts.json` is committed too). No workflow publishes either file to GitHub Pages.
5. **Extension** (TypeScript): reads Canvas (GET only), the timer and the tables, and runs the same queries with an exact port, checked against pgmpy by golden vectors in `shared/fixtures/`.
6. **Nightly, on the device**: `chrome.alarms` plans tomorrow each night, and a button plans today. Each run reads the free hours (Google Calendar free/busy, or the manual setting), re-runs both networks for all six actions per course, solves the plan exactly, and updates the planner's own study blocks on the calendar.

## Rebuild the CSVs and `cpts.json`

The v3 tables are rebuilt from the committed CSVs under `priors/tables/v3/` with:

```bash
pip install -e priors -e eval
python -m bsp_priors.publish_v3 --out priors/tables/cpts-v3.json
```

Rebuilding the CSVs needs the raw datasets, which are not committed because of their licences. Download sources, licences and build commands are in [`priors/tables/v3/README.md`](priors/tables/v3/README.md). For example:

```bash
python -m bsp_priors.oulad_v3 --raw <OULAD csv dir> --out priors/tables/v3
python -m bsp_priors.studentlife_v3 --out priors/tables/v3
python -m bsp_priors.linking_v3 --bins priors/tables/ubc_grade_bins.csv --out priors/tables/v3/ubc_linking_counts.csv
```

**Parked v2 path.** These commands build the v2 tables, kept so the parked v2 code and its tests still run (see [`priors/tables/README.md`](priors/tables/README.md)):

```bash
python -m bsp_priors.ingest_ubcgrades priors/data/pair priors/tables/ubc_grade_bins.csv
python -m bsp_priors.ingest_oulad --raw <OULAD dir> --out priors/tables/oulad
python -m bsp_priors.ingest_studentlife --raw <StudentLife dataset dir> --out priors/data/studentlife
python -m bsp_priors.publish --out site/cpts.json
```

## Releases

| Version | Date | What changed |
| --- | --- | --- |
| [v0.3.1](https://github.com/BrendenJones1/Bayesian-Study-Planner/releases/tag/v0.3.1) | Dec 14, 2026 | Final release. Repository clean-up: the design mockups behind the redesign and the presentation video's script and animation source are committed, the empty v1 `quiz/` folder is removed, and the docs are corrected (file tree, issue plans, the parked v2 rebuild command). The live Google Calendar path is confirmed working (#212). No model or interface changes |
| [v0.3.0](https://github.com/BrendenJones1/Bayesian-Study-Planner/releases/tag/v0.3.0) | Dec 13, 2026 | Redesigned interface: Today, Timer, Courses and Settings tabs, a day strip of hour blocks, a full-tab Insights view, and a System / Light / Dark theme. λ presets lowered to 0.5 / 1 / 2 (#286). Fixed extension ID and configured OAuth client for Google Calendar Connect (#285) |
| [v0.2.0](https://github.com/BrendenJones1/Bayesian-Study-Planner/releases/tag/v0.2.0) | Dec 2, 2026 | First release of the v3 model: two networks, six actions, exact DP, `.ics` export |
| [v0.1.2](https://github.com/BrendenJones1/Bayesian-Study-Planner/releases/tag/v0.1.2) and earlier | Nov 2026 | v2-era MVP releases |

To cut a release, merge the version bump to `main` and push a tag such as `v0.3.1`. The `release.yml` workflow then runs the tests, builds `extension/dist`, and attaches the zip to a GitHub release. The steps are in [`docs/release.md`](docs/release.md).

## Data attribution

- OULAD (CC BY 4.0, <https://creativecommons.org/licenses/by/4.0/>; modified: aggregated and discretised): Kuzilek J., Hlosta M., Zdrahal Z. Open University Learning Analytics dataset. Sci. Data 4:170171, doi: 10.1038/sdata.2017.171 (2017). Also: Kuzilek, J., Hlosta, M., & Zdrahal, Z. (2015). Open University Learning Analytics dataset [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5KK69.
- Grade distribution data: UBC PAIR.
- StudentLife: Wang et al. 2014, StudentLife (UbiComp 2014).
- Typeface: Atkinson Hyperlegible Next, Braille Institute of America, SIL Open Font License 1.1. The font files are bundled into the extension from `@fontsource-variable/atkinson-hyperlegible-next`; nothing is fetched at run time.

See [`docs/data-licences.md`](docs/data-licences.md) for the licence status of each source.

## AI usage

Claude (Anthropic), through Claude Code, was used throughout this project: system design, the Bayesian network and decision-layer design, coding and implementation of the extension and the Python packages, tests, the evaluation, documentation and this README, and project management (the GitHub issue plans and pull-request reviews). The project owner set the requirements, made the design decisions recorded in the issues, reviewed the work, and ran the checks that need a real browser and Google account.
