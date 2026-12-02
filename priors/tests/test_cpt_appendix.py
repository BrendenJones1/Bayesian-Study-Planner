"""Tests for cpt_appendix: one per acceptance criterion of issue #214, named after it."""

import itertools
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest
from bsp_priors import cpt_appendix as app
from bsp_priors.constants_v3 import DIFFICULTY3, LEVELS3, PCT_BINS
from bsp_priors.hand_built_v3 import (
    exam_difficulty_table,
    final_pct_table,
    load_tomorrow_table,
    overall_mastery_table,
    preparation_table,
)

ROOT = Path(__file__).resolve().parents[2]
CPTS = ROOT / "priors" / "tables" / "cpts-v3.json"
COMMITTED = ROOT / "docs" / "report" / "cpt-appendix.md"
LEARNED = ("module_difficulty", "mastery", "exam_standing", "stress_now", "stress_next")
SMOOTHING = "P(x | u) = (N(x, u) + 1) / (N(u) + |X|)"


@pytest.fixture(scope="module")
def cpts() -> dict:
    return json.loads(CPTS.read_text())


@pytest.fixture(scope="module")
def text(cpts) -> str:
    return app.render(cpts)


def section(text: str, number: int) -> str:
    """The text of the section of node #number, up to the next node section."""
    m = re.search(rf"^## #{number} .*?(?=^## |\Z)", text, re.DOTALL | re.MULTILINE)
    assert m, f"no section for #{number}"
    return m.group(0)


def rows(sec: str) -> list[list[str]]:
    """Every Markdown table row of a section as cells (header and separator rows included)."""
    out = []
    for line in sec.splitlines():
        if line.startswith("| "):
            out.append([c.strip() for c in re.split(r"(?<!\\)\|", line.strip())[1:-1]])
    return out


def has_row(sec: str, labels: list, tail: list[str]) -> bool:
    """Is there a table row that starts with `labels` and ends with `tail`?"""
    return any(r[: len(labels)] == [str(x) for x in labels] and r[len(r) - len(tail):] == tail for r in rows(sec))


def p3(xs) -> list[str]:
    return [f"{x:.3f}" for x in xs]


def run_cli(out: Path) -> None:
    subprocess.run([sys.executable, "-m", "bsp_priors.cpt_appendix", "--cpts", str(CPTS), "--out", str(out)],
                   check=True, cwd=ROOT)


def test_criterion_1_command_writes_one_section_per_node_1_to_18(tmp_path):
    out = tmp_path / "report" / "cpt-appendix.md"
    run_cli(out)
    written = out.read_text()
    assert [int(n) for n in re.findall(r"^## #(\d+) ", written, re.MULTILINE)] == list(range(1, 19))
    for n in range(1, 19):
        sec = section(written, n)
        for field in ("**States:**", "**Parents:**", "**Table kind:**"):
            assert field in sec, f"#{n} lacks {field}"


def test_criterion_2_learned_and_linking_tables_are_printed_in_full_with_counts_and_sources(text, cpts):
    for key in (*LEARNED, "exam_pct", "course_difficulty", "study_so_far"):
        t = cpts["tables"][key]
        sec = section(text, t["node"])
        assert t["source"] in sec and app.LEARNING[key]["csv"] in sec
        assert SMOOTHING in sec
        assert "data points per free parameter" in sec
        parents = list(t["parent_states"].values())
        if not parents:
            assert has_row(sec, ["Probability"], p3(t["values"]))
            assert has_row(sec, ["Count N(x)"], [app.count_str(c) for c in t["counts"]])
            continue
        for combo in itertools.product(*(range(len(p)) for p in parents)):
            labels = [p[i] for p, i in zip(parents, combo)]
            idx = combo
            counts = app._get(t["counts"], idx)
            assert has_row(sec, labels, p3(app._get(t["values"], idx)))
            assert has_row(sec, labels, [*[app.count_str(c) for c in counts], app.count_str(sum(counts))])


def test_criterion_2_data_points_per_free_parameter_are_the_counts_report_figures(text):
    expected = {5: ("182", "6", "30.3"), 6: ("124,729", "18", "6,929.4"), 10: ("107,775", "243", "443.5"),
                16: ("1,611", "6", "268.5"), 18: ("895", "18", "49.7"), 11: ("349,993", "100", "3,499.9")}
    for node, (rows_counted, free, per) in expected.items():
        sec = section(text, node)
        assert f"{rows_counted} rows counted" in sec and f"free parameters: {free}" in sec
        assert f"**{per} data points per free parameter**" in sec


def test_issue_270_exam_standing_prints_all_27_counted_rows_from_the_exam_proxy_csv(text):
    sec = section(text, 10)
    probability_rows = [r for r in rows(sec) if len(r) == 13 and r[0] in LEVELS3]
    assert len(probability_rows) == 27  # 3 parents + 10 deciles, every Exam difficulty level counted
    flat = sec.replace("\n", " ")
    assert "oulad_exam_standing_proxy.csv" in flat and "exam behaviour is approximated by assessment behaviour" in flat
    assert "parent combinations with no data: 0" in flat and "issue #218" in flat


def test_issue_270_mastery_section_says_the_child_is_ranked_against_the_whole_presentation(text):
    flat = section(text, 6).replace("\n", " ")
    assert "`mastery_course` (child)" in flat and "a hard module lowers mastery" in flat
    assert '"course_relative"' in flat  # MASTERY_RANK_SCOPE, from the JSON


def test_criterion_2_linking_table_prints_the_pooled_table_and_counts_the_per_course_tables(text, cpts):
    sec = section(text, 11)
    assert len([r for r in rows(sec) if len(r) == 12 and r[0].isdigit()]) == 10  # probabilities, 11 bins
    assert len([r for r in rows(sec) if len(r) == 13 and r[0].isdigit()]) == 10  # counts and N(u)
    by_course = cpts["tables"]["exam_pct"]["by_course"]
    assert f"{len(by_course)} of the {len(cpts['courses']):,} courses have their own table" in sec
    assert "tables.exam_pct.by_course" in sec
    assert "ANTH 100" not in sec  # not 305 tables
    assert "small positive numbers, not zeros" in sec


def test_criterion_2_printed_counts_reproduce_the_printed_probabilities_by_the_smoothing_formula(cpts):
    for key in (*LEARNED, "course_difficulty", "study_so_far"):
        t = cpts["tables"][key]
        counts = np.array(t["counts"], dtype=float)
        smoothed = (counts + 1) / (counts.sum(axis=-1, keepdims=True) + counts.shape[-1])
        assert np.allclose(smoothed, np.array(t["values"]), atol=1e-12)
    t = cpts["tables"]["exam_pct"]
    n = np.array(t["counts"])
    assert np.allclose((n + 1) / (n.sum(axis=1, keepdims=True) + 11), np.array(t["values"]), atol=1e-12)


def test_criterion_3_hand_built_tables_are_printed_in_full_with_formula_and_constants(text, cpts):
    assert has_row(section(text, 4), ["Probability"], p3([1 / 6] * 6))
    for node, key, table in ((7, "preparation", preparation_table()), (17, "load_tomorrow", load_tomorrow_table())):
        sec = section(text, node)
        assert "**Formula.**" in sec
        for days in ("le2", "d3_7", "gt7"):
            assert f"= {days} (" in sec
        printed = [r for r in rows(sec) if r[0] in ("low", "med", "high") and len(r) == 5]
        assert len(printed) == 54  # 3 parents x 6 hours x 3 days left, in three groups by Days left
        for d in range(3):
            group = printed[d * 18:(d + 1) * 18]
            for s in range(3):
                for h in range(6):
                    assert group[s * 6 + h][:2] == [LEVELS3[s], str(h)]
                    assert group[s * 6 + h][2:] == p3(table[s, h, d])
        for name in app.USES[key]:
            _, meaning, sensitivity = app.ASSUMED[name]
            assert f"`{name}`" in sec and meaning in sec and sensitivity in sec
            assert app._fmt_const(cpts["constants"][name]) in sec


def test_criterion_3_every_assumed_number_of_a_hand_built_table_is_in_the_json_with_a_sensitivity_check(cpts):
    for key in ("preparation", "load_tomorrow"):
        for name in app.USES[key]:
            assert name in cpts["constants"]
            assert app.ASSUMED[name][2]


def test_criterion_4_deterministic_tables_give_the_rule_and_an_excerpt(text, cpts):
    for node, table, states in ((8, exam_difficulty_table(3), DIFFICULTY3), (9, overall_mastery_table(3), LEVELS3)):
        sec = section(text, node)
        assert "floor(" in sec and "round half up" in sec
        assert "K = 3" in sec and "all 27 rows" in sec
        printed = [r for r in rows(sec) if len(r) == 6 and r[0] in states]
        assert len(printed) == 27
        for r, combo in zip(printed, np.ndindex(3, 3, 3)):
            assert r[:3] == [states[i] for i in combo]
            assert r[3:] == p3(table[combo])
        assert "exempt from the no-zeros rule" in sec and "not stored in `cpts-v3.json`" in sec
    sec = section(text, 12)
    assert "w = 0.4" in sec and "(1 - w) * C + w * E" in sec
    table = final_pct_table(0.4)
    printed = [r for r in rows(sec) if len(r) == 13 and r[0] in PCT_BINS]
    assert len(printed) == 9  # three coursework bins x three exam bins
    for r in printed:
        assert r[2:] == p3(table[PCT_BINS.index(r[0]), PCT_BINS.index(r[1])])
    assert "exempt from the no-zeros rule" in sec


def test_criterion_5_each_section_says_what_the_parameters_mean(text, cpts):
    for t in cpts["tables"].values():
        assert "**What the parameters mean.** " + t["explanation"] in section(text, t["node"])
    for n in (8, 9, 12):
        assert "**What the parameters mean.** There is nothing to estimate" in section(text, n)
    for n in range(1, 19):
        meaning = section(text, n).split("**What the parameters mean.** ")[1].split("\n")[0]
        assert len(meaning) > 80 and meaning.count(". ") >= 1


def test_criterion_5_root_priors_say_whether_the_node_is_always_observed(text):
    for n in (3, 4, 13, 14, 15):
        assert "**Observed or not.** Always" in section(text, n)
    assert "prior matters" in section(text, 1) and "prior matters" in section(text, 2)


def test_introduction_names_the_networks_the_query_variables_and_the_five_variables_of_interest(text):
    intro = text.split("\n## #1 ")[0]
    assert "two discrete Bayesian networks" in intro
    assert "The action is not a node" in intro
    assert "0, 1, 2, 3, 4 and 5 hours" in intro
    assert "Final % (#12)" in intro and "Stress next (#18)" in intro
    for name in ("#5 Module difficulty", "#6 Mastery", "#10 Exam standing", "#16 Stress now", "#18 Stress next"):
        assert name in intro
    assert "#11 Exam % is a linking table" in intro and "not one of the five" in intro


def test_wording_never_reduces_the_action_set_or_uses_you_will(text):
    low = text.lower()
    assert "you will" not in low and "three actions" not in low and "3 actions" not in low


def test_markdown_tables_escape_pipes_and_less_than_signs(text):
    assert all("<" not in line for line in text.splitlines() if line.startswith("| "))
    assert "&lt;50" in text
    assert app.esc("a|b<c") == "a\\|b&lt;c"


def test_output_is_deterministic(cpts):
    first = app.render(cpts)
    assert first == app.render(json.loads(CPTS.read_text()))
    assert "built_at" not in first and not re.search(r"20\d\d-\d\d-\d\dT", first)


def test_criterion_6_committed_appendix_equals_what_the_command_produces(tmp_path):
    out = tmp_path / "cpt-appendix.md"
    run_cli(out)
    assert out.read_text() == COMMITTED.read_text(), (
        "docs/report/cpt-appendix.md is out of date: run python -m bsp_priors.cpt_appendix "
        "--cpts priors/tables/cpts-v3.json --out docs/report/cpt-appendix.md")


def test_criterion_6_a_changed_table_changes_the_appendix_so_the_check_can_fail(cpts):
    changed = json.loads(json.dumps(cpts))
    changed["tables"]["stress_now"]["counts"][0][0] += 1
    assert app.render(changed) != COMMITTED.read_text()


def test_issue_238_appendix_never_calls_study_hours_the_action(text):
    sec = section(text, 4)
    assert "root random variable with a uniform prior" in sec and "outside the network" in sec
    assert "is the action" not in text.lower()
    assert text.lower().count("the action is not a node") == 1


def test_issue_238_counting_unit_is_stated_correctly_per_table(text):
    train = "the train students of the 80/20 split by student"
    for n in (6, 10, 16, 18):
        assert "**Counted over** " in section(text, n) and train in section(text, n)
    assert train in section(text, 2)
    for n in (1, 5):
        sec = section(text, n)
        assert "**Counted over** all " in sec and "no train/test split" in sec
    assert "all UBCO students of the course over 2021 to 2025" in section(text, 11)
    intro = text.split("\n## #1 ")[0]
    assert "course offering" not in intro and "#1 and #5 count all rows" in intro
    assert "#2, #6, #10, #16 and #18 count the train students" in intro and "#11 counts all UBCO students" in intro


def test_issue_238_closing_sentence_of_each_deterministic_section_names_only_its_inputs(text):
    closing = {8: "from K, the number of modules on the exam. It is exempt",
               9: "from K, the number of modules on the exam, and the coverage weights. It is exempt",
               12: "from w, the exam's share of the final grade. It is exempt"}
    for n, tail in closing.items():
        sec = section(text, n)
        assert f"generated by code, in Python and in the extension, {tail}" in sec
    assert "coverage weights" not in section(text, 8).split("**Excerpt")[1]
    assert "from K" not in section(text, 12).split("The full table is generated")[1]


def test_issue_238_vle_tma_cma_and_train_are_defined_at_first_use(text):
    for term, definition in (("VLE", "virtual learning environment (VLE)"), ("TMA", "tutor-marked assessments (TMA)"),
                             ("CMA", "computer-marked assessments (CMA)"), ("train", "the train students, meaning")):
        first = re.search(rf"\b{term}\b", text).start()
        assert text[first - 80:first + 80].find(definition) != -1, term


def test_issue_238_stress_weights_have_a_sensitivity_check_and_outside_numbers_are_listed(text, cpts):
    assert "sensitivity check: 0 / 0.25 / 1 and 0 / 0.75 / 1" in text.split("\n## #1 ")[0]
    sec = text.split("## Assumed numbers used outside the tables")[1]
    for name in ("STRESS_WEIGHTS", "LAMBDA_PRESETS", "DAILY_CAP_HOURS"):
        assert f"`{name}`" in sec and app._fmt_const(cpts["constants"][name]) in sec and app.ASSUMED[name][2] in sec
