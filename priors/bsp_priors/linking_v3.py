"""Linking table #11, P(Exam % bin | Exam standing decile), and Course difficulty labels (#1 evidence).

Research basis: equipercentile linking (Kolen & Brennan, Test Equating, Scaling, and Linking). A class
standing learned in OULAD (a decile, 1 = lowest) is matched to the percent bin that the same rank earns in
a UBCO course, so raw scores never cross datasets (CLAUDE.md 5c). Design: docs/design-v3.md, Learning the
tables, "#11 Linking".

Limitation, stated honestly: the table links exam standing to the course's FINAL-grade distribution
from UBC Grades (PAIR), because exam-score distributions are not public. It therefore assumes a student's
rank on the exam maps to the grade at the same rank of the final-grade distribution.

Input: the committed priors/tables/ubc_grade_bins.csv (course, year, bin, students, avg).
CLI: python -m bsp_priors.linking_v3 --bins priors/tables/ubc_grade_bins.csv
         --out priors/tables/v3/ubc_linking_counts.csv
         --difficulty-out priors/tables/v3/ubc_course_difficulty.csv
"""

import argparse
from collections.abc import Mapping, Sequence
from pathlib import Path

import numpy as np
import pandas as pd

from bsp_priors.ingest_ubcgrades import BINS as _BIN_EDGES

BINS = list(_BIN_EDGES)  # the 11 PAIR bin names as the CSV writes them, lowest percent first
DECILES = list(range(1, 11))  # 1 = lowest tenth of the class
ALPHA = 1.0  # Laplace, invariant 5a
# A course gets its own table only with this many students in the pooled years (30 per decile); with
# 11 pseudo-counts per decile, smoothing is then at most 11/41 of each row (design-v3, #11 Linking).
LINKING_MIN_STUDENTS = 300
POOLED = "pooled"  # course value of the all-courses default block
DIFFICULTY_STATES = ["hard", "med", "easy"]  # thirds of (course avg - department avg), lowest first


def _as_counts(bin_counts: Sequence[float] | Mapping[str, float]) -> np.ndarray:
    if isinstance(bin_counts, Mapping):
        bin_counts = [bin_counts.get(b, 0) for b in BINS]
    counts = np.asarray(bin_counts, dtype=float)
    if counts.shape != (len(BINS),):
        raise ValueError(f"expected {len(BINS)} bin counts, got shape {counts.shape}")
    return counts


def linking_counts(bin_counts: Sequence[float] | Mapping[str, float]) -> np.ndarray:
    """n(decile, bin): a 10 x 11 matrix of students per (exam standing decile, percent bin).

    Equipercentile linking (Kolen & Brennan, Test Equating, Scaling, and Linking): students are ordered
    by bin, lowest first, and bin b occupies ranks (C_b-1, C_b] of the N students (C = cumulative count).
    Decile d covers ranks ((d-1)N/10, dN/10]; n(d, b) is the overlap of the two intervals, so a bin that
    straddles a decile boundary is split in proportion. Rows sum to N/10, columns to the bin counts.
    bin_counts is 11 counts in BINS order, or a mapping from bin name to count.
    """
    counts = _as_counts(bin_counts)
    n = counts.sum()
    hi_b = np.cumsum(counts)
    lo_b = hi_b - counts
    d = np.array(DECILES, dtype=float)[:, None]
    lo_d, hi_d = (d - 1) * n / 10, d * n / 10
    return np.clip(np.minimum(hi_d, hi_b) - np.maximum(lo_d, lo_b), 0.0, None)


def linking_table(bin_counts: Sequence[float] | Mapping[str, float]) -> np.ndarray:
    """P(bin | decile) = (n(d, b) + 1) / (N/10 + 11): Laplace-smoothed linking counts (invariant 5a).

    Equipercentile linking (Kolen & Brennan, Test Equating, Scaling, and Linking) on the course's
    final-grade distribution. Every entry is above zero and every row sums to 1, even when N = 0.
    """
    n = linking_counts(bin_counts)
    return (n + ALPHA) / (n.sum(axis=1, keepdims=True) + ALPHA * len(BINS))


def _last_years(bins: pd.DataFrame, years: int) -> pd.DataFrame:
    """Rows from the last `years` distinct years present in the file."""
    keep = sorted(bins["year"].unique())[-years:]
    return bins[bins["year"].isin(keep)]


def _read_bins(bins_csv: Path) -> pd.DataFrame:
    bins = pd.read_csv(bins_csv, dtype={"course": str, "bin": str})
    order = list(dict.fromkeys(bins["bin"]))
    if order != BINS:
        raise ValueError(f"bins in {bins_csv} are {order}, expected {BINS}")
    return bins


def _block(course: str, counts: np.ndarray) -> pd.DataFrame:
    n = linking_counts(counts)
    return pd.DataFrame({"course": course, "decile": np.repeat(DECILES, len(BINS)),
                         "bin": BINS * len(DECILES), "count": n.ravel()})


def build_linking_counts(bins_csv: Path, years: int = 5, min_students: int = LINKING_MIN_STUDENTS) -> pd.DataFrame:
    """Rows (course, decile, bin, count): the pooled block, then one block per qualifying course.

    Students are summed per course and bin over the last `years` years in the file. A course with at
    least `min_students` students gets its own block; every other course uses the `pooled` block (all
    courses, same years). count is n(decile, bin) from linking_counts, before smoothing. Prints how many
    courses qualify.
    """
    bins = _last_years(_read_bins(bins_csv), years)
    per_course = bins.pivot_table(index="course", columns="bin", values="students", aggfunc="sum",
                                  fill_value=0)[BINS]
    totals = per_course.sum(axis=1)
    qualifying = per_course[totals >= min_students]
    print(f"linking: {len(qualifying)} of {len(per_course)} courses have >= {min_students} students "
          f"in {[int(y) for y in sorted(bins['year'].unique())]}; the rest use the pooled table ({int(totals.sum())} students)")
    blocks = [_block(POOLED, per_course.sum(axis=0).to_numpy())]
    blocks += [_block(course, row.to_numpy()) for course, row in qualifying.iterrows()]
    return pd.concat(blocks, ignore_index=True)


def course_difficulty_labels(bins_df: pd.DataFrame, years: int = 5) -> pd.DataFrame:
    """Course difficulty (#1 evidence) per course: columns course, course_difficulty.

    A course's student-weighted average grade over the last `years` years, minus its department's
    (subject code: the letters before the number) student-weighted average over the same years, is
    ranked across all courses and cut into thirds by rank (ties broken by course code): lowest third
    `hard`, middle `med`, highest `easy`. Relative difficulty within the same school, never raw scores
    across datasets (CLAUDE.md 5c).
    """
    bins = _last_years(bins_df, years)
    cy = bins.groupby(["course", "year"]).agg(students=("students", "sum"), avg=("avg", "first")).reset_index()
    cy["dept"] = cy["course"].str.extract(r"^([A-Za-z]+)", expand=False)
    cy["points"] = cy["avg"] * cy["students"]
    course = cy.groupby("course").agg(dept=("dept", "first"), points=("points", "sum"), students=("students", "sum"))
    dept = course.groupby("dept")[["points", "students"]].sum()
    gap = course["points"] / course["students"] - (dept["points"] / dept["students"]).reindex(course["dept"]).to_numpy()
    ranked = gap.rename("gap").reset_index().sort_values(["gap", "course"], kind="stable").reset_index(drop=True)
    third = np.arange(len(ranked)) * 3 // len(ranked)
    ranked["course_difficulty"] = [DIFFICULTY_STATES[t] for t in third]
    return ranked.sort_values("course")[["course", "course_difficulty"]].reset_index(drop=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="UBC Grades linking counts (#11) and course difficulty labels (#1)")
    ap.add_argument("--bins", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--difficulty-out", type=Path)
    ap.add_argument("--years", type=int, default=5)
    a = ap.parse_args()
    a.out.parent.mkdir(parents=True, exist_ok=True)
    build_linking_counts(a.bins, a.years).to_csv(a.out, index=False, float_format="%.10g", lineterminator="\n")
    if a.difficulty_out:
        a.difficulty_out.parent.mkdir(parents=True, exist_ok=True)
        course_difficulty_labels(_read_bins(a.bins), a.years).to_csv(a.difficulty_out, index=False, lineterminator="\n")
