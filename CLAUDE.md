# CLAUDE.md — Bayesian Study Planner

Instructions for Claude Code working in this repo (locally or through GitHub Actions).

## What this is
A local-first Chrome extension for UBC Canvas. Each night for tomorrow, and on demand for
today, it picks study hours for every course with an upcoming exam from A = {0, 1, 2, 3, 4, 5}
hours per course per day by comparing expected utility: the chance of reaching a grade target,
minus a stress cost. Two discrete Bayesian networks (grade, stress) compute the two numbers. A
decision layer outside them computes the expected utility of all six actions per course and
picks the plan with an exact dynamic program over total hours. Tables are learned by counting
from OULAD and StudentLife, plus a smoothed linking table from UBC Grades (PAIR), and the
student's own Canvas data is the evidence. The same model runs as a Python demo pipeline in
`eval/` on simulated students. Full design, including why each choice was made (see
Assumptions and limitations, and Out of scope and future work): `docs/design-v3.md`
(`docs/overview-v3.md` is the approved summary; `docs/design-v2.md` is history).
Read the relevant section before changing behaviour.

## Layout
- `extension/` — TypeScript, Chrome MV3, Vite, React popup
  - `src/canvas/` Canvas client (GET only) · `src/timer/` · `src/model/v3/` exact inference ·
    `src/planner/` EU table, exact DP, greedy comparison · `src/calendar/` Google Calendar
    free/busy, events and `.ics` (the only code allowed to call Google) · `src/storage/` · `src/ui/`
- `priors/` — Python 3.12, package `bsp_priors`: builds one CSV per learned table under
  `priors/tables/v3/` from OULAD, StudentLife and UBC PAIR, learns Laplace-smoothed CPTs,
  generates the hand-built and deterministic tables, publishes `priors/tables/cpts-v3.json`
- `eval/` — Python 3.12, package `bsp_eval`: pgmpy networks (`network_v3.py`), decision layer
  (`decision.py`), personas, simulation, held-out evaluation, and the demo pipeline (`demo/`).
  The demo pipeline's live mode calls the Google Calendar API for a dedicated test calendar
  with simulated personas only; no student data is involved, and rule 1 continues to govern
  the extension and all student data.
- `shared/fixtures/` — golden vectors for parity between pgmpy and TypeScript
  (`inference-v3.json`, `decision-v3.json`)
- v2 files (`cpts.json`, `inference.json`, `network.py`, the v2 model and planner code) stay
  until the TypeScript port lands; never edit them in place for v3

## Commands
Before every push, run exactly what CI runs, from the repo root:
- If `scripts/ci-local.sh` exists: `scripts/ci-local.sh` (add `--fix` to auto-fix lint).
- Otherwise:
  - Extension: `cd extension && npm ci && npm run lint && npm test && npm run build`
  - Python (repo root): `pip install ruff pytest -e priors -e eval && ruff check . && pytest -q`
- Rebuild the CSVs and `cpts.json` (entry point added by the `cpts.json` issue):
  `python -m bsp_priors.publish --out site/cpts.json`
- Rebuild the v3 tables (entry point added by the v3 learning issues):
  `python -m bsp_priors.publish_v3 --out priors/tables/cpts-v3.json`
- Run the Python demo pipeline (dry-run by default; prints the EU table, the plan and the
  calendar requests): `python -m bsp_eval.demo --persona typical`
A PR whose CI fails is not done. Never claim a check passed unless you ran it.

## Hard rules (privacy and scope)
1. **No student data leaves the browser,** with one exception: the student's own Google
   Calendar, and only after they click Connect. Allowed network calls: GET
   `canvas.ubc.ca/api/v1/...`; GET the published `cpts.json`; and, from `extension/src/calendar/`
   only, Google Calendar free/busy queries (scope `calendar.freebusy`) and create, update or
   delete of the study blocks the planner itself wrote (scope `calendar.events`). Never read
   event titles or details. Event titles contain a course code and hours only, never grades,
   probabilities or stress. No other host.
2. **Canvas is read-only.** Never issue POST/PUT/PATCH/DELETE to Canvas. Study blocks go to
   Google Calendar or to an `.ics` file, never to Canvas.
3. *(Moved to "Parked v1 rules" below. Quizzes are not part of v2 or v3.)*
4. **Inference must match.** `extension/src/model/v3/` (exact inference) must reproduce pgmpy
   `VariableElimination` from `eval/` on every vector in `shared/fixtures/inference-v3.json`,
   and the planner must reproduce the Python decision layer on every case in
   `shared/fixtures/decision-v3.json`. Only `priors/` turns counts into probabilities; the
   extension never re-estimates a population CPT. The deterministic and hand-built tables are
   generated from the shared constants on both sides. Any change to a CPT, the network
   structure, a constant or the decision rule updates `shared/fixtures/` and passes both test
   suites.
5. **Model invariants** (`docs/design-v3.md`: Grade network, Stress network, Learning the
   tables, Inference, Decision layer, Inputs and evidence):
   - **a. Laplace smoothing.** Every learned CPT (#5, #6, #10, #16, #18) and the linking table
     (#11) is (N(x,u) + α) / (N(u) + α·|X|) with α = 1; no shipped learned or linking table has
     a zero entry. The deterministic tables (#8, #9, #12) are exempt, and hand-built tables
     (#4, #7, #17) may contain zeros.
   - **b. No leakage.** Study so far, Preparation, Overall mastery and Exam difficulty for an
     assessment or exam use only data dated before it; the outcome uses that assessment or
     exam only. Held-out splits are by student, never by row.
   - **c. Ranks within class.** Thirds and deciles are computed per module presentation (OULAD)
     or per course offering (UBC), never pooled. OULAD and UBC data connect only through class
     standing and difficulty relative to the same school; raw scores never cross datasets.
   - **d.** *(Moved to "Parked v2 rules" below. The personal offset is not part of v3.)*
   - **e. Stress never changes P(grade).** It affects only which action is chosen.
   - **f. Probabilities from data, utility from the person.** λ and θ are settings or stated
     assumptions, never fitted. The assumed numbers live in one constants module per language,
     each with its sensitivity check.
   - **g. Bounds first.** Targets that are unreachable or already locked in get P = 0 or 1
     before inference, with the reason shown.
   - **h. Withdrawals are excluded** from OULAD counts.
   - **i. Action set.** A = {0, 1, 2, 3, 4, 5} hours per course per day; all six get an EU;
     never reduce it to three anywhere (model, planner, UI, tests, report).
   - **j. Study so far evidence order.** Override (until the next timer session for that
     course or until cleared), then timer, then unobserved and inferred. The timer measure is
     the spacing count, the sum over days of min(1, minutes/30).
   - **k. Exact DP.** The plan is chosen by the exact dynamic program over courses and total
     hours; greedy is a comparison only, never used for decisions.
   - **l. No action node.** The networks hold only random variables; actions, EU and plan
     search sit outside.
6. **No causal wording** in UI copy ("students like you", never "you will").
7. Never edit `.github/workflows/`. Never push directly to `main`. A PR may be merged to `main`
   once CI is green and a separate reviewer agent has labelled it `review:pass` (decided by
   Brenden, Dec 1, 2026).

## Parked v2 rules
These belong to the v2 design (`docs/design-v2.md`, Personal offset), which is parked as future
work. Do not apply them in v3; they return only if that scope does.
- **5d. Residuals against the baseline.** Offset residuals are measured against the baseline's
  prediction, using only evidence available before the item's due date, never against the
  personalized model, and each graded item counts once.
- **What is parked, and where it lives** (issue #216). Each file below starts with a `Parked (v2)`
  header comment, is still in the tree with its tests, and is not reachable from the popup or the
  background worker (`extension/src/parked.test.ts` walks the import graph; `eval/tests/test_parked_v2.py`
  checks the Python). Deleting it is a pending decision for the project owner (issue #218, Q9).
  - Extension, `extension/src/`: `model/infer.ts` (v2 exact enumeration, with the personal offset),
    `model/query.ts`, `model/encode.ts`, `model/stress.ts`, `model/bounds.ts`, `model/constants.ts`
    (including the three-value `ACTION_HOURS`), `planner/plan.ts` and `planner/utility.ts` (the
    three-action plan search), and `priors/cpts.ts` (the v2 tables loader).
  - Data: `priors/tables/cpts.json` and `shared/fixtures/inference.json` (the v2 tables and golden vectors).
  - Python: `priors/bsp_priors/offset.py`, `priors/bsp_priors/publish.py`, `priors/bsp_priors/hand_built.py`,
    `eval/bsp_eval/network.py` and `eval/make_fixtures.py`.
  - Shared with v3, so not parked: `model/shared.ts` (`localDay`, `deadlineCount`, `loadState`,
    `courseStanding`, `bound`, moved out of the v2 files; the v2 files re-export them), `model/evidence.ts`
    (`mastery`, `conceptDifficulty`, `level`, `meanPercentile`), `planner/availability.ts`, and in `priors/`
    `fit.py` and the `ingest_*.py` modules.

## Parked v1 rules
These belong to the v1 design (decisions 4, 11, 12 and 20-25 of its tradeoffs document), which is
parked as future work. The v1 documents were removed from the tree in #243. Read them in git
history: `git show 6119437:docs/design.md` and `git show 6119437:docs/tradeoffs.md` (6119437 is
the last commit that changed either file). Do not apply these rules in v2 or v3; they return only
if that scope does. (The v1 spacing definition is no longer parked: v3 uses it in invariant 5j.)
- **Quizzes run on device** (Chrome Prompt API, WebLLM fallback) and only after an explicit
  click. Never share generated questions or course text.
- Never apply a logit to an observed score and never clamp scores with an epsilon; graded items
  use the zero-and-one inflated beta likelihood.
- OULAD informs curve shape, spacing and lead time only, never the scale of beta.

## How to work an issue
1. Read the issue, its parent story, the issues it lists under "Depends on", and the linked
   design-doc section.
2. If the body starts with "Depends on #N" and any listed issue is still open, comment, add
   `blocked`, and stop.
3. If acceptance criteria are ambiguous or need a product decision, comment with
   specific questions, add `needs-human`, and stop.
4. Branch `claude/issue-<n>`; write tests for every criterion; keep the change focused
   on that issue.
5. Open a **draft** PR: body starts with `Closes #<n>`, then each criterion and how it
   was verified, then open questions.
6. A separate reviewer agent checks the PR against the issue's criteria and these rules,
   and the `requirements-review` check must pass. Write code it can verify: one test
   per criterion, named after it. Once CI is green and the reviewer has labelled the PR
   `review:pass`, it is marked ready and merged to `main`; work that depends on it then
   branches from `main`.
7. Ponytail is enabled: prefer the smallest change that meets the criteria, with no
   speculative abstractions or dependencies. These rules and the acceptance criteria
   override minimalism (tests are never optional).

## Style
- TypeScript strict mode; no `any` without a comment explaining why.
- Python: type hints, `ruff`, docstrings citing the research basis for model code
  (e.g. "Equipercentile linking — Kolen & Brennan, Test Equating, Scaling, and Linking").
- Small pure functions for model and planner math; UI calls them, never reimplements.
