"""Tests for the v3 pgmpy networks (issue #189), one per acceptance criterion, on a synthetic cpts dict."""

import itertools
import time
from pathlib import Path

import numpy as np
import pytest
from bsp_eval import network_v3
from bsp_eval.network_v3 import (
    build_grade_network,
    build_stress_network,
    expected_stress_next,
    load_cpts,
    p_final_at_least,
    query_final,
    stress_curve,
)
from bsp_priors.constants_v3 import (
    DAYS_LEFT,
    DECILES,
    DIFFICULTY3,
    HOURS,
    LEVELS3,
    PCT_BINS,
    STRESS_WEIGHTS,
)
from bsp_priors.hand_built_v3 import (
    load_tomorrow_table,
    overall_mastery_table,
    p_at_least,
    preparation_table,
    study_hours_prior,
)
from pgmpy.inference import BeliefPropagation
from pgmpy.models import DiscreteBayesianNetwork

ROOT = Path(__file__).parents[2]
CPTS_V3 = ROOT / "priors" / "tables" / "cpts-v3.json"
TARGETS = [50, 64, 72, 80, 90]
BASE_EV = {"days_left": "d3_7", "coursework_pct": "72-75"}


def _bump(n: int, mean: float, sd: float) -> list[float]:
    """A discretised normal over n ordered states: shifting the mean up gives a monotone likelihood
    ratio, so every such table is stochastically increasing in its parents."""
    p = np.exp(-((np.arange(n) - mean) ** 2) / (2 * sd**2))
    return (p / p.sum()).tolist()


def _table(parents: list[str], parent_states: dict, states: list, values) -> dict:
    return {"parents": parents, "parent_states": {p: parent_states[p] for p in parents}, "states": states,
            "values": np.asarray(values).tolist()}


def synthetic_cpts(seed: int = 0) -> dict:
    """A small cpts-v3.json-shaped dict: seeded Dirichlet rows, monotone bumps where a test needs a
    direction, hand-built tables from hand_built_v3."""
    rng = np.random.default_rng(seed)
    S = {"course_difficulty": DIFFICULTY3, "study_so_far": LEVELS3, "days_left": DAYS_LEFT, "study_hours": HOURS,
         "module_difficulty": DIFFICULTY3, "overall_mastery": LEVELS3, "preparation": LEVELS3,
         "exam_difficulty": DIFFICULTY3, "exam_standing": DECILES, "stress_now": LEVELS3, "load_tomorrow": LEVELS3,
         "load_now": LEVELS3, "base_load_tomorrow": LEVELS3}

    def dirichlet(*shape: int) -> np.ndarray:
        return rng.dirichlet(np.full(shape[-1], 2.0), size=shape[:-1])

    exam_pct = [_bump(11, 10 * x / 9, 1.5) for x in range(10)]
    exam_pct_hard = [_bump(11, 10 * x / 9 - 1.5, 1.5) for x in range(10)]
    t = {
        "course_difficulty": _table([], S, DIFFICULTY3, dirichlet(3)),
        "study_so_far": _table([], S, LEVELS3, dirichlet(3)),
        "days_left": _table([], S, DAYS_LEFT, [1 / 3] * 3),
        "study_hours": _table([], S, HOURS, study_hours_prior()),
        "coursework_pct": _table([], S, PCT_BINS, [1 / 11] * 11),
        "module_difficulty": _table(["course_difficulty"], S, DIFFICULTY3, [_bump(3, c, 0.9) for c in range(3)]),
        "mastery": _table(["study_so_far", "module_difficulty"], S, LEVELS3,
                          [[_bump(3, s - 0.7 * (d - 1), 0.8) for d in range(3)] for s in range(3)]),
        "preparation": _table(["study_so_far", "study_hours", "days_left"], S, LEVELS3, preparation_table()),
        "exam_standing": _table(["overall_mastery", "preparation", "exam_difficulty"], S, DECILES,
                                [[[_bump(10, 4.5 + 2 * (m - 1) + 1.5 * (p - 1) - 0.8 * (e - 1), 2.0) for e in range(3)]
                                  for p in range(3)] for m in range(3)]),
        "exam_pct": {**_table(["exam_standing"], S, PCT_BINS, exam_pct), "by_course": {"HARD 101": exam_pct_hard}},
        "load_now": _table([], S, LEVELS3, [1 / 3] * 3),
        "base_load_tomorrow": _table([], S, LEVELS3, [1 / 3] * 3),
        "stress_now": _table(["load_now"], S, LEVELS3, dirichlet(3, 3)),
        "load_tomorrow": _table(["base_load_tomorrow", "study_hours", "days_left"], S, LEVELS3, load_tomorrow_table()),
        "stress_next": _table(["stress_now", "load_tomorrow"], S, LEVELS3, dirichlet(3, 3, 3)),
    }
    return {"model_version": "3.0.0", "alpha": 1.0, "tables": t}


@pytest.fixture(scope="module")
def cpts() -> dict:
    return synthetic_cpts()


def expected_grade_edges(K: int) -> set[tuple[str, str]]:
    """The edges of design-v3's grade network table, written out by hand."""
    e = {("study_so_far", "preparation"), ("study_hours", "preparation"), ("days_left", "preparation"),
         ("overall_mastery", "exam_standing"), ("preparation", "exam_standing"), ("exam_difficulty", "exam_standing"),
         ("exam_standing", "exam_pct"), ("coursework_pct", "final_pct"), ("exam_pct", "final_pct")}
    for i in range(1, K + 1):
        d, m = f"module_difficulty_{i}", f"mastery_{i}"
        e |= {("course_difficulty", d), ("study_so_far", m), (d, m), (d, "exam_difficulty"), (m, "overall_mastery")}
    return e


@pytest.mark.parametrize("K", [3, 4, 6, 8])
def test_grade_network_passes_check_model_with_design_nodes_and_edges(cpts, K):
    model = build_grade_network(cpts, K, 0.5)
    assert model.check_model()
    assert len(model.nodes()) == 13 + 2 * (K - 1)
    assert set(model.edges()) == expected_grade_edges(K)
    assert set(model.nodes()) == {n for e in expected_grade_edges(K) for n in e}


@pytest.mark.parametrize("K", [3, 4, 6, 8])
def test_parameter_tying_every_difficulty_and_every_mastery_share_one_table(cpts, K):
    model = build_grade_network(cpts, K, 0.5)
    t = cpts["tables"]
    for i in range(1, K + 1):
        d, m = model.get_cpds(f"module_difficulty_{i}"), model.get_cpds(f"mastery_{i}")
        assert d.variables == [f"module_difficulty_{i}", "course_difficulty"]
        assert m.variables == [f"mastery_{i}", "study_so_far", f"module_difficulty_{i}"]
        np.testing.assert_array_equal(np.moveaxis(d.values, 0, -1), t["module_difficulty"]["values"])
        np.testing.assert_array_equal(np.moveaxis(m.values, 0, -1), t["mastery"]["values"])


def test_build_grade_network_uses_coverage_weights_and_the_course_linking_table(cpts):
    model = build_grade_network(cpts, 3, 0.5, coverage=[2, 1, 1], course="HARD 101")
    om = model.get_cpds("overall_mastery").values
    np.testing.assert_array_equal(np.moveaxis(om, 0, -1), overall_mastery_table(3, [2, 1, 1]))
    pct = model.get_cpds("exam_pct").values
    np.testing.assert_allclose(pct.T, cpts["tables"]["exam_pct"]["by_course"]["HARD 101"])
    pooled = build_grade_network(cpts, 3, 0.5, course="NOT IN FILE").get_cpds("exam_pct").values
    np.testing.assert_allclose(pooled.T, cpts["tables"]["exam_pct"]["values"])


def test_stress_network_has_nodes_14_to_18_days_left_study_hours_and_design_edges(cpts):
    model = build_stress_network(cpts)
    assert model.check_model()
    assert set(model.nodes()) == {"load_now", "base_load_tomorrow", "stress_now", "load_tomorrow", "stress_next",
                                  "days_left", "study_hours"}
    assert set(model.edges()) == {("load_now", "stress_now"), ("base_load_tomorrow", "load_tomorrow"),
                                  ("study_hours", "load_tomorrow"), ("days_left", "load_tomorrow"),
                                  ("stress_now", "stress_next"), ("load_tomorrow", "stress_next")}


def test_no_node_is_an_action_utility_or_plan_and_study_hours_has_six_states(cpts):
    for model in (build_grade_network(cpts, 3, 0.5), build_grade_network(cpts, 8, 0.5), build_stress_network(cpts)):
        for node in model.nodes():
            assert not any(word in node.lower() for word in ("action", "utility", "plan", "eu", "decision"))
        assert model.get_cpds("study_hours").state_names["study_hours"] == [0, 1, 2, 3, 4, 5]
        assert model.get_parents("study_hours") == []


class _CountingVE(network_v3.VariableElimination):
    calls = 0

    def query(self, *args, **kwargs):
        type(self).calls += 1
        return super().query(*args, **kwargs)


# BeliefPropagation (the reference) divides 0 by 0 on the deterministic tables' zero rows; its answer is unaffected.
@pytest.mark.filterwarnings("ignore:invalid value encountered in divide:RuntimeWarning")
@pytest.mark.parametrize("K", [3, 4])
def test_query_final_uses_variable_elimination_and_returns_11_bins_for_each_hours_value(cpts, K, monkeypatch):
    monkeypatch.setattr(network_v3, "VariableElimination", _CountingVE)
    _CountingVE.calls = 0
    model = build_grade_network(cpts, K, 0.4)
    ev = {**BASE_EV, "mastery_1": "high"}
    bp = BeliefPropagation(model)  # a second exact algorithm, as an independent check
    for h in HOURS:
        dist = query_final(model, ev, h)
        assert len(dist) == 11 and all(isinstance(p, float) for p in dist)
        assert sum(dist) == pytest.approx(1.0, abs=1e-12)
        ref = bp.query(["final_pct"], {**ev, "study_hours": h}, show_progress=False)
        np.testing.assert_allclose(dist, [ref.get_value(final_pct=b) for b in PCT_BINS], atol=1e-12)
        for t in TARGETS:
            assert p_final_at_least(model, ev, h, t) == pytest.approx(p_at_least(dist, t), abs=1e-15)
    assert _CountingVE.calls == len(HOURS) * (1 + len(TARGETS))


def _stress_by_hand(cpts: dict, ev: dict, h: int) -> float:
    """S(h) = sum_{s, l'} P(s | load now) P(l' | base load, h, days) P(S' | s, l'), weighted 0 / 0.5 / 1."""
    t = cpts["tables"]
    now = np.asarray(t["stress_now"]["values"])[LEVELS3.index(ev["load_now"])]
    if "stress_now" in ev:
        now = np.eye(3)[LEVELS3.index(ev["stress_now"])]
    lt = np.asarray(t["load_tomorrow"]["values"])[LEVELS3.index(ev["base_load_tomorrow"]), h,
                                                  DAYS_LEFT.index(ev["days_left"])]
    nxt = np.einsum("s,l,slx->x", now, lt, np.asarray(t["stress_next"]["values"]))
    return float(nxt @ STRESS_WEIGHTS)


@pytest.mark.parametrize("days", DAYS_LEFT)
@pytest.mark.parametrize("tap", [None, "high"])
def test_expected_stress_next_uses_variable_elimination_caps_total_hours_at_5_with_nearest_exam_days_left(
        cpts, days, tap, monkeypatch):
    monkeypatch.setattr(network_v3, "VariableElimination", _CountingVE)
    _CountingVE.calls = 0
    model = build_stress_network(cpts)
    ev = {"load_now": "med", "base_load_tomorrow": "low", "days_left": days}  # days: nearest exam, from the caller
    if tap:
        ev["stress_now"] = tap
    for h in HOURS:
        assert expected_stress_next(model, ev, h) == pytest.approx(_stress_by_hand(cpts, ev, h), abs=1e-12)
    assert _CountingVE.calls == len(HOURS)
    for total in (6, 7, 10):  # a multi-course day above 5 hours is evaluated at 5
        assert expected_stress_next(model, ev, total) == pytest.approx(_stress_by_hand(cpts, ev, 5), abs=1e-12)
    curve = stress_curve(model, ev, 7)
    assert len(curve) == 8 and curve[5] == curve[6] == curve[7]
    assert curve[:6] == pytest.approx([_stress_by_hand(cpts, ev, h) for h in HOURS], abs=1e-12)


def _marginal(model: DiscreteBayesianNetwork, node: str, ev: dict) -> np.ndarray:
    f = network_v3.VariableElimination(model).query([node], ev, show_progress=False)
    return np.array([f.get_value(**{node: s}) for s in f.state_names[node]])


def test_backward_then_forward_two_high_masteries_raise_study_so_far_and_an_ungraded_mastery(cpts):
    model = build_grade_network(cpts, 4, 0.5)
    ev = {**BASE_EV, "study_hours": 2}
    graded = {**ev, "mastery_1": "high", "mastery_2": "high"}
    assert _marginal(model, "study_so_far", graded)[2] > _marginal(model, "study_so_far", ev)[2]  # backward
    assert _marginal(model, "mastery_4", graded)[2] > _marginal(model, "mastery_4", ev)[2]  # then forward


def test_with_course_difficulty_observed_module_difficulty_evidence_moves_no_other_difficulty_unless_two_masteries_are(
        cpts):
    model = build_grade_network(cpts, 4, 0.5)
    ev = {**BASE_EV, "study_hours": 2, "course_difficulty": "med"}
    # No mastery observed: the fork at Course difficulty is blocked, so D_1 says nothing about D_2.
    no_m = [_marginal(model, "module_difficulty_2", {**ev, "module_difficulty_1": d}) for d in DIFFICULTY3]
    for m in no_m[1:]:
        np.testing.assert_allclose(m, no_m[0], atol=1e-12)
    assert not model.is_dconnected("module_difficulty_1", "module_difficulty_2", observed=list(ev))
    # M_1 and M_2 observed, Study so far not: D_1 -> M_1 <- Study so far -> M_2 <- D_2 is open.
    ev2 = {**ev, "mastery_1": "high", "mastery_2": "high"}
    two_m = [_marginal(model, "module_difficulty_2", {**ev2, "module_difficulty_1": d}) for d in DIFFICULTY3]
    assert np.abs(two_m[0] - two_m[2]).max() > 1e-3
    assert model.is_dconnected("module_difficulty_1", "module_difficulty_2", observed=list(ev2))


def test_stress_evidence_never_changes_p_final_at_least(cpts):
    grade, stress = build_grade_network(cpts, 3, 0.5), build_stress_network(cpts)
    assert not set(grade.nodes()) & {"load_now", "base_load_tomorrow", "stress_now", "load_tomorrow", "stress_next"}
    # Strictly one DAG (design-v3, Grade network): join the two models on Days left and Study hours.
    joint = DiscreteBayesianNetwork()
    joint.add_edges_from(list(grade.edges()) + list(stress.edges()))
    joint.add_cpds(*grade.get_cpds(), *(c for c in stress.get_cpds() if c.variable not in grade.nodes()))
    assert joint.check_model()
    for s in ("load_now", "base_load_tomorrow", "stress_now", "load_tomorrow", "stress_next"):
        assert not joint.is_dconnected("final_pct", s, observed=["days_left", "study_hours", "coursework_pct"])
    ev = {**BASE_EV, "mastery_1": "med"}
    for h in HOURS:
        base = [p_final_at_least(grade, ev, h, t) for t in TARGETS]
        for load_now in LEVELS3:
            for base_load in LEVELS3:
                for tap in (None, *LEVELS3):
                    sev = {"load_now": load_now, "base_load_tomorrow": base_load} | ({"stress_now": tap} if tap else {})
                    got = [p_final_at_least(joint, {**ev, **sev}, h, t) for t in TARGETS]
                    assert got == pytest.approx(base, abs=1e-12)


@pytest.mark.parametrize("K", [3, 4])
@pytest.mark.parametrize("ev", [{}, {"study_so_far": "low"}, {"study_so_far": "high"},
                                {"mastery_1": "low", "module_difficulty_1": "hard"},
                                {"mastery_1": "high", "mastery_2": "med", "course_difficulty": "easy"}])
def test_more_study_hours_never_lowers_p_final_at_least(cpts, K, ev):
    model = build_grade_network(cpts, K, 0.5)
    for days in DAYS_LEFT:
        full = {**BASE_EV, **ev, "days_left": days}
        dists = [query_final(model, full, h) for h in HOURS]
        for t in TARGETS:
            ps = [p_at_least(d, t) for d in dists]
            assert all(b >= a - 1e-12 for a, b in itertools.pairwise(ps)), (days, t, ps)


@pytest.mark.parametrize("graded", [{}, {"mastery_1": "high", "module_difficulty_1": "hard", "mastery_3": "low"}])
def test_k8_grade_query_for_all_six_hours_values_finishes_in_under_60_seconds(cpts, graded):
    """Nothing graded is the largest case: all 16 module nodes are summed out."""
    model = build_grade_network(cpts, 8, 0.5, coverage=[1, 2, 1, 1, 3, 1, 1, 2])
    ev = {**BASE_EV, **graded}
    start = time.perf_counter()
    dists = [query_final(model, ev, h) for h in HOURS]
    elapsed = time.perf_counter() - start
    assert all(sum(d) == pytest.approx(1.0, abs=1e-12) for d in dists)
    assert elapsed < 60, f"K = 8, six hours values took {elapsed:.1f} s"


@pytest.mark.skipif(not CPTS_V3.exists(), reason="priors/tables/cpts-v3.json is not built yet (issue #188)")
def test_full_queries_run_on_the_committed_cpts_v3_json():
    cpts = load_cpts(CPTS_V3)
    grade, stress = build_grade_network(cpts, 3, 0.5), build_stress_network(cpts)
    for h in HOURS:
        assert sum(query_final(grade, BASE_EV, h)) == pytest.approx(1.0, abs=1e-9)
        assert 0.0 <= p_final_at_least(grade, BASE_EV, h, 72) <= 1.0
    curve = stress_curve(stress, {"load_now": "med", "base_load_tomorrow": "med", "days_left": "le2"}, 6)
    assert len(curve) == 7 and all(0.0 <= s <= 1.0 for s in curve)
