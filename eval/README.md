Notebook: `notebooks/network_queries.ipynb` queries the parked v2 network (`bsp_eval/network.py`); the v3 queries are in `bsp_eval/network_v3.py`.

# Demo pipeline: persona → pgmpy → EU table → DP plan → Google Calendar

`python -m bsp_eval.demo` runs the v3 planner end to end on a **simulated** student
(docs/design-v3.md, "Python demo pipeline"):

1. **Persona** (`bsp_eval/personas.py`): courses, exam dates, K, evidence, targets, λ, busy time or manual hours.
2. **Bounds, then inference** (`bsp_eval/network_v3.py`): a course whose target is already locked in or out of
   reach gets P = 0 or 1 with the reason and is never queried; every other course is queried with pgmpy's
   `VariableElimination` for all six actions (0 to 5 h) on `priors/tables/cpts-v3.json`, and the stress network
   gives E[stress next] for each total of hours, at the nearest exam.
3. **Decision** (`bsp_eval/decision.py`): the EU table, the exact DP plan, and the greedy plan for comparison.
4. **Calendar** (`bsp_eval/demo/calendar.py`, `ics.py`): the hours budget from free/busy or manual hours, then
   one `freeBusy` query and the inserts, patches and deletes that bring the calendar to the plan.

Dry-run is the default: it needs no credentials and no network, prints every request, and writes an `.ics`.

## Commands

From the repo root, after `pip install -e priors -e eval`:

```sh
python -m bsp_eval.demo --persona struggling|typical|advanced   # dry run, one persona
python -m bsp_eval.demo --persona typical --out /tmp/bsp         # .ics written to /tmp/bsp
python -m bsp_eval.demo --persona struggling --hours 3           # manual hours budget, no free/busy data
python -m bsp_eval.demo --persona advanced --busy busy.json      # H from busy intervals (file or inline JSON)
python -m bsp_eval.demo --persona typical --lambda wellbeing     # another lambda preset
python -m bsp_eval.demo --scenario rest-day                      # a re-plan that clears the day: only deletes
python -m bsp_eval.demo --list-scenarios                         # every scenario name, one line each, then exit
python -m bsp_eval.demo --scenario far-below-grades              # any named scenario (the far-below student at Grades first; a constructed scenario, not a persona)
python -m bsp_eval.demo --persona typical --live                 # send the requests to the test calendar
```

| Flag | Meaning |
| --- | --- |
| `--persona struggling\|typical\|advanced` | Which simulated student |
| `--scenario NAME` | A named scenario in place of a persona: `rest-day` (last night's blocks for the day are on the calendar and both targets are now settled by bounds, so the plan is 0 h everywhere and the requests are deletes only) or any name from `bsp_eval.scenarios.build_scenarios()`, the scenarios of `eval/results/personas_v3.md`. A scenario is a persona with something changed, so it carries its own lambda preset; `--lambda` overrides it, as it does for a persona. The `.ics` is named `bsp-<scenario>-<date>.ics` |
| `--list-scenarios` | Print `name — what` for every `--scenario` name, one per line, and exit with code 0 |
| `--hours N` | Manual hours budget, used when there is no free/busy data. H = min(N, daily cap of 6) |
| `--busy <json>` | Busy intervals to compute H from instead of a live free/busy query: a list of `{"start", "end"}` ISO 8601 datetimes with an offset, or a saved `freeBusy` reply, inline or as a file path. H = min(whole free hours in 1 h+ blocks inside 08:00–22:00, 6) |
| `--out DIR` | Where the `.ics` is written (default: the current directory), as `bsp-<persona>-<date>.ics`. A rest day writes no file |
| `--date YYYY-MM-DD` | The planned day (default 2026-12-07, fixed so the dry-run output is reproducible; with `--live` and no `--date`, today's local date, printed before any request is sent); exams are counted from it |
| `--lambda grades\|balanced\|wellbeing` | Override the persona's λ preset (0.5 / 1 / 2) |
| `--live` | Send the requests to Google instead of printing them only |

Budget order: `--live` uses the live free/busy reply. If that call fails (network, auth), it falls back to `--hours`
and says so on stderr (the report line "Hours budget H = ... from ..." names the source); with no `--hours` it stops
with exit code 2 before writing anything. A free/busy reply that reports an error for a calendar (a mistyped id)
always stops the run, as does a calendar missing from the reply: it is a mistake to fix, not an outage to work around.
When `--live` plans today's date (no `--date`, or `--date` equal to today), the study window starts at the later of
08:00 and the current time in America/Vancouver rounded up to the next whole hour, so no block starts in the past; if
less than one whole hour is left before 22:00 the run stops with exit code 2 before signing in or sending anything.
Dry-run and any other date use the full 08:00-22:00 window. Otherwise `--busy`, then `--hours`, then the persona's own
busy intervals (the typical persona has 09:00–18:00 busy), then the persona's manual hours.

## Live mode

```sh
pip install -e "eval[calendar]"     # google-api-python-client and google-auth-oauthlib, imported lazily
export BSP_GOOGLE_CLIENT_SECRETS=/path/to/oauth-client.json
export BSP_GOOGLE_CALENDAR_ID=<id of a dedicated test calendar>@group.calendar.google.com
python -m bsp_eval.demo --persona typical --live --date 2026-12-07
```

| Variable | Meaning |
| --- | --- |
| `BSP_GOOGLE_CLIENT_SECRETS` | Path to the OAuth client JSON (Desktop app) from Google Cloud Console. Keep it outside the repo |
| `BSP_GOOGLE_CALENDAR_ID` | The dedicated test calendar the blocks are written to. `primary` is refused |
| `BSP_GOOGLE_ACCOUNT_EMAIL` | Optional. The email address of the Google account you authorise. A calendar id equal to it (compared ignoring case and spaces) is refused as the primary calendar |

`--live` refuses to run (exit code 2, nothing sent) unless both required variables are set, and refuses the calendar id
`primary`. The primary calendar also answers to the account's email address, and the demo cannot look that address up
without another scope or an extra API call (the credentials do not carry it), so `BSP_GOOGLE_ACCOUNT_EMAIL` is the only
way it learns the address. Caught: `primary` in any case or with surrounding whitespace, and an id equal to
`BSP_GOOGLE_ACCOUNT_EMAIL` when that is set. Not caught: the account's own address as the calendar id when the variable
is unset, spelling variants of the address (such as dots in a Gmail address), and any other person's primary
calendar; a dedicated test calendar id ends in `@group.calendar.google.com`, so use that. It asks for exactly two scopes, `https://www.googleapis.com/auth/calendar.freebusy` and
`https://www.googleapis.com/auth/calendar.events`. The first run opens the browser for consent; the token is cached
at `~/.config/bsp/token.json`, created with mode 0600 (the directory with 0700) so it is never readable by others, even
briefly; the state file is written the same way (macOS and Linux only; Windows has no `os.fchmod`). The ids of the events the demo creates are kept in `~/.config/bsp/demo-state.json`,
outside the repo, and only those ids are ever patched or deleted. The demo never calls `events.list` or
`events.get`, so it cannot read or touch anything it did not write. The free/busy query covers `primary` and the
test calendar and returns busy times only, never titles. Event titles carry the course code and hours only.
Running the same plan twice sends the freeBusy query and nothing else; a changed plan patches or deletes the
earlier blocks instead of duplicating them. Never commit the client JSON, the token or the state file.

## What it prints (dry run)

Sample: `python -m bsp_eval.demo --persona typical` (the UTC offsets come from the installed tz database).

```text
Persona: typical (simulated data)   planned day: 2026-12-07   lambda: balanced (1.0)
Hours budget H = 5 h, from free/busy (2 free blocks, cap 6 h)
Stress evidence: days_left=d3_7, load_now=med, base_load_tomorrow=high

MATH 200: exam in 3 days, K = 4, w = 40%, target 72%, coursework 74% on 50% graded
  grade evidence: days_left=d3_7, coursework_pct=72-75, course_difficulty=med, study_so_far=med, mastery_1=med, mastery_2=med, mastery_3=high, module_difficulty_1=med
COSC 111: exam in 5 days, K = 5, w = 45%, target 72%, coursework 71% on 45% graded
  grade evidence: days_left=d3_7, coursework_pct=68-71, course_difficulty=hard, study_so_far=med, mastery_1=med, mastery_2=low, mastery_3=med
MATH 221: exam in 10 days, K = 6, w = 50%, target 68%, coursework 75% on 35% graded
  grade evidence: days_left=gt7, coursework_pct=72-75, course_difficulty=med, mastery_1=med, mastery_2=med

course    hours  P(final>=t)  E[stress next]       EU
MATH 200      0       0.6411          0.5384   0.1027
MATH 200      1       0.6739          0.5384   0.1355
MATH 200      2       0.6918          0.5384   0.1534  <- chosen
MATH 200      3       0.7044          0.5384   0.1660
MATH 200      4       0.7075          0.5384   0.1691
MATH 200      5       0.7075          0.5384   0.1691
COSC 111      0       0.4335          0.5384  -0.1049
COSC 111      1       0.4659          0.5384  -0.0725
COSC 111      2       0.4858          0.5384  -0.0526  <- chosen
COSC 111      3       0.4997          0.5384  -0.0387
COSC 111      4       0.5032          0.5384  -0.0352
COSC 111      5       0.5032          0.5384  -0.0352
MATH 221      0       0.7228          0.5384   0.1844
MATH 221      1       0.7568          0.5384   0.2184  <- chosen
MATH 221      2       0.7719          0.5384   0.2335
MATH 221      3       0.7780          0.5384   0.2396
MATH 221      4       0.7802          0.5384   0.2418
MATH 221      5       0.7817          0.5384   0.2433
plan: 5 h in total, E[stress next] 0.5384, EU 1.3960

DP plan:     MATH 200 = 2 h, COSC 111 = 2 h, MATH 221 = 1 h  (EU 1.3960)
Greedy plan: MATH 200 = 2 h, COSC 111 = 2 h, MATH 221 = 1 h  (EU 1.3960)
EU difference (DP - greedy): 0.0000

DRY RUN: the Google Calendar API requests --live would send (nothing is sent):
POST https://www.googleapis.com/calendar/v3/freeBusy
{
  "timeMin": "2026-12-07T08:00:00-07:00",
  "timeMax": "2026-12-07T22:00:00-07:00",
  "timeZone": "America/Vancouver",
  "items": [
    {
      "id": "primary"
    },
    {
      "id": "test-calendar"
    }
  ]
}
POST https://www.googleapis.com/calendar/v3/calendars/test-calendar/events
{
  "summary": "MATH 221: 1 h review",
  "start": {
    "dateTime": "2026-12-07T08:00:00-07:00",
    "timeZone": "America/Vancouver"
  },
  "end": {
    "dateTime": "2026-12-07T09:00:00-07:00",
    "timeZone": "America/Vancouver"
  },
  "transparency": "transparent"
}
POST https://www.googleapis.com/calendar/v3/calendars/test-calendar/events
  (MATH 200: 2 h study, 18:00-20:00, and COSC 111: 2 h study, 20:00-22:00, in the same shape)
Wrote ./bsp-typical-2026-12-07.ics
```

Each EU row is that course taking that action alone: EU = P(final ≥ t) − λ · E[stress next]. The `plan:` line is
the whole day, with stress taken at the day's total hours. A re-plan prints `PATCH .../events/<id>` for a block
that moved and `DELETE .../events/<id>` for one no longer in the plan, addressed by the stored id. In a dry run the
calendar id is `BSP_GOOGLE_CALENDAR_ID` when set, else `test-calendar`.

Plans on the default day at the three presets, Grades first (lambda 0.5) / Balanced (1) / Well-being first (2), on the
committed `course_relative` tables: struggling 6 h at all three (MATH 100 = 2 h, CHEM 121 = 2 h, ECON 101 = 2 h);
typical 5 h at all three (MATH 200 = 2 h, COSC 111 = 2 h, MATH 221 = 1 h); advanced 2 h at all three (MATH 101 = 1 h,
ECON 101 = 1 h); rest-day scenario 0 h everywhere (both courses settled by bounds), which prints the freeBusy query and
two deletes. Every number is in `eval/results/personas_v3.md`.

When the day's plan is all zeros, the report ends with one more line saying what produced the rest day: every course
settled by bounds (with each reason), or expected utility choosing 0 h for a course the network was asked about.

**Plainly:** with the current tables and the presets 0.5 / 1 / 2 (#286), the three lambda presets give the same plan for
all three personas. Their tomorrow's load is med or high, where E[stress next] moves by at most 0.0134 over 0 to 5 h, so a
lambda of 2 or less does not outweigh their grade gains; their plans first change at lambda 10 (advanced) and 20
(struggling). The presets are small because E[stress next] rises with study mainly when tomorrow's load is light: over
every stress-evidence cell the 0 to 5 h rise has a median of 0.0397 when Base load tomorrow is low, 0.0095 when med and 0
when high. The presets do move the far-below student (5 h / 5 h / 3 h; it rests from lambda 5). The figures are in
`eval/results/sensitivity_v3.md`. Lambda changes the plan where an extra hour of study raises E[stress next] by more
than it raises P(final >= t), scaled by lambda. And the rest-day scenario comes from the bounds
(the targets are settled by arithmetic on the coursework scores, before any inference), not from the expected utility
trading grades against stress.

What drives these plans, with the learned tables: the whole 0 -> 5 h gain in P(final >= t) is a few points per
course, and E[stress next] rises little with hours (it is flat when tomorrow's load is already high), so the plan
mostly follows where P stops rising (sooner for higher study so far: the advanced student's P is flat after 1 h)
and which course an hour buys the most for. On the committed `course_relative` tables (issue #270) the struggling
student's three courses get 2 h each at all three presets; on the previous `within_assessment` tables its
MATH 100, furthest below its target, got 0 h at Grades first while the other two courses got 3 h each
(`eval/results/personas_v3.md` shows both).

## Video sequence: every action on a calendar

Four commands, each the model's own plan for a named scenario (no flag sets or overrides a plan), show all six actions
A = {0, 1, 2, 3, 4, 5} hours, a multi-course day with different hours per course, and a rest day. They were found by
running the scenarios of `eval/results/personas_v3.md`, on the committed `course_relative` tables, planned day 2026-12-07:

```sh
python -m bsp_eval.demo --scenario days-left-struggling-le2 --out /tmp/bsp  # MATH 100 = 5 h, "(mandatory)", opaque
python -m bsp_eval.demo --scenario multi-course-mixed --out /tmp/bsp    # MATH 101 = 1 h, MATH 200 = 2 h, CHEM 121 = 3 h
python -m bsp_eval.demo --scenario days-left-typical-d3_7 --out /tmp/bsp  # MATH 200 = 4 h
python -m bsp_eval.demo --scenario rest-day --out /tmp/bsp              # rest day, both courses settled by bounds
```

The 0 h of the last command is a plan of 0 h, so it writes no event and no `.ics`; its stored blocks from an earlier
plan show as deletes. Add `--live` to any of them to write to the test calendar instead.

The far-below student is a constructed scenario, not one of the personas: one course (MATH 100), target 70%, coursework
at 50% (on 30% graded). It is run at each lambda preset: on the committed `course_relative` tables
`far-below-grades` (0.5) and `far-below-balanced` (1) give 5 h and `far-below-wellbeing` (2) gives 3 h (on the
previous `within_assessment` tables it gets 1 h at Grades first and rests at the other two). The names encode the
preset and `--lambda` overrides it. At the presets 0.5 / 1 / 2 no scenario rests by trading grades against stress, so
the sequence's rest day is the `rest-day` scenario, from the bounds; `--scenario unreachable-in-network-wellbeing`
shows a rest day from the EU table (its P(final >= t) is 0 at every hour): the report's last line says which. The 5 h
day of the sequence is the struggling persona's first course alone with the exam two days away
(`days-left-struggling-le2`), and the 4 h day is the typical persona's first course alone with the exam five days away.

# Seven-day simulation

`python -m bsp_eval.simulate --persona all --out eval/results/sim_v3 [--seed 0]` simulates the seven days before a
persona's first exam (docs/design-v3.md, "Evaluation and demonstration"). Each night it plans tomorrow with the
demo pipeline from the events dated before that night; on a day with new morning evidence (a grade, a tap, a new
deadline) it plans the same day again on demand, and that plan is the one followed. The calendar requests of every
run come from `sync_requests` against the planner's stored blocks, so a re-planned day shows PATCH and DELETE
requests. `--persona` takes `struggling`, `typical`, `advanced`, `rest-week` (a scenario whose last coursework
marks settle both targets by bounds on day 4) or `all`. Per week it writes `week-<name>.md` (day-by-day table,
requests, EU tables), `week-<name>.ics` and, for `all`, `summary.md`. All data is simulated and seeded; the outputs
carry no timestamps, and `eval/tests/test_simulate_v3.py` regenerates the committed seed-0 files and compares them.
`bsp_eval/simulate.py` documents what is revealed and how.

# Greedy versus the DP

`python -m bsp_eval.greedy_report --out eval/results/greedy_vs_dp.md` runs `decision.compare` over every simulated run
(four weeks, seeds 0 to 2), the named scenarios and 2,000 seeded synthetic instances, and reports for each source how often
greedy finds the DP's optimum and how much EU it loses, with the worst model-based case's EU table. Greedy never chooses a
plan (invariant 5k). `eval/tests/test_greedy_report.py` regenerates the file and compares.

# Sensitivity sweeps

`python -m bsp_eval.sensitivity_v3 --out eval/results/sensitivity_v3.md` varies every assumed number of
`bsp_priors/constants_v3.py` one at a time over the range in docs/design-v3.md (Decision layer), plus a joint lambda x theta
table, for the three personas, the far-below student and the mixed day, and reports whether the chosen hours change. It
also reports the rise in E[stress next] from 0 h to 5 h by Base load tomorrow over every stress-evidence cell. It
reports; it never changes a constant or a table. `eval/tests/test_sensitivity_v3.py` regenerates the file and compares.

# Held-out calibration

`python -m bsp_eval.heldout_v3 --tables priors/tables/v3 --out eval/results/heldout_v3` scores the OULAD-learned tables #6 and #10,
and P(exam standing in the top k deciles) end to end, on the test students the tables never saw: multi-class Brier and
log-loss against baselines, a 10-bin calibration table, and `calibration.png` (needs the optional `plot` extra:
`pip install -e "eval[plot]"`, or pass `--no-plot`). With `--raw <OULAD dir>` it scores the in-memory frames of the builder
(which carry student ids) and checks that no student is in both splits. `eval/results/heldout_v3/README.md` quotes the
numbers and says where the model does not beat a baseline; `eval/tests/test_heldout_v3.py` regenerates the committed results.
