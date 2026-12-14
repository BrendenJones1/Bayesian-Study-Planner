# Bayesian Study Planner

A local-first Chrome extension for UBC Canvas. Each night for tomorrow, and on demand for today, it picks how many hours to study for every course with an upcoming exam. The choice per course per day is one of six actions, 0, 1, 2, 3, 4 or 5 hours, made by comparing expected utility: the chance of reaching a grade target, minus a stress cost. Two discrete Bayesian networks compute the two numbers, using tables learned by counting from public datasets, plus the student's own Canvas data. A decision layer outside the networks picks the plan and writes it to Google Calendar. Full design and the reasons behind each choice: [`docs/design-v3.md`](docs/design-v3.md). The previous design, [`docs/design-v2.md`](docs/design-v2.md), is kept as history.

Status: v3 is the current design and what the popup and the nightly job run. The v2 model (three actions, the personal offset) is parked: kept in the repo with its tests, marked `Parked (v2)`, and off the active path. The commands under "Rebuild the CSVs and `cpts.json`" build the parked v2 tables.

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

The action is not a node. The networks hold only random variables, and Study hours is an ordinary root. A decision layer outside the networks sets Study hours to each of 0, 1, 2, 3, 4 and 5 h in turn and asks two questions: the chance that the final grade reaches the target, P(final ≥ t), from the grade network, and the expected stress tomorrow, E[stress next], from the stress network. It then picks the hours for each course that give the highest expected utility within the day's free time. Node tables, the learned tables and their data are in [`docs/design-v3.md`](docs/design-v3.md).

## Install

Needs Node 20+ and Python 3.12.

```bash
git clone https://github.com/BrendenJones1/Bayesian-Study-Planner.git
cd Bayesian-Study-Planner
cd extension && npm ci && npm run build
```

Then open `chrome://extensions`, turn on Developer mode, click **Load unpacked** and pick `extension/dist`.

The `key` field in `extension/public/manifest.json` fixes the extension ID to `cfinhkcojoecemeekoblphkdolbkicmi` wherever it is loaded from. Google Calendar Connect needs an OAuth client of type **Chrome Extension** registered to that ID, with its client ID in the manifest's `oauth2.client_id`. Changing the key changes the ID and breaks Connect.

The popup's **Insights** button opens the same app in a full tab (`page.html`) with an Insights view: each course's final-grade distribution at today's planned hours, a map of the modules each exam covers, the chance and stress trade-off across hours, what each planned hour adds, and the timer's study rhythm. It reads the same plan the popup shows and contacts no host.

To see the popup with sample data and no Canvas sign-in, run `cd extension && npm run dev` and open `http://localhost:5173/preview.html` (add `?view=page` for the full-tab view). The preview page is for development only and is not part of the build.

Run the full checks (the same ones CI runs) from the repo root with `scripts/ci-local.sh`.

## Privacy model

No student data leaves the browser, with one exception: the student's own Google Calendar, and only after they click Connect.

- Canvas is read-only: the extension only sends GET requests to `canvas.ubc.ca/api/v1/...`.
- The population tables (`cpts-v3.json`, no student data) are bundled with the extension; the popup and the nightly job fetch no tables file.
- Google Calendar exception: free/busy queries (scope `calendar.freebusy`), and create, update or delete of the study blocks the planner itself wrote (scope `calendar.events`). Event titles and details are never read. Study-block titles carry only a course code and hours, never grades, probabilities or stress.
- No other host is contacted.

## Architecture

Learning happens once, offline, in Python. Inference happens in the browser, on the student's own data, and in Python for the demo on simulated students.

1. **Build CSVs** (Python, pandas): discretize OULAD, StudentLife and UBC Grades into one CSV per learned table.
2. **Learn CPTs**: Laplace-smoothed counts, plus the hand-built tables and the constants, written to `cpts-v3.json` (v2: `cpts.json`).
3. **Graded notebook** (pgmpy): builds the grade and stress networks from the tables and runs `VariableElimination` for every query. The same code drives the personas, the evaluation and the Python demo pipeline.
4. **Publish**: the tables file holds population tables only, no student data. It is committed and bundled with the extension (`cpts-v3.json`; the parked v2 `cpts.json` is committed too). No workflow publishes either file to GitHub Pages.
5. **Extension** (TypeScript): reads Canvas (GET only), the timer and the tables, and runs the same queries with an exact port, checked against pgmpy by golden vectors in `shared/fixtures/`.
6. **Nightly, on the device**: `chrome.alarms` plans tomorrow each night, and a button plans today. Each run reads the free hours (Google Calendar free/busy, or the manual setting), re-runs both networks for all six actions per course, solves the plan exactly, and updates the planner's own study blocks on the calendar.

Layout: `extension/` (Chrome MV3, Vite, React), `priors/` (package `bsp_priors`: CSV builders and learning), `eval/` (package `bsp_eval`: pgmpy networks, decision layer, personas, Python demo pipeline), `shared/fixtures/` (parity vectors).

## Calendar

The planner uses the Google Calendar API and no other calendar service.

**Google Calendar in the extension.** Nothing is sent to Google until you click **Connect** and sign in. The planner asks for two scopes:

- `calendar.freebusy`: it reads when you are busy on the planned day, inside your study window, to work out how many hours are free. It gets busy times only. Event titles and details are never read.
- `calendar.events`: it creates, updates and deletes the study blocks it wrote itself, found by the event ids it stored. It never lists or reads your other events.

What it writes: one or more blocks per course for the chosen hours, titled with the course code and hours only, for example `MATH 100: 3 h study`. A 1-hour action is titled `MATH 100: 1 h review`. A 5-hour action is titled `MATH 100: 5 h study (mandatory)` and marked busy. When the plan for a course is 0 hours, the planner's earlier blocks for that course that day are deleted. On a rest day (0 hours for every course) all of its blocks for the day are deleted and nothing is written. If Google is not connected, the planner uses the weekly hours you set by hand.

**Apple Calendar.** There is no iCloud integration. To see the study blocks in Apple Calendar, add your Google account to it: on macOS, System Settings → Internet Accounts; on iOS, Settings → Calendar → Accounts. The blocks and their updates then appear through that account. Limitation: free/busy sees only Google calendars. If your schedule lives only in iCloud, keep it in Google as well, or use manual hours.

**`.ics` fallback.** Without Google, the plan can be downloaded as an `.ics` file and imported into any calendar. It is a one-time import, not a live sync: later re-plans do not update it.

**Python demo.** `python -m bsp_eval.demo --persona typical` runs the whole pipeline on a simulated student: pgmpy inference, the expected-utility table for all six actions, the plan, and the calendar requests. It is a dry run by default: it prints each Google Calendar API request and writes an `.ics`, and needs no credentials. To write to a real calendar, install the optional extra (`pip install -e "eval[calendar]"`), set `BSP_GOOGLE_CLIENT_SECRETS` to the path of your OAuth client JSON and `BSP_GOOGLE_CALENDAR_ID` to a dedicated test calendar (`primary` is refused), and add `--live`. The token is cached at `~/.config/bsp/token.json`. Credentials are never committed. Details: `eval/README.md`.

## Rebuild the CSVs and `cpts.json`

This is the parked v2 path, kept so the v2 code and its tests still run; the v3 command is at the end of this section.

```bash
pip install -e priors -e eval
```

Build each CSV (raw sources are downloaded separately and not committed; see [`priors/tables/README.md`](priors/tables/README.md)):

```bash
python -m bsp_priors.ingest_ubcgrades priors/data/pair priors/tables/ubc_grade_bins.csv
python -m bsp_priors.ingest_oulad --raw <OULAD dir> --out priors/tables/oulad
python -m bsp_priors.ingest_studentlife --raw <StudentLife dataset dir> --out priors/data/studentlife
```

Then learn the CPTs and write `cpts.json`:

```bash
python -m bsp_priors.publish --out site/cpts.json
```

The v3 tables are built the same way by `python -m bsp_priors.publish_v3 --out priors/tables/cpts-v3.json`, from the CSVs under `priors/tables/v3/` (added with the v3 learning issues).

## Data attribution

- OULAD (CC BY 4.0, <https://creativecommons.org/licenses/by/4.0/>; modified: aggregated and discretised): Kuzilek J., Hlosta M., Zdrahal Z. Open University Learning Analytics dataset. Sci. Data 4:170171, doi: 10.1038/sdata.2017.171 (2017). Also: Kuzilek, J., Hlosta, M., & Zdrahal, Z. (2015). Open University Learning Analytics dataset [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5KK69.
- Grade distribution data: UBC PAIR.
- StudentLife: Wang et al. 2014, StudentLife (UbiComp 2014).
- Typeface: Atkinson Hyperlegible Next, Braille Institute of America, SIL Open Font License 1.1. The font files are bundled into the extension from `@fontsource-variable/atkinson-hyperlegible-next`; nothing is fetched at run time.

See [`docs/data-licences.md`](docs/data-licences.md) for the licence status of each source.
