"""Issue #187: the v3 hand-built and deterministic tables and the constants module.

One test per acceptance criterion, named after it, then a few extra checks of the conventions
later tasks rely on (state lists, tie guard, the closed form against brute-force integration).
"""

import csv
import itertools
import json
import math
import re
from fractions import Fraction
from pathlib import Path

import numpy as np
import pytest
from bsp_priors import constants_v3 as c
from bsp_priors import hand_built_v3 as hb

LEVEL_VALUES = np.array([0.0, 1.0, 2.0])
TOL = 1e-12


def _half_up(mean: Fraction) -> int:
    """floor(mean + 1/2) in exact arithmetic: the reference the tables are checked against."""
    return math.floor(mean + Fraction(1, 2))


def _level(row: np.ndarray) -> int:
    assert sorted(row.tolist()) == [0.0, 0.0, 1.0]  # one-hot
    return int(np.argmax(row))


# --- Criterion 1 ---------------------------------------------------------------------------------


def test_criterion_1_constants_hold_every_assumed_number_each_with_a_sensitivity_check_comment():
    want = {
        "THETA": 0.2,
        "CRAM": {"le2": 1.5, "d3_7": 1.0, "gt7": 0.5},
        "PREP_BASE": 0.75,
        "PREP_GAIN": 1.5,
        "PREP_DIMINISH": 0.7,
        "PREP_SPACING": {"le2": 0.6, "d3_7": 1.0, "gt7": 1.2},
        "LAMBDA_PRESETS": {"grades": 1.0, "balanced": 5.0, "wellbeing": 20.0},
        "DAILY_CAP_HOURS": 6,
        "LOAD_WINDOW_DAYS": 3,
        "STRESS_WEIGHTS": [0.0, 0.5, 1.0],
        # The rest of design-v3's assumed-numbers table: used by the CSV builders and the evidence.
        "LOAD_CUTS": {"low_max": 0, "med_max": 1},
        "PREP_WINDOW_DAYS": 14,
        "MODULE_DIFFICULTY_POINTS": 5,
        "STUDY_SPACING_CUTS": {"low_max": 2, "med_max": 4},
        "LINKING_MIN_STUDENTS": 300,
        "MASTERY_RANK_SCOPE": "course_relative",
    }
    assert set(c.ASSUMED_CONSTANTS) == set(want) and len(c.ASSUMED_CONSTANTS) == len(want)
    for name, value in want.items():
        assert getattr(c, name) == value, name
    assert list(c.CRAM) == list(c.PREP_SPACING) == c.DAYS_LEFT

    # Every number in the module is either an assumed constant or one of the named non-assumptions.
    not_assumed = {"LEVELS3", "DIFFICULTY3", "DAYS_LEFT", "HOURS", "DECILES", "PCT_BINS", "PCT_EDGES", "K_MIN",
                   "K_MAX", "ROUND_EPS", "ASSUMED_CONSTANTS"}
    public = {n for n in vars(c) if n.isupper()}
    assert public == not_assumed | set(want)

    # Each assumed constant is directly preceded by a comment block naming its sensitivity check.
    lines = Path(c.__file__).read_text().splitlines()
    for name in want:
        at = next(i for i, line in enumerate(lines) if re.match(rf"{name}\b.*=", line))
        block = []
        while at > 0 and lines[at - 1].startswith("#"):
            at -= 1
            block.append(lines[at])
        assert any("Sensitivity check (#210)" in line for line in block), name


def test_issue_269_lambda_presets_are_1_5_and_20_and_the_published_files_carry_the_same_values():
    """The TypeScript constants test (extension/src/model/v3/constants.test.ts) pins the same literals and files."""
    root = Path(__file__).parents[2]
    want = {"grades": 1.0, "balanced": 5.0, "wellbeing": 20.0}
    assert c.LAMBDA_PRESETS == want and list(c.LAMBDA_PRESETS) == ["grades", "balanced", "wellbeing"]
    assert json.loads((root / "priors" / "tables" / "cpts-v3.json").read_text())["constants"]["LAMBDA_PRESETS"] == want
    assert json.loads((root / "shared" / "fixtures" / "decision-v3.json").read_text())["lambda_presets"] == want


# --- Criterion 2 ---------------------------------------------------------------------------------


def test_criterion_2_study_hours_prior_has_six_states_with_probability_one_sixth_each():
    prior = hb.study_hours_prior()
    assert c.HOURS == [0, 1, 2, 3, 4, 5]
    assert prior.shape == (6,)
    assert prior.tolist() == [1 / 6] * 6


# --- Criterion 3 ---------------------------------------------------------------------------------


def test_criterion_3_preparation_shape_rows_sum_to_1_and_three_hand_computed_cells():
    t = hb.preparation_table()
    assert t.shape == (3, 6, 3, 3)  # study so far, hours, days left, preparation level
    assert np.all(t >= 0)
    assert np.allclose(t.sum(axis=-1), 1.0, atol=TOL, rtol=0)

    # z = 0.75 * s + 1.5 * m * (1 - 0.7^h) / (1 - 0.7^5), clamped to [0, 2]; 1 - 0.7^5 = 1 - 0.16807 = 0.83193.
    s, d = c.LEVELS3.index, c.DAYS_LEFT.index
    # Cell 1: low, 3 h, 3-7 days. z = 0 + 1.5 * 1.0 * (1 - 0.343) / 0.83193 = 0.9855 / 0.83193 = 1.185
    # -> P(med) = 0.815, P(high) = 0.185.
    assert t[s("low"), 3, d("d3_7")] == pytest.approx([0.0, 0.815, 0.185], abs=5e-4)
    # Cell 2: high, 0 h, any days left. z = 0.75 * 2 + 0 = 1.5 -> half med, half high.
    for days in c.DAYS_LEFT:
        assert t[s("high"), 0, d(days)] == pytest.approx([0.0, 0.5, 0.5], abs=TOL)
    # Cell 3: med, 1 h, <=2 days. gain = 1.5 * 0.6 * 0.3 / 0.83193 = 0.27 / 0.83193 = 0.324547;
    # z = 0.75 + 0.324547 = 1.074547 -> P(med) = 0.925453, P(high) = 0.074547.
    assert t[s("med"), 1, d("le2")] == pytest.approx([0.0, 0.925453, 0.074547], abs=1e-6)
    # Cell 4: med, 0 h. z = 0.75 -> P(low) = 0.25, P(med) = 0.75.
    assert t[s("med"), 0, d("gt7")] == pytest.approx([0.25, 0.75, 0.0], abs=TOL)
    # Ends of the scale: low with no hours is z = 0; z above 2 is clamped
    # (med, 5 h, 3-7 days: 0.75 + 1.5 = 2.25 -> high; high, 5 h, >7 days: 1.5 + 1.8 = 3.3 -> high).
    assert np.array_equal(t[s("low"), 0], np.tile([1.0, 0.0, 0.0], (3, 1)))
    assert t[s("med"), 5, d("d3_7")].tolist() == [0.0, 0.0, 1.0]
    assert t[s("high"), 5, d("gt7")].tolist() == [0.0, 0.0, 1.0]


# --- Criterion 4 ---------------------------------------------------------------------------------


def test_criterion_4_preparation_is_monotone_with_diminishing_gain_per_hour_and_more_with_days_left():
    expected = hb.preparation_table() @ LEVEL_VALUES  # (study so far, hours, days left)

    # Never falls when study so far rises, and rises strictly with no hours (z = 0, 0.75, 1.5).
    assert np.all(np.diff(expected, axis=0) >= -TOL)
    assert np.all(np.diff(expected[:, 0], axis=0) > 0)
    # Never falls when hours rise, and rises strictly while the scale has room (study so far = low).
    gain_per_hour = np.diff(expected, axis=1)
    assert np.all(gain_per_hour >= -TOL)
    assert np.all(gain_per_hour[0] > 0)
    # The gain per extra hour never grows.
    assert np.all(np.diff(gain_per_hour, axis=1) <= TOL)
    # Same hours, more days left: never lower, and strictly higher once any hour is studied and the
    # scale has room (study so far = low, where z stays below 2).
    by_days = np.diff(expected, axis=2)
    assert np.all(by_days >= -TOL)
    assert np.all(by_days[0, 1:] > 0)


# --- Criterion 5 ---------------------------------------------------------------------------------


def test_criterion_5_load_tomorrow_moves_up_one_level_with_chance_min_1_theta_hours_cram():
    t = hb.load_tomorrow_table()
    assert t.shape == (3, 6, 3, 3)  # base load tomorrow, hours, days left, load tomorrow level
    assert np.allclose(t.sum(axis=-1), 1.0, atol=TOL, rtol=0)

    for (hi, h), (di, days) in itertools.product(enumerate(c.HOURS), enumerate(c.DAYS_LEFT)):
        p = min(1.0, c.THETA * h * c.CRAM[days])
        assert t[0, hi, di] == pytest.approx([1 - p, p, 0.0], abs=TOL)  # low: stays, or up to med
        assert t[1, hi, di] == pytest.approx([0.0, 1 - p, p], abs=TOL)  # med: stays, or up to high
        assert t[2, hi, di].tolist() == [0.0, 0.0, 1.0]  # high stays high
    # 0 hours changes nothing.
    for base in range(3):
        assert np.array_equal(t[base, 0], np.tile(np.eye(3)[base], (3, 1)))

    d = c.DAYS_LEFT.index
    # By hand: 3 h, <=2 days: 0.2 * 3 * 1.5 = 0.9. 2 h, >7 days: 0.2 * 2 * 0.5 = 0.2.
    assert t[0, 3, d("le2")] == pytest.approx([0.1, 0.9, 0.0], abs=TOL)
    assert t[1, 2, d("gt7")] == pytest.approx([0.0, 0.8, 0.2], abs=TOL)
    # The cap: 4 h, <=2 days: 0.2 * 4 * 1.5 = 1.2 -> 1. 5 h, 3-7 days: 0.2 * 5 * 1 = 1.
    assert t[0, 4, d("le2")].tolist() == [0.0, 1.0, 0.0]
    assert t[1, 5, d("d3_7")].tolist() == [0.0, 0.0, 1.0]


# --- Criterion 6 ---------------------------------------------------------------------------------


def test_criterion_6_deterministic_tables_for_k_3_to_8_round_half_up_pinning_k_4_means_0_5_and_1_5():
    for K in range(c.K_MIN, c.K_MAX + 1):
        difficulty, mastery = hb.exam_difficulty_table(K), hb.overall_mastery_table(K)
        assert difficulty.shape == mastery.shape == (3,) * K + (3,)
        assert difficulty.reshape(-1, 3).shape[0] == 3**K  # 3^K rows
        assert np.array_equal(difficulty, mastery)
        for levels in itertools.product(range(3), repeat=K):
            assert _level(difficulty[levels]) == _half_up(Fraction(sum(levels), K)), levels

    for table in (hb.exam_difficulty_table(4), hb.overall_mastery_table(4)):
        # Mean 0.5 rounds up to 1 (Python's round(0.5) would give 0).
        assert _level(table[1, 1, 0, 0]) == 1
        assert _level(table[0, 0, 0, 2]) == 1
        # Mean 1.5 rounds up to 2.
        assert _level(table[2, 2, 1, 1]) == 2
        assert _level(table[0, 2, 2, 2]) == 2
        # Just either side of the halves: 0.25 -> 0, 0.75 -> 1, 1.25 -> 1, 1.75 -> 2.
        assert [_level(table[u]) for u in [(1, 0, 0, 0), (1, 1, 1, 0), (2, 1, 1, 1), (2, 2, 2, 1)]] == [0, 1, 1, 2]


# --- Criterion 7 ---------------------------------------------------------------------------------


def test_criterion_7_overall_mastery_uses_the_weighted_mean_and_equal_weights_reproduce_unweighted():
    weighted = hb.overall_mastery_table(3, [3, 1, 1])
    unweighted = hb.overall_mastery_table(3)
    # (0, 1, 1): weighted (0 + 1 + 1) / 5 = 0.4 -> low; unweighted 2/3 -> med.
    assert (_level(weighted[0, 1, 1]), _level(unweighted[0, 1, 1])) == (0, 1)
    # (2, 1, 1): weighted (6 + 1 + 1) / 5 = 1.6 -> high; unweighted 4/3 -> med.
    assert (_level(weighted[2, 1, 1]), _level(unweighted[2, 1, 1])) == (2, 1)
    # (1, 0, 0) with weights 2, 1, 1: weighted mean exactly 0.5 -> med (round half up).
    assert _level(hb.overall_mastery_table(3, [2, 1, 1])[1, 0, 0]) == 1

    # Whole tables against exact arithmetic, weights in M_1..M_K order. Whole-number weights (design-v3)
    # and the same weights as shares of the exam give the same table.
    for weights in ([3, 1, 1], [1, 2, 3, 4], [5, 1, 1, 1, 2], [2, 0, 1]):
        table = hb.overall_mastery_table(len(weights), weights)
        for levels in itertools.product(range(3), repeat=len(weights)):
            mean = Fraction(sum(w * x for w, x in zip(weights, levels)), sum(weights))
            assert _level(table[levels]) == _half_up(mean), (weights, levels)
        shares = [w / sum(weights) for w in weights]
        assert np.array_equal(hb.overall_mastery_table(len(weights), shares), table), weights

    # Equal weights, on any scale, reproduce the unweighted table.
    for K in range(c.K_MIN, c.K_MAX + 1):
        for weight in (1.0, 0.1, 1 / K, 7.3):
            assert np.array_equal(hb.overall_mastery_table(K, [weight] * K), hb.overall_mastery_table(K)), (K, weight)


def test_overall_mastery_weighted_tie_guard_rounds_a_true_half_up_despite_float_error():
    # Weights 0.1, 0.2, 0.3 and levels (0, 0, 1): the true mean is 0.3 / 0.6 = 0.5, but in floating
    # point 0.1 + 0.2 + 0.3 = 0.6000000000000001 and the quotient falls just below 0.5.
    assert 0.3 / (0.1 + 0.2 + 0.3) < 0.5
    table = hb.overall_mastery_table(3, [0.1, 0.2, 0.3])
    assert _level(table[0, 0, 1]) == 1
    # The same weights as integers give the same table.
    assert np.array_equal(table, hb.overall_mastery_table(3, [1, 2, 3]))


def test_overall_mastery_rejects_bad_weights():
    for bad in ([1, 1], [1, 1, -1], [0, 0, 0], [1, 1, float("nan")]):
        with pytest.raises(ValueError):
            hb.overall_mastery_table(3, bad)


# --- Criterion 8 ---------------------------------------------------------------------------------


def test_criterion_8_final_pct_table_spreads_bins_uniformly_columns_sum_to_1_and_w_0_and_1_are_identity():
    identity = np.eye(11)
    # w = 0 returns the coursework bin whatever the exam bin; w = 1 the exam bin. Exactly.
    assert np.array_equal(hb.final_pct_table(0.0), np.broadcast_to(identity[:, None, :], (11, 11, 11)))
    assert np.array_equal(hb.final_pct_table(1.0), np.broadcast_to(identity[None, :, :], (11, 11, 11)))

    for w in (0.0, 0.2, 0.35, 0.5, 0.999, 1.0):
        t = hb.final_pct_table(w)
        assert t.shape == (11, 11, 11)  # coursework bin, exam bin, final bin
        assert np.all(t >= 0)
        assert np.allclose(t.sum(axis=-1), 1.0, atol=TOL, rtol=0)  # every column sums to 1

    t = hb.final_pct_table(0.5)
    b = c.PCT_BINS.index
    # Both parents in 50-54: the final is in [50, 55) for certain.
    assert t[b("50-54"), b("50-54")] == pytest.approx(identity[b("50-54")], abs=TOL)
    # Coursework in [50, 55), exam in [55, 60): final is triangular on [52.5, 57.5], symmetric about 55.
    row = np.zeros(11)
    row[[b("50-54"), b("55-59")]] = 0.5
    assert t[b("50-54"), b("55-59")] == pytest.approx(row, abs=TOL)
    # Coursework in [0, 50), exam in [90, 100]: final = 45 + U[0, 25] + U[0, 5], a trapezoid on [45, 75]
    # with a = 5, b = 25. CDF at 50, 55, 60, 64, 68, 72, 76: 25/250 = 0.1; (10 - 2.5)/25 = 0.3;
    # 12.5/25 = 0.5; 16.5/25 = 0.66; 20.5/25 = 0.82; 1 - 3^2/250 = 0.964; 1. Differences:
    assert t[b("<50"), b("90-100")] == pytest.approx([0.1, 0.2, 0.2, 0.16, 0.16, 0.144, 0.036, 0, 0, 0, 0], abs=TOL)

    # Swapping the parents and the weight gives the same distribution.
    assert np.allclose(hb.final_pct_table(0.3), hb.final_pct_table(0.7).transpose(1, 0, 2), atol=1e-12, rtol=0)

    for bad in (-0.1, 1.1, float("nan")):
        with pytest.raises(ValueError):
            hb.final_pct_table(bad)


def test_final_pct_table_closed_form_matches_brute_force_integration_over_uniform_bins():
    n = 300  # midpoints per parent bin; the grid error is of order 1/n
    edges = np.array(c.PCT_EDGES)
    mid = (np.arange(n) + 0.5) / n
    for w in (0.3, 0.6):
        table = hb.final_pct_table(w)
        for ci, ei in itertools.product(range(11), repeat=2):
            coursework = edges[ci] + mid * (edges[ci + 1] - edges[ci])
            exam = edges[ei] + mid * (edges[ei + 1] - edges[ei])
            final = (1 - w) * coursework[:, None] + w * exam[None, :]
            counts = np.bincount(np.searchsorted(edges[1:-1], final.ravel(), side="right"), minlength=11)
            assert np.allclose(table[ci, ei], counts / n**2, atol=0.01, rtol=0), (w, ci, ei)


def test_final_pct_table_matches_the_design_v3_one_line_closed_form():
    def g(u: float) -> float:
        return max(0.0, u) ** 2 / 2

    edges = c.PCT_EDGES
    for w in (0.01, 0.2, 0.35, 0.5, 0.8, 0.99):
        table = hb.final_pct_table(w)
        for ci, ei in itertools.product(range(11), repeat=2):
            a1, b1 = (1 - w) * edges[ci], (1 - w) * edges[ci + 1]  # the two scaled intervals
            a2, b2 = w * edges[ei], w * edges[ei + 1]
            cdf = [(g(x - a1 - a2) - g(x - b1 - a2) - g(x - a1 - b2) + g(x - b1 - b2)) / ((b1 - a1) * (b2 - a2))
                   for x in edges]
            assert np.allclose(table[ci, ei], np.diff(cdf), atol=1e-10, rtol=0), (w, ci, ei)


# --- Criterion 9 ---------------------------------------------------------------------------------


def test_criterion_9_p_at_least_spreads_the_bin_containing_t_uniformly_at_t_50_72_and_90():
    #       <50  50-54 55-59 60-63 64-67 68-71 72-75 76-79 80-84 85-89 90-100
    dist = [0.05, 0.05, 0.05, 0.05, 0.10, 0.10, 0.15, 0.15, 0.10, 0.10, 0.10]
    assert sum(dist) == pytest.approx(1.0)
    # t on a bin edge: nothing of the bin below, all of the bin that starts at t.
    assert hb.p_at_least(dist, 50) == pytest.approx(0.95, abs=TOL)
    assert hb.p_at_least(dist, 72) == pytest.approx(0.15 + 0.15 + 0.10 + 0.10 + 0.10, abs=TOL)
    assert hb.p_at_least(dist, 90) == pytest.approx(0.10, abs=TOL)
    # t inside a bin: that bin contributes (hi - t) / (hi - lo) of its mass.
    assert hb.p_at_least(dist, 87) == pytest.approx(0.10 * (90 - 87) / 5 + 0.10, abs=TOL)  # in 85-89
    assert hb.p_at_least(dist, 74) == pytest.approx(0.15 * (76 - 74) / 4 + 0.15 + 0.30, abs=TOL)  # in 72-75
    assert hb.p_at_least(dist, 95) == pytest.approx(0.10 * (100 - 95) / 10, abs=TOL)  # in 90-100
    assert hb.p_at_least(dist, 25) == pytest.approx(0.05 * (50 - 25) / 50 + 0.95, abs=TOL)  # in <50
    # Outside the scale.
    assert hb.p_at_least(dist, 0) == pytest.approx(1.0, abs=TOL)
    assert hb.p_at_least(dist, -5) == pytest.approx(1.0, abs=TOL)
    assert hb.p_at_least(dist, 100) == 0.0
    assert hb.p_at_least(dist, 101) == 0.0
    # Works on a row of the Final % table and returns a plain float.
    row = hb.final_pct_table(0.5)[c.PCT_BINS.index("<50"), c.PCT_BINS.index("90-100")]
    assert isinstance(hb.p_at_least(row, 50), float)
    assert hb.p_at_least(row, 50) == pytest.approx(0.9, abs=TOL)
    assert hb.p_at_least(row, 72) == pytest.approx(0.036, abs=TOL)

    with pytest.raises(ValueError):
        hb.p_at_least(dist[:10], 50)


# --- State lists ---------------------------------------------------------------------------------


def test_state_lists_and_percent_bins_match_the_ubc_grades_csv():
    assert c.LEVELS3 == ["low", "med", "high"]
    assert c.DIFFICULTY3 == ["easy", "med", "hard"]
    assert c.DAYS_LEFT == ["le2", "d3_7", "gt7"]
    assert c.HOURS == [0, 1, 2, 3, 4, 5]
    assert c.DECILES == list(range(1, 11))
    assert (c.K_MIN, c.K_MAX) == (3, 8)

    with (Path(__file__).parents[1] / "tables" / "ubc_grade_bins.csv").open(newline="") as f:
        in_csv = list(dict.fromkeys(row["bin"] for row in csv.DictReader(f)))  # order of first appearance
    assert c.PCT_BINS == in_csv
    assert len(c.PCT_BINS) == 11 and len(c.PCT_EDGES) == 12
    assert c.PCT_EDGES == sorted(c.PCT_EDGES) and (c.PCT_EDGES[0], c.PCT_EDGES[-1]) == (0.0, 100.0)
    # Each named bin starts at its lower edge and the next bin starts one percent after its last.
    for name, lo, hi in zip(c.PCT_BINS[1:], c.PCT_EDGES[1:], c.PCT_EDGES[2:]):
        first, last = (int(x) for x in name.split("-"))
        assert first == lo and (last + 1 == hi or last == hi == 100)
