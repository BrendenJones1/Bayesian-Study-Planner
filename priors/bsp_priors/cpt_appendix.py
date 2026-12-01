"""The CPT appendix of the report: every v3 table, with an explanation of its parameters.

Reads the published tables (`priors/tables/cpts-v3.json`) and writes `docs/report/cpt-appendix.md`, one
section per node #1 to #18. Nothing is estimated here: the probabilities and counts are the ones in the
JSON, the deterministic excerpts come from the generators in `hand_built_v3`, and data points per free
parameter come from `counts_report.measure`, the function behind `docs/v3-data-counts.md`.

Basis: the course project asks to "handcraft the model variables and CPTs clearly with an explanation of
the parameters" and, for learned tables, to document the data source, the CSV and the smoothing. Laplace
(add-one) smoothing, P(x | u) = (N(x, u) + 1) / (N(u) + |X|): Manning, Raghavan and Schutze, Introduction
to Information Retrieval, section 13.2; Koller and Friedman, Probabilistic Graphical Models, ch. 17.
Design: docs/design-v3.md, Grade network, Stress network, Learning the tables, Decision layer.

The output is a pure function of the JSON, so it is deterministic (no timestamp). CLI:
python -m bsp_priors.cpt_appendix --cpts priors/tables/cpts-v3.json --out docs/report/cpt-appendix.md
"""

import argparse
import itertools
import json
import re
import statistics
from collections import Counter
from collections.abc import Sequence
from pathlib import Path

from bsp_priors.constants_v3 import DIFFICULTY3, HOURS, LEVELS3, PCT_BINS
from bsp_priors.counts_report import MIN_PER_PARAMETER, Row, measure
from bsp_priors.hand_built_v3 import (
    exam_difficulty_table,
    final_pct_table,
    overall_mastery_table,
)
from bsp_priors.publish_v3 import Learned

ROOT = Path(__file__).resolve().parents[2]
CPTS = ROOT / "priors" / "tables" / "cpts-v3.json"
OUT = ROOT / "docs" / "report" / "cpt-appendix.md"

K_EXCERPT = 3  # the deterministic excerpts of #8 and #9: K = 3, the smallest exam (27 rows)
W_EXCERPT = 0.4  # the exam weight of the worked slice of #12
SLICE_BINS = ["60-63", "72-75", "85-89"]  # coursework and exam bins of the #12 slice

# --- Node facts --------------------------------------------------------------------------------------

# Table key in cpts-v3.json -> (node number, name). #8, #9 and #12 are not stored in the JSON.
NODES: dict[str, tuple[int, str]] = {
    "course_difficulty": (1, "Course difficulty"),
    "study_so_far": (2, "Study so far"),
    "days_left": (3, "Days left"),
    "study_hours": (4, "Study hours"),
    "module_difficulty": (5, "Module difficulty Dᵢ"),
    "mastery": (6, "Mastery Mᵢ"),
    "preparation": (7, "Preparation"),
    "exam_difficulty": (8, "Exam difficulty"),
    "overall_mastery": (9, "Overall mastery"),
    "exam_standing": (10, "Exam standing"),
    "exam_pct": (11, "Exam %"),
    "final_pct": (12, "Final %"),
    "coursework_pct": (13, "Coursework %"),
    "load_now": (14, "Load now"),
    "base_load_tomorrow": (15, "Base load tomorrow"),
    "stress_now": (16, "Stress now"),
    "load_tomorrow": (17, "Load tomorrow"),
    "stress_next": (18, "Stress next"),
}
BY_NUMBER = {num: key for key, (num, _) in NODES.items()}
FIVE = ("module_difficulty", "mastery", "exam_standing", "stress_now", "stress_next")  # variables of interest
DETERMINISTIC = ("exam_difficulty", "overall_mastery", "final_pct")
DAYS_TEXT = {"le2": "2 days or fewer", "d3_7": "3 to 7 days", "gt7": "more than 7 days"}

# Facts about the three deterministic nodes, which are not in the JSON (design-v3, Grade network).
DETERMINISTIC_NODES = {
    "exam_difficulty": {"states": DIFFICULTY3, "parents": "D₁ … D_K, one #5 Module difficulty per module",
                        "depends": "K, the number of modules on the exam"},
    "overall_mastery": {"states": LEVELS3, "parents": "M₁ … M_K, one #6 Mastery per module",
                        "depends": "K, the number of modules on the exam, and the coverage weights"},
    "final_pct": {"states": PCT_BINS, "parents": "#13 Coursework %, #11 Exam %, and the constant w (the exam's "
                                                 "share of the final grade)",
                 "depends": "w, the exam's share of the final grade"},
}

# For each counted table: CSV in priors/tables/v3/, what one data point is, and what the columns mean
# (design-v3, Learning the tables). Only facts stated there.
LEARNING: dict[str, dict] = {
    "course_difficulty": {
        "csv": "oulad_module_difficulty.csv",
        "unit": "one OULAD module presentation (22 of them)",
        "counted": "all 22 presentations (a row is a class, so there is no train/test split)",
        "columns": [("`course_difficulty`: the presentation's mean class mean over its non-exam assessments, "
                    "ranked into thirds across the 22 presentations; the lowest-scoring third is `hard`.")],
    },
    "study_so_far": {
        "csv": "oulad_mastery.csv",
        "unit": "one non-withdrawn student's score on one non-exam assessment",
        "counted": "the rows of the train students of the 80/20 split by student",
        "columns": [("`study_so_far`: the third, within the presentation, of the student's total VLE clicks "
                    "dated strictly before the assessment; a student with no clicks counts as zero.")],
    },
    "module_difficulty": {
        "csv": "oulad_module_difficulty.csv",
        "unit": "one scored non-exam assessment (TMA or CMA) of one presentation; a row is a class, not a student",
        "counted": "all rows (every scored non-exam assessment; a row is a class, so there is no train/test split)",
        "columns": [
            ("`module_difficulty` (child): the assessment's class mean minus the mean of the class means of the "
            "presentation's scored non-exam assessments of the same type. More than 5 points above is `easy`, "
            "more than 5 points below is `hard`, otherwise `med`."),
            ("`course_difficulty` (parent): the presentation's mean class mean over its non-exam assessments, "
            "ranked into thirds across the 22 presentations; the lowest-scoring third is `hard`.")],
    },
    "mastery": {
        "csv": "oulad_mastery.csv",
        "unit": "one non-withdrawn student's score on one scored non-exam assessment",
        "counted": "the rows of the train students of the 80/20 split by student",
        "columns": [
            "`mastery` (child): the third of the score's rank within that assessment of that presentation.",
            ("`study_so_far` (parent): the third, within the presentation, of the student's total VLE clicks "
            "dated strictly before the assessment date; a student with no clicks counts as zero."),
            "`module_difficulty` (parent): the assessment's label from the #5 CSV."],
    },
    "exam_standing": {
        "csv": "oulad_exam_standing.csv",
        "unit": "one non-withdrawn student's final-exam score (6 presentations have exam scores)",
        "counted": "the rows of the train students of the 80/20 split by student",
        "columns": [
            "`exam_standing` (child): the decile, 1 to 10, of the exam score's rank within the presentation.",
            ("`overall_mastery` (parent): the mean of the student's `mastery` levels over the non-exam "
            "assessments dated before the exam that the student has a score for, rounded half up."),
            ("`preparation` (parent): the third, within the presentation, of the student's VLE clicks in the "
            "14 days before the exam date. A proxy: OULAD has no study hours."),
            ("`exam_difficulty` (parent in the network, not counted): the mean of the `module_difficulty` levels "
            "of those assessments, rounded half up.")],
    },
    "exam_pct": {
        "csv": "ubc_linking_counts.csv",
        "unit": "one student's final grade in one UBCO course",
        "counted": ("all UBCO students of the course over 2021 to 2025, summed over the years (aggregate counts, "
                    "so there is no train/test split)"),
        "columns": [
            ("`course`: a course code, or `pooled` for all courses together. `decile`, `bin`, `count`: the "
            "number n(decile, bin) of students."),
            ("Per course, the students in each of the 11 bins are summed over 2021 to 2025, ordered by bin and "
            "cut into ten deciles of N/10 students each (N = students in the course). A bin that straddles a "
            "decile boundary is split in proportion, so the counts can be fractions.")],
    },
    "stress_now": {
        "csv": "studentlife_stress_now_counts.csv",
        "unit": "one stress response of one student",
        "counted": "the responses of the train students of the 80/20 split by student",
        "columns": [
            ("One row per (`load_now`, `stress_now`) with the train `count`. Row-level StudentLife data may not "
            "be committed, so the CSV holds counts."),
            ("Stress level: Feeling great or Feeling good is `low`; A little stressed is `med`; Definitely "
            "stressed or Stressed out is `high`."),
            ("Load: the unweighted count of the student's deadlines in [day, day + W - 1], cut at 0 (`low`), "
            "1 (`med`) and 2 or more (`high`); each response is paired with the load of its local day.")],
    },
    "stress_next": {
        "csv": "studentlife_stress_next_counts.csv",
        "unit": "one pair of consecutive response days of one student (two students are never paired)",
        "counted": "the pairs of the train students of the 80/20 split by student",
        "columns": [
            "One row per (`stress_now`, `load_tomorrow`, `stress_next`) with the train `count`.",
            ("Responses are reduced to the last one per student per day. `stress_now` is the earlier day's "
            "level, `stress_next` the later day's, and `load_tomorrow` the load (same definition as for #16) "
            "on the later day.")],
    },
}

# Assumed numbers: name -> (symbol, meaning, sensitivity check). Text from constants_v3.py and the
# assumed-numbers table of design-v3 (Decision layer); the values are read from the JSON `constants`.
ASSUMED: dict[str, tuple[str, str, str]] = {
    "THETA": ("θ", ("Chance per study hour, at cram factor 1, that tomorrow's load moves up one level. Assumed: "
                   "no dataset measures the effect of study on load."), "0, 0.1, 0.2, 0.3"),
    "CRAM": ("cram", ("Multiplier on θ by days left: an hour studied close to the exam adds more to tomorrow's "
                     "load than an hour studied early. Keys `le2`, `d3_7`, `gt7`."), "all three 1.0; each one ± 0.5"),
    "PREP_BASE": ("b", "Levels of Preparation that one level of Study so far is worth before today's hours.",
                  "0.5, 1.0"),
    "PREP_GAIN": ("G", "Levels of Preparation gained from 5 hours of study at spacing multiplier 1.", "1.0, 2.0"),
    "PREP_DIMINISH": ("ρ", "Each extra hour adds ρ times the gain of the hour before it (diminishing returns).",
                      "0.5, 0.9"),
    "PREP_SPACING": ("m", ("Spacing multiplier by days left: the same hours prepare more when there are more days "
                          "left to space the study over. Keys `le2`, `d3_7`, `gt7`."), "all three 1.0 (no spacing effect)"),
    "PREP_WINDOW_DAYS": ("", ("Days of VLE activity before the exam that stand in for Preparation in OULAD, "
                             "which has no study hours."), "7, 28"),
    "MODULE_DIFFICULTY_POINTS": ("", ("A module is `easy` or `hard` when its class mean is more than this many "
                                     "points above or below the course mean, otherwise `med`."), "3 and 8 points"),
    "MASTERY_RANK_SCOPE": ("", ("Which rank defines the Mastery column: `assessment` ranks a score within its own "
                               "assessment; the alternative ranks it among all the presentation's assessment "
                               "scores."), "the `course_relative` variant of `publish_v3`"),
    "LOAD_WINDOW_DAYS": ("W", ("Deadlines are counted in [day, day + W - 1] for Load now and Base load tomorrow. A "
                              "default; not yet validated on real data."), "1, 2, 3, 5, 7"),
    "LOAD_CUTS": ("", ("Load level from the unweighted count of deadlines in the window: at most `low_max` is low, "
                      "at most `med_max` is med, more is high."),
                  "exams counted as 2 deadlines; deadlines counted by grade weight"),
    "LINKING_MIN_STUDENTS": ("", ("A course gets its own #11 table only with at least this many students in "
                                 "2021 to 2025 (30 per decile); otherwise it uses the pooled table."),
                             "100 and 1,000 students"),
}
# Assumed numbers that shape no probability table: they enter the decision layer (design-v3, Decision layer).
OUTSIDE = ("STRESS_WEIGHTS", "LAMBDA_PRESETS", "DAILY_CAP_HOURS")
ASSUMED.update({
    "STRESS_WEIGHTS": ("", ("Weights on Stress next = low / med / high in E[Stress next], the cost side of the "
                            "utility."), "0 / 0.25 / 1 and 0 / 0.75 / 1; whether any chosen action changes"),
    "LAMBDA_PRESETS": ("λ", ("Weight on E[Stress next] in the utility, as the student's setting (Grades first, "
                             "Balanced, Well-being first). A preference, never fitted."),
                       "all three presets; the λ at which each persona's plan changes"),
    "DAILY_CAP_HOURS": ("", ("Daily cap on the total planned study hours: the hours budget is H = min(free time, "
                             "cap). A setting with a default."), "4 and 8 hours; whether any chosen action changes"),
})
USES = {  # table key -> assumed numbers that shape it
    "module_difficulty": ["MODULE_DIFFICULTY_POINTS"], "mastery": ["MASTERY_RANK_SCOPE"],
    "preparation": ["PREP_BASE", "PREP_GAIN", "PREP_DIMINISH", "PREP_SPACING"],
    "exam_standing": ["PREP_WINDOW_DAYS"], "exam_pct": ["LINKING_MIN_STUDENTS"],
    "load_now": ["LOAD_WINDOW_DAYS", "LOAD_CUTS"], "base_load_tomorrow": ["LOAD_WINDOW_DAYS", "LOAD_CUTS"],
    "stress_now": ["LOAD_WINDOW_DAYS", "LOAD_CUTS"], "stress_next": ["LOAD_WINDOW_DAYS", "LOAD_CUTS"],
    "load_tomorrow": ["THETA", "CRAM"],
}

# Is the node observed, or does its prior matter? (design-v3, Grade network and Stress network.)
OBSERVED = {
    "course_difficulty": "Observed when the course is in the UBC Grades file; the prior matters only for a course "
                         "that is not in the file.",
    "study_so_far": "Observed from a manual override or the timer; when neither exists it is unobserved, the "
                    "prior matters, and the network infers it from the graded modules.",
    "days_left": "Always observed, from the exam date, so the prior never affects an answer.",
    "study_hours": "Always set by the decision layer, to each of 0, 1, 2, 3, 4 and 5 in turn, so the prior never "
                   "affects an answer.",
    "coursework_pct": "Always observed, from the grades already in Canvas, so the prior never affects an answer.",
    "load_now": "Always observed, from the Canvas deadlines in the window, so the prior never affects an answer.",
    "base_load_tomorrow": "Always observed, from the Canvas deadlines in the window shifted one day, so the prior "
                          "never affects an answer.",
}


# --- Markdown helpers --------------------------------------------------------------------------------


def esc(x: object) -> str:
    """A table cell: `|` would end the cell and `<` could start a tag (the `<50` bin), so both are escaped."""
    return str(x).replace("|", "\\|").replace("<", "&lt;")


def md_table(header: Sequence[object], rows: Sequence[Sequence[object]]) -> str:
    """A GitHub Markdown table."""
    lines = ["| " + " | ".join(esc(h) for h in header) + " |", "| " + " | ".join("---" for _ in header) + " |"]
    lines += ["| " + " | ".join(esc(c) for c in row) + " |" for row in rows]
    return "\n".join(lines)


def p3(x: float) -> str:
    """A probability to 3 decimals."""
    return f"{x:.3f}"


def count_str(x: float) -> str:
    """A count with thousands separators; one decimal when it is a fraction (the linking counts can be)."""
    return f"{x:,.0f}" if float(x).is_integer() else f"{x:,.1f}"


def _get(nested: list, idx: Sequence[int]):
    for i in idx:
        nested = nested[i]
    return nested


def _node(key: str) -> str:
    num, name = NODES[key]
    return f"#{num} {name}"


def _states(states: Sequence) -> str:
    return ", ".join(str(s) for s in states)


def _combos(parent_states: dict[str, list]) -> list[tuple[int, ...]]:
    return list(itertools.product(*(range(len(s)) for s in parent_states.values())))


# --- Table printers ----------------------------------------------------------------------------------


def dist_tables(t: dict, with_counts: bool, fix_last_parent: bool = False,
                drop_last_parent: bool = False) -> list[str]:
    """Probabilities (and, for counted tables, the counts) of one table, one row per parent combination.

    `fix_last_parent` prints one table per state of the last parent (Days left for #7 and #17).
    `drop_last_parent` prints the table once, for the first state of the last parent, and drops that parent
    from the counts (#10: counted without Exam difficulty, so every level carries the same rows).
    """
    parents = list(t["parent_states"])
    pstates = t["parent_states"]
    states = t["states"]
    blocks: list[str] = []
    if not parents:
        rows = [["Probability", *[p3(x) for x in t["values"]]]]
        if with_counts:
            rows.append(["Count N(x)", *[count_str(x) for x in t["counts"]]])
        return [md_table(["", *states], rows)]
    groups: list[tuple[str, list[int]]]
    if fix_last_parent:
        last = parents[-1]
        groups = [(f"{_node(last)} = {s}" + (f" ({DAYS_TEXT[s]})" if s in DAYS_TEXT else ""), [i])
                  for i, s in enumerate(pstates[last])]
        shown = parents[:-1]
    elif drop_last_parent:
        groups = [("", [0])]
        shown = parents[:-1]
    else:
        groups = [("", [])]
        shown = parents
    for title, fixed in groups:
        free = [range(len(pstates[p])) for p in shown]
        rows = []
        for combo in itertools.product(*free):
            idx = (*combo, *fixed)
            labels = [pstates[p][i] for p, i in zip(shown, combo)]
            rows.append([*labels, *[p3(x) for x in _get(t["values"], idx)]])
        header = [*[_node(p) for p in shown], *[f"P({s})" for s in states]]
        blocks.append((f"**{title}**\n\n" if title else "") + md_table(header, rows))
    if with_counts:
        cp = parents[:-1] if drop_last_parent else parents
        rows = []
        for combo in itertools.product(*(range(len(pstates[p])) for p in cp)):
            idx = (*combo, *([0] if drop_last_parent else []))
            c = _get(t["counts"], idx)
            rows.append([*[pstates[p][i] for p, i in zip(cp, combo)], *[count_str(x) for x in c],
                         count_str(sum(c))])
        blocks.append("**Counts N(x, u) before smoothing**, with N(u) the row total:\n\n"
                      + md_table([*[_node(p) for p in cp], *[f"N({s})" for s in states], "N(u)"], rows))
    return blocks


def learned_from_json(t: dict, drop_last_parent: bool = False) -> Learned:
    """The counts of a published table as a `Learned`, so that `counts_report.measure` can measure it."""
    parents = {p: s for p, s in t["parent_states"].items()}
    if drop_last_parent:
        parents.popitem()
    counts = {}
    for combo in _combos(parents):
        row = _get(t["counts"], (*combo, *([0] if drop_last_parent else [])))
        counts[tuple(parents[p][i] for p, i in zip(parents, combo))] = Counter(dict(zip(t["states"], row)))
    return Learned(parents, t["states"], counts)


def data_points_line(r: Row) -> str:
    """The counts report's figures for one table, in one paragraph."""
    verdict = ("at least " if not r.flags else "below ") + f"{MIN_PER_PARAMETER} per free parameter"
    out = (f"{count_str(r.rows)} rows counted; parent combinations: {r.combos}; free parameters: {r.free} (parent "
           f"combinations x (child states - 1)); **{r.per_parameter:,.1f} data points per free parameter** "
           f"({verdict}); smallest parent-combination count {count_str(r.smallest)}; "
           f"parent combinations with no data: {r.empty}.")
    return out


def _fmt_const(v: object) -> str:
    if isinstance(v, dict):
        return ", ".join(f"{k} = {x:g}" if isinstance(x, (int, float)) else f"{k} = {x}" for k, x in v.items())
    if isinstance(v, list):
        return " / ".join(f"{x:g}" for x in v)
    if isinstance(v, str):
        return f'"{v}"'
    return f"{v:g}"


def constants_table(names: Sequence[str], constants: dict) -> str:
    """One row per assumed number: value (from the JSON), meaning and sensitivity check."""
    rows = []
    for n in names:
        symbol, meaning, sens = ASSUMED[n]
        rows.append([f"`{n}`" + (f" ({symbol})" if symbol else ""), _fmt_const(constants[n]), meaning, sens])
    return md_table(["Name", "Value", "Meaning", "Sensitivity check"], rows)


# --- Sections ----------------------------------------------------------------------------------------


def _facts(key: str, states: Sequence, parents: str, kind: str, source: str | None = None,
           csv: str | None = None) -> list[str]:
    num = NODES[key][0]
    network = "Grade network" if num <= 13 else "Stress network"
    if key in ("days_left", "study_hours"):
        network += " (also a parent of #17 in the Stress network)"
    if key in ("module_difficulty", "mastery"):
        network += " (repeated once per module, i = 1 … K; every copy uses this one table)"
    lines = [f"## {_node(key)}", "", f"- **Network:** {network}", f"- **States:** {esc(_states(states))}",
             f"- **Parents:** {parents}", f"- **Table kind:** {kind}"]
    if source:
        lines.append(f"- **Source dataset:** {source}")
    if csv:
        lines.append(f"- **CSV:** `priors/tables/v3/{csv}`")
    return lines


def _parents_text(t: dict) -> str:
    return ", ".join(_node(p) for p in t["parents"]) or "none (a root node)"


def _smoothing(t: dict) -> str:
    n = len(t["states"])
    return (f"**Smoothing.** Add-one (Laplace) smoothing, P(x | u) = (N(x, u) + 1) / (N(u) + |X|), with |X| = {n} "
            "states here. N(x, u) is the count of rows with child state x and parent combination u, and N(u) is "
            "their sum over x. No entry is zero.")


def counted_section(key: str, t: dict, cpts: dict, courses: int) -> str:
    """#1, #2, #5, #6, #10, #11, #16, #18: a table counted from a CSV."""
    info = LEARNING[key]
    five = key in FIVE
    kind = ("learned, one of the five variables of interest for learning" if five else
            "linking table, counted and smoothed like a learned table but not one of the five variables of "
            "interest" if t["kind"] == "linking" else
            "learned prior on a root, counted and smoothed but not one of the five variables of interest")
    out = _facts(key, t["states"], _parents_text(t), kind, t["source"], info["csv"])
    out += ["", "**What the parameters mean.** " + t["explanation"], "",
            f"**One data point** is {info['unit']}. **Counted over** {info['counted']}. **CSV columns:**", ""]
    out += [f"- {c}" for c in info["columns"]]
    out += ["", _smoothing(t)]
    if key == "exam_pct":
        out += ["", ("Here N(u) is N/10, the students in one decile, and |X| = 11, so each entry is "
                    "(n + 1) / (N/10 + 11).")]
    if key in OBSERVED:
        out += ["", "**Observed or not.** " + OBSERVED[key]]
    drop = key == "exam_standing"
    if drop and any(row[0] != row[i] for grid in t["counts"] for row in grid for i in (1, 2)):
        raise ValueError("exam_standing counts differ across Exam difficulty; the appendix text assumes they are tied")
    r = measure(f"{_node(key)}", info["csv"], learned_from_json(t, drop_last_parent=drop))
    out += ["", "**Data points per free parameter** (`bsp_priors.counts_report.measure`, the figures of "
                "`docs/v3-data-counts.md`): " + data_points_line(r)]
    if key == "exam_standing":
        rows = r.rows
        out += ["", ("**Why 9 counted rows, not 27.** The network gives this node three parents (Overall mastery, "
                    "Preparation, Exam difficulty), a table of 27 rows. All six real OULAD exams have Exam "
                    "difficulty = med, so only the 9 rows with Exam difficulty = med can be counted; the other 18 "
                    "have no data. Counted as built, on Overall mastery and Preparation only, the table has 9 x 9 "
                    f"= 81 free parameters. Counted as a full 27-row table it would have 27 x 9 = 243, or "
                    f"{rows / 243:,.1f} data points per free parameter, with 18 of 27 rows empty, which is "
                    "flagged in `docs/v3-data-counts.md`. The 9 counted rows are printed once below. **The same "
                    "rows apply to every Exam difficulty level** (easy, med and hard): the published table "
                    "repeats them, and Exam difficulty therefore does not change this node's distribution.")]
    out += ["", "**Table.** Each row is one parent combination u; the probabilities in a row sum to 1."
            + (" Parents: Overall mastery and Preparation." if key == "exam_standing" else ""), ""]
    out += [b + "\n" for b in dist_tables(t, True, drop_last_parent=drop)]
    if key == "exam_pct":
        low = min(x for row in t["values"] for x in row)
        per = [measure("", "", learned_from_json({**t, **v})) for v in t["by_course"].values()]
        pp = [r2.per_parameter for r2 in per]
        out += [(f"Entries shown as 0.000 are small positive numbers, not zeros: the smallest probability in "
                f"this table is {low:.1e}."), "",
                (f"**Per-course tables.** {len(t['by_course'])} of the {courses:,} courses have their own table, "
                "stored in `priors/tables/cpts-v3.json` under `tables.exam_pct.by_course` with the same shape "
                "(values and counts), because they have at least 300 students in 2021 to 2025. Every other "
                "course uses the pooled table printed here. The per-course tables have "
                f"{min(pp):,.1f} to {max(pp):,.1f} data points per free parameter (median "
                f"{statistics.median(pp):,.1f}); {sum(x < MIN_PER_PARAMETER for x in pp)} of "
                f"{len(pp)} are below {MIN_PER_PARAMETER}. The pooled table has "
                f"{r.per_parameter:,.1f}. The requirement of {MIN_PER_PARAMETER} data points per parameter is "
                "argued on the five variables of interest; #11 is reported, and flagged where it falls short."),
                "", ("Exam-score distributions are not public, so the final-grade distribution of the course "
                "stands in for the exam's. Raw scores never cross datasets.")]
    if key == "course_difficulty":
        out += [(f"The course labels (easy, med or hard, by the course's historical average against its "
                f"department's) of the {courses:,} UBC courses are published under `courses` in the JSON and "
                "are the evidence for this node.")]
    used = USES.get(key, [])
    if used:
        out += ["", ("**Assumed numbers that shape this table.** Each is a setting or a stated assumption, never "
                    "fitted, with a sensitivity check."), "", constants_table(used, cpts["constants"])]
    return "\n".join(out)


def prior_section(key: str, t: dict) -> str:
    """#3, #13, #14, #15: a uniform prior on a root node."""
    out = _facts(key, t["states"], "none (a root node)", "prior, hand-built (uniform, no data behind it)")
    out += ["", "**What the parameters mean.** " + t["explanation"], "",
            "**Observed or not.** " + OBSERVED[key], "",
            md_table(["", *t["states"]], [["Probability", *[p3(x) for x in t["values"]]]])]
    if key == "days_left":
        out += ["", ("State names: `le2` is 2 days or fewer, `d3_7` is 3 to 7 days, `gt7` is more than 7 days "
                    "to the exam.")]
    return "\n".join(out)


def hand_built_section(key: str, t: dict, cpts: dict) -> str:
    """#4, #7, #17."""
    out = _facts(key, t["states"], _parents_text(t), "hand-built (not learned; zeros and ones are allowed)")
    out += ["", "**What the parameters mean.** " + t["explanation"]]
    if key == "study_hours":
        out += ["", "**Formula.** P(hours = h) = 1/6 for each h in 0, 1, 2, 3, 4, 5.", "",
                "**Observed or not.** " + OBSERVED[key], "",
                md_table(["", *t["states"]], [["Probability", *[p3(x) for x in t["values"]]]])]
        return "\n".join(out)
    v = t["values"]
    if key == "preparation":
        # Worked rows read from the published table: z is the expected level, since the mass is split
        # between the two levels next to z.
        def ex(s: int, h: int, d: int) -> tuple[float, list[float]]:
            row = v[s][HOURS.index(h)][d]
            return sum(i * p for i, p in enumerate(row)), row
        z1, r1 = ex(0, 3, 1)
        z2, r2 = ex(2, 0, 0)
        r3 = ex(1, 4, 1)[1]
        out += ["", ("**Formula.** A latent preparation score z on the level scale (0 = low, 1 = med, 2 = high), "
                    "then a split between the two nearest levels:"), "",
                "```text",
                "z = b * s + G * m(days left) * (1 - rho^h) / (1 - rho^5),   then z = min(2, max(0, z))",
                "k = floor(z):  P(level k) = 1 - (z - k),  P(level k + 1) = z - k",
                "```", "",
                ("Here s is the level of Study so far (low = 0, med = 1, high = 2) and h the hours (0 to 5). The "
                "table is monotone in s and in h, the gain of each extra hour never grows, and for the same hours "
                "Preparation is higher with more days left. Because z is capped at 2, a stronger student reaches "
                "a certain `high` with fewer hours."), "", "Worked rows, read from the table below:", "",
                (f"- Study so far = low, 3 hours, 3 to 7 days: z = {z1:.3f}, so P(med) = {p3(r1[1])} and "
                f"P(high) = {p3(r1[2])}."),
                (f"- Study so far = high, 0 hours, any Days left: z = {z2:.3f}, so P(med) = {p3(r2[1])} and "
                f"P(high) = {p3(r2[2])}. Past study alone leaves room for today's hours to matter."),
                f"- Study so far = med, 4 hours, 3 to 7 days: z reaches the cap of 2, so P(high) = {p3(r3[2])}.",
                "", "**Assumed numbers.** None is fitted; each has a sensitivity check.", "",
                constants_table(USES[key], cpts["constants"])]
    else:
        out += ["", ("**Formula.** With Base load tomorrow as the starting level, the load moves up one level "
                    "with probability p and stays otherwise; `high` stays `high`; 0 hours changes nothing."), "",
                "```text", "p = min(1, theta * hours * cram(days left))",
                "P(low | base low) = 1 - p,   P(med | base low) = p",
                "P(med | base med) = 1 - p,   P(high | base med) = p",
                "P(high | base high) = 1", "```", "",
                ("**Assumed numbers.** The study effect on load is assumed, not measured, because StudentLife has "
                "no study-hours data. Each number has a sensitivity check."), "",
                constants_table(USES[key], cpts["constants"])]
    out += ["", ("**Table.** One row per parent combination, 54 in all (3 x 6 x 3), printed in three groups by "
                "Days left (`le2` is 2 days or fewer, `d3_7` is 3 to 7 days, `gt7` is more than 7 days). "
                "Hand-built, so exact zeros and ones appear."), ""]
    out += [b + "\n" for b in dist_tables(t, False, fix_last_parent=True)]
    return "\n".join(out).rstrip("\n")


def _combo_rows(K: int, table, labels: Sequence[str]) -> list[list[str]]:
    """Every parent combination of a deterministic one-hot table with its three probabilities."""
    return [[*[labels[i] for i in combo], *[p3(x) for x in _get(table.tolist(), combo)]]
            for combo in itertools.product(range(3), repeat=K)]


def deterministic_section(key: str, cpts: dict) -> str:
    """#8, #9, #12: the rule plus an excerpt."""
    meta = DETERMINISTIC_NODES[key]
    out = _facts(key, meta["states"], meta["parents"],
                 "deterministic (computed by code; not in `cpts-v3.json`)")
    rule, _, generator = cpts["deterministic"][key].partition("; ")
    rule = rule.split(": ", 1)[1]  # the JSON string starts with the node number
    out += ["", f"**Rule.** {rule}. Generated by `{generator}`.", ""]
    if key == "exam_difficulty":
        t = exam_difficulty_table(K_EXCERPT)
        out += [("**What the parameters mean.** There is nothing to estimate: Exam difficulty is the average "
                "difficulty of the exam's modules, rounded half up (a mean of exactly 1.5 gives `hard`, never "
                "rounded to even). The node exists so that Exam standing has three parents rather than K + 2. "
                f"A table has 3^K rows: {3 ** K_EXCERPT} for K = {K_EXCERPT}."), "",
                (f"**Excerpt: all {3 ** K_EXCERPT} rows for K = {K_EXCERPT}** (levels: easy = 0, med = 1, "
                "hard = 2)."), "",
                md_table(["D₁", "D₂", "D₃", *[f"P({s})" for s in DIFFICULTY3]], _combo_rows(K_EXCERPT, t, DIFFICULTY3))]
    elif key == "overall_mastery":
        t = overall_mastery_table(K_EXCERPT)
        out += [("**What the parameters mean.** There is nothing to estimate: Overall mastery is the mean level "
                "of the modules' mastery, weighted by each module's coverage of the exam when known "
                "and equally weighted when not, rounded half up. The weights are whole numbers, so "
                "the rounding is exact. "
                f"A table has 3^K rows: {3 ** K_EXCERPT} for K = {K_EXCERPT}."), "",
                (f"**Excerpt: all {3 ** K_EXCERPT} rows for K = {K_EXCERPT}, equal weights** (levels: low = 0, "
                "med = 1, high = 2)."), "",
                md_table(["M₁", "M₂", "M₃", *[f"P({s})" for s in LEVELS3]], _combo_rows(K_EXCERPT, t, LEVELS3))]
    else:
        t = final_pct_table(W_EXCERPT)
        idx = [PCT_BINS.index(b) for b in SLICE_BINS]
        rows = [[PCT_BINS[c], PCT_BINS[e], *[p3(x) for x in t[c, e]]] for c in idx for e in idx]
        out += [("**What the parameters mean.** There is nothing to estimate. Each parent bin says only that the "
                "percent lies in an interval ([0, 50), [50, 55), and so on, the last one closed at 100). Within "
                "its bin the coursework percent C and the exam percent E are spread uniformly and are "
                "independent, and the final percent is (1 - w) C + w E, where w is the exam's share of the "
                "final grade (from the syllabus or the Canvas assignment groups). The probability of each "
                "final bin is exact (the distribution of a sum of two uniform variables), with no sampling. "
                "w = 0 returns the coursework bin and w = 1 the exam bin. w is a constant, not a node, so the "
                "full table (11 x 11 x 11) is generated for each course's w."), "",
                (f"**Excerpt: w = {W_EXCERPT}, three coursework bins by three exam bins.** Each row is P(Final % "
                "bin | Coursework % bin, Exam % bin) and sums to 1."), "",
                md_table(["Coursework %", "Exam %", *[f"P({b})" for b in PCT_BINS]], rows)]
    out += ["", (f"The full table is generated by code, in Python and in the extension, from {meta['depends']}. "
                "It is exempt from the no-zeros rule that holds "
                "for learned and linking tables, and it is not stored in `cpts-v3.json`.")]
    return "\n".join(out)


# --- The document ------------------------------------------------------------------------------------


def _intro(cpts: dict) -> str:
    tables = cpts["tables"]
    sw = cpts["constants"]["STRESS_WEIGHTS"]
    rows = []
    for key, (num, name) in sorted(NODES.items(), key=lambda kv: kv[1][0]):
        if key in DETERMINISTIC:
            kind, parents = "deterministic", DETERMINISTIC_NODES[key]["parents"]
        else:
            t = tables[key]
            kind = {"learned": "learned" if key in FIVE else "learned prior", "linking": "linking",
                    "hand_built": "hand-built", "prior": "prior (uniform)"}[t["kind"]]
            parents = ", ".join(f"#{NODES[p][0]}" for p in t["parents"]) or "none"
        rows.append([num, name, kind, parents])
    return "\n".join([
        "# CPT appendix",
        "",
        ("Generated by `python -m bsp_priors.cpt_appendix --cpts priors/tables/cpts-v3.json --out "
        "docs/report/cpt-appendix.md` from the published tables (model version "
        f"{cpts['model_version']}, variant {cpts['variant']}, smoothing alpha = {cpts['alpha']:g}). Do not edit by "
        "hand; a test fails if this file differs from the command's output."),
        "",
        "## Introduction",
        "",
        ("The model is two discrete Bayesian networks. The **grade network** (nodes #1 to #13) predicts the "
        "final grade of one course. The **stress network** (nodes #14 to #18) predicts tomorrow's stress. "
        "Days left (#3) and Study hours (#4) are roots that appear in both. Nodes #5 and #6 repeat once per "
        "module the exam covers (i = 1 … K, with K from 3 to 8) and all copies share one table, so the two "
        "networks together have 16 + 2K random variables (22 for K = 3)."),
        "",
        ("**The action is not a node.** Study hours (#4) is an ordinary root. The decision layer sets it, as "
        "evidence, to each of 0, 1, 2, 3, 4 and 5 hours in turn, for each course, and compares the expected "
        "utility of the six actions. 0, 1 and 5 hours are also called rest, light and intense."),
        "",
        ("**The two query variables** are Final % (#12), asked as P(Final % >= t | evidence, hours = a) for a grade "
        "target t, and Stress next (#18), asked as E[Stress next | evidence, hours = a] with weights "
        f"{' / '.join(f'{x:g}' for x in sw)} on low / med / high (sensitivity check: {ASSUMED['STRESS_WEIGHTS'][2]}). "
        "For one course the expected utility of "
        "an action a is P(Final % >= t) - lambda * E[Stress next], with lambda the student's setting."),
        "",
        ("**The variables of interest for learning** are the five tables learned from data by counting with "
        "Laplace smoothing: #5 Module difficulty (OULAD), #6 Mastery (OULAD), #10 Exam standing (OULAD), #16 "
        "Stress now (StudentLife) and #18 Stress next (StudentLife). #11 Exam % is a linking table built from "
        "UBC Grades counts and smoothed in the same way, but it is not one of the five. #1 and #2 are root "
        "priors counted from the OULAD CSVs."),
        "",
        ("**Data sources** (`docs/data-licences.md`): OULAD, the Open University Learning Analytics Dataset "
        "(22 module presentations of a UK distance-learning university: scores on tutor-marked assessments "
        "(TMA) and computer-marked assessments (CMA), and the daily clicks of each student in the university's "
        "virtual learning environment (VLE)); "
        "StudentLife (48 Dartmouth students, stress self-reports and deadlines for one term); UBC Grades (PAIR), "
        "final-grade distributions of UBCO sections in 11 percent bins, 2021 to 2025. Only within-class ranks "
        "and relative difficulty transfer from OULAD to UBC; raw scores never cross datasets."),
        "",
        ("**Smoothing and counting.** Every learned and linking table is a count of rows in one CSV under "
        "`priors/tables/v3/`, smoothed with add-one (Laplace) smoothing, P(x | u) = (N(x, u) + 1) / "
        "(N(u) + |X|), where N(x, u) counts the rows with child state x and parent combination u and |X| is the "
        "number of child states. No learned or linking table has a zero entry. Withdrawn students are excluded, "
        "ranks are taken within one OULAD module presentation, and a student-level parent uses only data "
        "dated before the row's assessment. What is counted differs by table, and each section says which: #1 and #5 "
        "count all rows, because a row is a class and not a student; #2, #6, #10, #16 and #18 count the train "
        "students, meaning the 80% of students (chosen at random with a fixed seed) whose rows are counted, with "
        "the other 20%, the test students, kept for held-out evaluation, so the split is by student and never by "
        "row; #11 counts all UBCO students of a course over 2021 to 2025, from aggregate counts with no split. "
        "A free parameter is one probability that can vary: parent combinations x (child states - 1). "
        f"The counts report requires at least {MIN_PER_PARAMETER} data points per free parameter."),
        "",
        ("**How to read the tables.** States are listed in index order. Each row is one parent combination and "
        "its probabilities sum to 1. Probabilities are shown to 3 decimals. Hand-built and deterministic "
        "tables may contain exact zeros and ones. Days left has the states `le2` (2 days or fewer), `d3_7` (3 "
        "to 7 days) and `gt7` (more than 7 days). The percent bins are UBC Grades' bins, each a half-open "
        "interval ([0, 50), [50, 55), and so on; the last is closed at 100)."),
        "",
        md_table(["#", "Node", "Table kind", "Parents (node numbers)"], rows),
    ])


def outside_section(cpts: dict) -> str:
    """The assumed numbers that shape no probability table."""
    return "\n".join([
        "## Assumed numbers used outside the tables",
        "",
        ("These numbers appear in no probability table. They enter the decision layer, which turns the two "
         "queries into an expected utility and picks the hours. Each is a setting or a stated assumption, never "
         "fitted, with a sensitivity check."),
        "",
        constants_table(OUTSIDE, cpts["constants"]),
    ])


def render(cpts: dict) -> str:
    """The whole appendix for a loaded `cpts-v3.json`, as Markdown ending in one newline."""
    tables = cpts["tables"]
    courses = len(cpts["courses"])
    parts = [_intro(cpts)]
    for num in sorted(BY_NUMBER):
        key = BY_NUMBER[num]
        if key in DETERMINISTIC:
            parts.append(deterministic_section(key, cpts))
            continue
        t = tables[key]
        if t["kind"] in ("learned", "linking"):
            parts.append(counted_section(key, t, cpts, courses))
        elif t["kind"] == "prior":
            parts.append(prior_section(key, t))
        else:
            parts.append(hand_built_section(key, t, cpts))
    parts.append(outside_section(cpts))
    return re.sub(r"\n{3,}", "\n\n", "\n\n".join(parts)).rstrip("\n") + "\n"


def main(argv: Sequence[str] | None = None) -> None:
    """CLI: write the appendix."""
    ap = argparse.ArgumentParser(description="Write the CPT appendix of the report from cpts-v3.json")
    ap.add_argument("--cpts", type=Path, default=CPTS)
    ap.add_argument("--out", type=Path, default=OUT)
    a = ap.parse_args(argv)
    cpts = json.loads(a.cpts.read_text())
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(render(cpts))


if __name__ == "__main__":
    main()
