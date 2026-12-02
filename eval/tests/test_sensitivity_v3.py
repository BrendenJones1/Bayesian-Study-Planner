"""Issue #210: sensitivity sweeps of the assumed numbers, one test per acceptance criterion (named after it).

The whole sweep runs the real demo pipeline (pgmpy variable elimination, the exact DP) on copies of the
committed `priors/tables/cpts-v3.json`, about 20 seconds in one module-scoped fixture, so no reduced sweep is
needed: every test reads the same `Report`. The tests check the shape and the construction of each table and
that the committed file is its regeneration; they do not assert that a plan changes or that it does not,
because that is what the results file reports (a failed relation is a finding, not a reason to adjust a
persona or a range, docs/design-v3.md, "Evaluation and demonstration").
"""

import copy
import json
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest
from bsp_eval import scenarios as sc
from bsp_eval import sensitivity_v3 as sv
from bsp_eval.demo import pipeline
from bsp_eval.network_v3 import load_cpts
from bsp_eval.personas import PERSONAS
from bsp_priors import constants_v3 as constants
from bsp_priors.hand_built_v3 import load_tomorrow_table, preparation_table

RESULTS = Path(__file__).parents[1] / "results" / "sensitivity_v3.md"


@pytest.fixture(scope="module")
def base() -> dict:
    return load_cpts(pipeline.CPTS_PATH)


@pytest.fixture(scope="module")
def report(base) -> sv.Report:
    return sv.compute(base)


@pytest.fixture(scope="module")
def text(report) -> str:
    return sv.render(report)


def sweep(report: sv.Report, title: str) -> sv.Sweep:
    return next(s for s in report.sweeps if s.title == title)


def labels(sw: sv.Sweep) -> list[str]:
    return [label for label, _ in sw.rows]


def section(text: str, title: str) -> str:
    """The part of the results file from the heading `### title` to the next heading."""
    body = text.split(f"### {title}\n", 1)[1]
    return body.split("\n## ", 1)[0].split("\n### ", 1)[0]


def hours(cell: sv.Cell) -> tuple[int, ...]:
    return tuple(cell.plan.values())


def every_student_has_all_its_courses(sw: sv.Sweep) -> bool:
    codes = {n: list(sw.baseline[n].plan) for n in sv.STUDENTS}
    return all(list(cells[n].plan) == codes[n] for _, cells in sw.rows for n in sv.STUDENTS)


# ---- theta in {0, 0.1, 0.2, 0.3}: the chosen hours per persona and course for each value

def test_theta_in_0_0p1_0p2_0p3_gives_the_chosen_hours_per_persona_and_course(report, base):
    sw = sweep(report, "THETA")
    assert labels(sw) == ["0", "0.1", "0.2 (committed)", "0.3"]
    assert every_student_has_all_its_courses(sw)
    assert set(sw.rows[0][1]) == set(sv.STUDENTS) and set(PERSONAS) <= set(sv.STUDENTS)
    # Each row is what the real pipeline plans on a table built with that theta (not on the shortcut).
    for (label, cells), theta in zip(sw.rows, sv.THETAS, strict=True):
        tables = sv.with_load_tomorrow(base, theta=theta)
        for name, persona in sv.STUDENTS.items():
            assert cells[name].plan == sc.plan_day(persona, tables).plan, (label, name)
    assert sw.rows[2][1] == sw.baseline  # the committed theta reproduces the committed plans


# ---- The three lambda presets: the chosen hours per persona for each

def test_the_three_lambda_presets_give_the_chosen_hours_per_persona(report, base):
    sw = sweep(report, "LAMBDA_PRESETS")
    assert labels(sw) == ["Grades first (0.5)", "Balanced (1)", "Well-being first (2)"]
    for (_, cells), preset in zip(sw.rows, constants.LAMBDA_PRESETS, strict=True):
        for name, persona in sv.STUDENTS.items():
            assert cells[name].plan == sc.plan_day(replace(persona, lam=preset), base).plan
    # The wider sweep is the sweep of scenarios.lambda_sweep, on the same numbers.
    wide = sweep(report, "LAMBDA_PRESETS, wider sweep")
    assert not wide.design_range and labels(wide) == [sv.lambda_label(x) for x in sc.SWEEP_LAMBDAS]
    assert [lab for lab in labels(wide) if sv.OUT_OF_RANGE in lab] == [
        f"{x:g} ({sv.OUT_OF_RANGE})" for x in (0.1, 0.4, 5, 10, 20, 50)]  # the three presets carry no label
    existing = sc.lambda_sweep(base)
    for name, series in existing.items():
        for (lam, plan), (_, cells) in zip(series, wide.rows, strict=True):
            assert cells[name].plan == plan, (name, lam)
    # ... and carries the thresholds where each plan changes and becomes a rest day.
    notes = " ".join(wide.notes)
    for name, series in existing.items():
        changes, rests = sc.sweep_thresholds(series)
        want_changes = "never in this range" if changes is None else f"lambda {sv.lambda_label(changes)}"
        want_rests = "never in this range" if rests is None else f"lambda {sv.lambda_label(rests)}"
        assert (f"{name}: plan first differs from the plan at lambda 0.1 at {want_changes}; every course at 0 h from "
                f"{want_rests}") in notes


def test_replanning_with_a_number_for_lambda_or_other_weights_equals_the_full_pipeline(base):
    """The shortcut used for the lambda sweep, the stress weights and the joint table agrees with `decide`."""
    for persona in sv.STUDENTS.values():
        full = sv.plan_cell(persona, base)
        assert sv.plan_cell(persona, base, lam=constants.LAMBDA_PRESETS[persona.lam]) == full
        assert sv.plan_cell(persona, base, weights=constants.STRESS_WEIGHTS) == full


# ---- Cram factors and each preparation constant over a stated range; the table shows where an action changes

def test_cram_factors_and_each_preparation_constant_are_varied_one_at_a_time_over_the_stated_range(report):
    cram = sweep(report, "CRAM")
    assert labels(cram) == ["1.5 / 1 / 0.5 (committed)", "1 / 1 / 1 (all 1.0)", "1 / 1 / 0.5 (le2 -0.5)",
                            "2 / 1 / 0.5 (le2 +0.5)", "1.5 / 0.5 / 0.5 (d3_7 -0.5)", "1.5 / 1.5 / 0.5 (d3_7 +0.5)",
                            "1.5 / 1 / 0 (gt7 -0.5)", "1.5 / 1 / 1 (gt7 +0.5)"]
    assert labels(sweep(report, "PREP_BASE")) == ["0.5", "0.75 (committed)", "1"]
    assert labels(sweep(report, "PREP_GAIN")) == ["1", "1.5 (committed)", "2"]
    assert labels(sweep(report, "PREP_DIMINISH")) == ["0.5", "0.7 (committed)", "0.9"]
    assert labels(sweep(report, "PREP_SPACING")) == ["0.6 / 1 / 1.2 (committed)", "1 / 1 / 1 (all 1.0)"]
    for title in ("CRAM", "PREP_BASE", "PREP_GAIN", "PREP_DIMINISH", "PREP_SPACING"):
        sw = sweep(report, title)
        assert every_student_has_all_its_courses(sw)
        committed = next(cells for label, cells in sw.rows if "committed" in label)
        assert committed == sw.baseline


def test_the_table_marks_exactly_the_plans_that_differ_from_the_committed_one(report, text):
    for sw in report.sweeps:
        if sw.not_swept:
            continue
        marks = section(text, sw.title).count("**[differs]**")
        assert marks == len(sv.differing(sw)), sw.title
        assert marks == sum(1 for _, cells in sw.rows for n, c in cells.items() if hours(c) != hours(sw.baseline[n]))


def test_a_variant_changes_only_the_table_it_names(base):
    before = json.dumps(base, sort_keys=True)
    prep = sv.with_preparation(base, gain=2.0)
    load = sv.with_load_tomorrow(base, theta=0.3)
    assert json.dumps(base, sort_keys=True) == before  # the committed dict is never mutated
    assert prep["tables"]["preparation"]["values"] != base["tables"]["preparation"]["values"]
    assert prep["tables"]["load_tomorrow"] is base["tables"]["load_tomorrow"]
    assert load["tables"]["preparation"] is base["tables"]["preparation"]
    assert load["constants"]["THETA"] == 0.3 and base["constants"]["THETA"] == 0.2
    assert constants.THETA == 0.2 and constants.CRAM == {"le2": 1.5, "d3_7": 1.0, "gt7": 0.5}  # module values untouched


def test_hand_built_overrides_at_the_committed_values_reproduce_the_committed_tables(base):
    t = base["tables"]
    assert np.allclose(preparation_table(), np.array(t["preparation"]["values"]), atol=1e-12)
    assert np.allclose(load_tomorrow_table(), np.array(t["load_tomorrow"]["values"]), atol=1e-12)
    assert sv.with_preparation(base)["tables"]["preparation"]["values"] == t["preparation"]["values"]


# ---- Exams counted as 2 deadlines, and by grade weight: whether any chosen action changes

def test_exams_counted_as_2_deadlines_and_by_grade_weight_change_the_load_count_through_the_pipeline(report, base):
    sw = sweep(report, "LOAD_CUTS (how deadlines are counted)")
    assert labels(sw) == ["unweighted count (committed)", "exams counted as 2 deadlines",
                          "by grade weight, reference 10%", "by grade weight, reference 25%"]
    advanced = PERSONAS["advanced"]
    twice = sv.exams_counted_twice(advanced)
    assert twice.deadlines == (3, 8)  # each exam is one more dated item
    heavy = sv.exams_by_grade_weight(advanced, 0.10)  # w = 0.5 and 0.4: 5 and 4 deadlines, so 4 and 3 more
    assert heavy.deadlines.count(3) == 4 and heavy.deadlines.count(8) == 3
    light = sv.exams_by_grade_weight(advanced, 0.25)  # round(2.0) = 2 and round(1.6) = 2: one more each
    assert light.deadlines == (3, 8)
    # The evidence the pipeline gives the stress network: advanced has one exam inside [1, 3] (day 3).
    courses = pipeline.planned_courses(advanced)
    ev = {v: pipeline.stress_evidence(p, courses, base) for v, p in (("one", advanced), ("two", twice))}
    assert ev["one"]["base_load_tomorrow"] == "med" and ev["two"]["base_load_tomorrow"] == "high"
    assert sw.rows[1][1]["advanced"].load == "low / high" and sw.baseline["advanced"].load == "low / med"
    # The cut points, W and every table stay committed; only the dated items change.
    assert base["cut_points"]["load"] == constants.LOAD_CUTS and sw.show_load


# ---- W in {1, 2, 3, 5, 7}: whether any chosen action changes (persona-side counting only)

def test_w_in_1_2_3_5_7_varies_only_the_persona_side_load_counting(report, base):
    sw = sweep(report, "LOAD_WINDOW_DAYS (W)")
    assert labels(sw) == ["1", "2", "3 (committed)", "5", "7"]
    assert sw.rows[2][1] == sw.baseline
    assert "cannot be rebuilt for another W without the raw StudentLife files" in sw.varied
    stress_tables = ("stress_now", "stress_next")
    for W in sv.WINDOWS:
        c = sv.with_window(base, W)
        assert c["cut_points"]["load_deadlines_window_days"] == W
        assert all(c["tables"][t] is base["tables"][t] for t in stress_tables)  # learned at W = 3, not rebuilt
    # Struggling: dated items at days 0, 1 and exams at 4, 6, 9. W = 1 counts [0, 0] and [1, 1]: one each, so med / med.
    assert sw.rows[0][1]["struggling"].load == "med / med"
    assert sw.rows[4][1]["struggling"].load == "high / high"  # W = 7: [0, 6] has 0, 1, 4, 6 and [1, 7] has 1, 4, 6


# ---- The constants that change LEARNED tables

def test_numbers_that_need_the_raw_oulad_files_are_said_to_be_not_swept_with_the_command(report):
    for name in ("PREP_WINDOW_DAYS", "MODULE_DIFFICULTY_POINTS"):
        sw = sweep(report, name)
        assert sw.not_swept and sw.rows == []
        assert sv.RAW_OULAD in sw.not_swept and "python -m bsp_priors.oulad_v3 --raw" in sw.not_swept
    assert {s.constant for s in report.sweeps if s.not_swept} == {"PREP_WINDOW_DAYS", "MODULE_DIFFICULTY_POINTS"}


def test_learned_tables_that_the_committed_csvs_can_rebuild_are_rebuilt_in_memory(report, base):
    mastery = sweep(report, "MASTERY_RANK_SCOPE")
    assert labels(mastery) == ['"course_relative" (committed)', '"within_assessment"']
    assert mastery.rows[1][1] == {n: sv.plan_cell(p, sc.build_cpts(variant="within_assessment"))
                                  for n, p in sv.STUDENTS.items()}
    linking = sweep(report, "LINKING_MIN_STUDENTS")
    assert labels(linking) == ["100", "300 (committed)", "1000"]
    rebuilt = sv.with_linking_min(300)  # the rebuild path reproduces the committed table at the committed value
    assert rebuilt["tables"]["exam_pct"]["values"] == base["tables"]["exam_pct"]["values"]
    assert rebuilt["tables"]["exam_pct"]["by_course"] == base["tables"]["exam_pct"]["by_course"]
    own = {m: len(sv.with_linking_min(m)["tables"]["exam_pct"]["by_course"]) for m in (100, 1000)}
    assert own[100] > len(base["tables"]["exam_pct"]["by_course"]) > own[1000]  # a different number of own tables


def test_every_other_assumed_number_has_the_design_range(report):
    assert labels(sweep(report, "DAILY_CAP_HOURS")) == ["4", "6 (committed)", "8"]
    assert labels(sweep(report, "STRESS_WEIGHTS")) == ["0 / 0.5 / 1 (committed)", "0 / 0.25 / 1", "0 / 0.75 / 1"]
    assert labels(sweep(report, "STUDY_SPACING_CUTS")) == ["one level lower", "committed levels", "one level higher"]
    cap = sweep(report, "DAILY_CAP_HOURS")
    assert [cells["struggling"].H for _, cells in cap.rows] == [4, 6, 6]  # manual 6 h: a cap of 8 changes nothing
    assert all(c.total <= c.H for _, cells in cap.rows for c in cells.values())


# ---- Joint lambda x theta

def test_the_joint_lambda_by_theta_table_covers_the_three_personas_and_labels_the_outside_columns(report, text, base):
    assert tuple(report.joint) == sv.MAIN and sv.JOINT_LAMBDAS == (0.5, 1.0, 2.0, 5.0, 20.0)
    assert sv.JOINT_THETAS == (0.2, 0.3, 0.5, 1.0)
    for name in sv.MAIN:
        assert [lam for lam, _ in report.joint[name]] == list(sv.JOINT_LAMBDAS)
        assert all(len(cells) == len(sv.JOINT_THETAS) for _, cells in report.joint[name])
        assert report.joint[name][1][1][0] == report.joint_baseline[name]  # Balanced (lambda 1), theta 0.2 is the committed plan
    one = report.joint["struggling"][3][1][1]  # lambda 5, theta 0.3, on the real pipeline
    persona = sv.STUDENTS["struggling"]
    assert one.plan == sv.plan_cell(persona, sv.with_load_tomorrow(base, theta=0.3), lam=5.0).plan
    head = next(line for line in text.split("## Joint table")[1].splitlines() if line.startswith("| lambda |"))
    assert head.count(sv.OUTSIDE) == 2 and "theta 0.5 (" in head and "theta 1 (" in head
    assert "theta 0.3 |" in head  # 0.3 is the top of the design's range: no label
    rows = [line for line in text.split("## Joint table")[1].splitlines() if line.startswith("| ")]
    for lam in ("5", "20"):  # lambda 5 and 20 are not presets since #286, and say so in every persona's table
        assert sum(r.startswith(f"| {lam} ({sv.OUT_OF_RANGE}) |") for r in rows) == len(sv.MAIN)
    assert sum(r.startswith(("| 0.5 |", "| 1 (committed Balanced) |", "| 2 |")) for r in rows) == 3 * len(sv.MAIN)


def test_the_joint_headline_counts_are_split_by_the_design_ranges(report, text):
    """Recount the four splits straight from the plans in the table, not from `joint_stats`."""
    def plan(n, lam, theta):
        return tuple(dict(report.joint[n])[lam][sv.JOINT_THETAS.index(theta)].plan.values())

    thetas, lambdas = sv.JOINT_THETAS, sv.JOINT_LAMBDAS
    lam_presets = sum(len({plan(n, lam, t) for lam in (0.5, 1.0, 2.0)}) > 1 for n in sv.MAIN for t in thetas)
    lam_all = sum(len({plan(n, lam, t) for lam in lambdas}) > 1 for n in sv.MAIN for t in thetas)
    th_range = sum(len({plan(n, lam, t) for t in (0.2, 0.3)}) > 1 for n in sv.MAIN for lam in lambdas)
    th_all = sum(len({plan(n, lam, t) for t in thetas}) > 1 for n in sv.MAIN for lam in lambdas)
    corner = sum(plan(n, lam, t) != tuple(report.joint_baseline[n].plan.values())
                 for n in sv.MAIN for lam in (0.5, 1.0, 2.0) for t in (0.2, 0.3))
    j = sv.joint_stats(report)
    assert (len(j.lambda_presets), len(j.lambda_all), len(j.theta_in_range), len(j.theta_all), len(j.corner)) == (
        lam_presets, lam_all, th_range, th_all, corner)
    assert (j.rows, j.cols, j.corner_total) == (15, 12, 18)
    assert lam_presets <= lam_all and th_range <= th_all  # widening a range can only add changes
    # The first lines state them, with the out-of-range values named as such.
    joint_line = next(f for f in sv.findings(report) if f.startswith("Joint lambda x theta"))
    assert (f"Lambda within the presets (0.5, 1 and 2) changes the plan in {lam_presets} of 12 (persona, theta) cells"
            in joint_line)
    assert f"including lambda 5 and 20, {sv.OUT_OF_RANGE}, in {lam_all} of 12" in joint_line
    assert f"Theta within 0.2 to 0.3 changes the plan in {th_range} of 15 (persona, lambda) rows" in joint_line
    assert f"including theta 0.5 and 1.0, {sv.OUT_OF_RANGE}, in {th_all} of 15" in joint_line
    assert f"{corner} of 18 cells differ from the persona's committed plan" in joint_line
    summary = next(line for line in text.splitlines() if line.startswith("| joint lambda x theta |"))
    assert f"{lam_presets} of 12 cells within the presets, {lam_all} of 12 including 5 and 20" in summary
    assert sv.OUT_OF_RANGE in summary


def test_lambda_values_that_are_not_presets_are_labelled_outside_the_design_range_in_the_summary_and_findings(report, text):
    wide_row = next(line for line in text.splitlines() if line.startswith("| LAMBDA_PRESETS, wider sweep |"))
    assert f"0.1, 0.4, 5, 10, 20, 50 ({sv.OUT_OF_RANGE})" in wide_row
    lam = next(f for f in sv.findings(report) if f.startswith("The three lambda presets"))
    assert f"Lambda 0.1, 0.4, 5, 10, 20, 50 are {sv.OUT_OF_RANGE}" in lam and "a threshold at one of them is outside it too" in lam


# ---- The command writes all the tables; the committed file is its regeneration; the findings come first

def test_the_command_writes_all_tables_and_the_committed_file_is_its_regeneration(report, text, tmp_path):
    out = tmp_path / "sensitivity_v3.md"
    assert sv.main(["--out", str(out)]) == 0
    assert out.read_text() == text == RESULTS.read_text()
    for sw in report.sweeps:
        assert f"### {sw.title}\n" in text
    assert "## Summary" in text and "## Joint table: lambda x theta" in text and "## Context" in text
    for sw in report.sweeps:  # every table has a header, one row per value and one cell per student
        if not sw.not_swept:
            assert all(set(cells) == set(sv.STUDENTS) for _, cells in sw.rows) and sw.rows


def test_the_first_lines_state_the_findings_computed_from_the_tables(report, text):
    lines = text.splitlines()
    assert lines[0].startswith("# Sensitivity sweeps") and lines[1] == ""
    assert "{" not in text and "}" not in text  # no unformatted placeholder in any sentence
    bullets = [line for line in lines[2:7]]
    assert [b.startswith("- ") for b in bullets] == [True] * 5  # four findings, then the statement that nothing was tuned
    assert bullets[:4] == [f"- {f}" for f in sv.findings(report)]
    swept = [s for s in report.sweeps if not s.not_swept and s.design_range]
    assert f"Of the {len(swept)} assumed numbers swept here" in bullets[0]
    assert "Nothing in this file was tuned" in bullets[4]


def test_the_committed_tables_are_not_rewritten(base):
    before = pipeline.CPTS_PATH.read_bytes()
    sv.with_linking_min(100)
    sv.with_preparation(base, base=0.5)
    assert pipeline.CPTS_PATH.read_bytes() == before
    assert json.loads(before) == base == copy.deepcopy(base)


# ---- Every constant in constants_v3.py is covered by a sweep; a test compares the names

def test_every_constant_in_constants_v3_is_covered_by_a_sweep(report, base):
    assert sv.covered_constants(report.sweeps) == set(constants.ASSUMED_CONSTANTS)
    assert set(base["constants"]) == set(constants.ASSUMED_CONSTANTS)
    # An assumed number added to the module but not to ASSUMED_CONSTANTS would be missed by the line above.
    named = {n for n in vars(constants) if n.isupper() and not n.startswith("_")}
    structural = {"LEVELS3", "DIFFICULTY3", "DAYS_LEFT", "HOURS", "DECILES", "PCT_BINS", "PCT_EDGES", "K_MIN", "K_MAX",
                  "ROUND_EPS", "ASSUMED_CONSTANTS"}
    assert named - structural == set(constants.ASSUMED_CONSTANTS)


# ---- STRESS_WEIGHTS: the sign of the hours effect on E[stress next], and why

def independent_stress_change(persona, base, weights):
    """E[stress next] at 5 h minus at 0 h, straight from the stress network (not through `plan_cell`)."""
    day = sc.plan_day(persona, base)
    net = sv.build_stress_network(base)
    e = [sum(w * p for w, p in zip(weights, sv.query_stress(net, day.stress_evidence, h), strict=True)) for h in (0, 5)]
    return e[1] - e[0]


def test_stress_weights_report_the_sign_of_the_hours_effect_and_say_the_plan_changes_because_it_flips(report, base):
    sw = sweep(report, "STRESS_WEIGHTS")
    assert sw.show_stress
    sets = [tuple(constants.STRESS_WEIGHTS), *sv.WEIGHT_SETS]
    for (_, cells), weights in zip(sw.rows, sets, strict=True):
        for name, persona in sv.STUDENTS.items():
            assert cells[name].dstress == pytest.approx(independent_stress_change(persona, base, weights), abs=1e-12)
    committed, mid, high = (cells for _, cells in sw.rows)
    assert all(c.dstress >= -1e-12 for c in committed.values())  # at the committed weights more study never lowers it
    falling = [n for n, c in high.items() if sv.stress_direction(c.dstress) == "falls"]
    assert falling and all(sv.stress_direction(committed[n].dstress) == "rises" for n in falling)  # a flip, not a larger rise
    assert all(sv.stress_direction(c.dstress) != "falls" for c in mid.values())
    changed = [n for n, c in high.items() if c.plan != sw.baseline[n].plan]
    assert changed and set(changed) <= set(falling)  # every plan that changes is one where the sign flipped
    text = sv.findings(report)[2]
    assert "STRESS_WEIGHTS, direction of the hours effect: at 0 / 0.5 / 1 (committed)" in text
    assert f"falls for {', '.join(falling)}" in text
    assert f"At 0 / 0.75 / 1 the plan changes for {', '.join(changed)}; the direction of the hours effect differs" in text
    for n in changed:
        assert (f"{n} {sw.baseline[n].s0:.4f} to {sw.baseline[n].s5:.4f} at the committed weights, "
                f"{high[n].s0:.4f} to {high[n].s5:.4f} here") in text
    assert "because the direction of the stress effect flips, not because the stress cost is larger" in text


def test_the_why_table_shows_the_learned_stress_next_rows_and_where_e_is_not_monotone(report, base):
    sw = sweep(report, "STRESS_WEIGHTS")
    t = base["tables"]["stress_next"]
    i = t["parent_states"]["stress_now"].index("high")
    rows = [line for line in sw.extra if line.startswith("| ") and "---" not in line][1:]
    assert [r.split(" | ")[0].removeprefix("| ") for r in rows] == t["parent_states"]["load_tomorrow"] == ["low", "med", "high"]
    sets = [tuple(constants.STRESS_WEIGHTS), *sv.WEIGHT_SETS]
    es = []
    for j, row in enumerate(rows):
        probs = t["values"][i][j]
        es.append([sum(w * p for w, p in zip(ws, probs, strict=True)) for ws in sets])
        assert row == "| " + f"{t['parent_states']['load_tomorrow'][j]} | " + " | ".join(f"{p:.4f}" for p in probs) \
            + " | " + " | ".join(f"{e:.4f}" for e in es[-1]) + " |"
    nondecreasing = [all(es[k + 1][c] >= es[k][c] for k in range(2)) for c in range(3)]
    assert nondecreasing == [True, True, False]  # only 0 / 0.75 / 1 is not monotone in load
    last = sw.extra[-2]
    assert last.startswith("E[stress next] as Load tomorrow goes low to med to high is non-decreasing at 0 / 0.5 / 1; "
                           "non-decreasing at 0 / 0.25 / 1; not monotone at 0 / 0.75 / 1")
    assert "Why the sign depends on the weights" in "\n".join(sw.extra)


# ---- A "no change" that the sweep could not have shown is said to be vacuous, apart from a real null

def test_a_sweep_that_could_not_move_the_evidence_is_not_reported_as_a_plain_no(report, base, text):
    summary = {line.split(" | ")[0].removeprefix("| "): line for line in text.splitlines() if line.startswith("| ")}
    # LINKING_MIN_STUDENTS: every persona course has its own table at every minimum tried.
    used = {c.code for p in sv.STUDENTS.values() for c in p.courses}
    for m in (100, 1000):
        assert used <= set(sv.with_linking_min(m)["tables"]["exam_pct"]["by_course"])
    assert used <= set(base["tables"]["exam_pct"]["by_course"])
    linking = sweep(report, "LINKING_MIN_STUDENTS")
    assert not sv.differing(linking) and "sweep could not move the evidence" in linking.vacuous
    assert f"all {len(used)} persona courses keep their own table at 100, 300 and 1,000" in linking.vacuous
    assert "not informative for these students" in summary["LINKING_MIN_STUDENTS"]
    # LOAD_CUTS: count the students whose load levels change, straight from the pipeline's evidence.
    cuts = sweep(report, "LOAD_CUTS (how deadlines are counted)")
    variants = [sv.exams_counted_twice, *[lambda p, r=r: sv.exams_by_grade_weight(p, r) for r in sv.WEIGHT_REFERENCES]]
    moved = []
    for name, persona in sv.STUDENTS.items():
        courses = pipeline.planned_courses(persona)
        committed = pipeline.stress_evidence(persona, courses, base)
        if any(pipeline.stress_evidence(v(persona), courses, base) != committed for v in variants):
            moved.append(name)
    assert moved == sv.evidence_moved(cuts) and 0 < len(moved) < len(sv.STUDENTS)
    stuck = len(sv.STUDENTS) - len(moved)
    assert not sv.differing(cuts)
    assert cuts.vacuous.startswith(f"sweep could not move the evidence for {stuck} of {len(sv.STUDENTS)} students")
    assert f"changed only for {', '.join(moved)}" in cuts.vacuous
    notes = " ".join(cuts.notes)
    assert f"The load evidence itself changed for {len(moved)} of {len(sv.STUDENTS)} students ({', '.join(moved)})" in notes
    assert cuts.vacuous in summary["LOAD_CUTS (how deadlines are counted)"]
    # PREP_SPACING: on the committed course_relative tables (#270), measured at 1 / 5 / 20 and again at 0.5 / 1 / 2 (#286),
    # it is a real null:
    # the table changes and no plan does (on the within_assessment tables at Balanced = 5 it moved struggling).
    spacing = sweep(report, "PREP_SPACING")
    assert not sv.differing(spacing) and not spacing.vacuous
    flat = sv.with_preparation(base, spacing=dict.fromkeys(constants.PREP_SPACING, 1.0))
    assert flat["tables"]["preparation"]["values"] != base["tables"]["preparation"]["values"]
    assert "real null" in summary["PREP_SPACING"] and "could not move" not in summary["PREP_SPACING"]
    # The headline names the two that could not move a plan apart from the real null.
    first = sv.findings(report)[0]
    assert f"LOAD_CUTS ({cuts.vacuous})" in first and "PREP_SPACING (real null" in first
    assert f"LINKING_MIN_STUDENTS ({linking.vacuous})" in first
    assert len({sv.null_text(sw) for sw in (linking, cuts)}) == 2


# ---- The W and MASTERY_RANK_SCOPE caveats are in the summary, and the lambda finding names the student the presets move

def test_the_w_and_mastery_caveats_are_in_the_summary_rows_and_the_lambda_finding_names_the_students_the_presets_move(report, base, text):
    summary = {line.split(" | ")[0].removeprefix("| "): line for line in text.splitlines() if line.startswith("| ")}
    w = summary["LOAD_WINDOW_DAYS (W)"]
    assert "persona-side load counting only" in w and "stay as learned at W = 3" in w and "issue #185" in w
    assert sv.differing(sweep(report, "LOAD_WINDOW_DAYS (W)"))  # a caveat is printed beside a result that changes
    mastery = summary["MASTERY_RANK_SCOPE"]
    assert "also swaps the exam-standing table to the real exams" in mastery
    # Measured on the committed course_relative tables at 0.5 / 1 / 2 (#286): the presets move far-below only; the
    # hours at the three presets are computed from the pipeline.
    totals = {n: [sc.plan_day(replace(p, lam=preset), base).result.dp.hours for preset in constants.LAMBDA_PRESETS]
              for n, p in sv.STUDENTS.items()}
    moved = [n for n, plans in totals.items() if len(set(plans)) > 1]
    assert moved == ["far-below"]
    line = next(f for f in sv.findings(report) if f.startswith("The three lambda presets"))
    for n, want in (("far-below", "5 h / 5 h / 3 h"),):
        hours = " / ".join(f"{sum(h)} h" for h in totals[n])
        assert hours == want
        assert f"{n} ({hours} at Grades first / Balanced / Well-being first)" in line


# ---- Issue #286: the rise in E[stress next] from 0 h to 5 h, by Base load tomorrow

def test_sensitivity_v3_md_reports_the_rise_in_e_stress_next_from_0_to_5_h_by_base_load_tomorrow(report, base, text):
    """Every stress-evidence cell (Days left x Load now x Base load tomorrow x Stress now, unobserved included) is
    recomputed here straight from pgmpy, then grouped; the file's table and the lambda finding state the same numbers."""
    from itertools import product
    from statistics import median

    from bsp_eval.network_v3 import build_stress_network, expected_stress_next

    net, t = build_stress_network(base), base["tables"]
    want: dict[str, list[float]] = {}
    for days, load, tomorrow, now in product(t["days_left"]["states"], t["load_now"]["states"],
                                             t["base_load_tomorrow"]["states"], ["low", "med", "high", None]):
        ev = {"days_left": days, "load_now": load, "base_load_tomorrow": tomorrow} | ({"stress_now": now} if now else {})
        want.setdefault(tomorrow, []).append(expected_stress_next(net, ev, 5) - expected_stress_next(net, ev, 0))
    assert list(report.stress_rise) == ["low", "med", "high"] and sum(map(len, want.values())) == 108
    for level, xs in want.items():
        assert report.stress_rise[level] == pytest.approx(xs, abs=1e-12)
        row = f"| {level} | {len(xs)} | {min(xs):.4f} | {median(xs):.4f} | {max(xs):.4f} |"
        assert row in text.split("## Rise in E[stress next] from 0 h to 5 h, by Base load tomorrow")[1]
    line = next(f for f in sv.findings(report) if f.startswith("The three lambda presets"))
    assert "E[stress next] rises with study mainly when tomorrow's load is light" in line
    assert "; ".join(f"{lv} {median(xs):.4f} / {max(xs):.4f}" for lv, xs in want.items()) in line
    assert median(want["low"]) > median(want["med"]) > median(want["high"])  # measured on the committed tables
