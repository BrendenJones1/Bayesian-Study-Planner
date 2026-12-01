# v3 gap analysis

Read-only audit of `origin/main` at `22d0956` (Merge PR #173) against the approved v3 design in [docs/overview-v3.md](overview-v3.md), December 1, 2026. Open PRs were read from `origin/*` branches; open issues from `gh issue list`. Everything below was verified by reading code or running it unless it is marked **unverified**.

## Summary

- **About a fifth of v3 exists as reusable code; almost none of the v3 network does.** The reusable parts are the counting and Laplace machinery ([priors/bsp_priors/fit.py](../priors/bsp_priors/fit.py) `smooth`/`cpt`), the OULAD leakage loop, the 80/20 student split and the VLE-before-item "study" thirds, the StudentLife stress pairs (#16 and #18 are already learned, at W = 3), the UBC 11-bin data, the whole Canvas loader, mastery and difficulty evidence from Canvas class statistics, the bounds, the timer, manual exam entry, and the pgmpy-vs-TypeScript fixture harness.
- **Missing entirely:** the v3 grade network (K plate, Preparation, Overall mastery, Exam %, Final %, Coursework %), learned tables #5 and #6, the linking table #11, hand-built #7 and #17, the six-option action set anywhere, the DP solver and the greedy comparison, Google Calendar event writes (Python and extension), the `.ics` export, the Python demo pipeline, the stress tap, the Study so far override, the 3-persona and difficulty scenarios, the multi-day simulation, and held-out calibration for #6 and #10.
- **Three-action assumption:** `ACTION_HOURS` in [priors/bsp_priors/hand_built.py](../priors/bsp_priors/hand_built.py) and [extension/src/model/constants.ts](../extension/src/model/constants.ts), `ACTIONS` in [extension/src/model/query.ts](../extension/src/model/query.ts) (used by planner, UI and tests), the `Action` root node in [eval/bsp_eval/network.py](../eval/bsp_eval/network.py) and `infer.ts`, and the fixtures.
- **Biggest data risks:** (1) only 6 OULAD presentations (modules CCC and DDD) have exam scores, and all 6 exams come out "Exam difficulty = med", so 18 of #10's 27 parent rows would have no data. (2) Within-class ranks make Mastery and Exam standing almost independent of difficulty by construction, so "different concept difficulties give different actions" may not hold. (3) The linking table #11 needs about 1,000 students per course for >10 data points per parameter, and only 80 of 1,418 UBCO courses have that many. (4) The raw StudentLife data needed to choose the window W is not on disk.
- **Shortest path to a demo covering every spec row:** build it all in Python first: v3 CSV builders and `cpts.json`, a pgmpy v3 network in `eval/`, EU table → DP (plus greedy) → Google Calendar API with a dry-run `.ics`, then personas, difficulty scenarios and the 7-day simulation. That covers every row of the spec table without touching the extension. Port to TypeScript (parity fixtures, six options, DP, event writes) after Dec 5.

## State of main

**Local CI (`scripts/ci-local.sh`, fresh `python3.12 -m venv .venv` in this worktree, Python 3.12, Node from the system): all steps passed, exit 0.**

| Step | Result |
| --- | --- |
| extension: `npm ci` | pass (248 packages; npm audit reports 14 vulnerabilities: 10 moderate, 1 high, 3 critical; informational, CI does not gate on it) |
| extension: lint (`eslint src`) | pass, no findings |
| extension: test (`vitest run`) | pass: **26 files, 246 tests** |
| extension: build (`tsc --noEmit && vite build`) | pass; one warning: `popup-*.js` is 1,488 kB (bundled `cpts.json`) |
| python: `pip install -r requirements-dev.txt`, `-e priors`, `-e eval` | pass (pgmpy 1.1.2) |
| python: `ruff check .` | pass |
| python: `pytest -q` | pass: **117 passed**, 1 pgmpy FutureWarning, 85 s. By folder: priors 60, eval 15, github-setup 32, shared 10 |
| guardrail: Canvas GET-only, host allowlist | pass |

**Already broken or stale on main:**

- **Priors nightly workflow fails every day** (last 3 scheduled runs: failure). [.github/workflows/priors-nightly.yml](../.github/workflows/priors-nightly.yml) runs `python -m priors.publish --out site/priors.json`, but the package is `bsp_priors` and the file is `cpts.json` (issue #98, human edit under rule 7). So `cpts.json` is probably not published to Pages, and the extension runs on the bundled copy (inferred from [extension/src/priors/cpts.ts](../extension/src/priors/cpts.ts) fallback logic, not checked against the live URL).
- **v2 action bug (#171), visible in the committed fixtures:** in [shared/fixtures/inference.json](../shared/fixtures/inference.json), Light and Rest give identical P(grade) in all 8 cases, and Intense = Light in 2 of 8. `e_stress_next` is identical across actions in every case, because `answer()` never applies θ (only `stress_curve` does). Cause: the one-hot `study_before` table in `hand_built.py`.
- [shared/fixtures/README.md](../shared/fixtures/README.md) says 21 queries (7 × 3). The file has 24 queries (8 × 3) plus 4 stress curves, and [eval/tests/test_fixtures.py](../eval/tests/test_fixtures.py) asserts 24.
- `hand_built.py` still carries `ACTIVE_SHARE` and `ACTIVE_DAY_CUTS` marked PLACEHOLDER, though `oulad_study_cuts.json` now has real thirds.
- **The OULAD raw files contain `?` for 11 exam dates** (all AAA, BBB and CCC exams, plus DDD 2014J) and for 173 scores. `pd.read_csv` reads these columns as strings, and `ingest_oulad.build_tables` only `fillna`s dates. A cleaned copy exists at `priors/data/oulad_clean/` in the main checkout (git-ignored; `?` → NaN), but no code or doc in the repo produces or mentions it. That the builder fails on the raw copy is inferred from the code, not run.
- The agent workflows (`claude.yml`, `claude-nightly.yml`, `claude-review.yml`) read `docs/design-v2.md` and so describe v2: three actions, nightly offset, 23-node network. [README.md](../README.md) and [CLAUDE.md](../CLAUDE.md) described v2 at the audited commit; the PR that adds this file updates both to v3 (six actions, two networks).
- PR #154 (free/busy) was conflicting with main at the audited commit. It has since been merged (Dec 1, 2026, merge commit `93fa1d2`), so `extension/src/calendar/freebusy.ts` is on main.

## Area by area

### priors/: CSV builders and learning

How data reaches the builders: each builder is a CLI that takes the raw folder as an argument (`ingest_oulad --raw <dir> --out <dir>`, `ingest_studentlife --raw <dir> --out <dir>`, `ingest_ubcgrades <raw_dir> <out.csv>`). There is no config file or environment variable. **`fit.build()` and `publish` read only committed files** under `priors/tables/` (the `TABLES` constant), never raw data, so CI rebuilds `cpts.json` from committed CSVs. Raw data exists only in the main checkout's git-ignored `priors/data/` (`oulad/`, `oulad_clean/`, `pair-repo/`, and `studentlife/` holding derived CSVs only; see Data feasibility).

| Path | What it does today | v3 status | What v3 needs |
| --- | --- | --- | --- |
| [priors/bsp_priors/ingest_oulad.py](../priors/bsp_priors/ingest_oulad.py) | Per module presentation and assessment, using only earlier-dated data: `perf` (thirds of the weighted mean score), `study` (thirds of VLE clicks before the item), `timeliness`, `exam_difficulty` (`exam_difficulty()`, ±`DIFFICULTY_CUT` = 5 within type), `exam_standing` (deciles of the item's score), `final_standing` at `CHECKPOINTS` (25, 50) with `item_weight` (`WEIGHT_CUT` 0.15). Also `split_students()` (80/20 by student, seed 0), the withdrawal filter, `active_share()`, `cell_report()` (81 cells, `SPARSE` = 30) | MODIFY | Keep `bucket`, `label`, `split_students`, the withdrawal filter, the `grp.date < a.date` leakage loop and the `study` column (the OULAD stand-in for Study so far). New outputs: **#5** (one row per assessment: presentation difficulty vs all presentations, D = class mean vs the presentation mean ±5); **#6** (per student and assessment: Study so far, D of that assessment, M = thirds of the score within the assessment); **#10** (per student and exam: Overall mastery = rounded mean of M over earlier assessments, Preparation = VLE activity in a window before the exam, in thirds, Exam difficulty = rounded mean of D, Exam standing decile). Drop Perf, Timeliness, Item weight, Final standing and the checkpoints (PARK). Document or code the `?` → NaN cleaning |
| [priors/bsp_priors/ingest_studentlife.py](../priors/bsp_priors/ingest_studentlife.py) | `check_labels`, `RECODE` (5 labels → 3 levels), `next3()` (3-day rolling deadline count), `load_cuts()` (thirds, currently 0 and 1), `build_tables` (last response per day, consecutive-day pairs), `stress_counts()` (aggregate per split) | MODIFY | Generalize `next3` to a window W, use fixed cuts 0 / 1 / 2+, and add W selection over {1, 2, 3, 5, 7} by held-out log-loss (split by student). Write the #16 and #18 CSVs (an aggregate counts CSV can be committed; row-level ones cannot, see [docs/data-licences.md](data-licences.md)). Needs the raw dataset re-downloaded |
| [priors/bsp_priors/ingest_ubcgrades.py](../priors/bsp_priors/ingest_ubcgrades.py) | PAIR section CSVs → `ubc_grade_bins.csv` (`course, year, bin, students, avg`; winter only, `MIN_STUDENTS` = 10, 11 `BINS`); `difficulty()` with absolute cuts `HARD_BELOW` 75.3 / `EASY_FROM` 81.0; `_p_in_decile`, `grade_map`, `parse_course_code`, `download()` at a pinned commit | MODIFY | **#1:** Course difficulty vs its **department** average (now absolute cuts across all UBCO courses). **#11:** count students per (decile, bin) for each course, α = 1. Optionally keep `Professor` (present in the raw PAIR CSVs, dropped by `build_rows`) for "same instructor's sections". Keep `BINS`, `parse_course_code`, `_p_in_decile` |
| [priors/bsp_priors/fit.py](../priors/bsp_priors/fit.py) | `smooth()` (α = 1), `cpt()` (keys `a\|b\|c` in product order), `_read`, `_stress_cpt`, `grade_map_table` (unsmoothed P(grade ≥ t \| decile, course) plus `pooled_medium`), `build()` → `cpts.json` `MODEL_VERSION` 2.2.0 with `tables` = `study, exam_standing, stress_now, stress_next, final_standing_g25, final_standing_g50, grade_map`, `cut_points` (timeliness, study volume, active-day share, study_level_sum, `load_deadlines_next_3_days`, item weight), `offset`, `hand_built` | MODIFY | Keep `smooth`, `cpt`, `_stress_cpt`, the split parameter. New table set: `difficulty` (#5), `mastery` (#6), `exam_standing` (#10, new parents), `stress_now` (#16), `stress_next` (#18), `linking` (#11, per course), course difficulty per course; cut points `load_window_days` W and 0/1/2+. Remove `offset`, `final_standing_*`, `grade_map`, timeliness and item-weight cuts. Bump to 3.0.0. Add a counts-per-free-parameter report |
| [priors/bsp_priors/hand_built.py](../priors/bsp_priors/hand_built.py) | `_mean_table` for `exam_difficulty` (d1–d3) and `perf` (m1–m3), 27 rows each; `study_before_table()` (Study × **`ACTION_HOURS` = {Intense 5, Light 1, Rest 0}** × `DAYS_LEFT` 1-2/3-7/8+), `PACE_H_PER_WEEK`, placeholder `ACTIVE_SHARE` | MODIFY | #4 Study hours prior (6 states 0–5); **#7 Preparation** rule (Study so far × hours 0–5 × Days left ≤2/3–7/>7, monotone, diminishing returns, spacing); #8 and #9 mean tables generated for K = 3…8 (3^K rows; #9 optionally coverage-weighted); #12 Final % (121 parent rows × 11, mass spread within bins, parameter w); #17 Load tomorrow (θ = 0.2, cram 1.5 / 1 / 0.5). Delete `study_before`, `perf` |
| [priors/bsp_priors/offset.py](../priors/bsp_priors/offset.py) | Personal offset: residuals vs baseline decile, `p0`, `m` from `M_GRID` by prequential log-loss | PARK | Remove from `fit.build()` (the lazy import of `learn`); keep the file and tests as parked |
| [priors/bsp_priors/publish.py](../priors/bsp_priors/publish.py) | `publish(out)` writes `fit.build()` | KEEP | Nothing |
| [priors/tables/](../priors/tables/) | `cpts.json` (2.2.0); `oulad/oulad_exam_standing.csv` (139,537 rows), `oulad_study.csv` (188,081), `oulad_final_standing_g25.csv` (15,542), `g50` (7,479), `oulad_split.csv` (21,118 students), `oulad_study_cuts.json`; `studentlife/load_cuts.json` (`{low_max 0, med_max 1}`), `stress_counts.json`; `ubc_grade_bins.csv` (43,527 rows, 1,418 courses) | MODIFY | New CSVs: `priors/tables/oulad/oulad_difficulty.csv` (#5), `oulad_mastery.csv` (#6), rewritten `oulad_exam_standing.csv` (#10), `priors/tables/studentlife/stress_now_counts.csv` and `stress_next_counts.csv` (#16, #18), linking counts for #11 (one CSV, or derived from `ubc_grade_bins.csv` at fit time). Keep `oulad_split.csv`, `oulad_study.csv`, `ubc_grade_bins.csv`. Park the `final_standing` CSVs |
| [priors/tests/](../priors/tests/) | 60 tests: Laplace formula, no zeros, leakage, ranks within presentation, withdrawals, split, labels, W = 3 load, UBC rules, offset, publish | MODIFY | Most leakage, split and withdrawal tests carry over. Rewrite `test_hand_built.py`, `test_fit.py` (table list, `criterion_4`); park `test_offset.py`; add one test per new table and per counts check |

### eval/: pgmpy

| Path | What it does today | v3 status | What v3 needs |
| --- | --- | --- | --- |
| [eval/bsp_eval/network.py](../eval/bsp_eval/network.py) | v2 23-node network from `cpts.json`: roots `D1..Dk`, `M1..Mk`, `Timeliness`, `DaysLeft`, `GradedSoFar`, `ItemWeight`, `LoadToday`, `LoadTomorrow`, **`Action`**, `PersonalOffset`; CPDs `ExamDifficulty`, `Perf`, `Study`, `StudyBefore`, `ExamStanding`, `StressNow`, `StressNext`, `FinalStanding` (offset shift, checkpoint switch), `Grade` (grade map). `stress_curve()` shifts the LoadTomorrow count by θ·h. `answer()` returns P(grade ≥ t) for the 10 `TARGETS` and E[stress next] | MODIFY (rewrite) | v3 grade network (13 node types, K plate 3–8) and stress network (#14–#18); query functions P(Final % ≥ t \| e, hours = h) and E[Stress next \| e, hours = h] for h ∈ {0..5}; Study so far unobserved when no evidence. Keep `load_cpts`, the `_cpd`/`_root` pattern and `STRESS_SCORE` (0 / 0.5 / 1) |
| [eval/make_fixtures.py](../eval/make_fixtures.py) | 8 `CASES` × `("Intense", "Light", "Rest")` = 24 queries, 4 `STRESS_CASES`; writes `shared/fixtures/inference.json` from the committed `cpts.json` | MODIFY | Cases × 6 hours, K ∈ {3, 5, 8}, graded and ungraded modules, hidden stats, Study so far observed/unobserved, tap/no tap, each Days left bucket |
| [eval/bsp_eval/grade_map_stability.py](../eval/bsp_eval/grade_map_stability.py), [eval/results/grade_map_stability.json](../eval/results/grade_map_stability.json) | Temporal holdout of UBC difficulty groups | KEEP | Optional supporting evidence for #1/#11 |
| [eval/notebooks/network_queries.ipynb](../eval/notebooks/network_queries.ipynb) | 3 cells: `answer()` for the 3 actions on MATH 100 | MODIFY | EU table for 6 options; inference task and query variables shown by name |
| [eval/tests/](../eval/tests/) | 15 tests: 23 nodes, no typed probabilities, 2-concept hand enumeration, fixtures = fresh pgmpy, notebook calls only `answer` | MODIFY | Same shape for v3 (node count at K = 3 is 22 per overview-v3) |
| `eval/bsp_eval/decision.py` | — | NEW | EU per course and option, DP over courses × total hours ≤ H (O(n·H·6)), greedy (Fox 1966) for comparison, bounds-first |
| `eval/bsp_eval/personas.py`, `eval/bsp_eval/simulate.py` | — | NEW | Struggling/typical/advanced personas and easy vs hard module scenarios with expected actions as tests; 7-day re-planned simulation |
| `eval/bsp_eval/calendar_demo.py` (or a `demo/` package) | — | NEW | Google Calendar API writes (events per action, mandatory 5 h, rest day deletes), dry-run printing requests and writing `.ics`; credentials never committed. New dependencies (Google client libs, or plain `urllib`) |
| `eval/bsp_eval/calibration.py`, `eval/bsp_eval/sensitivity.py` | — | NEW | Held-out Brier, log-loss and calibration for #6, #10 and end to end vs a coursework-only baseline; sweeps for θ, λ, cram, Preparation constants, exams as 2 deadlines, W, greedy vs DP |

### extension/src/model

| Path | What it does today | v3 status | What v3 needs |
| --- | --- | --- | --- |
| [extension/src/model/constants.ts](../extension/src/model/constants.ts) | `ITEM_WEIGHT_CUT` 0.15, `THETA` 0.2, `LAMBDA_PRESETS` {grades 0.1, balanced 0.4, wellbeing 1.0}, **`ACTION_HOURS` {Intense 5, Light 1, Rest 0}** | MODIFY | `HOURS = [0, 1, 2, 3, 4, 5]`, cram factors, daily cap 6, W; drop `ITEM_WEIGHT_CUT` |
| [extension/src/model/infer.ts](../extension/src/model/infer.ts) | Exact enumeration over the v2 nodes (`buildNodes` mirrors `network.py`, including `Action`, `PersonalOffset`, `FinalStanding` with checkpoint tables); `gradeMapFor`; `stressNext` | MODIFY (rewrite) | v3 nodes. **Performance risk:** plain enumeration over unobserved D_i and M_i is 3^(2K) assignments (≈ 43 million at K = 8) per query, times 6 options per course. Needs elimination, or using the fact that #8 and #9 are means (convolve level sums) |
| [extension/src/model/query.ts](../extension/src/model/query.ts) | **`ACTIONS = ["Intense", "Light", "Rest"]`** (the extension's single source of the action set), **`SLOTS = 3`** with `slotGroups()` folding any number of modules into 3 slots; `buildEvidence` sets `Timeliness`, `DaysLeft`, `Study`, `ItemWeight`, `GradedSoFar`, `M1..M3`, `D1..D3`; `gradeQuery` returns per action with `personalized: null` | MODIFY | One (D_i, M_i) pair per covered module, K = 3..8 (rule for fewer than 3 or more than 8 covered modules); evidence for Course difficulty, Coursework %, w, Study so far (override → timer → unobserved), Load now / base load tomorrow; queries for h = 0..5 |
| [extension/src/model/evidence.ts](../extension/src/model/evidence.ts) | `interpolatePercentile` (Canvas five-number summary), `historicalPercentile`, `meanPercentile`, `perf`, `mastery`, `level` (thirds), `conceptDifficulty` (±5 within item type) | KEEP / MODIFY | `conceptDifficulty` → observed D_i (already the v3 definition). `mastery` → observed M_i for graded modules only: today it falls back to the course Perf level when a module has no graded items (`evidence.ts`, `mastery`), whereas v3 leaves an ungraded module unobserved, so the fallback must go. Drop `perf` (Perf node removed). Count how often `class_stats` is null, for the report |
| [extension/src/model/encode.ts](../extension/src/model/encode.ts) | `encodeStudy` (28-day hours per week + active-day share, `study_level_sum`), `encodeTimeliness`, `encodeDaysLeft` (`1-2`/`3-7`/`8+`), `localDay` | MODIFY | Days left keeps the same cuts (rename states ≤2 / 3–7 / >7). overview-v3 says "keep the existing spacing definition, sum of min(1, minutes/30)", but **no code implements that**: it exists only under "Parked v1 rules" in CLAUDE.md. `encodeStudy` uses hours/week + active-day share. Decide which. Timeliness → PARK |
| [extension/src/model/bounds.ts](../extension/src/model/bounds.ts) | `itemWeightState`, `gradedSoFarState` (25/50), `courseStanding` (`itemShare`, G, R, c), `bound`, `inferBounded` | MODIFY | Keep `bound`, `inferBounded`, `courseStanding` (c gives Coursework %, `itemShare[exam]` gives w). Drop the two state encoders |
| [extension/src/model/stress.ts](../extension/src/model/stress.ts) | `LOAD_WINDOW_DAYS = 3`, `loadState` (cuts from `cpts.json`), `deadlineCount` (dated items with points > 0, all courses, any submission state), `stressCurve` S(h) via `LoadTomorrow` count + θ·h | MODIFY | W from `cpts.json`, fixed 0/1/2+ cuts, #17 as a CPT with cram factor (needs Days left), Stress now tap as evidence, exams counted (and ×2 sensitivity) |

### Planner

| Path | What it does today | v3 status | What v3 needs |
| --- | --- | --- | --- |
| [extension/src/planner/plan.ts](../extension/src/planner/plan.ts) | `bestPlan(p, stress, λ)`: exhaustive **3^n** search over `ACTIONS` with `ACTION_HOURS`, U = Σ 100·P_c − λ·100·S(h), h ≤ H; tie-break `RANK` Rest < Light < Intense | MODIFY (replace) | Exact DP over courses × total hours with 6 options per course; tie-break on fewer hours |
| `extension/src/planner/greedy.ts` | — | NEW | Greedy marginal allocation, comparison only (the existing plan.test.ts already has a greedy-suboptimal instance worth porting) |
| [extension/src/planner/utility.ts](../extension/src/planner/utility.ts) | `utility()`, `bestAction()` over `ACTIONS` | MODIFY | EU = Σ_c P_c − λ·S(h); 6 options |
| [extension/src/planner/availability.ts](../extension/src/planner/availability.ts) | `availableHours` (manual weekly defaults minus `busy_blocks` inside the 9:00–22:00 window, capped at `max_hours`, default 6), `validate` (`MIN_MAX_HOURS` 5 "so Intense stays possible"), `onAvailabilityChange` | KEEP / MODIFY | Remains the manual fallback. The min-5 cap rule is tied to Intense; with 6 options it is optional. Add "today's remaining time" for on-demand planning |
| `extension/src/planner/blocks.ts` | — | NEW | Split h hours per course into free blocks of at least 1 h; titles "COURSE: h h study", "(mandatory)" for 5 h, review for 1 h |

### Calendar

| Path | What it does today | v3 status | What v3 needs |
| --- | --- | --- | --- |
| `extension/src/calendar/` | Absent at the audited commit; on main since PR #154 merged (`freebusy.ts` and its test only) | MODIFY | Event writes and `.ics` (rows below) |
| `extension/src/calendar/freebusy.ts` (PR #154, merged Dec 1, 2026) | `connectCalendar` (`chrome.identity.getAuthToken`, scope `calendar.freebusy`), `busyIntervals` (POST `freeBusy` on `primary`, no event details), `freeHours` (gaps of at least 1 h), `tomorrowHours` (H = min(F, M), manual fallback with a note); wires a Connect button into `App.tsx` and `calendarHours` into `Tonight.tsx`; manifest adds `identity`, the freeBusy host and an `oauth2` block with a placeholder client id | KEEP | Matches v3's H for tomorrow. Missing: today's remaining time, subtracting the planner's own blocks from busy |
| `extension/src/calendar/events.ts`, `extension/src/calendar/ics.ts` | — | NEW | Insert, patch and delete only planner-written events (scope `calendar.events`), rest day = delete that day's planner blocks and write nothing; `.ics` fallback; a `planned_blocks` store for event ids |
| [extension/public/manifest.json](../extension/public/manifest.json), [extension/src/manifest.test.ts](../extension/src/manifest.test.ts) | At the audited commit: permissions exactly `["idle"]`, hosts exactly `canvas.ubc.ca`, version 0.1.2. Since PR #154: permissions `["idle", "identity"]`, hosts `canvas.ubc.ca` and the Google freeBusy endpoint, an `oauth2` block with scope `calendar.freebusy`; the test asserts these exactly | MODIFY | The `calendar.events` scope and the events host, `alarms` for the nightly job; update the exact-set assertions |

### Canvas client

| Path | What it does today | v3 status | What v3 needs |
| --- | --- | --- | --- |
| [extension/src/canvas/client.ts](../extension/src/canvas/client.ts) | GET-only, paginated, retries 429/5xx, refuses non-Canvas URLs | KEEP | Nothing |
| [extension/src/canvas/load.ts](../extension/src/canvas/load.ts) | Courses, `calendar_events` (title, start, end), announcements, modules (`unlock_at`), assignment groups, assignments with `submission` and `score_statistics` (`ClassStats`, null when hidden), standalone quizzes; item type from group name, group-split weights, `study_candidate`; submissions with `late`, `missing`, `seconds_late` | KEEP / MODIFY | Already supplies D_i, M_i, w, Coursework % and deadlines. Calendar events are stored but **never turned into exam dates** (only `propose.ts` reads their titles to suppress duplicate proposals): v3 wants exams from calendar events as well as assignments |
| [extension/src/canvas/coverage.ts](../extension/src/canvas/coverage.ts) | Modules released since the previous exam (or an override) → covered module ids; `isProvisional` | KEEP | Gives K. Needs the rule for coverage under 3 or over 8 |
| [extension/src/canvas/addExam.ts](../extension/src/canvas/addExam.ts), [propose.ts](../extension/src/canvas/propose.ts), [undated.ts](../extension/src/canvas/undated.ts) | Manual exam entry (title, day, modules, weight, kind), syllabus/announcement date proposals (never auto-applied), one-click date confirm | KEEP | Satisfies "manual entry as a fallback" |

### Timer

| Path | What it does today | v3 status | What v3 needs |
| --- | --- | --- | --- |
| [extension/src/timer/session.ts](../extension/src/timer/session.ts), [sessions.ts](../extension/src/timer/sessions.ts), [ui/Timer.tsx](../extension/src/ui/Timer.tsx), [ui/Sessions.tsx](../extension/src/ui/Sessions.tsx) | Start/stop with module picker, `chrome.idle` pause (`IDLE_SECONDS` 600), edit/delete sessions | KEEP | Feeds Study so far. The manual override (wins until the next timer session for that course) is NEW |

### Storage

| Path | What it does today | v3 status | What v3 needs |
| --- | --- | --- | --- |
| [extension/src/storage/db.ts](../extension/src/storage/db.ts) | Stores `cpts_cache`, `course_cache`, `submission_history`, `study_session`, `quiz_item`, `quiz_answer`, `posterior`, `availability`, `frozen_prediction`, `coverage_override`, `timer_meta`, `settings` (`lambda_preset`, `targets`, `ticked`); append-only `MIGRATIONS` | MODIFY | Append: `planned_blocks` (event ids), Study so far override, stress tap with date, calendar connection settings. `quiz_*`, `posterior`, `frozen_prediction` stay unused (PARK) |
| [extension/src/storage/export.ts](../extension/src/storage/export.ts) | Export every store to JSON | KEEP | Nothing |

### UI

| Path | What it does today | v3 status | What v3 needs |
| --- | --- | --- | --- |
| [extension/src/ui/Tonight.tsx](../extension/src/ui/Tonight.tsx) | For each course with an exam in 14 days: target select (10 `TARGETS`), one line per `ACTIONS` entry ("% of students like you reached the target"), `bestPlan` result; H = `availableHours(availability, now)` (**today's** weekday, though the card says tonight); stress from `deadlineCount` today/tomorrow | MODIFY | EU table for 6 options per course, DP plan, plan for tomorrow and on demand for today, stress tap, Study so far override, write-to-calendar action, bound reasons |
| [extension/src/ui/App.tsx](../extension/src/ui/App.tsx), [main.tsx](../extension/src/ui/main.tsx), [open.ts](../extension/src/ui/open.ts), Hours, Undated, Courses, AddExam, Grades, MyCourses | Wiring, manual hours, exam entry, grades, course ticks; `main.tsx` bundles `priors/tables/cpts.json` | KEEP | Calendar settings (Connect, Apple Calendar note), λ preset already exists |
| `extension/src/ui/StressTap.tsx`, `extension/src/ui/StudyOverride.tsx` | — | NEW | Stress now tap; Study so far override |

### shared/fixtures

| Path | What it does today | v3 status | What v3 needs |
| --- | --- | --- | --- |
| [shared/fixtures/inference.json](../shared/fixtures/inference.json) | 24 queries (8 cases × Intense/Light/Rest) with `p_grade` for 10 targets and `e_stress_next`, plus 4 stress curves; `model_version` 2.2.0. Read by `extension/src/model/infer.test.ts`, `query.test.ts` and `eval/tests/test_fixtures.py` | MODIFY (regenerate) | v3 cases from `make_fixtures.py`; hours 0..5 |
| [shared/fixtures/README.md](../shared/fixtures/README.md) | Says 21 queries | MODIFY | Stale count |
| [shared/tests/](../shared/tests/) | `test_repo_layout.py` (expects `extension/src/quiz` and the four priors modules), `test_readme.py` (README sections, the six Architecture step names incl. "Nightly, on the device", no "you will"), `test_tradeoffs_v2.py` (decision log cites design-v2 headings) | MODIFY | Any v3 README rewrite must update `test_readme.py` together |

### docs

| Path | What it does today | v3 status | What v3 needs |
| --- | --- | --- | --- |
| [docs/overview-v3.md](overview-v3.md) | The v3 design (untracked in this worktree) | NEW | Commit |
| [docs/design-v2.md](design-v2.md), [tradeoffs-v2.md](tradeoffs-v2.md), [backlog-v2.md](backlog-v2.md), [salvage-audit.md](salvage-audit.md) | v2 design, decision log, v2 backlog, v1→v2 audit | KEEP as history | A v3 decision log and backlog (`docs/tradeoffs-v3.md`, `docs/backlog-v3.md`) are NEW if wanted |
| `docs/design.md`, `docs/tradeoffs.md` | v1 | REMOVED in #243 (git history: `git show 6119437:docs/design.md`, `git show 6119437:docs/tradeoffs.md`) | — |
| [docs/data-licences.md](data-licences.md) | Licences; StudentLife row-level CSVs never committed | KEEP / MODIFY | Add counts per parameter; note the StudentLife re-download |
| [README.md](../README.md), [CLAUDE.md](../CLAUDE.md) | v2 descriptions (intense/light/rest, offset, 23 nodes) | MODIFY | Six options, v3 networks, Python demo; CLAUDE.md 5a exemption for deterministic #8/#9/#12; 5d (offset) parked; decide on the spacing rule now under "Parked v1 rules" |
| [docs/release.md](release.md), [github-setup.md](github-setup.md) | Release and agent setup | KEEP | — |

### github-setup and CI

| Path | What it does today | v3 status | What v3 needs |
| --- | --- | --- | --- |
| [github-setup/create_issues.py](../github-setup/create_issues.py), [issues-v2.yaml](../github-setup/issues-v2.yaml), `archive/issues-v1.yaml` (removed in #243; `git show fb475ab:github-setup/archive/issues-v1.yaml`), tests (32) | Creates/updates issues from a YAML plan (`previous_titles`, `depends_on`, `--update`, `--dry-run`) | KEEP | `github-setup/issues-v3.yaml` is NEW (stories 1–9) |
| [scripts/ci-local.sh](../scripts/ci-local.sh) | Mirrors `ci.yml`; host guardrail scans `extension/src` only, allows Google hosts only under `extension/src/calendar` | KEEP | The Python demo calling Google from `eval/` is outside the guardrail's scan; fine under rule 1 (it uses simulated personas only) |
| [.github/workflows/ci.yml](../.github/workflows/ci.yml) | Same steps | KEEP | — |
| [.github/workflows/priors-nightly.yml](../.github/workflows/priors-nightly.yml) | Broken (wrong module and file name), cron | MODIFY (human, rule 7) | Issue #98 |
| `.github/workflows/claude*.yml` | Agents read `docs/design-v2.md` | MODIFY (human, rule 7) | Point at `docs/overview-v3.md` |

## Spec table mapping

Rows copied from the "How v3 meets the project spec" table in [docs/overview-v3.md](overview-v3.md), first two columns abbreviated.

| Spec requirement | v3 (abbreviated) | Code that serves it today | Gap |
| --- | --- | --- | --- |
| Use a calendar API | Google Calendar both ways: free/busy sets H; actions written as events; extension and Python demo | `extension/src/calendar/freebusy.ts` (free/busy read; PR #154, merged Dec 1, 2026) | Event writes (extension and Python): missing. Python Google client: missing. `.ics`: missing |
| Exam dates as input | From Canvas assignments and calendar events, manual fallback; gives Days left | [canvas/load.ts](../extension/src/canvas/load.ts), [addExam.ts](../extension/src/canvas/addExam.ts), [undated.ts](../extension/src/canvas/undated.ts), [propose.ts](../extension/src/canvas/propose.ts), `encodeDaysLeft` | Calendar events are not mapped to exam dates. Python demo takes persona exam dates (missing) |
| Dynamically schedules | Nightly for tomorrow and on demand for today; new evidence changes the plan; planner events updated/deleted | `Tonight.tsx` recomputes on popup open | No nightly job (`chrome.alarms`), no today-vs-tomorrow distinction, no event update/delete, no multi-day simulation: missing |
| Mastery of course concepts | M_i per module, observed from module scores, predicted when not graded | `mastery`, `interpolatePercentile` ([evidence.ts](../extension/src/model/evidence.ts)); v2 M1–M3 are roots folded into 3 slots | Learned #6, backward inference via Study so far, K plate: missing |
| Difficulty of 3+ concepts | D_i per module, plate K ≥ 3 | `conceptDifficulty`; v2 D1–D3 roots; `exam_difficulty` mean table | Learned #5, K = 3..8: missing. Data risk below |
| Current stress level | Stress now from load or tap | `stress_now` CPT (W = 3), `stressCurve` | Tap UI and storage: missing; W selection: missing |
| Days remaining | Days left (preparation, cramming stress) | `encodeDaysLeft`, `DaysLeft` node (affects nothing in practice, see #171) | #7 and #17 with Days left as parent: missing |
| Utility; minimize cramming stress | EU = P(final ≥ t) − λ·E[stress next]; cram factor | [planner/utility.ts](../extension/src/planner/utility.ts), `LAMBDA_PRESETS`, `THETA` | Cram factor (#17): missing; Final % query: missing |
| 3+ specific actions | A = {0..5} h per course; 5 h mandatory, 1 h review, all-0 rest day clears the calendar | 3 actions (`ACTIONS`, `ACTION_HOURS`) | Six options everywhere, mandatory/review titles, rest-day deletion: missing |
| Handcraft CPTs with explanation | CPT appendix, every table printed | `hand_built.py` `explanation` strings (v2 tables) | v3 hand-built tables and appendix generator: missing |
| Inference task and query variables | P(Final % ≥ t \| e, h), E[Stress next \| e, h]; Final % and Stress next | v2 `answer()` (queries `Grade`, `StressNext`) | v3 query nodes: missing; report section: missing |
| Built-in inference; EU of each action; best; into calendar | Python pipeline pgmpy VE → EU table → DP → Google Calendar; TS port with parity | `network.py` (pgmpy VE, v2), `infer.ts` + fixtures (parity harness), `plan.ts` (3^n search) | Python EU table, DP, calendar step: missing. TS parity must be redone for v3 |
| 4+ learned tables, CSV, Laplace | #5, #6, #10, #16, #18 one CSV each, α = 1; #11 smoothed | `fit.smooth`/`cpt`; `oulad_study.csv`, v2 `oulad_exam_standing.csv`; StudentLife stress pairs (aggregate JSON only committed) | #5, #6, v3 #10, #11 counts: missing. #16/#18 exist (as v2 `stress_now`/`stress_next`) but need W and committed CSVs |
| Data sources; >10 points per parameter | OULAD, StudentLife, UBC Grades in data-licences; counts per table reported | [docs/data-licences.md](data-licences.md); `cell_report()` (v2 cells under 30 students) | Counts-per-free-parameter report: missing. #10 and #11 at risk (below) |
| Personas and difficulty scenarios; multi-day simulation | Struggling/typical/advanced, easy vs hard modules, 7-day sim with calendar output | PR #167 (`eval/bsp_eval/personas.py`, four v2 personas, 3 actions, draft) | v3 personas, scenarios as tests, simulation, calendar screenshots: missing |

## Data feasibility for the learned tables

Counts below come from pandas on the raw files in the main checkout's `priors/data/` (read only) and the committed tables. "Free parameters" = parent rows × (child states − 1). v3 requires more than 10 data points per free parameter (so the needed minimum is 10 × free). Counts are before the 80/20 split; the train split is about 80%.

| Table | Needs | On disk? | Data points | Free params (min needed) | Verdict and risk |
| --- | --- | --- | --- | --- | --- |
| **#5** D_i \| Course difficulty | Per assessment: class mean, its presentation's mean, presentation mean vs all presentations | Yes: `studentAssessment.csv`, `assessments.csv` | 182 non-exam assessments with scores, in 22 presentations (7 modules). D labels (±5 vs presentation mean, all types pooled): med 98, hard 42, easy 42. Parent rows (presentation thirds): hard 54, med 78, easy 50 | 3 × 2 = 6 (60) | **Count OK (≈30 per parameter).** Risk: D is measured against its own presentation's mean, so it averages to zero within every presentation; course difficulty can change only D's spread, not its centre (seen: hard presentations 7 easy / 38 med / 9 hard; easy presentations 18 / 15 / 17). Only 22 presentations define the parent, and presentations of one module are correlated. OULAD "presentation vs all presentations" differs from UBC "course vs its department". The extension's `conceptDifficulty` compares within item type; the OULAD label should too |
| **#6** M_i \| Study so far, D_i | Per student and assessment: score rank within the assessment (thirds), VLE activity before it (thirds), the assessment's D | Yes; `study` column already in [oulad_study.csv](../priors/tables/oulad/oulad_study.csv) | 168,780 scored non-exam rows (withdrawals not yet removed); smallest parent row 6,112 | 9 × 2 = 18 (180) | **Count OK by far.** Structural risk: with mastery as a rank within each assessment, every assessment has one third in each level, so **P(M \| D) is uniform by construction**. Measured: easy 0.337/0.283/0.380, hard 0.336/0.319/0.345. D acts only through its interaction with Study (Low study: P(High) 0.275 easy vs 0.185 hard) |
| **#10** Exam standing \| Overall mastery, Preparation, Exam difficulty | Exam scores, ranks within the presentation, earlier assessments' M and D, VLE activity in a window before the exam date | Partly. 24 exams in `assessments.csv`, but **exam scores exist for only 6 presentations of 2 modules** (CCC 2014B/J, DDD 2013B/J, 2014B/J). 11 exam dates are `?` (all CCC, and DDD 2014J), so the Preparation window must fall back to `module_presentation_length` | 4,958 non-withdrawn exam rows (4,632 students); ≈ 3,970 in train | 27 × 9 = 243 (2,430) | **Fails in practice.** Total is ≈ 16 per parameter in train, but Exam difficulty (rounded mean of the earlier D levels) is **med for all 6 exams** (means 0.83 to 1.17 on the 0–2 scale), so the 18 easy/hard parent rows get zero data and are pure Laplace uniform. Two modules stand in for every exam. The v2 alternative (each assessment as an exam proxy, 139,537 rows) has the same problem: `exam_difficulty` is Med in 98% of rows (Easy 1,345, Hard 1,065), and the learned v2 rows for Easy and Hard at (Med, Med, On time) have E[decile] = 5.5, the mean of a uniform row (Med gives 5.445), so no detectable effect. Overall mastery over earlier assessments uses up to 13 "modules" (DDD 2013B), above the K cap of 8 |
| **#11** Exam % \| Exam standing (linking) | Per course: students per (decile, 11 bins), α = 1; or this term's Canvas exam statistics | UBC: yes, `ubc_grade_bins.csv` (winter 2021–2025, sections of 10+, UBCO only; raw PAIR CSVs also carry `Professor`). Canvas: `ClassStats` gives min, quartiles, max and mean only | Students per course over 5 winters: median 86, p75 222, p90 698. 80 of 1,418 courses have at least 1,000; 3,957 course-years, median 38 students | 10 × 10 = 100 (1,000 students per course) | **Fails >10 per parameter for about 94% of courses.** With α = 1 over 11 bins, a decile of an 86-student course (≈ 9 students) gets 11 pseudo-counts, so the smoothed map is more than half uniform. Arguably the linking map has only the course distribution's 10 free proportions (needs about 100 students), but overview-v3 counts it as a smoothed table. **Canvas exam statistics cannot be "counted"** (no per-bin counts), so that path needs a different construction (interpolated distribution). Grade data is final grades, not exam scores (already a stated limitation) |
| **#16** Stress now \| Load now | Stress EMA with dates and student ids; deadlines per student per day; window W | **Raw StudentLife is not on disk.** Only the derived CSVs `studentlife_stress_now.csv` and `studentlife_stress_next.csv` (built with W = 3, load already bucketed) and the aggregate counts. Not found anywhere under `~/Downloads`, `~/Documents` or `~/Desktop` | 1,924 responses, 43 students, 2013-03-27 to 2013-06-05 (1,128 student-days); load Low 857, Med 523, High 544 | 3 × 2 = 6 (60) | **Count OK at W = 3** (≈ 320 per parameter). Rows include several responses per day per student. **Choosing W over {1, 2, 3, 5, 7} needs the raw `education/deadlines.csv` and EMA files re-downloaded** (the ingest docstring names the Kaggle copy `dartweichen/student-life`). Whether StudentLife deadlines include exams: **unverified**. With fixed cuts 0/1/2+, a long W may put most days in High (unverified) |
| **#18** Stress next \| Stress now, Load tomorrow | Consecutive-day responses with next-day load | Derived CSV only (as above) | 1,085 consecutive-day pairs, 43 students; smallest parent row 79 (Low, Med) | 9 × 2 = 18 (180) | **Count OK** (≈ 60 per parameter, ≈ 48 in train). Same W dependency |
| #1 Course difficulty (observed, not learned) | Course average vs department average | Yes (65 departments in `ubc_grade_bins.csv`) | — | — | Feasible; current code uses absolute cuts, not department-relative |

**Conflicts between overview-v3.md and the data (questions for the project owner):**

1. **#10 source.** Learn from the 6 scored OULAD exams (2 modules, ≈ 3,970 train rows), or keep v2's "every assessment as an exam proxy"? Either way Exam difficulty has almost no easy/hard data. Coarsen Exam difficulty to two levels, drop it as a parent of #10, or define it differently?
2. **Difficulty may not move actions.** Ranks within a class (invariant 5c) make P(M_i | D_i) and P(Exam standing | Exam difficulty) uniform by construction, apart from interactions. With M_i observed, D_i affects nothing except through #8 → #10. The spec row "different concept difficulties give different actions" may then fail, as v2's draft personas PR #167 already found ("only for the overloaded persona"). This needs a modelling decision before the difficulty scenarios are written as tests.
3. **#11 counts.** Accept the >10 rule for the linking table as "per course-distribution proportion" (≈ 100 students), pool small courses by department or difficulty group, or coarsen the deciles? And how should Canvas exam statistics (five-number summary) become a smoothed table?
4. **StudentLife W selection** needs the raw dataset re-downloaded, which takes time before Dec 5. Is W = 3 acceptable for the video, with W validation for Dec 12?
5. **Cram factor in S(h).** #17 has Days left (#3) as a parent, but S(h) is one curve over the day's total hours across courses, each with its own Days left. Which Days left applies (the nearest exam, hours-weighted, or per-course load increments)?
6. **"One CSV each" for #16 and #18.** Row-level StudentLife CSVs may not be committed ([docs/data-licences.md](data-licences.md) rule 3). Commit aggregate count CSVs instead?
7. **Study so far spacing.** overview-v3 says "keep the existing spacing definition, sum of min(1, minutes/30)", but the code uses hours/week + active-day share (`encodeStudy`), and min(1, minutes/30) appears only under CLAUDE.md "Parked v1 rules". Also, the OULAD Study so far proxy is VLE clicks, not minutes.
8. **K outside 3..8.** OULAD presentations have 6 to 13 earlier assessments; Canvas coverage can give 1 or 2 modules. What happens below 3 and above 8 (v2's `slotGroups` repeats modules to fill 3 slots)?

## Existing issues and PRs

Stories: 1 Learning, 2 pgmpy network, 3 Decision layer, 4 Google Calendar, 5 Inputs, 6 TS parity, 7 Demonstrations and evaluation, 8 Report, 9 Parking v2.

| # | Title (abbreviated) | Kind | v3 disposition |
| --- | --- | --- | --- |
| PR #168 | Held-out OULAD evaluation vs course-history-only model (draft, issue #112) | PR | superseded by v3 (7): evaluates v2 tables; reuse its harness for #6/#10 calibration |
| PR #167 | Personas: four simulated students across λ and θ (draft, issue #53) | PR | superseded by v3 (7): 3 actions, v2 network; its finding on difficulty is relevant |
| PR #154 | Read tomorrow's hours from Google free/busy (issue #61) | PR | still valid (4): merged Dec 1, 2026 |
| PR #153 | Store the baseline's predicted decile (draft, issue #28) | PR | parked (offset) |
| #171 | Study before the exam: anchor the window | issue | superseded by v3 (2): Study before the exam replaced by Preparation #7 |
| #170 | Align Perf; drop M1–M3 | issue | superseded by v3 (1, 2): Perf removed, M_i learned (#6) |
| #151 | Package the final release (zip), tag v1.0.0 | issue | still valid (8) |
| #144 | buildEvidence: asOf date | issue | superseded by v3 (5): an as-of date is still useful for the multi-day simulation (7) |
| #143 | Priors: numeric timeliness.some_late_max | issue | superseded by v3 (9): Timeliness removed |
| #142 | Loader: timeliness record for every item past due | issue | superseded by v3 (9): Timeliness removed |
| #139 | Publish each course's pooled 11-bin distribution | issue | superseded by v3 (1): the 11-bin course distribution becomes the #11 linking input |
| #114 | Assumed numbers in one module, sensitivity sweeps | issue | superseded by v3 (7): new constant set (θ, cram, Preparation constants, W, λ, exams as 2 deadlines) |
| #113 | Three-model ladder incl. offset | issue | parked |
| #112 | Held-out OULAD evaluation | issue | superseded by v3 (7) |
| #111 | Nightly job: recompute on new grade | issue | superseded by v3 (4): nightly re-plan stays, offset recount goes |
| #110 | Write study blocks to Google Calendar, .ics fallback | issue | superseded by v3 (4): add per-action titles, mandatory 5 h, rest-day deletion, today on demand |
| #106 | Baseline and personalized side by side | issue | parked |
| #105 | Personal offset in the extension | issue | parked |
| #98 | priors-nightly → publish-on-change | issue | still valid (human workflow edit; Pages publishing is broken today) |
| #95 | Load concluded courses for the personal replay | issue | parked |
| #87 | Story: study blocks appear on my calendar | story | superseded by v3 (4) |
| #86 | Story: chance of a grade from a network checked against pgmpy | story | superseded by v3 (2, 6) |
| #85 | Story: repo, rules and data ready for v2 | story | superseded by v3 (9): CLAUDE.md, README, workflows to v3 |
| #69 | Stretch: other Canvas schools | stretch | parked |
| #68 | Stretch: Chrome Web Store listing | stretch | parked |
| #67 | Stretch: differential privacy | stretch | parked |
| #66 | Stretch: quizzes with own API key | stretch | parked |
| #65 | Stretch: sleep and wellbeing inputs | stretch | parked |
| #64 | Stretch: data donation | stretch | parked |
| #63 | Stretch: Redis question bank cache | stretch | parked |
| #62 | Stretch: shared class question bank | stretch | parked |
| #61 | Read tomorrow's hours from Google free/busy | issue | still valid (4) |
| #58 | Final report | issue | superseded by v3 (8): sections the spec names, CPT appendix |
| #57 | Story: final deliverables submitted | story | still valid (8) |
| #56 | Record and submit the video | issue | still valid (8) |
| #55 | Script and slides | issue | still valid (8), v3 content |
| #54 | Story: presentation video submitted | story | still valid (8) |
| #53 | Personas: four students across λ and θ | issue | superseded by v3 (7) |
| #50 | Personal replay on my own Canvas term | issue | parked (offset) |
| #47 | Story: report claims backed by held-out evidence | story | superseded by v3 (7) |
| #46 | Stretch: start-date chart | stretch | parked |
| #44 | Stretch: crunch warning | stretch | parked |
| #40 | Story: nightly plan across courses fits my calendar | story | superseded by v3 (3) |
| #36 | Story: exam coverage detected | story | superseded by v3 (5): coverage gives K |
| #28 | Store the baseline's predicted decile | issue | parked (offset) |
| #24 | Story: predictions adapt to my graded work | story | parked (offset) |
| #19 | Story: predictions make sense from day one | story | superseded by v3 (1) |
| #18 | Ship the logging MVP to friends | issue | parked (its purpose was data for the offset and replay) |
| #13 | Story: Start studying logs my time | story | still valid (5): timer feeds Study so far |
| #12 | Spike: concluded courses and score-statistics threshold | spike | still valid (5): v3 asks to measure how often statistics are hidden |
| #6 | Story: Canvas data loads automatically | story | still valid (5): add exam dates from calendar events |

## Risks to Dec 5 (video) and Dec 12 (deliverables)

1. **Time.** Four days to the video, and the v3 network, DP, calendar writes and personas do not exist in either language. Building the Python pipeline first is the only path that covers every spec row by Dec 5; the TypeScript port, parity fixtures and extension calendar writes fit Dec 12 at best.
2. **The difficulty demonstration may not work** (data feasibility conflicts 1 and 2). If easy vs hard modules do not change the chosen action, a spec row fails on camera. Decide the modelling fix before writing scenario tests.
3. **#10 and #11 fail the >10-per-parameter rule as specified.** The report must either coarsen them or justify the count; each choice changes the CPTs and therefore the fixtures.
4. **StudentLife raw data must be re-downloaded** for W selection and committed CSVs; until then, #16/#18 can only be rebuilt from the derived CSVs at W = 3.
5. **Google OAuth for the live demo depends on Brenden's setup** (client id is a placeholder in PR #154; the Python pipeline needs its own credentials and a test calendar). Dry-run `.ics` must be good enough for the video if OAuth slips.
6. **TypeScript enumeration at K = 8** is exponential (3^(2K) hidden assignments per query); the parity port needs a different algorithm, which adds risk to Dec 12.
7. **Automation is pointed at v2.** The agent workflows read `docs/design-v2.md` and the reviewer checks v2 invariants (CLAUDE.md itself now states the six-action set, invariant 5i). Until a human updates the workflows (rule 7), agents may build or approve v2-shaped work. The priors nightly also keeps failing.
8. **Undocumented raw-data cleaning.** The OULAD builders appear to need `oulad_clean/` (`?` → NaN), which no code in the repo produces; anyone rebuilding from the published OULAD download may hit this.
9. **PR #154** conflicted with main at the audited commit. It is now merged, so the free/busy part of the calendar row is on main; event writes are still missing.
