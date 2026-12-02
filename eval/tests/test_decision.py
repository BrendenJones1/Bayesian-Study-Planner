"""Issue #190: the v3 decision layer (docs/overview-v3.md, "Decision layer (outside the networks)").

One test (or a small group) per acceptance criterion, named after it. The brute-force reference
below enumerates all 6^n plans and applies the tie rule directly, sharing no code with the solvers.
"""

import ast
import itertools
import random
import sys
from pathlib import Path

import pytest
from bsp_eval import decision
from bsp_eval.decision import (
    ACTIONS,
    TIE_TOL,
    apply_bounds,
    compare,
    eu_table,
    format_eu_table,
    solve_dp,
    solve_greedy,
)

LAMBDAS = (0.1, 0.4, 1.0)  # grades first, balanced, well-being first
FLAT_S = [0.0] * 26  # stress the same at every total, for the tests where it plays no part


def eu(p, s, lam, hours):
    return sum(row[h] for row, h in zip(p, hours)) - lam * s[sum(hours)]


def brute_force(p, s, lam, H, fixed=None):
    """Best of all 6^n plans within H: highest EU, then fewer total hours, then the earlier course.

    A fixed course may only take 0 h.
    """
    fixed = fixed or [False] * len(p)
    plans = [h for h in itertools.product(ACTIONS, repeat=len(p))
             if sum(h) <= H and not any(a and held for a, held in zip(h, fixed))]
    value = {h: eu(p, s, lam, h) for h in plans}
    tied = [h for h in plans if value[h] >= max(value.values()) - TIE_TOL]
    fewest = min(map(sum, tied))
    return max(h for h in tied if sum(h) == fewest)  # lexicographically largest: earlier course first


def random_instance(rng, i, *, grid=False):
    """Instance i of a sweep over 1 to 5 courses and H from 0 to 12; p is not monotone.

    With grid=True every number is a small binary fraction, so sums are exact and ties are common.
    """
    n, H = 1 + i % 5, (i // 5) % 13
    top = min(H, 5 * n)  # s covers exactly the totals a plan can reach
    if grid:
        p = [[rng.randrange(3) / 2 for _ in ACTIONS] for _ in range(n)]
        s = [rng.randrange(3) / 2 for _ in range(top + 1)]
        return p, s, (0.25, 0.5, 1.0)[i % 3], H
    p = [[rng.random() for _ in ACTIONS] for _ in range(n)]
    s = [rng.random() for _ in range(top + 1)]
    if i % 2:  # half the instances have stress rising with hours, as the stress network gives
        s.sort()
    return p, s, LAMBDAS[i % 3], H


def peaked(a):
    """A row whose best action is a: gains of 0.1 per hour up to a, losses after it."""
    return [1 - 0.1 * abs(h - a) for h in ACTIONS]


# --- criterion 1: all six actions, everywhere (invariant 5i) ---

def test_criterion_1_actions_are_zero_to_five_hours():
    assert ACTIONS == (0, 1, 2, 3, 4, 5)


def test_criterion_1_every_course_eu_table_has_six_rows():
    rng = random.Random(1)
    for n in range(1, 6):
        p = [[rng.random() for _ in ACTIONS] for _ in range(n)]
        table = eu_table(p, [0.1 * h for h in ACTIONS], 0.4)
        assert len(table) == n
        for rows in table:
            assert len(rows) == 6
            assert tuple(r.hours for r in rows) == ACTIONS


@pytest.mark.parametrize("width", [3, 5, 7])
def test_criterion_1_every_function_rejects_a_course_without_exactly_six_actions(width):
    p = [[0.5] * 6, [0.5] * width]
    for call in (lambda: eu_table(p, FLAT_S, 0.4), lambda: solve_dp(p, FLAT_S, 0.4, 6),
                 lambda: solve_greedy(p, FLAT_S, 0.4, 6), lambda: compare(p, FLAT_S, 0.4, 6),
                 lambda: format_eu_table(p, FLAT_S, 0.4, (0, 0))):
        with pytest.raises(ValueError, match="six"):
            call()


@pytest.mark.parametrize("a", ACTIONS)
def test_criterion_1_every_function_can_return_each_of_the_six_actions(a):
    p = [peaked(a), peaked(5 - a)]
    assert solve_dp(p, FLAT_S, 0.4, 10).hours == (a, 5 - a)
    assert solve_greedy(p, FLAT_S, 0.4, 10).hours == (a, 5 - a)
    both = compare(p, FLAT_S, 0.4, 10)
    assert both.dp.hours == both.greedy.hours == (a, 5 - a)
    assert f"{a:>5}  {1:>11.4f}  {0:>14.4f}  {1:>7.4f}  <- chosen" in format_eu_table(p, FLAT_S, 0.4, both.dp.hours)


# --- criterion 2: eu_table ---

def test_criterion_2_eu_table_gives_p_stress_term_and_eu_for_every_course_and_action():
    p = [[0.10, 0.20, 0.35, 0.60, 0.70, 0.72], [0.50, 0.55, 0.40, 0.90, 0.90, 0.95]]
    s = [0.20, 0.25, 0.32, 0.41, 0.52, 0.65]
    table = eu_table(p, s, 0.4)
    for c, rows in enumerate(table):
        for a, row in zip(ACTIONS, rows, strict=True):
            assert row.hours == a
            assert row.p == p[c][a]
            assert row.e_stress == s[a]
            assert row.stress_term == pytest.approx(0.4 * s[a])
            assert row.eu == pytest.approx(p[c][a] - 0.4 * s[a])  # that action alone, other courses at 0 h
    assert table[0][3].eu == pytest.approx(0.60 - 0.164)


def test_criterion_2_eu_table_needs_stress_for_all_six_actions():
    with pytest.raises(ValueError, match="0..5"):
        eu_table([[0.5] * 6], [0.1, 0.2, 0.3], 0.4)


# --- criterion 3: solve_dp ---

P3 = [[0.20, 0.22, 0.25, 0.80, 0.81, 0.82], [0.50, 0.70, 0.74, 0.75, 0.75, 0.75]]
S3 = [0.20 + 0.05 * h for h in range(11)]  # each extra hour costs 0.4 * 0.05 = 0.02 of EU at lam = 0.4


@pytest.mark.parametrize("H, hours", [(0, (0, 0)), (1, (0, 1)), (2, (0, 2)), (3, (3, 0)), (4, (3, 1)), (5, (3, 2)),
                                      (10, (3, 2))])
def test_criterion_3_solve_dp_returns_the_plan_maximising_eu_within_the_budget(H, hours):
    plan = solve_dp(P3, S3, 0.4, H)
    assert plan.hours == hours  # worked by hand: course 1 pays off only at 3 h, course 2 at 1 h and a little at 2 h
    assert plan.total == sum(hours) <= H
    assert plan.eu == pytest.approx(eu(P3, S3, 0.4, hours))
    assert plan.eu == pytest.approx(max(eu(P3, S3, 0.4, h) for h in itertools.product(ACTIONS, repeat=2)
                                        if sum(h) <= H))


def test_criterion_3_solve_dp_rejects_a_budget_that_is_not_whole_hours_or_stress_it_cannot_reach():
    with pytest.raises(ValueError, match="H must be"):
        solve_dp(P3, S3, 0.4, -1)
    with pytest.raises(TypeError):
        solve_dp(P3, S3, 0.4, 2.5)
    for solve in (solve_dp, solve_greedy, compare):
        with pytest.raises(TypeError, match="not True"):  # a bool is an int in Python; it is not a budget
            solve(P3, S3, 0.4, True)
    with pytest.raises(ValueError, match="0..10"):
        solve_dp(P3, S3[:6], 0.4, 12)


# --- criterion 4: the DP is exact ---

def test_criterion_4_dp_equals_brute_force_on_200_random_instances():
    rng = random.Random(190)
    seen = set()
    for i in range(200):
        p, s, lam, H = random_instance(rng, i)
        plan, best = solve_dp(p, s, lam, H), brute_force(p, s, lam, H)
        assert plan.hours == best, (i, p, s, lam, H)
        assert plan.eu == pytest.approx(eu(p, s, lam, best), abs=1e-12)
        assert plan.total == sum(best) <= H
        seen.add((len(p), H))
    assert seen == {(n, H) for n in range(1, 6) for H in range(13)}  # 1 to 5 courses, H from 0 to 12


# --- criterion 5: ties ---

def test_criterion_5_ties_go_to_fewer_total_hours():
    flat = [[0.5] * 6, [0.7] * 6]  # no hour changes anything: every plan ties
    assert solve_dp(flat, FLAT_S, 0.4, 10).hours == (0, 0)
    assert solve_greedy(flat, FLAT_S, 0.4, 10).hours == (0, 0)
    # the first hour gains 0.25 and costs 1.0 * 0.25: 0 h and 1 h tie, and 0 h wins
    paid_for = [[0.5, 0.75, 0.75, 0.75, 0.75, 0.75]]
    s = [0.25 * h for h in ACTIONS]
    assert solve_dp(paid_for, s, 1.0, 5) == (((0,), 0, 0.5))
    assert solve_greedy(paid_for, s, 1.0, 5).hours == (0,)
    # two ways to reach the same EU: 1 h in course 2, or 2 h in course 1; the 1 h plan wins
    assert solve_dp([[0.5, 0.5, 0.75, 0.75, 0.75, 0.75], [0.5, 0.75, 0.75, 0.75, 0.75, 0.75]], FLAT_S, 0.4, 2).hours == (0, 1)


def test_criterion_5_ties_with_equal_hours_go_to_the_earlier_course():
    same = [0.25, 0.5, 0.75, 0.75, 0.75, 0.75]
    assert solve_dp([same, same], FLAT_S, 0.4, 1).hours == (1, 0)  # not (0, 1)
    assert solve_greedy([same, same], FLAT_S, 0.4, 1).hours == (1, 0)
    # lexicographically largest in course order: (2, 0, 0) over (1, 1, 0), (1, 0, 1), (0, 2, 0), ...
    assert solve_dp([same, same, same], FLAT_S, 0.4, 2).hours == (2, 0, 0)
    assert solve_dp([same, same, same], FLAT_S, 0.4, 3).hours == (2, 1, 0)
    assert solve_greedy([same, same, same], FLAT_S, 0.4, 3).hours == (2, 1, 0)
    # (1, 0, 1) and (0, 2, 0) both reach 1.0 with 2 h; the plan that gives the first course an hour wins
    first_hour, second_hour = [0, 0.5, 0.5, 0.5, 0.5, 0.5], [0, 0, 1.0, 1.0, 1.0, 1.0]
    assert solve_dp([first_hour, second_hour, first_hour], FLAT_S, 0.4, 2).hours == (1, 0, 1)
    # the earlier course wins a tie only: a course that gains more still gets the hour
    assert solve_dp([same, [0.25, 0.75, 0.75, 0.75, 0.75, 0.75]], FLAT_S, 0.4, 1).hours == (0, 1)


def test_criterion_5_sums_that_differ_only_by_float_rounding_are_ties():
    row = [0.2, 0.7, 0.7, 0.7, 0.7, 0.7]
    assert (0.7 + 0.2) + 0.2 != (0.2 + 0.2) + 0.7  # (1, 0, 0) and (0, 0, 1) are equal on paper, not in floats
    assert solve_dp([row, row, row], FLAT_S, 0.4, 1).hours == (1, 0, 0)
    assert brute_force([row, row, row], FLAT_S, 0.4, 1) == (1, 0, 0)


def test_criterion_5_utilities_within_1e_9_are_ties_and_larger_gaps_are_not():
    assert TIE_TOL == 1e-9  # the design's value, and the parity tolerance between pgmpy and TypeScript

    def first_hour_gains(gain):
        return [0.5, 0.5 + gain, 0.5 + gain, 0.5 + gain, 0.5 + gain, 0.5 + gain]

    # fewer total hours: an hour worth 5e-10 is a tie with resting; one worth 5e-9 is taken
    for solve in (solve_dp, solve_greedy):
        assert solve([first_hour_gains(5e-10)], FLAT_S, 0.4, 5).hours == (0,)
        assert solve([first_hour_gains(5e-9)], FLAT_S, 0.4, 5).hours == (1,)
        # the earlier course: the later course being 5e-10 better does not win it the hour; 5e-9 does
        assert solve([first_hour_gains(0.2), first_hour_gains(0.2 + 5e-10)], FLAT_S, 0.4, 1).hours == (1, 0)
        assert solve([first_hour_gains(0.2), first_hour_gains(0.2 + 5e-9)], FLAT_S, 0.4, 1).hours == (0, 1)


def test_criterion_5_tie_rule_matches_brute_force_on_200_tie_heavy_instances():
    rng = random.Random(5)
    tied = 0
    for i in range(200):
        p, s, lam, H = random_instance(rng, i, grid=True)
        best = brute_force(p, s, lam, H)
        assert solve_dp(p, s, lam, H).hours == best, (i, p, s, lam, H)
        plans = [h for h in itertools.product(ACTIONS, repeat=len(p)) if sum(h) <= H]
        tied += sum(eu(p, s, lam, h) == eu(p, s, lam, best) for h in plans) > 1
    assert tied > 100  # the sweep really does exercise the tie rule


# --- criterion 6: the budget ---

def test_criterion_6_h_zero_returns_zero_hours_for_every_course():
    rng = random.Random(6)
    for n in range(1, 6):
        p = [sorted(rng.random() for _ in ACTIONS) for _ in range(n)]  # every hour helps, but there are none
        for solve in (solve_dp, solve_greedy):
            plan = solve(p, [0.3], 0.1, 0)
            assert plan.hours == (0,) * n
            assert plan.total == 0


def test_criterion_6_h_above_5n_never_assigns_more_than_five_hours_to_a_course():
    for n in range(1, 6):
        p = [[0.1 * h for h in ACTIONS]] * n  # every hour helps and stress is free: take all you can
        s = [0.0] * (5 * n + 1)  # callers supply s up to min(H, 5n) only
        for solve in (solve_dp, solve_greedy):
            plan = solve(p, s, 0.4, 5 * n + 7)
            assert plan.hours == (5,) * n
            assert plan.total == 5 * n
    rng = random.Random(66)
    for i in range(200):
        p, _, lam, _ = random_instance(rng, i)
        s = [rng.random() for _ in range(5 * len(p) + 1)]
        assert max(solve_dp(p, s, lam, 99).hours) <= 5
        assert max(solve_greedy(p, s, lam, 99).hours) <= 5


# --- criterion 7: greedy (Fox 1966) ---

def test_criterion_7_greedy_adds_one_hour_at_a_time_by_largest_marginal_gain_and_stops_when_no_hour_helps():
    # marginal P per hour: course 1 .40 .20 .10 .05 .01, course 2 .30 .20 .01 0 0; each hour costs 0.02
    p = [[0.10, 0.50, 0.70, 0.80, 0.85, 0.86], [0.30, 0.60, 0.80, 0.81, 0.81, 0.81]]
    s = [0.05 * h for h in range(11)]
    path = [solve_greedy(p, s, 0.4, H).hours for H in range(9)]
    assert path == [(0, 0), (1, 0), (1, 1), (2, 1), (2, 2), (3, 2), (4, 2), (4, 2), (4, 2)]
    for before, after in itertools.pairwise(path[:7]):  # one more hour of budget adds one hour, to one course
        assert sum(after) == sum(before) + 1
        assert sum(a != b for a, b in zip(after, before)) == 1


def test_criterion_7_greedy_matches_the_dp_when_returns_diminish():
    """Fox (1966): marginal allocation is optimal when each course's gains per hour diminish."""
    rng = random.Random(7)
    for i in range(200):
        n, H = 1 + i % 5, (i // 5) % 13
        p = []
        for _ in range(n):
            gains = sorted((rng.random() / 5 for _ in ACTIONS[1:]), reverse=True)
            p.append([rng.random() / 5, *itertools.accumulate(gains, initial=rng.random() / 5)][1:])
        steps = sorted(rng.random() / 5 for _ in range(5 * n))  # stress rises faster with every hour
        s = list(itertools.accumulate(steps, initial=0.1))
        both = compare(p, s, LAMBDAS[i % 3], H)
        assert both.greedy_loss == pytest.approx(0, abs=1e-9)


def test_criterion_7_threshold_shaped_p_makes_greedy_worse_than_the_dp():
    threshold = [[0.05, 0.05, 0.05, 0.90, 0.90, 0.90]]  # nothing until the third hour
    s = [0.1 * h for h in ACTIONS]
    assert solve_greedy(threshold, s, 0.4, 5).hours == (0,)  # the first hour alone only adds stress
    assert solve_dp(threshold, s, 0.4, 5).hours == (3,)
    assert solve_dp(threshold, s, 0.4, 5).eu > solve_greedy(threshold, s, 0.4, 5).eu
    # with a second course whose first hours pay a little, greedy spends the whole budget there
    p = [threshold[0], [0.30, 0.40, 0.48, 0.54, 0.58, 0.60]]
    greedy, dp = solve_greedy(p, s, 0.1, 3), solve_dp(p, s, 0.1, 3)
    assert greedy.hours == (0, 3)
    assert dp.hours == (3, 0)
    assert dp.eu - greedy.eu == pytest.approx((0.90 + 0.30) - (0.05 + 0.54))


# --- criterion 8: compare (invariant 5k) ---

def test_criterion_8_compare_returns_the_dp_plan_the_greedy_plan_and_the_eu_loss_of_greedy():
    p = [[0.05, 0.05, 0.05, 0.90, 0.90, 0.90], [0.30, 0.40, 0.48, 0.54, 0.58, 0.60]]
    s = [0.1 * h for h in range(11)]
    both = compare(p, s, 0.1, 3)
    assert both.dp == solve_dp(p, s, 0.1, 3)
    assert both.greedy == solve_greedy(p, s, 0.1, 3)
    assert both.greedy_loss == pytest.approx(both.dp.eu - both.greedy.eu) == pytest.approx(0.61)
    assert tuple(both._fields) == ("dp", "greedy", "greedy_loss")


def test_criterion_8_greedy_is_never_used_to_choose_the_plan():
    rng = random.Random(8)
    worse = 0
    for i in range(200):
        p, s, lam, H = random_instance(rng, i)
        both = compare(p, s, lam, H)
        assert both.dp.hours == brute_force(p, s, lam, H)  # the plan is the exact one whatever greedy found
        assert both.greedy_loss >= -len(p) * TIE_TOL
        worse += both.greedy_loss > 1e-9
    assert worse > 0  # greedy does lose on some of these, and the plan did not follow it


# --- criterion 9: bounds first (invariant 5g) ---

LOCKED = {"score": 0.90, "graded_weight": 0.70, "target": 0.60}  # 0.9 * 0.7 = 63% is already earned
UNREACHABLE = {"score": 0.40, "graded_weight": 0.70, "target": 0.80}  # 0.4 * 0.7 + 0.3 = 58% at best
OPEN = {"score": 0.70, "graded_weight": 0.60, "target": 0.70}  # between 42% and 82%


def test_criterion_9_apply_bounds_gives_p_one_for_every_action_when_the_target_is_locked_in():
    (bound,) = apply_bounds([LOCKED])
    assert bound.p == (1.0,) * 6
    assert bound.reason == ("already locked in: graded work so far is worth 63.0% of the final grade, "
                            "at or above the 60.0% target")


def test_criterion_9_apply_bounds_gives_p_zero_for_every_action_when_the_target_is_unreachable():
    (bound,) = apply_bounds([UNREACHABLE])
    assert bound.p == (0.0,) * 6
    assert bound.reason == ("out of reach: full marks on everything still ungraded puts the final grade at 58.0%, "
                            "below the 80.0% target")


def test_criterion_9_apply_bounds_leaves_a_reachable_target_to_the_network_and_keeps_course_order():
    bounds = apply_bounds([LOCKED, OPEN, UNREACHABLE, {**OPEN, "name": "MATH 100"}])
    assert [b is None for b in bounds] == [False, True, False, True]
    assert bounds[0].p[0] == 1.0 and bounds[2].p[0] == 0.0
    # the edges, as in v2's bound(): exactly at the floor is locked in, exactly at the ceiling is still reachable
    assert apply_bounds([{"score": 0.5, "graded_weight": 0.5, "target": 0.25}])[0].p == (1.0,) * 6
    assert apply_bounds([{"score": 0.5, "graded_weight": 0.5, "target": 0.75}]) == [None]
    assert apply_bounds([]) == []


def test_criterion_9_apply_bounds_uses_the_graded_weight_so_a_partly_graded_course_is_not_locked_in():
    """The reviewer's example on PR #223: 0.9 on coursework worth 70%, but only 20% of the grade is graded so far."""
    assert apply_bounds([{"score": 0.9, "graded_weight": 0.2, "target": 0.6}]) == [None]  # 18% earned, 98% possible
    assert apply_bounds([{"score": 0.9, "graded_weight": 0.7, "target": 0.6}])[0].p == (1.0,) * 6  # 63% earned
    # nothing graded yet: every target is still open; everything graded: the grade is the score
    assert apply_bounds([{"score": 0.0, "graded_weight": 0.0, "target": 0.9}]) == [None]
    done = apply_bounds([{"score": 0.72, "graded_weight": 1.0, "target": t} for t in (0.72, 0.73)])
    assert [b.p[0] for b in done] == [1.0, 0.0]
    with pytest.raises(KeyError):  # the keys of the first version are gone, not silently reinterpreted
        apply_bounds([{"coursework": 0.9, "exam_weight": 0.3, "target": 0.6}])


def test_criterion_9_reasons_carry_no_causal_wording_and_percent_inputs_are_refused():
    for bound in apply_bounds([LOCKED, UNREACHABLE]):
        assert "you will" not in bound.reason.lower()  # CLAUDE.md rule 6
    # a percent in any one field is refused, even when the other two are fractions
    for percent in ({"score": 90}, {"graded_weight": 70}, {"target": 60}, {"score": -0.1}):
        with pytest.raises(ValueError, match="fractions"):
            apply_bounds([{**LOCKED, **percent}])


def test_criterion_9_bounds_come_before_any_inference_the_module_imports_only_the_standard_library():
    tree = ast.parse(Path(decision.__file__).read_text())
    modules = {alias.name.split(".")[0] for node in ast.walk(tree) if isinstance(node, ast.Import)
               for alias in node.names}
    modules |= {node.module.split(".")[0] for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)}
    assert "pgmpy" not in modules
    assert modules <= sys.stdlib_module_names


def test_criterion_9_a_bounded_course_gets_zero_hours():
    rng = random.Random(9)
    courses = [OPEN, LOCKED, OPEN, UNREACHABLE]
    bounds = apply_bounds(courses)
    fixed = [b is not None for b in bounds]
    assert fixed == [False, True, False, True]
    for i in range(100):
        # the open courses' rows stand in for the grade network; stress is free to rise or fall with hours
        p = [list(b.p) if b else [rng.random() for _ in ACTIONS] for b in bounds]
        s = [rng.random() for _ in range(11)]
        both = compare(p, s, LAMBDAS[i % 3], i % 13, fixed=fixed)
        for plan in (both.dp, both.greedy):
            assert plan.hours[1] == 0 and plan.hours[3] == 0
    # with stress out of the picture the open courses take everything and the bounded ones nothing
    p = [list(b.p) if b else [0.1 * h for h in ACTIONS] for b in bounds]
    assert solve_dp(p, FLAT_S, 0.4, 20, fixed=fixed).hours == (5, 0, 5, 0)
    assert [len(rows) for rows in eu_table(p, FLAT_S, 0.4)] == [6, 6, 6, 6]  # the table keeps all six rows (5i)


def test_criterion_9_a_bounded_course_gets_zero_hours_even_when_stress_falls_with_hours():
    """The reviewer's counterexample on PR #223: hours 4 and 5 lower stress, so a flat row alone attracts hours."""
    p = [[1, 1, 1, 1, 1, 1], [0.30, 0.40, 0.50, 0.60, 0.60, 0.60]]  # the first course is locked in
    s = [0.5, 0.5, 0.5, 0.5, 0.4, 0.3, 0.3]
    assert solve_dp(p, s, 1, 6).hours == (2, 3)  # without the flag the locked-in course is given 2 h
    both = compare(p, s, 1, 6, fixed=[True, False])
    assert both.dp.hours == (0, 5)
    assert both.dp.eu == pytest.approx(1 + 0.60 - 0.3)
    assert both.greedy.hours == (0, 5)
    assert solve_dp(p, s, 1, 6, fixed=[True, False]) == both.dp
    assert solve_greedy(p, s, 1, 6, fixed=[True, False]) == both.greedy


def test_criterion_9_dp_with_fixed_courses_equals_brute_force_on_200_random_instances():
    rng = random.Random(99)
    masks = set()
    for i in range(200):
        p, _, lam, H = random_instance(rng, i)
        fixed = [rng.random() < 0.4 for _ in p]
        s = [rng.random() for _ in range(min(H, 5 * fixed.count(False)) + 1)]  # only the totals a plan can reach
        plan, best = solve_dp(p, s, lam, H, fixed=fixed), brute_force(p, s, lam, H, fixed)
        assert plan.hours == best, (i, p, s, lam, H, fixed)
        assert plan.eu == pytest.approx(eu(p, s, lam, best), abs=1e-9)
        assert all(a == 0 for a, held in zip(plan.hours, fixed) if held)
        assert all(a == 0 for a, held in zip(solve_greedy(p, s, lam, H, fixed=fixed).hours, fixed) if held)
        masks.add((any(fixed), all(fixed)))
    assert masks == {(False, False), (True, False), (True, True)}  # none, some and all courses fixed


def test_criterion_9_fixed_needs_one_flag_per_course():
    for solve in (solve_dp, solve_greedy, compare):
        with pytest.raises(ValueError, match="one flag per course"):
            solve([[0.5] * 6, [0.5] * 6], FLAT_S, 0.4, 6, fixed=[True])


# --- criterion 10: format_eu_table ---

def test_criterion_10_format_eu_table_prints_one_row_per_course_and_action_and_marks_the_chosen_action():
    p = [[0.05, 0.05, 0.05, 0.90, 0.90, 0.90], [0.30, 0.40, 0.48, 0.54, 0.58, 0.60]]
    s = [0.1 * h for h in range(11)]
    plan = solve_dp(p, s, 0.4, 4)
    assert plan.hours == (3, 1)
    lines = format_eu_table(p, s, 0.4, plan.hours, ["MATH 100", "COSC 121"]).splitlines()
    assert lines[0].split() == ["course", "hours", "P(final>=t)", "E[stress", "next]", "EU"]
    rows = lines[1:-1]
    assert len(rows) == 12  # one per course and action
    table = eu_table(p, s, 0.4)
    for c, name in enumerate(["MATH 100", "COSC 121"]):
        for a in ACTIONS:
            row = rows[6 * c + a]
            assert row.startswith(name)
            cells = row.removeprefix(name).split()
            assert int(cells[0]) == a
            assert [float(x) for x in cells[1:4]] == pytest.approx(
                [table[c][a].p, table[c][a].e_stress, table[c][a].eu], abs=5e-5)
            assert row.endswith("<- chosen") == (a == plan.hours[c])
    assert sum("<- chosen" in row for row in rows) == 2
    assert lines[-1] == "plan: 4 h in total, E[stress next] 0.4000, EU 1.1400"


def test_criterion_10_format_eu_table_names_courses_by_position_when_no_names_are_given():
    text = format_eu_table([[0.5] * 6, [0.5] * 6], FLAT_S, 0.4, (0, 0))
    assert sum(line.startswith("course 1") for line in text.splitlines()) == 6
    assert sum(line.startswith("course 2") for line in text.splitlines()) == 6


def test_criterion_10_format_eu_table_refuses_a_chosen_plan_that_is_not_one_action_per_course():
    p = [[0.5] * 6, [0.5] * 6]
    for hours in ((0,), (0, 0, 0), (6, 0), (0, -1)):  # too few, too many, above 5 h, below 0 h
        with pytest.raises(ValueError, match="one action from"):
            format_eu_table(p, FLAT_S, 0.4, hours)
    with pytest.raises(ValueError, match="0..10"):  # the plan's total needs its own stress value
        format_eu_table(p, FLAT_S[:6], 0.4, (5, 5))


# --- issue #250: a floor or ceiling that is on the target on paper counts as on it ---
# The TypeScript twin is in extension/src/model/bounds.test.ts, with the same numbers.


def test_issue_250_a_floor_equal_to_the_target_on_paper_is_locked_in_though_the_float_product_is_below():
    c, G = 25 / 36, 0.72  # c * G is 0.49999999999999994, the target is 0.5
    assert c * G < 0.5
    (bound,) = apply_bounds([{"score": c, "graded_weight": G, "target": 0.5}])
    assert bound is not None and bound.p == (1.0,) * 6


def test_issue_250_a_ceiling_equal_to_the_target_on_paper_is_not_out_of_reach_though_the_float_sum_is_below():
    c, G = 0.5125, 0.8  # c * G + (1 - G) is 0.6099999999999999, the target is 0.61
    assert c * G + (1 - G) < 0.61
    assert apply_bounds([{"score": c, "graded_weight": G, "target": 0.61}]) == [None]
