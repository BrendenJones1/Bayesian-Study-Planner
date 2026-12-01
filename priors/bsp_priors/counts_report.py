"""The counts check of design-v3 (Learning the tables): data points per free parameter, per table.

Research basis: a discrete CPT has, for each parent combination, (child states - 1) free parameters;
add-one smoothed counts are only as trustworthy as the data behind each parameter (Koller & Friedman,
Probabilistic Graphical Models, ch. 17). A table passes with at least 10 data points per free parameter
(`MIN_PER_PARAMETER`); the report also flags every parent combination with no data. A flagged table is
a question for the project owner, never silently patched.

Uses the same counts as publish_v3 (`learned_inputs`, `linking_inputs`), so the report and cpts-v3.json
cannot disagree. CLI: python -m bsp_priors.counts_report [--out docs/v3-data-counts.md]
"""

import argparse
import statistics
from dataclasses import dataclass
from pathlib import Path

from bsp_priors.constants_v3 import DECILES, DIFFICULTY3, LEVELS3, LINKING_MIN_STUDENTS
from bsp_priors.linking_v3 import POOLED
from bsp_priors.publish_v3 import (
    V3,
    Learned,
    _csv,
    _train,
    count_rows,
    learned_inputs,
    linking_inputs,
)

MIN_PER_PARAMETER = 10
OUT = Path(__file__).resolve().parents[2] / "docs" / "v3-data-counts.md"


@dataclass
class Row:
    """The counts of one table: rows counted, parent combinations, free parameters, smallest combination."""

    label: str
    csv: str
    rows: float
    combos: int
    free: int
    smallest: float
    empty: int

    @property
    def per_parameter(self) -> float:
        return self.rows / self.free

    @property
    def flags(self) -> list[str]:
        out = []
        if self.per_parameter < MIN_PER_PARAMETER:
            out.append(f"{self.label}: {self.per_parameter:.1f} data points per free parameter, below {MIN_PER_PARAMETER}.")
        if self.empty:
            out.append(f"{self.label}: {self.empty} of {self.combos} parent combinations have no data.")
        return out


def measure(label: str, csv: str, lr: Learned) -> Row:
    """Rows, parent combinations, free parameters (combinations x (child states - 1)) and smallest combination."""
    totals = [sum(c.values()) for c in lr.counts.values()]
    return Row(label, csv, lr.rows, len(totals), len(totals) * (len(lr.states) - 1), min(totals),
               sum(t == 0 for t in totals))


def _fmt(x: float, decimals: int = 0) -> str:
    return f"{x:,.{decimals}f}"


def _line(r: Row) -> str:
    verdict = "FLAG" if r.flags else "pass"
    return (f"| {r.label} | `{r.csv}` | {_fmt(r.rows)} | {r.combos} | {r.free} | {_fmt(r.per_parameter, 1)} "
            f"| {_fmt(r.smallest)} | {r.empty} | {verdict} |")


HEADER = ("| Table | CSV | Rows counted | Parent combinations | Free parameters | Data points per free parameter "
          "| Smallest parent-combination count | Empty combinations | Result |\n"
          "| --- | --- | --- | --- | --- | --- | --- | --- | --- |")


def render(tables: Path = V3) -> str:
    """The text of docs/v3-data-counts.md, computed from the committed CSVs in `tables`."""
    learned = learned_inputs(tables)
    linking = linking_inputs(tables)
    exam_parents = {"overall_mastery": LEVELS3, "preparation": LEVELS3, "exam_difficulty": DIFFICULTY3}
    exam = _train(_csv(tables / "oulad_exam_standing.csv"))
    exam = exam.assign(exam_standing=exam["exam_standing"].astype(float).astype(int))
    full = Learned(exam_parents, DECILES, count_rows(exam, exam_parents, "exam_standing", DECILES))
    variables = [
        measure("#5 Module difficulty given Course difficulty", "oulad_module_difficulty.csv", learned["module_difficulty"]),
        measure("#6 Mastery given Study so far, Module difficulty", "oulad_mastery.csv", learned["mastery"]),
        measure("#10 Exam standing, as built: Overall mastery x Preparation (tied across Exam difficulty)",
                "oulad_exam_standing.csv", learned["exam_standing"]),
        measure("#10 Exam standing, full 27-row view: Overall mastery x Preparation x Exam difficulty",
                "oulad_exam_standing.csv", full),
        measure("#16 Stress now given Load now", "studentlife_stress_now_counts.csv", learned["stress_now"]),
        measure("#18 Stress next given Stress now, Load tomorrow", "studentlife_stress_next_counts.csv",
                learned["stress_next"]),
    ]
    roots = [
        measure("#1 Course difficulty (root prior, one data point per presentation)", "oulad_module_difficulty.csv",
                learned["course_difficulty"]),
        measure("#2 Study so far (root prior)", "oulad_mastery.csv", learned["study_so_far"]),
    ]
    pooled = measure("#11 Exam % given Exam standing, pooled table (one data point per student)", "ubc_linking_counts.csv",
                     linking[POOLED])
    per_course = [measure(c, "ubc_linking_counts.csv", lr) for c, lr in linking.items() if c != POOLED]
    below = [r for r in per_course if r.per_parameter < MIN_PER_PARAMETER]
    per_param = [r.per_parameter for r in per_course]
    smallest = [r.smallest for r in per_course]
    n_courses = len(_csv(tables / "ubc_course_difficulty.csv"))

    flags = [f for r in [*variables, *roots, pooled] for f in r.flags]
    course_summary = (
        f"| #11 per-course tables ({len(per_course)} courses with their own table, of {n_courses}) "
        f"| `ubc_linking_counts.csv` | {_fmt(min(r.rows for r in per_course))} to {_fmt(max(r.rows for r in per_course))} "
        f"| {per_course[0].combos} | {per_course[0].free} | {_fmt(min(per_param), 1)} to {_fmt(max(per_param), 1)} (median {_fmt(statistics.median(per_param), 1)}) "
        f"| {_fmt(min(smallest), 1)} to {_fmt(max(smallest), 1)} | 0 | {'FLAG' if below else 'pass'} |")
    if below:
        flags.append(
            f"#11 per-course tables: {len(below)} of {len(per_course)} courses with their own table are below "
            f"{MIN_PER_PARAMETER} data points per free parameter (a table needs 1,000 students for that; the "
            f"cut for having a table is {LINKING_MIN_STUDENTS} students). "
            f"{len(per_course) - len(below)} are at or above it.")
    lines = [
        "# v3 data counts",
        "",
        ("Generated by `python -m bsp_priors.counts_report` from the committed CSVs in `priors/tables/v3/`. "
         "Do not edit by hand; a test fails if this file is out of date."),
        "",
        ("Every learned table is a count of rows in one CSV, smoothed with add-one (Laplace) smoothing "
        "(`docs/design-v3.md`, Learning the tables). Rows counted are train rows for the student-level OULAD CSVs, "
        "the train counts for StudentLife, all rows for #5 (its rows are classes) and the students in the linking "
        "counts for #11. Free parameters are parent combinations x (child states - 1). A table passes with at least "
        f"{MIN_PER_PARAMETER} data points per free parameter and no parent combination without data; otherwise it is "
        "flagged below as a question, not patched."),
        "",
        "## The variables of interest (#5, #6, #10, #16, #18)",
        "",
        HEADER,
        *[_line(r) for r in variables],
        "",
        "## The linking table (#11)",
        "",
        HEADER,
        _line(pooled),
        course_summary,
        "",
        "## Root priors counted from the same CSVs (#1, #2)",
        "",
        HEADER,
        *[_line(r) for r in roots],
        "",
        "## Flagged",
        "",
        *([f"- {f}" for f in flags] or ["Nothing is flagged."]),
        "",
    ]
    return "\n".join(lines)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Write the data-points-per-parameter report")
    ap.add_argument("--out", type=Path, default=OUT)
    ap.add_argument("--tables", type=Path, default=V3, help="folder with the v3 CSVs")
    a = ap.parse_args()
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(render(a.tables))
