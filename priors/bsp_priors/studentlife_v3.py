"""StudentLife count CSVs for the v3 stress tables #16 and #18, and the window validation.

Design: docs/design-v3.md, Learning the tables ("#16 and #18 Stress"; "Window W: built at 3, not yet
validated"). Research basis: StudentLife (Wang et al. 2014, UbiComp) for the stress self-reports and
the per-day deadline counts; Laplace (add-one) smoothing of counted CPTs (Koller & Friedman,
Probabilistic Graphical Models, ch. 17); choosing W by held-out log-loss on a split by student is
the cross-entropy model selection of Hastie, Tibshirani & Friedman, The Elements of Statistical
Learning, ch. 7.

Row-level StudentLife data may not be committed (docs/data-licences.md), so the committed CSVs hold
train counts only: no student id, response text or time finer than a day.

The committed CSVs are rebuilt from the committed aggregate `priors/tables/studentlife/stress_counts.json`
(train counts per (load, stress) and per (stress_now, load_tomorrow, stress_next), built by
`ingest_studentlife` with a 3-day window). Its thirds of the 3-day deadline counts came out as
`load_cuts.json` = {low_max: 0, med_max: 1}, which is exactly the v3 rule 0 / 1 / 2+, so those counts
are the v3 counts at W = 3. W itself is a default that has not been validated on real data: the raw
StudentLife files are not on disk, so `validate_window` is tested on synthetic data only.

Run: python -m bsp_priors.studentlife_v3 [--counts priors/tables/studentlife/stress_counts.json] --out priors/tables/v3
"""

import argparse
import itertools
import json
import math
from pathlib import Path

import pandas as pd

from bsp_priors.fit import TABLES, cpt
from bsp_priors.ingest_oulad import LEVELS, split_students
from bsp_priors.ingest_studentlife import LABELS, RECODE, TZ, to_load

DEFAULT_W = 3
WINDOWS = (1, 2, 3, 5, 7)
LOAD_CUTS = (0.0, 1.0)  # unweighted deadline count: 0 low, 1 med, 2 or more high
STATES = ["low", "med", "high"]  # v3 state names, same order as the v2 LEVELS (Low, Med, High)
V3 = dict(zip(LEVELS, STATES))
DEFAULT_STATUS = "default, not validated on real data"
COUNTS = TABLES / "studentlife" / "stress_counts.json"
NOW_CSV = "studentlife_stress_now_counts.csv"
NEXT_CSV = "studentlife_stress_next_counts.csv"
WINDOW_JSON = "studentlife_window.json"


def window_deadlines(deadlines: pd.DataFrame, W: int) -> pd.DataFrame:
    """Unweighted count of each student's deadlines in [day, day + W - 1]: columns uid, date, deadlines.

    deadlines: wide, as in StudentLife education/deadlines.csv: `uid`, then one column per ISO date
    holding that student's number of deadlines on that day. Same rule as `ingest_studentlife.next3`
    (which is W = 3), for any W. A date missing from the columns counts as no deadline; the last days
    of the term see fewer days.
    """
    wide = deadlines.set_index("uid")
    wide.columns = pd.to_datetime(wide.columns)
    days = wide.columns.sort_values()
    full = wide.reindex(columns=pd.date_range(days[0], days[-1], freq="D"))
    ahead = full.T.iloc[::-1].rolling(W, min_periods=1).sum().iloc[::-1].T[days]
    ahead.columns = days.strftime("%Y-%m-%d")
    return ahead.reset_index().melt(id_vars="uid", var_name="date", value_name="deadlines").dropna()


def build_rows(responses: pd.DataFrame, deadlines: pd.DataFrame, W: int) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Row-level data points of #16 and #18 for window W. Returns (now, nxt).

    Inputs are the frames `ingest_studentlife.write_all` reads from the raw dataset (after `check_labels`
    on EMA_definition.json), so the real run needs no reshaping:
    - responses: `uid` (student), `level` (the EMA Stress answer, 1..5, index into LABELS; NaN rows are
      dropped), `resp_time` (epoch seconds; only its America/New_York day is used).
    - deadlines: wide, `uid` then one column per ISO date (`window_deadlines`).

    Load is the unweighted count of the student's deadlines in [day, day + W - 1], cut 0 / 1 / 2+.
    now (#16): every response with a load, columns uid, date, load, stress.
    nxt (#18): the last response per student per day; a row is two consecutive response days of one
    student (a skipped day yields one pair across the gap), columns uid, date, stress_now, load_tomorrow,
    stress_next, where load_tomorrow is the load of the later day: the window shifted one day when the
    days are consecutive. Two students are never paired. Levels use the v2 names (LEVELS) so
    `ingest_studentlife.stress_counts` counts them; the CSVs use STATES.
    """
    long = window_deadlines(deadlines, W)
    long["load"] = to_load(long.deadlines, LOAD_CUTS)
    r = responses.dropna(subset=["level"]).copy()
    r["stress"] = r.level.astype(int).map(lambda i: RECODE[LABELS[i - 1]])
    r["date"] = pd.to_datetime(r.resp_time, unit="s", utc=True).dt.tz_convert(TZ).dt.strftime("%Y-%m-%d")
    r = r.sort_values(["uid", "resp_time"])
    now = r.merge(long[["uid", "date", "load"]], on=["uid", "date"])[["uid", "date", "load", "stress"]]
    day = now.groupby(["uid", "date"], as_index=False).last()  # last response of the day
    day["stress_now"] = day.groupby("uid").stress.shift()  # shift within one student only
    nxt = day.dropna(subset=["stress_now"]).rename(columns={"stress": "stress_next", "load": "load_tomorrow"})
    return now.reset_index(drop=True), nxt[["uid", "date", "stress_now", "load_tomorrow", "stress_next"]]


def split_of(responses: pd.DataFrame) -> pd.Series:
    """80/20 train/test by student with the fixed seed (`split_students`), indexed by uid: same as v2."""
    return split_students(responses.dropna(subset=["level"]).uid).set_index("id_student").split


def validate_window(responses: pd.DataFrame, deadlines: pd.DataFrame,
                    windows: tuple[int, ...] = WINDOWS) -> dict[int, float]:
    """Held-out log-loss of P(stress | load) for each W: {W: mean -ln P(stress | load) over test responses}.

    For each W, build the #16 rows (`build_rows`), learn P(stress | load) by counting the train
    students' responses with alpha = 1 (`fit.cpt`, invariant 5a), and score every response of the test
    students. The split is by student (invariant 5b), the same for every W. The W with the lowest value
    wins. Inputs as in `build_rows`.
    """
    part = split_of(responses)
    losses = {}
    for w in windows:
        now, _ = build_rows(responses, deadlines, w)
        sp = now.uid.map(part)
        p = cpt(now[sp == "train"].to_dict("records"), "stress", LEVELS, {"load": LEVELS})["values"]
        test = now[sp == "test"]
        losses[w] = -sum(math.log(p[ld][LEVELS.index(s)]) for ld, s in zip(test.load, test.stress)) / len(test)
    return losses


def count_frames(counts: dict, split: str = "train") -> tuple[pd.DataFrame, pd.DataFrame]:
    """The two count tables from `ingest_studentlife.stress_counts` output, every combination present."""
    now, nxt = counts["stress_now"][split], counts["stress_next"][split]
    rows_now = [(V3[ld], V3[s], now[ld][s]) for ld, s in itertools.product(LEVELS, LEVELS)]
    rows_next = [(V3[a], V3[ld], V3[b], nxt[a][ld][b]) for a, ld, b in itertools.product(LEVELS, LEVELS, LEVELS)]
    return (pd.DataFrame(rows_now, columns=["load_now", "stress_now", "count"]),
            pd.DataFrame(rows_next, columns=["stress_now", "load_tomorrow", "stress_next", "count"]))


def write_count_csvs(counts: dict, out: Path, W: int = DEFAULT_W, status: str = DEFAULT_STATUS) -> None:
    """Write the train count CSVs and studentlife_window.json into `out`.

    counts: the `ingest_studentlife.stress_counts` dict (as in stress_counts.json) built with window W.
    """
    now, nxt = count_frames(counts)
    out.mkdir(parents=True, exist_ok=True)
    now.to_csv(out / NOW_CSV, index=False)
    nxt.to_csv(out / NEXT_CSV, index=False)
    window = {
        "W": W,
        "status": status,
        "windows_to_validate": list(WINDOWS),
        "held_out_log_loss": None,
        "load_rule": "unweighted count of the student's deadlines in [day, day + W - 1]: 0 low, 1 med, 2+ high",
    }
    (out / WINDOW_JSON).write_text(json.dumps(window, indent=1) + "\n")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--counts", type=Path, default=COUNTS, help="stress_counts.json built with W = 3")
    ap.add_argument("--out", type=Path, default=TABLES / "v3")
    args = ap.parse_args()
    write_count_csvs(json.loads(args.counts.read_text()), args.out)
