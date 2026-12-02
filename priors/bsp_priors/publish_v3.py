"""Learn every v3 table by Laplace counting and write cpts-v3.json (design-v3, Learning the tables).

Research basis: Laplace (add-alpha) smoothing, P(x | u) = (N(x, u) + a) / (N(u) + a |X|) with a = 1
(Manning, Raghavan & Schutze, Introduction to Information Retrieval, ch. 13); counting CPTs for
discrete Bayesian networks (Koller & Friedman, Probabilistic Graphical Models, ch. 17). The linking
table #11 is the equipercentile linking of Kolen & Brennan, Test Equating, Scaling, and Linking, with
the same smoothing. The counting is `fit.smooth`; this module only reads the committed CSVs of
`priors/tables/v3/`, assembles the tables in the schema of design-v3 and copies the hand-built tables
and constants from `hand_built_v3` and `constants_v3` (it types no probability and no assumed number).

CLI: python -m bsp_priors.publish_v3 --out priors/tables/cpts-v3.json [--variant course_relative|within_assessment]
The default variant is `course_relative` (`constants_v3.MASTERY_RANK_SCOPE`; Brenden, issue #218 Q1 and Q2,
Dec 2): Mastery is ranked among all the presentation's non-exam scores, and Exam standing is counted from
the proxy CSV (every assessment as an exam) on all 27 parent combinations. `within_assessment` is the
previous default (Mastery ranked within its own assessment; Exam standing from the six real exams, tied
across Exam difficulty), kept so it can be rebuilt for comparison. It is never the committed cpts-v3.json.
"""

import argparse
import itertools
import json
from collections import Counter
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd

from bsp_priors import constants_v3 as constants
from bsp_priors.constants_v3 import (
    DAYS_LEFT,
    DECILES,
    DIFFICULTY3,
    HOURS,
    LEVELS3,
    PCT_BINS,
)
from bsp_priors.fit import ALPHA, smooth
from bsp_priors.hand_built_v3 import (
    load_tomorrow_table,
    preparation_table,
    study_hours_prior,
)
from bsp_priors.linking_v3 import POOLED, _last_years, _read_bins

MODEL_VERSION = "3.0.0"
TABLES = Path(__file__).resolve().parents[1] / "tables"
V3 = TABLES / "v3"
BINS_CSV = TABLES / "ubc_grade_bins.csv"
LINKING_YEARS = 5  # the pooled years of linking_v3.build_linking_counts and course_difficulty_labels
VARIANTS = ("course_relative", "within_assessment")
DEFAULT_VARIANT = constants.MASTERY_RANK_SCOPE  # the committed cpts-v3.json

Counts = dict[tuple, Counter]  # parent combination -> N(x, u) per child state


@dataclass
class Learned:
    """One table to be learned: its parents (name -> states), child states and counts N(x, u)."""

    parents: dict[str, list]
    states: list
    counts: Counts

    @property
    def rows(self) -> float:
        """Data points counted."""
        return sum(sum(c.values()) for c in self.counts.values())


# --- counting -------------------------------------------------------------------------------------


def count_rows(df: pd.DataFrame, parents: dict[str, list], child: str, states: list,
               weight: str | None = None) -> Counts:
    """N(x, u): rows (or the sum of `weight`) per parent combination u and child state x.

    Every combination of the given parent states is present, with zeros where no row falls. A value
    outside the given states raises, so a typo in a CSV cannot silently drop data points.
    """
    out: Counts = {u: Counter() for u in itertools.product(*parents.values())}
    cols = [*parents, child]
    grouped = df.groupby(cols).size() if weight is None else df.groupby(cols)[weight].sum()
    for key, n in grouped.items():
        *u, x = key if isinstance(key, tuple) else (key,)
        u = tuple(v.item() if hasattr(v, "item") else v for v in u)
        x = x.item() if hasattr(x, "item") else x
        if u not in out or x not in states:
            raise ValueError(f"unexpected state in {cols}: {u} -> {x}")
        out[u][x] += n.item() if hasattr(n, "item") else n
    return out


def nest(parent_states: Sequence[Sequence], leaf: Callable[[tuple], list]) -> list:
    """Nested list indexed by the parents in order; leaf(u) is the list over the child states."""
    def go(prefix: tuple, rest: Sequence[Sequence]):
        return leaf(prefix) if not rest else [go((*prefix, s), rest[1:]) for s in rest[0]]
    return go((), list(parent_states))


def values_and_counts(learned: Learned) -> tuple[list, list]:
    """Laplace-smoothed P(x | u) (fit.smooth, alpha = 1) and the raw N(x, u), both nested."""
    ps = list(learned.parents.values())
    return (nest(ps, lambda u: smooth(learned.counts[u], learned.states, ALPHA)),
            nest(ps, lambda u: [learned.counts[u][x] for x in learned.states]))


def _csv(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, dtype={"course": str, "bin": str}, keep_default_na=False)


def _train(df: pd.DataFrame) -> pd.DataFrame:
    return df[df["split"] == "train"]


def learned_inputs(tables: Path = V3, variant: str = DEFAULT_VARIANT) -> dict[str, Learned]:
    """The five variables of interest plus the two counted root priors, counted from their CSVs.

    Student-level OULAD CSVs are counted on their `train` rows. #5 has no split column: its rows are
    classes. Roots: #1 is counted over the presentations (one data point per class, whatever its
    number of assessments) and #2 over the train rows of the #6 CSV.
    """
    if variant not in VARIANTS:
        raise ValueError(f"variant must be one of {VARIANTS}")
    course_relative = variant == "course_relative"
    classes = _csv(tables / "oulad_module_difficulty.csv")
    mastery = _train(_csv(tables / "oulad_mastery.csv"))
    exam = _train(_csv(tables / ("oulad_exam_standing_proxy.csv" if course_relative else "oulad_exam_standing.csv")))
    exam = exam.assign(exam_standing=exam["exam_standing"].astype(float).astype(int))
    if course_relative:
        mastery = mastery.assign(mastery=mastery["mastery_course"])
    presentations = classes.drop_duplicates(["code_module", "code_presentation", "course_difficulty"])
    if presentations.duplicated(["code_module", "code_presentation"]).any():
        raise ValueError("a presentation has more than one course_difficulty in oulad_module_difficulty.csv")
    exam_parents = {"overall_mastery": LEVELS3, "preparation": LEVELS3}
    if course_relative:
        exam_parents["exam_difficulty"] = DIFFICULTY3
    now = _csv(tables / "studentlife_stress_now_counts.csv")
    nxt = _csv(tables / "studentlife_stress_next_counts.csv")
    return {
        "course_difficulty": Learned({}, DIFFICULTY3, count_rows(presentations, {}, "course_difficulty", DIFFICULTY3)),
        "study_so_far": Learned({}, LEVELS3, count_rows(mastery, {}, "study_so_far", LEVELS3)),
        "module_difficulty": Learned({"course_difficulty": DIFFICULTY3}, DIFFICULTY3,
                                     count_rows(classes, {"course_difficulty": DIFFICULTY3}, "module_difficulty",
                                                DIFFICULTY3)),
        "mastery": Learned({"study_so_far": LEVELS3, "module_difficulty": DIFFICULTY3}, LEVELS3,
                           count_rows(mastery, {"study_so_far": LEVELS3, "module_difficulty": DIFFICULTY3}, "mastery",
                                      LEVELS3)),
        "exam_standing": Learned(exam_parents, DECILES, count_rows(exam, exam_parents, "exam_standing", DECILES)),
        "stress_now": Learned({"load_now": LEVELS3}, LEVELS3,
                              count_rows(now, {"load_now": LEVELS3}, "stress_now", LEVELS3, weight="count")),
        "stress_next": Learned({"stress_now": LEVELS3, "load_tomorrow": LEVELS3}, LEVELS3,
                               count_rows(nxt, {"stress_now": LEVELS3, "load_tomorrow": LEVELS3}, "stress_next",
                                          LEVELS3, weight="count")),
    }


def linking_inputs(tables: Path = V3) -> dict[str, Learned]:
    """#11 counts n(decile, bin) per course, from ubc_linking_counts.csv; the pooled block is `pooled`."""
    df = _csv(tables / "ubc_linking_counts.csv")
    return {course: Learned({"exam_standing": DECILES}, PCT_BINS,
                            count_rows(block.rename(columns={"decile": "exam_standing"}),
                                       {"exam_standing": DECILES}, "bin", PCT_BINS, weight="count"))
            for course, block in df.groupby("course", sort=True)}


# --- explanations ---------------------------------------------------------------------------------


def _n(x: float) -> str:
    return f"{x:,.0f}"


def _explanations(learned: dict[str, Learned], variant: str, n_qualifying: int, n_courses: int) -> dict[str, str]:
    course_relative = variant == "course_relative"
    window = constants.LOAD_WINDOW_DAYS
    mastery_scope = ("ranked among all the non-exam assessment scores of its presentation, so a hard module lowers "
                     "mastery" if course_relative else "ranked within its own assessment (the within_assessment variant)")
    return {
        "course_difficulty": (
            "Prior on Course difficulty (easy, med, hard), used when the course is not in the UBC file. Each "
            "parameter is the chance of one difficulty level. It is counted over the OULAD module presentations "
            f"({_n(learned['course_difficulty'].rows)} classes, one data point each) and smoothed by adding one to "
            "each count. The levels are thirds of the presentations by construction, so the prior is close to uniform."),
        "study_so_far": (
            "Prior on Study so far (low, med, high), used only when Study so far is not observed. Each parameter is "
            "the chance of one level. It is counted over the train rows of the OULAD mastery CSV "
            f"({_n(learned['study_so_far'].rows)} student-assessment rows) and smoothed by adding one to each count. "
            "The levels are thirds of each student's VLE clicks within the presentation, so the prior is close to uniform."),
        "days_left": (
            "Prior on Days left (<=2, 3-7, >7 days to the exam). Uniform and never used: Days left is always "
            "observed, from the exam date and today's date, so the prior cancels in every query."),
        "study_hours": (
            "Prior on Study hours (0 to 5). Study hours is a root random variable with a uniform prior, one sixth "
            "each, hand-built. The decision layer, outside the network, sets it as evidence to each of 0 to 5 hours "
            "in turn, so the prior never affects an answer."),
        "module_difficulty": (
            "P(Module difficulty | Course difficulty): how hard a single module is, given how hard the whole course "
            "is. Each parameter is the chance of easy, med or hard for one course-difficulty level (3 x 2 = 6 free "
            "parameters). It is counted over every scored non-exam assessment of the OULAD presentations "
            f"({_n(learned['module_difficulty'].rows)} assessments, one data point each), where an assessment is "
            f"easy or hard if its class mean is more than {constants.MODULE_DIFFICULTY_POINTS} points above or "
            "below the presentation's mean, and smoothed by adding one to each count. One table is shared by every "
            "module of an exam."),
        "mastery": (
            "P(Mastery | Study so far, Module difficulty): the student's class standing (low, med, high third) on "
            "one module, given how much they had studied before it and how hard the module was. Each parameter is "
            "the chance of one standing for one combination of the two parents (9 x 2 = 18 free parameters). It is "
            f"counted over the train students' non-exam scores ({_n(learned['mastery'].rows)} rows), each score "
            f"{mastery_scope} within its presentation, and smoothed by adding one to each count. One table is "
            "shared by every module of an exam."),
        "preparation": (
            "P(Preparation | Study so far, Study hours, Days left): hand-built, not learned, because OULAD has no "
            "study hours. A latent preparation score starts at PREP_BASE per level of Study so far and adds up to "
            "PREP_GAIN levels from the day's hours, with each extra hour worth PREP_DIMINISH of the one before and "
            "the same hours worth more with more days left (PREP_SPACING). The score is split between the two "
            "nearest levels. The assumed numbers are in the constants block, each with a sensitivity check."),
        "exam_standing": (
            "P(Exam standing | Overall mastery, Preparation, Exam difficulty): the decile (1 lowest, 10 highest) of "
             "the exam score within the class. Each parameter is the chance of one decile for one parent "
             "combination (27 x 9 = 243 free parameters). It is counted on all 27 parent combinations from the "
             "proxy CSV, which treats every scored non-exam assessment of an OULAD presentation as an exam "
             f"({_n(learned['exam_standing'].rows)} train rows): the decile is the score's rank among all the "
             "presentation's non-exam scores, Overall mastery is the mean of the student's earlier mastery levels "
             "(ranked the same way), Preparation is the third of the VLE clicks in the 14 days before it, and Exam "
             "difficulty is the assessment's own module difficulty. Smoothed by adding one to each count. Only six "
             "OULAD presentations have exam scores, all of difficulty med, so exam behaviour is approximated by "
             "assessment behaviour. Preparation is a proxy: VLE clicks, not study hours."
             if course_relative else
             "P(Exam standing | Overall mastery, Preparation, Exam difficulty): the decile (1 lowest, 10 highest) of "
             "the exam score within the class. Within_assessment variant: it is counted on Overall mastery and "
             "Preparation only, over the "
             f"train students' final exams ({_n(learned['exam_standing'].rows)} rows; 9 x 9 = 81 free parameters), "
             "and the same smoothed column is copied to every Exam difficulty level. Reason: all six OULAD exams "
             "have difficulty med, so the other 18 of the 27 parent combinations have no data, and the real exams "
             "have one difficulty level; the edge from Exam difficulty stays in the network but changes nothing. "
             "The counts are repeated for the three levels so that they reproduce the "
             "values. Preparation is a proxy: VLE clicks in the 14 days before the exam, not study hours."),
        "exam_pct": (
            "P(Exam % bin | Exam standing): the percent bin of the exam given the student's decile in the class, "
            "from equipercentile linking of the UBCO final-grade distributions (11 bins x 10 deciles; 10 x 10 = 100 "
            "free parameters per table). Students of a course are ordered by bin and cut into ten deciles of N/10 "
            "students; a bin that straddles a boundary is split in proportion; each row is smoothed as "
            "(n + 1) / (N/10 + 11). The table under `values` pools all courses; "
            f"{n_qualifying} of {n_courses} courses have at least {constants.LINKING_MIN_STUDENTS} students in "
            "2021 to 2025 and carry their own table under `by_course`; every other course uses the pooled table. "
            "Exam-score distributions are not public, so the final-grade distribution stands in for the exam's."),
        "coursework_pct": (
            "Prior on Coursework % (11 percent bins). Uniform and never used: Coursework % is always observed, "
            "from the grades already in Canvas, so the prior cancels in every query."),
        "load_now": (
            "Prior on Load now (low, med, high). Uniform and never used: Load now is always observed, as the count "
            f"of Canvas deadlines in the {window}-day window starting today (0 low, 1 med, 2 or more high)."),
        "base_load_tomorrow": (
            "Prior on Base load tomorrow (low, med, high). Uniform and never used: it is always observed, as the "
            f"count of Canvas deadlines in the {window}-day window starting tomorrow, before today's study."),
        "stress_now": (
            "P(Stress now | Load now): how stressed a student reports being (low, med, high) given the deadline "
            f"load of that day (6 free parameters). Counted from StudentLife stress responses of the train "
            f"students ({_n(learned['stress_now'].rows)} responses) at a deadline window of W = {window} days, "
            "and smoothed by adding one to each count. The window is a default that has not been validated on "
            "real data."),
        "load_tomorrow": (
            "P(Load tomorrow | Base load tomorrow, Study hours, Days left): hand-built, not learned. Studying moves "
            "tomorrow's load up one level with probability min(1, THETA x hours x CRAM), where CRAM is larger "
            "the closer the exam is; the load stays put otherwise, and high stays high. The study effect on load "
            "is assumed, not measured; THETA and CRAM are in the constants block, each with a sensitivity check."),
        "stress_next": (
            "P(Stress next | Stress now, Load tomorrow): tomorrow's reported stress (low, med, high) given today's "
            "stress and tomorrow's deadline load (9 x 2 = 18 free parameters). Counted from pairs of consecutive "
            f"response days of the same train student in StudentLife ({_n(learned['stress_next'].rows)} pairs) at "
            f"W = {window} days, and smoothed by adding one to each count. The window is a default that has not "
            "been validated on real data."),
    }


# --- assembling cpts-v3.json ----------------------------------------------------------------------

_SOURCE = {"course_difficulty": "OULAD", "study_so_far": "OULAD", "module_difficulty": "OULAD", "mastery": "OULAD",
           "exam_standing": "OULAD", "stress_now": "StudentLife", "stress_next": "StudentLife"}
_NODE = {"course_difficulty": 1, "study_so_far": 2, "days_left": 3, "study_hours": 4, "module_difficulty": 5,
         "mastery": 6, "preparation": 7, "exam_standing": 10, "exam_pct": 11, "coursework_pct": 13, "load_now": 14,
         "base_load_tomorrow": 15, "stress_now": 16, "load_tomorrow": 17, "stress_next": 18}
_DETERMINISTIC = {
    "exam_difficulty": "#8: floor(mean of the module difficulty levels D_1..D_K + 0.5), round half up; "
                       "bsp_priors.hand_built_v3.exam_difficulty_table(K)",
    "overall_mastery": "#9: floor(coverage-weighted mean of the mastery levels M_1..M_K + 0.5), round half up, "
                       "equal weights when coverage is unknown; bsp_priors.hand_built_v3.overall_mastery_table(K, weights)",
    "final_pct": "#12: P(final bin | coursework bin, exam bin) with coursework and exam uniform within their bins "
                 "and independent, final = (1 - w) * C + w * E; bsp_priors.hand_built_v3.final_pct_table(w)",
}


def _entry(name: str, kind: str, parents: dict[str, list], states: list, values: list, source: str,
           explanation: str, counts: list | None = None) -> dict:
    entry = {"node": _NODE[name], "kind": kind, "parents": list(parents), "parent_states": parents,
             "states": states, "values": values}
    if counts is not None:
        entry["counts"] = counts
    entry["source"] = source
    entry["explanation"] = explanation
    return entry


def _tie(table: list) -> list:
    """[overall_mastery][preparation] -> column becomes [overall_mastery][preparation][Exam difficulty] -> column."""
    return [[[list(column) for _ in DIFFICULTY3] for column in row] for row in table]


def _uniform(states: list) -> list:
    return [1.0 / len(states)] * len(states)


def build(tables: Path = V3, bins_csv: Path = BINS_CSV, variant: str = DEFAULT_VARIANT,
          built_at: str | None = None) -> dict:
    """Assemble cpts-v3.json from the committed CSVs of `tables` and the UBC grade bins."""
    learned = learned_inputs(tables, variant)
    linking = linking_inputs(tables)
    by_course = {c: lk for c, lk in linking.items() if c != POOLED}
    difficulty = _csv(tables / "ubc_course_difficulty.csv")
    bins = _last_years(_read_bins(bins_csv), LINKING_YEARS)
    students = bins.groupby("course")["students"].sum()
    text = _explanations(learned, variant, len(by_course), len(difficulty))
    window = json.loads((tables / "studentlife_window.json").read_text())["W"]
    if window != constants.LOAD_WINDOW_DAYS:
        raise ValueError(f"the stress CSVs use W = {window}, constants_v3.LOAD_WINDOW_DAYS is {constants.LOAD_WINDOW_DAYS}")

    out: dict = {}
    for name, lr in learned.items():
        values, counts = values_and_counts(lr)
        parents = lr.parents
        if name == "exam_standing" and "exam_difficulty" not in parents:
            # Counted on (overall_mastery, preparation); the same column serves every Exam difficulty level.
            parents = {**parents, "exam_difficulty": DIFFICULTY3}
            values, counts = _tie(values), _tie(counts)
        out[name] = _entry(name, "learned", parents, lr.states, values, _SOURCE[name], text[name], counts)
    out["days_left"] = _entry("days_left", "prior", {}, DAYS_LEFT, _uniform(DAYS_LEFT), "hand-built", text["days_left"])
    out["coursework_pct"] = _entry("coursework_pct", "prior", {}, PCT_BINS, _uniform(PCT_BINS), "hand-built",
                                   text["coursework_pct"])
    for name in ("load_now", "base_load_tomorrow"):
        out[name] = _entry(name, "prior", {}, LEVELS3, _uniform(LEVELS3), "hand-built", text[name])
    out["study_hours"] = _entry("study_hours", "hand_built", {}, HOURS, study_hours_prior().tolist(), "hand-built",
                                text["study_hours"])
    out["preparation"] = _entry("preparation", "hand_built",
                                {"study_so_far": LEVELS3, "study_hours": HOURS, "days_left": DAYS_LEFT}, LEVELS3,
                                preparation_table().tolist(), "hand-built", text["preparation"])
    out["load_tomorrow"] = _entry("load_tomorrow", "hand_built",
                                  {"base_load_tomorrow": LEVELS3, "study_hours": HOURS, "days_left": DAYS_LEFT}, LEVELS3,
                                  load_tomorrow_table().tolist(), "hand-built", text["load_tomorrow"])

    pooled_values, pooled_counts = values_and_counts(linking[POOLED])
    out["exam_pct"] = _entry("exam_pct", "linking", {"exam_standing": DECILES}, PCT_BINS, pooled_values, "UBC Grades",
                             text["exam_pct"], pooled_counts)
    out["exam_pct"]["by_course"] = {c: dict(zip(("values", "counts"), values_and_counts(lk), strict=True))
                                    for c, lk in by_course.items()}
    return {
        "model_version": MODEL_VERSION,
        "built_at": built_at or datetime.now(UTC).isoformat(timespec="seconds"),
        "alpha": ALPHA,
        "variant": variant,
        # MASTERY_RANK_SCOPE names the variant, so a within_assessment build says so (issue #270 review)
        "constants": {name: variant if name == "MASTERY_RANK_SCOPE" else getattr(constants, name)
                      for name in constants.ASSUMED_CONSTANTS},
        "cut_points": {
            "load_deadlines_window_days": constants.LOAD_WINDOW_DAYS,
            "load": constants.LOAD_CUTS,
            "module_difficulty_points": constants.MODULE_DIFFICULTY_POINTS,
            "study_spacing_days_per_week": constants.STUDY_SPACING_CUTS,
        },
        "courses": {r.course: {"course_difficulty": r.course_difficulty, "students": int(students[r.course])}
                    for r in difficulty.itertuples()},
        "deterministic": _DETERMINISTIC,
        "tables": {name: out[name] for name in sorted(out, key=lambda n: _NODE[n])},
    }


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Write cpts-v3.json from the committed v3 CSVs")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--variant", choices=VARIANTS, default=DEFAULT_VARIANT)
    ap.add_argument("--tables", type=Path, default=V3, help="folder with the v3 CSVs")
    ap.add_argument("--bins", type=Path, default=BINS_CSV, help="ubc_grade_bins.csv")
    a = ap.parse_args()
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(build(a.tables, a.bins, a.variant), separators=(",", ":")) + "\n")
