"""Does P(final >= t) rise with Study hours on the committed v3 tables? A committed grid answers (issue #273, #218 Q24).

Method: exact inference by variable elimination (Koller & Friedman, Probabilistic Graphical Models, ch. 9),
run by pgmpy on the grade network (`bsp_eval.network_v3`) built from the committed
`priors/tables/cpts-v3.json`. Nothing is estimated or tuned here: the tables are read, never altered, and a
fall is reported, not repaired (decision on #218 Q24: Exam standing, #10, is kept as learned).

The grid, defined by the constants below (every case is one combination, K = 3 modules, exam weight
w = 0.5, every module's difficulty observed as med):

- Study so far: low, med, high (3);
- uniform mastery on all three modules: low, med, high (3), so Overall mastery (#9) takes that level;
- Days left: le2, d3_7, gt7 (3);
- coursework bin, chosen against the middle target of 72: below = "60-63", near = "72-75", above = "85-89" (3);
- target t: 60, 72, 85 (3).

3 x 3 x 3 x 3 x 3 = 243 cases. A different grid gives a different count (the one-off grids quoted on #218
gave 96 and 84 of 243), so the count is only meaningful with this definition.

For each case P(final >= t | evidence, hours = h) is computed for h = 0..5 (the six actions). A case "falls"
when, for some h, P(h + 1) < P(h) - 1e-12; its largest drop is the greatest P(h) - P(h + 1) over h.

The same grid is also run on the previous default tables (`within_assessment`, built in memory by
`bsp_priors.publish_v3.build`, never committed) so the file shows what changed from the tables on which Q24 was
observed; the headline count is always the committed tables'.

CLI: python -m bsp_eval.monotonicity_v3 [--out eval/results/monotonicity_v3.md]
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from itertools import pairwise, product
from pathlib import Path

import numpy as np
from bsp_priors.constants_v3 import HOURS
from bsp_priors.hand_built_v3 import p_at_least
from bsp_priors.publish_v3 import build as build_cpts

from bsp_eval.demo.pipeline import CPTS_PATH
from bsp_eval.network_v3 import build_grade_network, load_cpts, query_final

K = 3
W = 0.5
MODULE_DIFFICULTY = "med"
STUDY_SO_FAR = ("low", "med", "high")
MASTERY = ("low", "med", "high")
DAYS_LEFT = ("le2", "d3_7", "gt7")
COURSEWORK = (("below", "60-63"), ("near", "72-75"), ("above", "85-89"))  # against the middle target, 72
TARGETS = (60, 72, 85)
TOL = 1e-12
PREVIOUS_VARIANT = "within_assessment"  # the previous default tables, built in memory for the comparison
DEFAULT_OUT = Path("eval/results/monotonicity_v3.md")


@dataclass(frozen=True)
class Case:
    study_so_far: str
    mastery: str
    days_left: str
    coursework: str  # "below" | "near" | "above"
    coursework_bin: str
    target: int
    p: tuple[float, ...]  # P(final >= target) at hours 0..5

    @property
    def drops(self) -> tuple[float, ...]:
        """P(h) - P(h + 1) for h = 0..4; positive means P fell."""
        return tuple(a - b for a, b in zip(self.p, self.p[1:]))

    @property
    def falls(self) -> bool:
        return any(d > TOL for d in self.drops)

    @property
    def largest_drop(self) -> float:
        return max(self.drops)

    @property
    def drop_step(self) -> int:
        """The h at which the largest drop starts (P falls from h to h + 1 hours)."""
        return self.drops.index(self.largest_drop)

    @property
    def evidence(self) -> str:
        return (f"Study so far {self.study_so_far}, mastery {self.mastery} on all {K} modules, "
                f"Days left {self.days_left}, coursework {self.coursework_bin} ({self.coursework}), t = {self.target}")


def compute(cpts: dict) -> list[Case]:
    """Every case of the grid, in a fixed order (Study so far, mastery, Days left, coursework, target)."""
    model = build_grade_network(cpts, K, W)
    cases = []
    for s, m, d, (cw, cw_bin) in product(STUDY_SO_FAR, MASTERY, DAYS_LEFT, COURSEWORK):
        evidence = {"study_so_far": s, "days_left": d, "coursework_pct": cw_bin,
                    **{f"mastery_{i}": m for i in range(1, K + 1)},
                    **{f"module_difficulty_{i}": MODULE_DIFFICULTY for i in range(1, K + 1)}}
        dists = [query_final(model, evidence, h) for h in HOURS]  # one query per hours, shared by the targets
        for t in TARGETS:
            cases.append(Case(s, m, d, cw, cw_bin, t, tuple(p_at_least(x, t) for x in dists)))
    return cases


def exam_standing_rows(cpts: dict) -> list[tuple[str, str, float, float, float, float]]:
    """#10 rows at Exam difficulty = med, for each Overall mastery and Preparation level: the mean decile,
    P(decile >= 6), P(decile >= 9) and P(decile 10). Read straight from the table."""
    t = cpts["tables"]["exam_standing"]
    v = np.asarray(t["values"], dtype=float)
    ps = t["parent_states"]
    e = ps["exam_difficulty"].index(MODULE_DIFFICULTY)
    deciles = np.asarray(t["states"], dtype=float)
    return [(m, p, float(r @ deciles), float(r[5:].sum()), float(r[8:].sum()), float(r[9]))
            for i, m in enumerate(ps["overall_mastery"]) for j, p in enumerate(ps["preparation"])
            for r in (v[i, j, e],)]


def non_monotone_in_preparation(cpts: dict) -> dict[str, list[str]]:
    """For each Overall mastery (Exam difficulty = med), what falls as Preparation goes low, med, high: "mean decile"
    when the mean is not non-decreasing, and "P(decile >= k)" for each k in 2..10 whose tail is not non-decreasing."""
    t = cpts["tables"]["exam_standing"]
    v = np.asarray(t["values"], dtype=float)
    ps = t["parent_states"]
    e = ps["exam_difficulty"].index(MODULE_DIFFICULTY)
    deciles = np.asarray(t["states"], dtype=float)
    out: dict[str, list[str]] = {}
    for i, m in enumerate(ps["overall_mastery"]):
        rows = v[i, :, e]
        bad = [] if all(b >= a - TOL for a, b in zip(rows @ deciles, (rows @ deciles)[1:])) else ["mean decile"]
        for k in range(1, rows.shape[1]):
            tail = rows[:, k:].sum(axis=1)
            if any(b < a - TOL for a, b in pairwise(tail)):
                bad.append(f"P(decile >= {k + 1})")
        out[m] = bad
    return out


def _f(x: float) -> str:
    return f"{x:.4f}"


def _summary(cases: list[Case]) -> tuple[list[Case], Case]:
    return [c for c in cases if c.falls], max(cases, key=lambda c: c.largest_drop)


def _standing_block(cpts: dict) -> list[str]:
    lines = ["| Overall mastery | Preparation | Mean decile | P(decile >= 6) | P(decile >= 9) | P(decile 10) |",
             "| --- | --- | --- | --- | --- | --- |"]
    lines += [f"| {m} | {p} | {mean:.4f} | {p6:.4f} | {p9:.4f} | {p10:.4f} |"
              for m, p, mean, p6, p9, p10 in exam_standing_rows(cpts)]
    lines += [""]
    for m, bad in non_monotone_in_preparation(cpts).items():
        lines.append(f"- Overall mastery {m}: " + (f"not non-decreasing in Preparation: {', '.join(bad)}." if bad
                                                    else "non-decreasing in Preparation in the mean and every tail."))
    return lines


def _falling_table(cases: list[Case]) -> list[str]:
    falling, _ = _summary(cases)
    if not falling:
        return ["No case falls."]
    lines = [("| Study so far | Mastery | Days left | Coursework | t | P at 0 h | 1 h | 2 h | 3 h | 4 h | 5 h "
             "| Largest drop | At step |"),
             "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for c in falling:
        lines.append(f"| {c.study_so_far} | {c.mastery} | {c.days_left} | {c.coursework_bin} ({c.coursework}) | "
                     f"{c.target} | {' | '.join(_f(x) for x in c.p)} | {c.largest_drop:.6f} | "
                     f"{c.drop_step} to {c.drop_step + 1} h |")
    return lines


def render(cases: list[Case], cpts: dict, other: tuple[list[Case], dict] | None = None) -> str:
    """The results file. `other` is the same grid on the previous (within_assessment) tables, for comparison."""
    falling, worst = _summary(cases)
    lines = [
        "# P(final >= t) against Study hours on the committed tables (issue #273, #218 Q24)",
        "",
        (f"- **{len(falling)} of {len(cases)} cases** have P(final >= t) fall somewhere between 0 and 5 hours "
        f"(some h with P(h + 1) < P(h) - {TOL:g}) on the committed `{cpts['variant']}` tables."),
        f"- **Largest single drop on the committed tables: {worst.largest_drop:.6f}**"
        + ("" if not falling else f", from {worst.p[worst.drop_step]:.6f} at {worst.drop_step} h to "
           f"{worst.p[worst.drop_step + 1]:.6f} at {worst.drop_step + 1} h ({worst.evidence})") + ".",
    ]
    if other:
        o_cases, o_cpts = other
        o_fall, o_worst = _summary(o_cases)
        lines.append(f"- On the previous default tables (`{o_cpts['variant']}`, built in memory and never committed): "
                     f"**{len(o_fall)} of {len(o_cases)} cases** fall, **largest drop {o_worst.largest_drop:.6f}**, from "
                     f"{o_worst.p[o_worst.drop_step]:.6f} at {o_worst.drop_step} h to "
                     f"{o_worst.p[o_worst.drop_step + 1]:.6f} at {o_worst.drop_step + 1} h ({o_worst.evidence}).")
    lines += [
        ("- The tables are as committed in `priors/tables/cpts-v3.json` "
        f"(`variant` = `{cpts['variant']}`, `model_version` = `{cpts['model_version']}`); nothing was altered "
        "or tuned. Regenerate with `python -m bsp_eval.monotonicity_v3`; "
        "`eval/tests/test_monotonicity_v3.py` checks that this file is that output."),
        "",
        "## The grid",
        "",
        (f"K = {K} modules, exam weight w = {W}, every module's difficulty observed as {MODULE_DIFFICULTY}. "
        "A different grid gives a different count (the one-off grids quoted on #218 gave 96 and 84 of 243)."),
        "",
        f"- Study so far: {', '.join(STUDY_SO_FAR)} ({len(STUDY_SO_FAR)})",
        f"- Uniform mastery on all {K} modules: {', '.join(MASTERY)} ({len(MASTERY)}); Overall mastery takes that level",
        f"- Days left: {', '.join(DAYS_LEFT)} ({len(DAYS_LEFT)})",
        "- Coursework bin, against the middle target of 72: "
        + ", ".join(f"{b} ({n})" for n, b in COURSEWORK) + f" ({len(COURSEWORK)})",
        f"- Target t: {', '.join(str(t) for t in TARGETS)} ({len(TARGETS)})",
        "",
        (f"Cases: {len(STUDY_SO_FAR)} x {len(MASTERY)} x {len(DAYS_LEFT)} x {len(COURSEWORK)} x {len(TARGETS)} = "
        f"{len(cases)}. P is computed for hours 0 to 5 by pgmpy variable elimination "
        "(`bsp_eval.network_v3.query_final`, `bsp_priors.hand_built_v3.p_at_least`)."),
        "",
        "## Where a fall would come from: table #10 (Exam standing) at Exam difficulty = med",
        "",
        ("Overall mastery equals the uniform mastery, and Exam difficulty is med for three med modules. Preparation "
        "rises with hours in the hand-built table #7 (checked: P(Preparation >= med) and P(Preparation = high) are "
        "non-decreasing in hours for every Study so far and Days left), so whether P(final >= t) rises with hours "
        "depends on how #10 changes with Preparation. Preparation in the counts is a VLE-click proxy from OULAD and "
        "the data are observational."),
        "",
        f"### Committed tables (`{cpts['variant']}`)",
        "",
        *_standing_block(cpts),
        "",
    ]
    if other:
        lines += [f"### Previous default tables (`{other[1]['variant']}`, in memory, never committed)", "",
                  *_standing_block(other[1]), ""]
    lines += [f"## Cases where P(final >= t) falls, committed tables ({len(falling)} of {len(cases)})", "",
              "P at hours 0 to 5, the largest drop and the hour step where it starts, one row per case.", "",
              *_falling_table(cases), ""]
    if other:
        lines += [(f"## Cases where P(final >= t) falls, previous default tables ({len(_summary(other[0])[0])} of "
                  f"{len(other[0])})"), "", ("Same columns. These tables are not shipped; the rows show the size of the "
                  "effect that Q24 described."), "", *_falling_table(other[0]), ""]
    return "\n".join(lines).rstrip("\n") + "\n"


def results_text(cpts: dict | None = None, previous: dict | None = None) -> str:
    cpts = cpts or load_cpts(CPTS_PATH)
    previous = previous or build_cpts(variant=PREVIOUS_VARIANT)
    return render(compute(cpts), cpts, (compute(previous), previous))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m bsp_eval.monotonicity_v3", description=__doc__.split("\n")[0])
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT)
    a = ap.parse_args(argv)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(results_text())
    print(f"Wrote {a.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
