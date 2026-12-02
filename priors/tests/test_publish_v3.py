"""Tests for publish_v3: one per acceptance criterion of issue #188, named after it."""

import csv
import itertools
import json
import math
import random
import subprocess
import sys
from pathlib import Path

import pytest
from bsp_priors import constants_v3 as constants
from bsp_priors import linking_v3 as lk
from bsp_priors import publish_v3 as pub
from bsp_priors.constants_v3 import (
    DAYS_LEFT,
    DECILES,
    DIFFICULTY3,
    HOURS,
    LEVELS3,
    PCT_BINS,
)
from bsp_priors.hand_built_v3 import (
    load_tomorrow_table,
    preparation_table,
    study_hours_prior,
)

PRIORS = Path(__file__).resolve().parents[1]
COMMITTED = PRIORS / "tables" / "cpts-v3.json"
TABLE_NAMES = {"course_difficulty", "study_so_far", "days_left", "study_hours", "module_difficulty", "mastery",
               "preparation", "exam_standing", "exam_pct", "coursework_pct", "load_now", "base_load_tomorrow",
               "stress_now", "load_tomorrow", "stress_next"}
LEARNED = ["module_difficulty", "mastery", "exam_standing", "stress_now", "stress_next"]


def _rows(path: Path) -> list[dict]:
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def _write(path: Path, header: list[str], rows: list[list]) -> None:
    with path.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def _pick(rng: random.Random, states: list):
    return states[rng.randrange(len(states))]


@pytest.fixture
def synthetic(tmp_path: Path) -> tuple[Path, Path]:
    """Tiny CSVs in the layout of priors/tables/v3/ (random but seeded) and a grade-bins file."""
    rng = random.Random(7)
    t = tmp_path / "v3"
    t.mkdir()
    md = [[m, "2014J", 100 + i, "TMA", cd, _pick(rng, DIFFICULTY3)]
          for m, cd in (("AAA", "easy"), ("BBB", "med"), ("CCC", "hard")) for i in range(30)]
    _write(t / "oulad_module_difficulty.csv", ["code_module", "code_presentation", "id_assessment", "assessment_type",
                                               "course_difficulty", "module_difficulty"], md)
    ms = [["AAA", "2014J", 100, _pick(rng, ["train", "train", "test"]), s, d, _pick(rng, LEVELS3), _pick(rng, LEVELS3)]
          for s, d in itertools.product(LEVELS3, DIFFICULTY3) for _ in range(40)]
    _write(t / "oulad_mastery.csv", ["code_module", "code_presentation", "id_assessment", "split", "study_so_far",
                                     "module_difficulty", "mastery", "mastery_course"], ms)
    header = ["code_module", "code_presentation", "id_assessment", "split", "overall_mastery", "preparation",
              "exam_difficulty", "exam_standing"]
    es = [["CCC", "2014B", 1, _pick(rng, ["train", "train", "test"]), om, p, "med", _pick(rng, DECILES)]
          for om, p in itertools.product(LEVELS3, LEVELS3) for _ in range(30)]
    proxy = [["AAA", "2013J", 2, _pick(rng, ["train", "train", "test"]), om, p, d, _pick(rng, DECILES)]
             for om, p, d in itertools.product(LEVELS3, LEVELS3, DIFFICULTY3) for _ in range(30)]
    _write(t / "oulad_exam_standing.csv", header, es)
    _write(t / "oulad_exam_standing_proxy.csv", header, proxy)
    _write(t / "studentlife_stress_now_counts.csv", ["load_now", "stress_now", "count"],
           [[a, b, rng.randrange(1, 50)] for a, b in itertools.product(LEVELS3, LEVELS3)])
    _write(t / "studentlife_stress_next_counts.csv", ["stress_now", "load_tomorrow", "stress_next", "count"],
           [[a, b, c, rng.randrange(1, 50)] for a, b, c in itertools.product(LEVELS3, LEVELS3, LEVELS3)])
    (t / "studentlife_window.json").write_text(json.dumps({"W": constants.LOAD_WINDOW_DAYS}))
    bins = tmp_path / "bins.csv"
    _write(bins, ["course", "year", "bin", "students", "avg"],
           [[c, y, b, rng.randrange(0, 80) * (1 + (c == "MATH 100")), 60 + 5 * i]
            for i, c in enumerate(["ANTH 100", "MATH 100", "MATH 101"]) for y in (2021, 2022) for b in lk.BINS])
    lk.build_linking_counts(bins, min_students=300).to_csv(t / "ubc_linking_counts.csv", index=False)
    lk.course_difficulty_labels(lk._read_bins(bins)).to_csv(t / "ubc_course_difficulty.csv", index=False)
    return t, bins


@pytest.fixture(scope="module")
def committed_build() -> dict:
    return pub.build()


def _smoothed(counts: list[float]) -> list[float]:
    return [(n + 1) / (sum(counts) + len(counts)) for n in counts]


def _train(path: Path) -> list[dict]:
    return [r for r in _rows(path) if r["split"] == "train"]


def test_criterion_1_every_table_has_parents_parent_states_states_values_kind_source_explanation(committed_build):
    c = committed_build
    assert set(c["tables"]) == TABLE_NAMES
    assert c["model_version"] == "3.0.0" and c["alpha"] == 1.0 and c["variant"] == "course_relative"
    for name, t in c["tables"].items():
        for key in ("node", "kind", "parents", "parent_states", "states", "values", "source", "explanation"):
            assert key in t, (name, key)
        assert t["kind"] in ("learned", "linking", "hand_built", "prior")
        assert list(t["parent_states"]) == t["parents"]
        assert len(t["explanation"].split()) > 20 and "\n" not in t["explanation"]
        shape = [len(t["parent_states"][p]) for p in t["parents"]] + [len(t["states"])]
        assert _shape(t["values"]) == shape  # values nest the parents in order, then the child state
    for key in ("constants", "cut_points", "courses", "deterministic"):
        assert key in c
    assert set(c["tables"]["exam_pct"]["by_course"]["ANTH 100"]) >= {"values", "counts"}
    assert c["courses"]["ANTH 100"].keys() == {"course_difficulty", "students"}


def test_criterion_2_learned_tables_recomputed_by_hand_from_train_rows(committed_build):
    v3 = pub.V3
    t = committed_build["tables"]
    # #5: all rows (rows are classes); P(module difficulty = hard | course difficulty = hard)
    rows = _rows(v3 / "oulad_module_difficulty.csv")
    hard = [r for r in rows if r["course_difficulty"] == "hard"]
    n_hard = sum(r["module_difficulty"] == "hard" for r in hard)
    assert t["module_difficulty"]["values"][2][2] == pytest.approx((n_hard + 1) / (len(hard) + 3), abs=1e-12)
    # #6: train rows only, the mastery_course column; P(mastery = high | study so far = med, module difficulty = easy)
    cell = [r for r in _train(v3 / "oulad_mastery.csv") if r["study_so_far"] == "med" and r["module_difficulty"] == "easy"]
    n = sum(r["mastery_course"] == "high" for r in cell)
    assert t["mastery"]["values"][1][0][2] == pytest.approx((n + 1) / (len(cell) + 3), abs=1e-12)
    # #10: train rows of the proxy CSV; P(decile 7 | overall mastery = high, preparation = low, difficulty d)
    for d, level in enumerate(DIFFICULTY3):
        cell = [r for r in _train(v3 / "oulad_exam_standing_proxy.csv")
                if (r["overall_mastery"], r["preparation"], r["exam_difficulty"]) == ("high", "low", level)]
        n = sum(int(r["exam_standing"]) == 7 for r in cell)
        assert t["exam_standing"]["values"][2][0][d][6] == pytest.approx((n + 1) / (len(cell) + 10), abs=1e-12)
    # #16: already train counts; P(stress now = high | load now = med)
    rows = [r for r in _rows(v3 / "studentlife_stress_now_counts.csv") if r["load_now"] == "med"]
    n = sum(int(r["count"]) for r in rows if r["stress_now"] == "high")
    assert t["stress_now"]["values"][1][2] == pytest.approx((n + 1) / (sum(int(r["count"]) for r in rows) + 3), abs=1e-12)
    # #18: P(stress next = low | stress now = high, load tomorrow = low)
    rows = [r for r in _rows(v3 / "studentlife_stress_next_counts.csv")
            if r["stress_now"] == "high" and r["load_tomorrow"] == "low"]
    n = sum(int(r["count"]) for r in rows if r["stress_next"] == "low")
    assert t["stress_next"]["values"][2][0][0] == pytest.approx((n + 1) / (sum(int(r["count"]) for r in rows) + 3),
                                                                abs=1e-12)
    # the linking table: (n + 1) / (N/10 + 11) for one pooled cell
    pooled = [r for r in _rows(v3 / "ubc_linking_counts.csv") if r["course"] == "pooled" and r["decile"] == "4"]
    row_n = sum(float(r["count"]) for r in pooled)
    n = float(next(r["count"] for r in pooled if r["bin"] == "72-75"))
    assert t["exam_pct"]["values"][3][6] == pytest.approx((n + 1) / (row_n + 11), abs=1e-12)


def test_criterion_2_course_difficulty_prior_counts_one_data_point_per_presentation(committed_build):
    rows = _rows(pub.V3 / "oulad_module_difficulty.csv")
    presentations = {(r["code_module"], r["code_presentation"]): r["course_difficulty"] for r in rows}
    counts = [sum(v == s for v in presentations.values()) for s in DIFFICULTY3]
    assert committed_build["tables"]["course_difficulty"]["counts"] == counts
    assert committed_build["tables"]["course_difficulty"]["values"] == pytest.approx(_smoothed(counts))


def test_criterion_3_within_assessment_exam_standing_uses_the_same_smoothed_columns_for_every_exam_difficulty():
    t = pub.build(variant="within_assessment")["tables"]["exam_standing"]
    assert t["parents"] == ["overall_mastery", "preparation", "exam_difficulty"]
    for per_prep in t["values"]:
        for slices in per_prep:
            assert slices[0] == slices[1] == slices[2]
    assert "same smoothed column" in t["explanation"] and "one difficulty level" in t["explanation"]
    # the nine columns come from (overall_mastery, preparation) only: train rows, so the counts sum to them
    assert sum(sum(s[0]) for row in t["counts"] for s in row) == len(_train(pub.V3 / "oulad_exam_standing.csv"))


def test_criterion_4_course_relative_variant_builds_both_variants_from_synthetic_csvs(synthetic, tmp_path):
    t, bins = synthetic
    previous = pub.build(t, bins, variant="within_assessment")
    variant = pub.build(t, bins)  # no flag: course_relative (issue #270)
    assert previous["variant"] == "within_assessment" and variant["variant"] == "course_relative"
    # mastery is counted on mastery_course instead of mastery, from the same train rows
    train = _train(t / "oulad_mastery.csv")
    cell = [r for r in train if r["study_so_far"] == "low" and r["module_difficulty"] == "hard"]
    for col, tab in (("mastery", previous), ("mastery_course", variant)):
        counts = [sum(r[col] == s for r in cell) for s in LEVELS3]
        assert tab["tables"]["mastery"]["counts"][0][2] == counts
    # exam standing: the proxy CSV with all 27 parent rows counted (no tying), the default CSV is tied
    proxy = _train(t / "oulad_exam_standing_proxy.csv")
    cell = [r for r in proxy if (r["overall_mastery"], r["preparation"], r["exam_difficulty"]) == ("med", "low", "hard")]
    got = variant["tables"]["exam_standing"]
    assert got["counts"][1][0][2] == [sum(int(r["exam_standing"]) == d for r in cell) for d in DECILES]
    assert got["values"][1][0][2] != got["values"][1][0][0]
    assert sum(sum(c) for p in got["counts"] for q in p for c in q) == len(proxy)
    # the CLI writes the variant to the given --out
    out = tmp_path / "variant.json"
    subprocess.run([sys.executable, "-m", "bsp_priors.publish_v3", "--out", str(out), "--variant", "within_assessment",
                    "--tables", str(t), "--bins", str(bins)], check=True, capture_output=True)
    assert json.loads(out.read_text())["variant"] == "within_assessment"


def test_criterion_4_default_variant_cli_writes_the_given_out(synthetic, tmp_path):
    t, bins = synthetic
    out = tmp_path / "sub" / "cpts.json"
    subprocess.run([sys.executable, "-m", "bsp_priors.publish_v3", "--out", str(out), "--tables", str(t),
                    "--bins", str(bins)], check=True, capture_output=True)
    assert json.loads(out.read_text())["tables"].keys() == TABLE_NAMES


def _tables_with_counts(cpts: dict):
    for name, t in cpts["tables"].items():
        if "counts" in t:
            yield name, t["values"], t["counts"]
    for course, t in cpts["tables"]["exam_pct"]["by_course"].items():
        yield f"exam_pct[{course}]", t["values"], t["counts"]


def _shape(node) -> list[int]:
    dims = []
    while isinstance(node, list):
        dims.append(len(node))
        node = node[0]
    return dims


def _leaves(node):
    return [node] if not isinstance(node[0], list) else [leaf for child in node for leaf in _leaves(child)]


def test_criterion_5_learned_and_linking_tables_have_no_zero_and_rows_sum_to_one(committed_build):
    seen = 0
    for name, values, _ in _tables_with_counts(committed_build):
        for row in _leaves(values):
            assert min(row) > 0, name
            assert abs(sum(row) - 1) < 1e-9, name
            seen += 1
    assert seen > 300


def test_criterion_5_synthetic_variant_tables_also_have_no_zero(synthetic):
    for variant in pub.VARIANTS:
        for name, values, _ in _tables_with_counts(pub.build(*synthetic, variant=variant)):
            assert all(min(r) > 0 and abs(sum(r) - 1) < 1e-9 for r in _leaves(values)), (variant, name)


def test_criterion_6_raw_counts_reproduce_the_values(committed_build):
    n = 0
    for name, values, counts in _tables_with_counts(committed_build):
        for v, c in zip(_leaves(values), _leaves(counts), strict=True):
            assert v == pytest.approx(_smoothed(c), abs=1e-12), name
            n += 1
    assert n > 300
    assert {n for n, t in committed_build["tables"].items() if "counts" in t} == {
        "course_difficulty", "study_so_far", *LEARNED, "exam_pct"}


def test_criterion_7_hand_built_tables_and_constants_are_copied_from_the_generators(committed_build):
    t = committed_build["tables"]
    assert t["study_hours"]["values"] == study_hours_prior().tolist() and t["study_hours"]["states"] == HOURS
    assert t["preparation"]["values"] == preparation_table().tolist()
    assert t["load_tomorrow"]["values"] == load_tomorrow_table().tolist()
    assert t["preparation"]["parent_states"] == {"study_so_far": LEVELS3, "study_hours": HOURS, "days_left": DAYS_LEFT}
    assert t["load_tomorrow"]["parents"] == ["base_load_tomorrow", "study_hours", "days_left"]
    assert committed_build["constants"] == {n: getattr(constants, n) for n in constants.ASSUMED_CONSTANTS}
    assert committed_build["cut_points"] == {
        "load_deadlines_window_days": constants.LOAD_WINDOW_DAYS, "load": constants.LOAD_CUTS,
        "module_difficulty_points": constants.MODULE_DIFFICULTY_POINTS,
        "study_spacing_days_per_week": constants.STUDY_SPACING_CUTS}
    for name in ("days_left", "coursework_pct", "load_now", "base_load_tomorrow"):  # uniform, always observed
        assert t[name]["kind"] == "prior" and "always observed" in t[name]["explanation"]
        assert t[name]["values"] == pytest.approx([1 / len(t[name]["states"])] * len(t[name]["states"]))
    assert t["exam_pct"]["states"] == PCT_BINS


def test_criterion_10_committed_cpts_v3_json_is_the_output_of_the_command_except_built_at(committed_build):
    committed = json.loads(COMMITTED.read_text())
    assert committed["built_at"]
    rebuilt = {**committed_build, "built_at": committed["built_at"]}
    _assert_same(committed, rebuilt)


def _assert_same(a, b, where="") -> None:
    """Equal structure and strings; floats equal to 1e-12 (numpy powers can differ in the last bit by platform)."""
    if isinstance(a, dict):
        assert isinstance(b, dict) and list(a) == list(b), where
        for k in a:
            _assert_same(a[k], b[k], f"{where}/{k}")
    elif isinstance(a, list):
        assert isinstance(b, list) and len(a) == len(b), where
        for i, (x, y) in enumerate(zip(a, b, strict=True)):
            _assert_same(x, y, f"{where}[{i}]")
    elif isinstance(a, float):
        assert math.isclose(a, b, rel_tol=1e-12, abs_tol=1e-15), where
    else:
        assert a == b, where


def test_issue_238_no_table_explanation_calls_a_node_the_action(committed_build):
    for name, t in committed_build["tables"].items():
        text = t["explanation"].lower()
        assert "the action" not in text and "an action" not in text, name
        if name != "study_hours":  # the one explanation that mentions the decision layer
            assert "decision" not in text and "utility" not in text, name
    hours = committed_build["tables"]["study_hours"]["explanation"]
    assert "root random variable with a uniform prior" in hours
    assert "outside the network" in hours and "0 to 5 hours in turn" in hours


# ---- Issue #270: the course-relative tables are the default


def test_issue_270_publish_v3_with_no_flag_produces_the_course_relative_tables_and_the_committed_file_is_its_output(
        synthetic, tmp_path, committed_build):
    t, bins = synthetic
    out = tmp_path / "noflag.json"
    subprocess.run([sys.executable, "-m", "bsp_priors.publish_v3", "--out", str(out), "--tables", str(t),
                    "--bins", str(bins)], check=True, capture_output=True)
    noflag = json.loads(out.read_text())
    explicit = pub.build(t, bins, variant="course_relative", built_at=noflag["built_at"])
    _assert_same(noflag, explicit)
    assert pub.DEFAULT_VARIANT == constants.MASTERY_RANK_SCOPE == "course_relative"
    committed = json.loads(COMMITTED.read_text())
    assert committed["variant"] == "course_relative" == committed["constants"]["MASTERY_RANK_SCOPE"]
    _assert_same(committed, {**committed_build, "built_at": committed["built_at"]})
    # #6 counted on mastery_course, #10 on the proxy CSV with all 27 parent combinations (no tying)
    mastery = _train(pub.V3 / "oulad_mastery.csv")
    got = committed["tables"]["mastery"]["counts"]
    for i, s in enumerate(LEVELS3):
        for j, d in enumerate(DIFFICULTY3):
            cell = [r for r in mastery if (r["study_so_far"], r["module_difficulty"]) == (s, d)]
            assert got[i][j] == [sum(r["mastery_course"] == m for r in cell) for m in LEVELS3]
    proxy = _train(pub.V3 / "oulad_exam_standing_proxy.csv")
    counts = committed["tables"]["exam_standing"]["counts"]
    assert sum(sum(c) for p in counts for q in p for c in q) == len(proxy)
    assert all(sum(c) > 0 for p in counts for q in p for c in q)  # all 27 parent combinations have data
    assert counts[1][1][0] != counts[1][1][2]  # Exam difficulty now matters: the #8 -> #10 edge is active


def test_issue_270_the_previous_default_is_reproducible_with_the_within_assessment_flag_and_is_not_committed(tmp_path):
    out = tmp_path / "within.json"
    subprocess.run([sys.executable, "-m", "bsp_priors.publish_v3", "--out", str(out), "--variant", "within_assessment"],
                   check=True, capture_output=True)
    previous = json.loads(out.read_text())
    assert previous["variant"] == "within_assessment" == previous["constants"]["MASTERY_RANK_SCOPE"]  # names its variant
    _assert_same(previous, pub.build(variant="within_assessment", built_at=previous["built_at"]))
    # the previous default: mastery from the within-assessment column, exam standing from the real exams, tied
    exam = previous["tables"]["exam_standing"]
    assert sum(sum(s[0]) for row in exam["counts"] for s in row) == len(_train(pub.V3 / "oulad_exam_standing.csv"))
    assert all(s[0] == s[1] == s[2] for row in exam["values"] for s in row)
    assert previous["tables"]["mastery"]["counts"] != json.loads(COMMITTED.read_text())["tables"]["mastery"]["counts"]
    assert json.loads(COMMITTED.read_text())["variant"] != "within_assessment"


def test_issue_270_mastery_and_exam_standing_are_laplace_counted_with_no_zero_and_rows_summing_to_one(committed_build):
    for name in ("mastery", "exam_standing"):
        t = committed_build["tables"][name]
        for v, c in zip(_leaves(t["values"]), _leaves(t["counts"]), strict=True):
            assert min(v) > 0 and abs(sum(v) - 1) < 1e-9, name
            assert v == pytest.approx(_smoothed(c), abs=1e-12), name  # (N(x, u) + 1) / (N(u) + |X|), alpha = 1
    assert committed_build["alpha"] == 1.0
