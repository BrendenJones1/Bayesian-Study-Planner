"""Issue #207: personas and difficulty scenarios, one test per acceptance criterion (named after it).

Everything runs the real demo pipeline (pgmpy variable elimination, the exact DP) on the committed
`priors/tables/cpts-v3.json` (`course_relative`, the default since issue #270) and on the previous default,
the `within_assessment` variant built in memory by `bsp_priors.publish_v3.build`. Expected actions are relations, never magic numbers (docs/design-v3.md,
"Evaluation and demonstration").

Several criteria, read literally, do NOT hold for the current tables. Those are not tuned until they pass
(a failed relation is a finding, not a reason to adjust a persona):

* Where the true, measured relation differs from the criterion, a test asserts that measured relation.
* Where the criterion as written fails for a student, the parametrised case is `xfail(strict=True)` and
  asserts the criterion as written, so it stays visible as an expected failure and turns red (XPASS) the
  day the tables make it true.
* The findings are the first lines of `eval/results/personas_v3.md`; questions for the project owner are
  issue #218 Q1 (difficulty) and Q21 (lambda).
"""

from dataclasses import replace
from pathlib import Path

import pytest
from bsp_eval import scenarios as sc
from bsp_eval.decision import ACTIONS, eu_table
from bsp_eval.demo import pipeline
from bsp_eval.network_v3 import load_cpts
from bsp_eval.personas import PERSONAS
from bsp_priors.constants_v3 import LAMBDA_PRESETS
from bsp_priors.publish_v3 import build

RESULTS = Path(__file__).parents[1] / "results" / "personas_v3.md"
VARIANTS = ("course_relative", "within_assessment")  # the committed tables first, then the previous default


@pytest.fixture(scope="module")
def cpts() -> dict[str, dict]:
    return {"course_relative": load_cpts(pipeline.CPTS_PATH), "within_assessment": build(variant="within_assessment")}


@pytest.fixture(scope="module")
def rows(cpts) -> dict[str, dict[str, dict]]:
    """variant -> scenario name -> row, planned once for the whole file."""
    return {v: sc.by_name(sc.run_all(cpts[v])) for v in VARIANTS}


@pytest.fixture(scope="module")
def sweeps(cpts) -> dict[str, dict]:
    return {v: sc.lambda_sweep(cpts[v]) for v in VARIANTS}


def hours(row: dict) -> tuple[int, ...]:
    return tuple(row["plan"].values())


def test_the_two_table_variants_are_the_committed_course_relative_and_the_in_memory_within_assessment(cpts):
    assert cpts["course_relative"]["variant"] == "course_relative"
    assert cpts["within_assessment"]["variant"] == "within_assessment"
    assert pipeline.CPTS_PATH.name == "cpts-v3.json"


# ---- Struggling, typical and advanced each have a test stating the hours under Balanced; not all the same

@pytest.mark.parametrize("variant", VARIANTS)
@pytest.mark.parametrize("persona", sorted(PERSONAS))
def test_each_persona_states_the_hours_the_planner_chooses_under_balanced(persona, variant, rows):
    r = rows[variant][f"persona-{persona}"]
    assert r["lam_name"] == "balanced" and r["lam"] == LAMBDA_PRESETS["balanced"]
    assert set(r["plan"]) == {c.code for c in PERSONAS[persona].courses}  # one action per planned course
    assert all(h in ACTIONS for h in hours(r)) and r["total"] == sum(hours(r)) <= r["H"]
    print(f"{variant} {persona} Balanced: {r['plan']} ({r['total']} h of {r['H']} h)")  # stated in the test output
    # The plan is the one in the results file the report quotes.
    assert f"{sc._plan(r)} |" in RESULTS.read_text()


@pytest.mark.parametrize("variant", VARIANTS)
def test_the_three_personas_are_not_all_given_the_same_plan_under_balanced(variant, rows):
    plans = {n: rows[variant][f"persona-{n}"] for n in PERSONAS}
    assert len({hours(r) for r in plans.values()}) == 3  # three different plans
    assert len({r["total"] for r in plans.values()}) >= 2  # and not only different courses: different amounts of study


# ---- Struggling gets at least as many hours as advanced for the same exam under Grades first

@pytest.mark.parametrize("variant", VARIANTS)
def test_struggling_gets_at_least_as_many_hours_as_advanced_for_the_same_exam_under_grades_first(variant, rows):
    s, a = rows[variant]["lambda-struggling-grades"], rows[variant]["lambda-advanced-grades"]
    assert s["lam_name"] == a["lam_name"] == "grades" and s["lam"] == LAMBDA_PRESETS["grades"]
    assert s["H"] == a["H"]  # the same hours budget, so the comparison is about the student
    assert s["total"] >= a["total"]
    shared = set(s["plan"]) & set(a["plan"])  # ECON 101 is an exam of both students
    assert shared == {"ECON 101"}
    assert all(s["plan"][c] >= a["plan"][c] for c in shared)


# ---- Difficulty scenario: easy vs hard modules, committed course_relative tables and within_assessment

# On the committed course_relative tables at Balanced = 1 (#286) struggling and typical hold; advanced held at Balanced
# = 5 (#269) only. On the previous within_assessment tables all three are identical.
DIFFICULTY_CASES = [
    "struggling",
    "typical",
    pytest.param("advanced", marks=pytest.mark.xfail(strict=True, reason=(
        "Q1, measured at the presets 0.5 / 1 / 2 (#286): the advanced plans (MATH 101 1 / ECON 101 1) are identical "
        "for all modules easy and all modules hard on the committed tables; at Balanced = 5 (#269) they differed"))),
]


@pytest.mark.parametrize("persona", DIFFICULTY_CASES)
def test_difficulty_scenario_chosen_actions_differ_between_easy_and_hard_under_the_committed_tables(persona, rows):
    """The criterion as written (spec requirement), per student, on the committed tables; in the results file."""
    easy, hard = (rows["course_relative"][f"difficulty-{persona}-{lvl}-all"] for lvl in ("easy", "hard"))
    assert hours(easy) != hours(hard), f"{persona}: easy and hard modules give the same plan"


@pytest.mark.parametrize("scope", ["all", "graded", "ungraded"])
@pytest.mark.parametrize("persona", sorted(PERSONAS))
def test_difficulty_pair_gives_identical_plans_under_the_previous_within_assessment_tables(persona, scope, rows):
    """Recorded finding (#207, #218 Q1), kept for comparison: under the previous default tables mastery is ranked within
    each assessment, a rank cancels the difficulty the whole class shares, and P(M | D) is nearly flat, so easy and
    hard modules give the same hours, for graded modules, for ungraded modules and for both. The model does see the
    difficulty: P(final >= t) is not the same.
    """
    w = rows["within_assessment"]
    easy, hard = w[f"difficulty-{persona}-easy-{scope}"], w[f"difficulty-{persona}-hard-{scope}"]
    assert hours(easy) == hours(hard)
    assert easy["p"] != hard["p"]  # not a vacuous equality: the evidence reaches the probabilities
    first = RESULTS.read_text().splitlines()[2]
    assert first.startswith("- Q1 (difficulty)") and "identical" in first


def test_difficulty_changes_the_plan_under_course_relative_for_struggling_and_typical_only(rows):
    """Recorded (#270, after the 5b fix, measured at Balanced = 1, #286): the committed tables change the plan of the
    struggling and typical students, who move hours between courses with the same total. The advanced student keeps
    MATH 101 1 / ECON 101 1 (at Balanced = 5, #269, hard modules added an hour)."""
    r = rows["course_relative"]
    changed = {n for n in PERSONAS if hours(r[f"difficulty-{n}-easy-all"]) != hours(r[f"difficulty-{n}-hard-all"])}
    assert changed == {"struggling", "typical"}
    for n in ("struggling", "typical"):
        assert r[f"difficulty-{n}-easy-all"]["total"] == r[f"difficulty-{n}-hard-all"]["total"]
    easy, hard = r["difficulty-typical-easy-all"], r["difficulty-typical-hard-all"]
    assert easy["plan"]["COSC 111"] < hard["plan"]["COSC 111"]  # 1 h with easy modules, 2 h with hard ones
    easy, hard = r["difficulty-struggling-easy-all"], r["difficulty-struggling-hard-all"]
    assert easy["plan"]["MATH 100"] > hard["plan"]["MATH 100"]  # 2 h with easy modules, 1 h with hard ones
    assert easy["plan"]["CHEM 121"] < hard["plan"]["CHEM 121"]  # 2 h with easy modules, 3 h with hard ones


# ---- Days-left scenario: the same student at gt7, d3_7 and le2

DAYS_CASES = [
    pytest.param("struggling", marks=pytest.mark.xfail(strict=True, reason=(
        "measured at the presets 0.5 / 1 / 2 (#286): the struggling student's first course alone takes 5 h at gt7, "
        "d3_7 and le2 under both variants (as at the presets before #269; it differed at Balanced = 5)"))),
    "typical",
    "advanced",
]


def test_days_left_scenario_moves_the_exam_through_the_three_states():
    states = [pipeline.days_left_state(d) for d in sc.DAYS_LEFT_DAYS.values()]
    assert states == ["gt7", "d3_7", "le2"]


@pytest.mark.parametrize("variant", VARIANTS)
@pytest.mark.parametrize("persona", DAYS_CASES)
def test_days_left_scenario_records_the_hours_at_each_state_and_at_least_two_differ(persona, variant, rows):
    chosen = {s: rows[variant][f"days-left-{persona}-{s}"]["total"] for s in sc.DAYS_LEFT_DAYS}
    print(f"{variant} {persona}: hours at {chosen}")
    assert len(set(chosen.values())) >= 2


# ---- Lambda scenario: Grades first never gives fewer total hours than Well-being first

@pytest.mark.parametrize("variant", VARIANTS)
@pytest.mark.parametrize("persona", sorted(PERSONAS))
def test_grades_first_never_gives_fewer_total_hours_than_well_being_first_for_the_same_evidence(persona, variant, rows):
    g, w = rows[variant][f"lambda-{persona}-grades"], rows[variant][f"lambda-{persona}-wellbeing"]
    assert (g["lam"], w["lam"]) == (LAMBDA_PRESETS["grades"], LAMBDA_PRESETS["wellbeing"]) and g["H"] == w["H"]
    assert g["p"] == w["p"] and g["s"] == w["s"]  # the same evidence: only lambda differs
    assert g["total"] >= w["total"]


@pytest.mark.parametrize("variant", VARIANTS)
def test_total_hours_never_rise_with_lambda_along_the_sweep(variant, sweeps):
    for name, sweep in sweeps[variant].items():
        totals = [sum(plan.values()) for _, plan in sweep]
        assert totals == sorted(totals, reverse=True), name


@pytest.mark.parametrize("variant", VARIANTS)
def test_the_three_lambda_presets_give_the_same_plan_for_all_three_personas_q21(variant, rows):
    """Q21, measured at the presets 0.5 / 1 / 2 (#286): every persona keeps one plan at all three presets.

    The three personas' tomorrow loads are med or high, where E[stress next] rises by at most 0.0134 from 0 h to 5 h
    (eval/results/sensitivity_v3.md), so a lambda of 2 or less never outweighs their grade gains. The presets do move
    the far-below student (see Known behaviour below); the sweep shows where each persona's plan changes (from 10).
    """
    for p in PERSONAS:
        assert len({hours(rows[variant][f"lambda-{p}-{k}"]) for k in sc.PRESETS}) == 1, p


@pytest.mark.xfail(strict=True, reason="Q21, measured at the presets 0.5 / 1 / 2 (#286): no persona gets fewer hours "
                                       "at Well-being first than at Grades first, under either variant (it held at "
                                       "1 / 5 / 20, #269); the far-below student does (5 h vs 3 h, course_relative)")
@pytest.mark.parametrize("variant", VARIANTS)
def test_well_being_first_gives_strictly_fewer_hours_than_grades_first_for_at_least_one_persona(variant, rows):
    """An expected failure at 0.5 / 1 / 2 (#286) as at the presets before #269."""
    assert any(rows[variant][f"lambda-{p}-wellbeing"]["total"] < rows[variant][f"lambda-{p}-grades"]["total"]
               for p in PERSONAS)


@pytest.mark.parametrize("variant", VARIANTS)
def test_a_higher_lambda_never_gives_more_total_hours_in_any_scenario_at_the_three_presets_q35(variant, cpts):
    """Q35 check (#269, rerun at 0.5 / 1 / 2 in #286): the learned stress table is not monotone in load, so a higher lambda could add hours.

    Every scenario's student is planned at Grades first, Balanced and Well-being first on the same evidence.
    Measured: no scenario gets more hours at a higher preset, under either variant. If a table change ever
    makes one do so, this test fails and the case must be recorded as an expected failure and reported.
    """
    for s in sc.build_scenarios():
        totals = [sum(sc.plan_day(replace(s.persona, lam=k), cpts[variant]).result.dp.hours) for k in sc.PRESETS]
        assert totals == sorted(totals, reverse=True), (s.name, totals)


def test_the_lambda_sweep_finds_where_each_persona_changes_and_rests_in_a_range_that_includes_the_presets(sweeps):
    assert sc.SWEEP_LAMBDAS == (0.1, 0.4, 0.5, 1, 2, 5, 10, 20, 50)
    assert set(sc.LAMBDA_PRESETS.values()) <= set(sc.SWEEP_LAMBDAS)
    changes, rest = sc.sweep_thresholds(sweeps["course_relative"]["struggling"])
    assert changes is not None and rest is not None and changes <= rest
    assert changes > 2.0  # beyond the largest preset
    assert sc.sweep_thresholds(sweeps["course_relative"]["typical"]) == (None, None)  # never in this range


# ---- Known behaviour: a student far below the target studies less as lambda rises, and rests from lambda 5 (committed)

def test_a_student_far_below_the_target_is_told_to_rest_at_balanced_and_well_being_first_within_assessment_tables(
        rows, sweeps):
    """The design's known behaviour (docs/design-v3.md, Decision layer), on the previous within_assessment tables,
    measured at 0.5 / 1 / 2 (#286).

    The reward is a threshold, P(final >= t): for this student the target needs about 90% on the exam, so P is
    about 4% and study moves it by under half a point per hour. Each hour raises E[stress next] by about 0.003, which
    lambda = 1 (Balanced) already charges for more than an hour of study buys, so rest has the highest EU at Balanced
    and Well-being first. At Grades first (0.5) the student is given 1 h.
    """
    assert rows["within_assessment"]["far-below-grades"]["total"] == 1
    for k in ("balanced", "wellbeing"):
        r = rows["within_assessment"][f"far-below-{k}"]
        assert r["bounds"] == {"MATH 100": None}  # not rest-by-bounds: the network was asked
        p, s = r["p"]["MATH 100"], r["s"]
        assert len(p) == 6 and 0 < p[0] < p[5]  # a real, small, rising chance, never zero
        assert all(p[h] - p[0] < r["lam"] * (s[h] - s[0]) for h in range(1, 6))  # every hour costs more than it buys
        assert r["total"] == 0
    first = sweeps["within_assessment"]["far-below"][0]
    assert first[0] == 0.1 and sum(first[1].values()) > 0  # lambda is what sends it to rest


def test_the_far_below_student_at_the_three_presets_under_the_committed_course_relative_tables(rows, sweeps):
    """Recorded (#270, measured on the committed tables at 0.5 / 1 / 2, #286): study moves P more than on the previous
    tables, so the far-below student studies 5 h at Grades first and Balanced and 3 h at Well-being first. It first
    rests at lambda 5 in the sweep, beyond the largest preset (at 1 / 5 / 20, #269, it rested from Balanced)."""
    totals = [rows["course_relative"][f"far-below-{k}"]["total"] for k in sc.PRESETS]
    assert totals == [5, 5, 3]
    assert sc.sweep_thresholds(sweeps["course_relative"]["far-below"]) == (2, 5)


def test_a_target_the_bounds_allow_but_the_network_cannot_reach_rests_at_every_lambda_for_a_different_reason(rows):
    """Recorded: P = 0 at every hour, so any lambda rests; this is not the threshold-reward behaviour."""
    for v in VARIANTS:
        for preset in ("grades", "wellbeing"):
            r = rows[v][f"unreachable-in-network-{preset}"]
            assert r["bounds"] == {"MATH 100": None}  # bounds first let it through
            assert max(r["p"]["MATH 100"]) < 5e-5 and r["total"] == 0


# ---- Multi-course scenario: different hours for at least two courses on the same day

MULTI_CASES = [(n, v) if (n, v) != ("persona-struggling", "course_relative") else pytest.param(
    n, v, marks=pytest.mark.xfail(strict=True, reason="the struggling persona gets 2 h for each of its three courses "
                                                      "under course_relative"))
               for n in ("persona-struggling", "persona-typical", "multi-course-mixed") for v in VARIANTS]


@pytest.mark.parametrize(("scenario", "variant"), MULTI_CASES)
def test_a_multi_course_day_gives_different_hours_to_at_least_two_courses(scenario, variant, rows):
    r = rows[variant][scenario]
    assert len(r["plan"]) >= 3
    assert len(set(hours(r))) >= 2


# ---- Every scenario's EU table has six actions per course (invariant 5i)

@pytest.mark.parametrize("variant", VARIANTS)
def test_every_scenarios_eu_table_has_six_actions_per_course(variant, rows):
    assert len(rows[variant]) == len(sc.build_scenarios()) > 40
    for name, r in rows[variant].items():
        assert r["p"] and len(r["p"]) == len(r["plan"])
        assert all(len(p) == 6 for p in r["p"].values()), name
        assert len(r["s"]) >= 6
        table = eu_table(list(r["p"].values()), r["s"], r["lam"])
        assert all([row.hours for row in course] == list(ACTIONS) for course in table), name


# ---- The results table is written to eval/results/personas_v3.md

def test_the_results_table_is_written_to_eval_results_personas_v3_md_and_is_what_the_command_regenerates(
        tmp_path, rows, sweeps, capsys):
    out = tmp_path / "personas_v3.md"
    assert sc.main(["--out", str(out)]) == 0
    assert out.read_text() == RESULTS.read_text()  # deterministic, and the committed file is current
    assert sc.render(list(rows["course_relative"].values()), list(rows["within_assessment"].values()),
                     sweeps["course_relative"], sweeps["within_assessment"]) == RESULTS.read_text()


def test_the_results_file_starts_with_the_findings_and_shows_both_variants_for_every_scenario(rows):
    lines = RESULTS.read_text().splitlines()
    assert lines[2].startswith("- Q1 (difficulty)") and lines[3].startswith("- Q21 (lambda)")  # first lines
    table = [ln for ln in lines if ln.startswith("| ") and any(f"| {n} |" in ln for n in rows["course_relative"])]
    assert {ln.split(" | ")[0].removeprefix("| ") for ln in table} >= set(rows["course_relative"])
    assert "| 0.1 | 0.4 | 0.5 | 1 | 2 | 5 | 10 | 20 | 50 |" in RESULTS.read_text()  # the sweep
