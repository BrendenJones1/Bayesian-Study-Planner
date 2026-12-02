"""Issue #191: shared/fixtures/decision-v3.json is what bsp_eval.decision answers now, and it covers the required cases.

The TypeScript planner (extension/src/planner/dp.test.ts) reads the same file, so these tests keep both
implementations pinned to one set of vectors.
"""

import importlib.util
import itertools
import json
from pathlib import Path

from bsp_eval.decision import solve_dp, solve_greedy
from bsp_priors.constants_v3 import LAMBDA_PRESETS

ROOT = Path(__file__).parents[2]
FIXTURE = ROOT / "shared" / "fixtures" / "decision-v3.json"
_spec = importlib.util.spec_from_file_location("make_fixtures_decision_v3", ROOT / "eval" / "make_fixtures_decision_v3.py")
assert _spec and _spec.loader
gen = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(gen)
FX = json.loads(FIXTURE.read_text())
CASES = FX["cases"]


def eu(p, s, lam, hours):
    return sum(row[a] for row, a in zip(p, hours)) - lam * s[sum(hours)]


def test_criterion_6_the_committed_fixture_is_what_the_generator_produces():
    """Fails when decision.py, the lambda presets or the generator change and the committed file was not regenerated."""
    assert FIXTURE.read_text() == gen.render(gen.build()), "run: python eval/make_fixtures_decision_v3.py"


def test_criterion_6_the_generator_is_deterministic():
    assert gen.render(gen.build()) == gen.render(gen.build())


def test_criterion_1_at_least_40_cases_cover_1_to_5_courses_h_0_to_12_and_the_three_lambda_presets():
    assert len(CASES) >= 40
    assert {len(c["p"]) for c in CASES} == {1, 2, 3, 4, 5}
    assert {c["H"] for c in CASES} >= set(range(13))
    # The hand-built tie cases keep the lambdas their arithmetic was designed with (0.1, 0.4, 1), so the cases
    # cover the three presets (1, 5, 20) and may carry others.
    assert set(LAMBDA_PRESETS.values()) == set(FX["lambda_presets"].values()) <= {c["lam"] for c in CASES}
    for c in CASES:
        assert set(c) == {"name", "p", "s", "lam", "H", "fixed", "dp", "greedy"}
        assert all(len(row) == 6 for row in c["p"])
        assert len(c["fixed"]) == len(c["p"])
        assert len(c["s"]) > min(c["H"], 5 * c["fixed"].count(False)) and len(c["s"]) >= 6
        for key in ("dp", "greedy"):
            assert set(c[key]) == {"hours", "total", "eu"}
            assert c[key]["total"] == sum(c[key]["hours"]) <= c["H"]
    assert len({c["name"] for c in CASES}) == len(CASES)


def test_criterion_1_every_case_is_what_the_python_solvers_answer():
    for c in CASES:
        for key, solve in (("dp", solve_dp), ("greedy", solve_greedy)):
            plan = solve(c["p"], c["s"], c["lam"], c["H"], fixed=c["fixed"])
            assert list(plan.hours) == c[key]["hours"], c["name"]
            assert plan.total == c[key]["total"] and plan.eu == c[key]["eu"], c["name"]


def test_criterion_1_fixtures_include_non_monotone_threshold_rising_falling_and_greedy_losing_cases():
    def rises(c):
        return all(a <= b for a, b in zip(c["s"], c["s"][1:])) and c["s"][0] < c["s"][-1]

    def falls(c):
        return all(a >= b for a, b in zip(c["s"], c["s"][1:])) and c["s"][0] > c["s"][-1]

    assert any(any(r[a] > r[a + 1] for r in c["p"] for a in range(5)) for c in CASES)  # non-monotone p
    assert any(any(r[2] == r[0] < r[3] for r in c["p"]) for c in CASES)  # threshold shape
    assert any(rises(c) for c in CASES) and any(falls(c) for c in CASES)
    assert any(c["dp"]["eu"] - c["greedy"]["eu"] > 1e-9 for c in CASES)  # greedy loses
    assert any(c["dp"]["hours"] != c["greedy"]["hours"] for c in CASES)


def test_criterion_5_fixtures_include_exact_ties_for_both_halves_of_the_tie_rule():
    """Replays each case's plan against every other plan with the same EU (within the tolerance)."""
    fewer = earlier = 0
    for c in CASES:
        if len(c["p"]) > 3 or any(c["fixed"]):
            continue
        p, s, lam, H = c["p"], c["s"], c["lam"], c["H"]
        chosen = tuple(c["dp"]["hours"])

        tied = [h for h in itertools.product(range(6), repeat=len(p))
                if sum(h) <= H and h != chosen and abs(eu(p, s, lam, h) - c["dp"]["eu"]) <= FX["tie_tol"]]
        fewer += any(sum(h) > sum(chosen) for h in tied)  # a plan with more hours ties, and fewer won
        earlier += any(sum(h) == sum(chosen) and h < chosen for h in tied)  # same hours, later course lost
    assert fewer >= 2 and earlier >= 2


def test_criterion_1_fixtures_include_fixed_courses_that_take_no_hours():
    fixed_cases = [c for c in CASES if any(c["fixed"])]
    assert len(fixed_cases) >= 3
    for c in fixed_cases:
        for key in ("dp", "greedy"):
            assert all(h == 0 for h, f in zip(c[key]["hours"], c["fixed"]) if f), c["name"]
    assert any(all(c["fixed"]) for c in fixed_cases)
    # where stress falls with hours, a fixed course must stay at 0 h although an hour would raise EU
    falling = next(c for c in fixed_cases if c["name"].startswith("fixed: out-of-reach"))
    assert sum(falling["dp"]["hours"]) > 0 and falling["dp"]["hours"][0] == falling["dp"]["hours"][2] == 0
