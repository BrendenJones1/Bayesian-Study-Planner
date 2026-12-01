import json
import math
import random
from collections import Counter
from datetime import datetime
from zoneinfo import ZoneInfo

import pandas as pd
import pytest
from bsp_priors import ingest_studentlife as v2
from bsp_priors import studentlife_v3 as s
from bsp_priors.fit import TABLES, smooth
from bsp_priors.ingest_oulad import LEVELS, split_students

V3_DIR = TABLES / "v3"
LEVEL_OF = {"Low": 5, "Med": 1, "High": 2}  # an EMA answer index (1..5 into LABELS) for each stress level


def ts(day: int, hour: int = 12) -> float:
    return datetime(2013, 4, day, hour, tzinfo=ZoneInfo(v2.TZ)).timestamp()


# u00: deadlines 0, 1, 0, 1, 1 on Apr 1-5; answers days 1, 2, 4 (skips 3).
# u01: deadlines 2, 0, 0, 0, 0; answers day 1 twice (the later one counts for pairs) and day 2.
DL = pd.DataFrame({"uid": ["u00", "u01"], "2013-04-01": [0, 2], "2013-04-02": [1, 0], "2013-04-03": [0, 0],
                   "2013-04-04": [1, 0], "2013-04-05": [1, 0]})
RESP = pd.DataFrame(
    [("u00", LEVEL_OF["Low"], ts(1)), ("u00", LEVEL_OF["Med"], ts(2)), ("u00", LEVEL_OF["High"], ts(4)),
     ("u01", LEVEL_OF["Med"], ts(1)), ("u01", LEVEL_OF["Low"], ts(1, 20)), ("u01", LEVEL_OF["High"], ts(2))],
    columns=["uid", "level", "resp_time"],
)


def loads(now: pd.DataFrame, uid: str) -> list[str]:
    return list(now[now.uid == uid].load)


# --- Criterion: count CSVs, one row per combination with the train count, built from the derived data


def test_count_csvs_have_one_row_per_combination_with_the_train_count_and_equal_the_builder_output(tmp_path):
    counts = json.loads(s.COUNTS.read_text())
    s.write_count_csvs(counts, tmp_path)
    for name in (s.NOW_CSV, s.NEXT_CSV, s.WINDOW_JSON):
        assert (V3_DIR / name).read_text() == (tmp_path / name).read_text(), name
    now = pd.read_csv(V3_DIR / s.NOW_CSV)
    nxt = pd.read_csv(V3_DIR / s.NEXT_CSV)
    assert len(now) == 9 and not now.duplicated(["load_now", "stress_now"]).any()
    assert len(nxt) == 27 and not nxt.duplicated(["stress_now", "load_tomorrow", "stress_next"]).any()
    train = counts["stress_now"]["train"]
    for r in now.itertuples(index=False):
        assert r.count == train[r.load_now.capitalize()][r.stress_now.capitalize()]
    train = counts["stress_next"]["train"]
    for r in nxt.itertuples(index=False):
        assert r.count == train[r.stress_now.capitalize()][r.load_tomorrow.capitalize()][r.stress_next.capitalize()]


def test_state_names_are_low_med_high_in_that_order():
    now = pd.read_csv(V3_DIR / s.NOW_CSV)
    assert s.STATES == ["low", "med", "high"]
    assert list(now.load_now.drop_duplicates()) == s.STATES
    assert list(now.stress_now[:3]) == s.STATES


# --- Criterion: the counts reproduce the v2 stress tables after alpha = 1 smoothing


def test_counts_reproduce_v2_stress_now_and_stress_next_after_alpha_1_smoothing():
    cpts = json.loads((TABLES / "cpts.json").read_text())
    assert cpts["split"] == "train" and cpts["alpha"] == 1
    now = pd.read_csv(V3_DIR / s.NOW_CSV)
    v2_now = cpts["tables"]["stress_now"]["values"]
    for load, g in now.groupby("load_now"):
        got = smooth(Counter(dict(zip(g.stress_now, g["count"]))), s.STATES)
        assert got == pytest.approx(v2_now[load.capitalize()], abs=1e-12)
    nxt = pd.read_csv(V3_DIR / s.NEXT_CSV)
    v2_next = cpts["tables"]["stress_next"]["values"]
    for (a, load), g in nxt.groupby(["stress_now", "load_tomorrow"]):
        got = smooth(Counter(dict(zip(g.stress_next, g["count"]))), s.STATES)
        assert got == pytest.approx(v2_next[f"{a.capitalize()}|{load.capitalize()}"], abs=1e-12)
    assert len(v2_now) == 3 and len(v2_next) == 9  # every v2 parent row was compared


# --- Criterion: build_rows, load window, load_tomorrow and pairing


def test_build_rows_w1_load_counts_deadlines_on_the_day_only():
    now, _ = s.build_rows(RESP, DL, 1)
    assert loads(now, "u00") == ["Low", "Med", "Med"]  # days 1, 2, 4: 0, 1, 1
    assert loads(now, "u01") == ["High", "High", "Low"]  # day 1 (twice): 2; day 2: 0


def test_build_rows_w3_load_counts_deadlines_in_day_to_day_plus_2_cut_0_1_2plus():
    now, _ = s.build_rows(RESP, DL, 3)
    assert loads(now, "u00") == ["Med", "High", "High"]  # windows 0+1+0, 1+0+1, 1+1 (term ends)
    assert loads(now, "u01") == ["High", "High", "Low"]
    assert list(now.stress) == ["Low", "Med", "High", "Med", "Low", "High"]


def test_build_rows_load_tomorrow_is_the_window_shifted_one_day():
    for w, expected in ((1, ["Med", "Med", "Low"]), (3, ["High", "High", "Low"])):
        _, nxt = s.build_rows(RESP, DL, w)
        assert list(nxt.load_tomorrow) == expected, w  # u00 day 2, u00 day 4 (after a skip), u01 day 2
        now, _ = s.build_rows(RESP, DL, w)
        later = now.drop_duplicates(["uid", "date"], keep="last").set_index(["uid", "date"]).load
        assert [later[(u, d)] for u, d in zip(nxt.uid, nxt.date)] == expected


def test_build_rows_pairs_consecutive_responses_of_the_same_student_and_never_two_students():
    _, nxt = s.build_rows(RESP, DL, 3)
    got = [tuple(r) for r in nxt[["uid", "stress_now", "stress_next"]].itertuples(index=False)]
    # u00: Low -> Med -> High; u01: day 1 ends Low (last answer), day 2 High. u00's High is never paired
    # with u01's day 1, which would be a ("High", "Low") pair.
    assert got == [("u00", "Low", "Med"), ("u00", "Med", "High"), ("u01", "Low", "High")]
    solo = pd.concat([RESP, pd.DataFrame([("u02", 1, ts(3))], columns=RESP.columns)])
    dl = pd.concat([DL, pd.DataFrame({"uid": ["u02"], **{c: [0] for c in DL.columns[1:]}})])
    _, nxt = s.build_rows(solo, dl, 3)
    assert "u02" not in set(nxt.uid)  # one response day gives no pair


def test_build_rows_at_w3_has_the_same_load_as_v2_next3_with_the_committed_cut_points():
    cuts = json.loads((TABLES / "studentlife" / "load_cuts.json").read_text())
    assert (cuts["low_max"], cuts["med_max"]) == s.LOAD_CUTS  # v2 thirds at W = 3 were exactly 0 / 1 / 2+
    v2_long = v2.next3(DL).sort_values(["uid", "date"]).reset_index(drop=True)
    v3_long = s.window_deadlines(DL, 3).sort_values(["uid", "date"]).reset_index(drop=True)
    pd.testing.assert_frame_equal(v2_long, v3_long, check_dtype=False)


def test_window_deadlines_counts_a_date_missing_from_the_file_as_no_deadline():
    dl = DL.drop(columns=["2013-04-03"])
    got = s.window_deadlines(dl, 3)
    by_day = got.set_index(["uid", "date"]).deadlines
    assert by_day[("u00", "2013-04-02")] == 2  # Apr 2-4 by date: 1 + 0 (missing) + 1, not Apr 2, 4, 5 (3)
    assert "2013-04-03" not in set(got.date)  # no row for a day the file does not list


# --- Criterion: validate_window


def synthetic(generating_w: int, students: int = 40, days: int = 40, seed: int = 0):
    """Deadlines at random; one stress answer a day that follows the load at `generating_w` 85% of the time."""
    rng = random.Random(seed)
    dates = pd.date_range("2013-04-01", periods=days, freq="D")
    dl = pd.DataFrame({"uid": [f"u{i:02d}" for i in range(students)],
                       **{d.strftime("%Y-%m-%d"): [rng.choice([0, 0, 0, 1, 1, 2]) for _ in range(students)]
                          for d in dates}})
    long = s.window_deadlines(dl, generating_w)
    long["load"] = v2.to_load(long.deadlines, s.LOAD_CUTS)
    rows = []
    for r in long.itertuples(index=False):
        stress = r.load if rng.random() < 0.85 else rng.choice(LEVELS)
        noon = datetime.fromisoformat(r.date).replace(hour=12, tzinfo=ZoneInfo(v2.TZ)).timestamp()
        rows.append((r.uid, LEVEL_OF[stress], noon))
    return pd.DataFrame(rows, columns=["uid", "level", "resp_time"]), dl


def test_validate_window_picks_w2_when_w2_generated_the_data():
    responses, dl = synthetic(2)
    losses = s.validate_window(responses, dl)
    assert list(losses) == [1, 2, 3, 5, 7]
    assert min(losses, key=losses.get) == 2


def test_validate_window_learns_on_train_students_with_alpha_1_and_scores_test_students():
    responses, dl = synthetic(2, students=20, days=15, seed=1)
    split = split_students(responses.uid).set_index("id_student").split
    now, _ = s.build_rows(responses, dl, 3)
    train, test = now[now.uid.map(split) == "train"], now[now.uid.map(split) == "test"]
    assert set(train.uid).isdisjoint(test.uid) and len(test) > 0
    n = train.groupby(["load", "stress"]).size()
    loss = 0.0
    for ld, st in zip(test.load, test.stress):
        row = n.get(ld, pd.Series(dtype=int))
        loss -= math.log((row.get(st, 0) + 1) / (row.sum() + 3))
    assert s.validate_window(responses, dl, windows=(3,)) == {3: pytest.approx(loss / len(test))}


# --- Criterion: studentlife_window.json records W = 3, not validated


def test_window_json_records_w3_with_status_default_not_validated_on_real_data():
    got = json.loads((V3_DIR / s.WINDOW_JSON).read_text())
    assert got["W"] == 3 and got["status"] == "default, not validated on real data"
    assert got["held_out_log_loss"] is None and got["windows_to_validate"] == [1, 2, 3, 5, 7]


# --- Criterion: no student id, response text or timestamp finer than the day in any output


def test_outputs_hold_only_state_and_count_columns_no_student_id_text_or_time(tmp_path):
    assert list(pd.read_csv(V3_DIR / s.NOW_CSV).columns) == ["load_now", "stress_now", "count"]
    assert list(pd.read_csv(V3_DIR / s.NEXT_CSV).columns) == ["stress_now", "load_tomorrow", "stress_next", "count"]
    assert set(json.loads((V3_DIR / s.WINDOW_JSON).read_text())) == {
        "W", "status", "windows_to_validate", "held_out_log_loss", "load_rule"}
    # End to end from row-level frames: nothing of a row reaches the files.
    now, nxt = s.build_rows(RESP, DL, 3)
    split = pd.DataFrame({"uid": ["u00", "u01"], "split": ["train", "train"]})
    s.write_count_csvs(v2.stress_counts(now, nxt, split), tmp_path)
    text = "".join((tmp_path / f).read_text() for f in (s.NOW_CSV, s.NEXT_CSV, s.WINDOW_JSON))
    for leak in ("u00", "u01", "uid", "2013", "resp_time", str(int(ts(1)))[:4], *v2.LABELS):
        assert leak not in text, leak
    assert pd.read_csv(tmp_path / s.NOW_CSV)["count"].sum() == len(now)
    assert pd.read_csv(tmp_path / s.NEXT_CSV)["count"].sum() == len(nxt)


# --- Criterion: totals and the smallest parent count quoted in the PR body


def test_train_totals_and_smallest_parent_count_quoted_in_the_pr():
    now = pd.read_csv(V3_DIR / s.NOW_CSV)
    nxt = pd.read_csv(V3_DIR / s.NEXT_CSV)
    assert now["count"].sum() == 1611 and nxt["count"].sum() == 895
    assert now.groupby("load_now")["count"].sum().min() == 421  # load med
    assert nxt.groupby(["stress_now", "load_tomorrow"])["count"].sum().min() == 63  # stress low, load med
    assert now["count"].min() == 114 and nxt["count"].min() == 8
