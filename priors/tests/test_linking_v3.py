"""Tests for linking_v3: one per acceptance criterion of issue #186, named after it."""

import itertools
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from bsp_priors import linking_v3 as lk

BINS_CSV = Path(__file__).resolve().parents[1] / "tables" / "ubc_grade_bins.csv"
# Bin midpoints: each bin is [lower edge, next edge), the last closed at 100.
EDGES = [0, 50, 55, 60, 64, 68, 72, 76, 80, 85, 90, 100]
MIDPOINTS = np.array([(a + b) / 2 for a, b in itertools.pairwise(EDGES)])


def _bins_frame(rows: list[tuple[str, int, dict[str, int], float]]) -> pd.DataFrame:
    """(course, year, {bin: students}, avg) -> the ubc_grade_bins.csv layout."""
    return pd.DataFrame([{"course": c, "year": y, "bin": b, "students": counts.get(b, 0), "avg": avg}
                         for c, y, counts, avg in rows for b in lk.BINS])


def test_criterion_1_linking_counts_is_10x11_rows_sum_to_n_over_10_columns_to_bin_counts():
    counts = [7, 3, 0, 12, 5, 9, 1, 0, 14, 6, 4]  # N = 61: decile edges fall inside bins
    n = lk.linking_counts(counts)
    assert n.shape == (10, 11)
    np.testing.assert_allclose(n.sum(axis=1), [6.1] * 10)
    np.testing.assert_allclose(n.sum(axis=0), counts)
    assert (n >= 0).all()
    # ordered by bin: decile 1 holds the 6.1 lowest students, all from <50 (7 students)
    np.testing.assert_allclose(n[0], [6.1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0])
    # decile 2 covers ranks (6.1, 12.2]: 0.9 of <50, all 3 of 50-54, 2.2 of 60-63 (fractional boundary)
    np.testing.assert_allclose(n[1], [0.9, 3, 0, 2.2, 0, 0, 0, 0, 0, 0, 0])
    # a mapping from bin name gives the same matrix
    np.testing.assert_allclose(lk.linking_counts(dict(zip(lk.BINS, counts, strict=True))), n)


def test_criterion_2_linking_table_is_laplace_smoothed_no_zero_rows_sum_to_one():
    counts = [7, 3, 0, 12, 5, 9, 1, 0, 14, 6, 4]
    p = lk.linking_table(counts)
    n = lk.linking_counts(counts)
    np.testing.assert_allclose(p, (n + 1) / (sum(counts) / 10 + 11))
    assert (p > 0).all()
    np.testing.assert_allclose(p.sum(axis=1), np.ones(10))


def _expected_percent(counts) -> np.ndarray:
    return lk.linking_table(counts) @ MIDPOINTS


def test_criterion_3_higher_deciles_never_get_a_lower_expected_percent():
    bins = pd.read_csv(BINS_CSV, dtype={"course": str, "bin": str})
    per_course = bins.pivot_table(index="course", columns="bin", values="students", aggfunc="sum")[lk.BINS]
    for course in per_course.sum(axis=1).nlargest(3).index:  # three real courses, the largest in the file
        e = _expected_percent(per_course.loc[course].to_numpy())
        assert (np.diff(e) >= -1e-12).all(), course
        assert e[-1] > e[0], course
    skewed = [500, 2, 1, 0, 0, 1, 0, 3, 40, 120, 900]  # bimodal, heavily skewed to both ends
    e = _expected_percent(skewed)
    assert (np.diff(e) >= -1e-12).all()
    assert e[-1] > e[0]


def test_criterion_4_last_five_years_pooled_courses_below_300_fall_back_and_builder_prints(tmp_path, capsys):
    assert lk.LINKING_MIN_STUDENTS == 300
    rows = [
        # BIG 100: 150 students in each of 2021 and 2022 = 300 -> own table
        ("BIG 100", 2021, {"60-63": 100, "90-100": 50}, 70.0),
        ("BIG 100", 2022, {"60-63": 100, "90-100": 50}, 70.0),
        # OLD 100: 2000 students in 2016, the sixth-latest year present -> outside the window 2018-2022
        ("OLD 100", 2016, {"<50": 2000}, 40.0),
        ("OLD 100", 2022, {"<50": 10}, 40.0),
        # SMALL 100: 299 students over 2018-2020 -> falls back to pooled
        ("SMALL 100", 2018, {"80-84": 100}, 82.0),
        ("SMALL 100", 2019, {"80-84": 100}, 82.0),
        ("SMALL 100", 2020, {"80-84": 99}, 82.0),
    ]
    path = tmp_path / "bins.csv"
    _bins_frame(rows).to_csv(path, index=False)
    out = lk.build_linking_counts(path)
    assert "1 of 3 courses" in capsys.readouterr().out
    assert sorted(out["course"].unique()) == ["BIG 100", "pooled"]
    pooled = out[out["course"] == "pooled"].pivot(index="decile", columns="bin", values="count")[lk.BINS]
    # pooled = all courses in 2018-2022 only: OLD 100's 2016 students are not in it
    expected = {"<50": 10, "60-63": 200, "80-84": 299, "90-100": 100}
    np.testing.assert_allclose(pooled.sum(axis=0).to_numpy(), [expected.get(b, 0) for b in lk.BINS])
    big = out[out["course"] == "BIG 100"].pivot(index="decile", columns="bin", values="count")[lk.BINS]
    np.testing.assert_allclose(big.to_numpy(), lk.linking_counts({"60-63": 200, "90-100": 100}))


def test_criterion_5_cli_writes_one_row_per_course_decile_and_bin(tmp_path):
    out = tmp_path / "v3" / "ubc_linking_counts.csv"
    diff = tmp_path / "v3" / "ubc_course_difficulty.csv"
    subprocess.run([sys.executable, "-m", "bsp_priors.linking_v3", "--bins", str(BINS_CSV), "--out", str(out),
                    "--difficulty-out", str(diff)], check=True, capture_output=True)
    df = pd.read_csv(out, dtype={"course": str, "bin": str})
    assert list(df.columns) == ["course", "decile", "bin", "count"]
    assert not df.duplicated(["course", "decile", "bin"]).any()
    courses = df["course"].unique()
    assert courses[0] == "pooled" and len(courses) > 1
    assert len(df) == len(courses) * 10 * 11
    assert (df.groupby("course").size() == 110).all()
    bins = pd.read_csv(BINS_CSV, dtype={"course": str, "bin": str})
    totals = bins.groupby("course")["students"].sum()
    assert set(courses) - {"pooled"} == set(totals[totals >= lk.LINKING_MIN_STUDENTS].index)
    # the committed CSV is the output of this command
    committed = Path(__file__).resolve().parents[1] / "tables" / "v3" / "ubc_linking_counts.csv"
    assert committed.read_text() == out.read_text()


def test_criterion_6_course_with_all_students_in_one_bin_gives_valid_table_with_no_zero():
    for b in range(11):
        counts = [0] * 11
        counts[b] = 450
        n = lk.linking_counts(counts)
        np.testing.assert_allclose(n[:, b], [45] * 10)
        p = lk.linking_table(counts)
        assert (p > 0).all()
        np.testing.assert_allclose(p.sum(axis=1), np.ones(10))
    p = lk.linking_table([0] * 11)  # no students at all: uniform
    np.testing.assert_allclose(p, np.full((10, 11), 1 / 11))


def test_criterion_7_course_difficulty_labels_are_thirds_of_course_minus_department_average():
    # Three departments; gap = course avg - its department's student-weighted avg.
    rows = [
        # AAA dept avg = (60*100 + 80*100)/200 = 70 -> AAA 100: -10, AAA 200: +10
        ("AAA 100", 2024, {"60-63": 100}, 60.0),
        ("AAA 200", 2024, {"80-84": 100}, 80.0),
        # BBB: 2023 avg 70 (100 students) and 2024 avg 76 (300) -> BBB 100 weighted avg 74.5;
        # BBB 200 avg 80.5 (100) -> dept (74.5*400 + 80.5*100)/500 = 75.7 -> gaps -1.2, +4.8
        ("BBB 100", 2023, {"68-71": 100}, 70.0),
        ("BBB 100", 2024, {"76-79": 300}, 76.0),
        ("BBB 200", 2024, {"80-84": 100}, 80.5),
        # CC: CC 101 avg 65 (50), CC 102 avg 75 (50) -> dept 70 -> gaps -5, +5
        ("CC 101", 2024, {"64-67": 50}, 65.0),
        ("CC 102", 2024, {"72-75": 50}, 75.0),
    ]
    labels = lk.course_difficulty_labels(_bins_frame(rows))
    assert list(labels.columns) == ["course", "course_difficulty"]
    got = dict(zip(labels["course"], labels["course_difficulty"], strict=True))
    # ranked gaps: AAA 100 -10, CC 101 -5 | BBB 100 -1.2, BBB 200 +4.8 | CC 102 +5, AAA 200 +10
    assert got == {"AAA 100": "hard", "CC 101": "hard", "BBB 100": "med", "BBB 200": "med",
                   "CC 102": "easy", "AAA 200": "easy"}
    committed = Path(__file__).resolve().parents[1] / "tables" / "v3" / "ubc_course_difficulty.csv"
    committed_labels = pd.read_csv(committed, dtype=str)
    pd.testing.assert_frame_equal(committed_labels, lk.course_difficulty_labels(
        pd.read_csv(BINS_CSV, dtype={"course": str, "bin": str})))


@pytest.mark.parametrize("bad", [[1] * 10, [1] * 12])
def test_linking_counts_rejects_wrong_number_of_bins(bad):
    with pytest.raises(ValueError):
        lk.linking_counts(bad)
