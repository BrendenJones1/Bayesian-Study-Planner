"""Writes shared/fixtures/decision-v3.json: decision-layer cases the TypeScript planner must reproduce exactly.

Run from the repo root after any change to bsp_eval.decision or the lambda presets:
    python eval/make_fixtures_decision_v3.py
Each case records p (six values per course), s, lam, H, fixed, and what bsp_eval.decision answers: the DP plan
(hours, total, EU) and the greedy plan. Seeded, so the output is byte-for-byte the same on every run.
Research basis: the DP is Bellman (1957); greedy is Fox (1966) marginal allocation; see bsp_eval/decision.py.
"""

import json
import random
from pathlib import Path

from bsp_eval.decision import ACTIONS, Plan, solve_dp, solve_greedy
from bsp_priors.constants_v3 import LAMBDA_PRESETS

ROOT = Path(__file__).parents[1]
OUT = ROOT / "shared" / "fixtures" / "decision-v3.json"
LAMS = tuple(LAMBDA_PRESETS.values())  # grades first, balanced, well-being first
SAME = [0.25, 0.5, 0.75, 0.75, 0.75, 0.75]
THRESHOLD = [0.05, 0.05, 0.05, 0.90, 0.90, 0.90]  # nothing until the third hour
DIMINISHING = [0.30, 0.40, 0.48, 0.54, 0.58, 0.60]


def _rise(n: int, step: float = 0.1, start: float = 0.1) -> list[float]:
    """s for total hours 0..n: stress that rises with hours."""
    return [round(start + step * h, 12) for h in range(n + 1)]


def _fall(n: int, step: float = 0.05, start: float = 1.0) -> list[float]:
    """s for total hours 0..n: stress that falls with hours."""
    return [round(start - step * h, 12) for h in range(n + 1)]


def _plan(plan: Plan) -> dict:
    return {"hours": list(plan.hours), "total": plan.total, "eu": plan.eu}


def _case(name: str, p: list[list[float]], s: list[float], lam: float, H: int,
          fixed: list[bool] | None = None) -> dict:
    """Run both solvers on one instance. s gets at least the six values the EU table needs."""
    fixed = fixed or [False] * len(p)
    top = min(H, ACTIONS[-1] * sum(not f for f in fixed))
    s = s + [s[-1]] * (max(top, ACTIONS[-1]) + 1 - len(s))
    dp, greedy = solve_dp(p, s, lam, H, fixed=fixed), solve_greedy(p, s, lam, H, fixed=fixed)
    return {"name": name, "p": p, "s": s, "lam": lam, "H": H, "fixed": fixed, "dp": _plan(dp), "greedy": _plan(greedy)}


def _hand_built() -> list[dict]:
    flat = [0.0] * 6
    cases = [_case(f"threshold-shaped p, one course, lam {lam}", [THRESHOLD], _rise(5), lam, 5) for lam in LAMS]
    cases += [
        # greedy spends the budget on the diminishing course; the DP takes the threshold (Fox 1966 needs diminishing returns)
        _case("greedy loses: threshold course beside a diminishing one", [THRESHOLD, DIMINISHING], _rise(10), 0.1, 3),
        _case("non-monotone p: a bump at 2 h, then a dip", [[0.2, 0.5, 0.7, 0.4, 0.45, 0.5]], _rise(5, 0.05), 0.4, 5),
        # ties, first half: fewer total hours
        _case("tie: flat p, no hour changes anything", [[0.5] * 6, [0.7] * 6], [0.0] * 11, 0.4, 10),
        _case("tie: 1 h gains exactly what it costs", [[0.5, 0.75, 0.75, 0.75, 0.75, 0.75]], [0.25 * h for h in ACTIONS], 1.0, 5),
        _case("tie: 1 h in course 2 or 2 h in course 1, fewer hours wins",
              [[0.5, 0.5, 0.75, 0.75, 0.75, 0.75], [0.5, 0.75, 0.75, 0.75, 0.75, 0.75]], [0.0] * 3, 0.4, 2),
        _case("tie within 1e-9: an hour worth 5e-10 is not taken", [[0.5] + [0.5 + 5e-10] * 5], [0.0] * 6, 0.4, 5),
        _case("no tie beyond 1e-9: an hour worth 5e-9 is taken", [[0.5] + [0.5 + 5e-9] * 5], [0.0] * 6, 0.4, 5),
        # ties, second half: same total, the earlier course wins
        _case("tie: two identical courses, one hour", [SAME, SAME], [0.0] * 2, 0.4, 1),
        _case("tie: three identical courses, two hours go to the first", [SAME] * 3, [0.0] * 3, 0.4, 2),
        _case("tie: three identical courses, three hours", [SAME] * 3, [0.0] * 4, 0.4, 3),
        _case("tie: (1, 0, 1) over (0, 2, 0)",
              [[0, 0.5, 0.5, 0.5, 0.5, 0.5], [0, 0, 1.0, 1.0, 1.0, 1.0], [0, 0.5, 0.5, 0.5, 0.5, 0.5]], [0.0] * 3, 0.4, 2),
        _case("not a tie: the later course gains more and gets the hour", [SAME, [0.25, 0.75, 0.75, 0.75, 0.75, 0.75]],
              [0.0] * 2, 0.4, 1),
        _case("tie by rounding only: sums equal on paper differ in the last bit", [[0.2] + [0.7] * 5] * 3, [0.0] * 2, 0.4, 1),
        _case("tie: the earlier course's 5e-10 deficit does not lose it the hour",
              [[0.5] + [0.7] * 5, [0.5] + [0.7 + 5e-10] * 5], [0.0] * 2, 0.4, 1),
    ]
    # fixed courses: locked in (p = 1) and out of reach (p = 0) take 0 h, even where stress falls with hours
    cases += [
        _case("fixed: locked-in course beside an open one, stress falling", [[1.0] * 6, THRESHOLD], _fall(10), 0.4, 6,
              [True, False]),
        _case("fixed: out-of-reach course, stress falling so hours would raise EU", [flat, DIMINISHING, flat],
              _fall(15, 0.04), 1.0, 8, [True, False, True]),
        _case("fixed: every course fixed", [[1.0] * 6, flat], _fall(5), 1.0, 12, [True, True]),
        _case("fixed: none fixed, same rows, hours are taken", [flat, DIMINISHING], _fall(10, 0.04), 1.0, 8, [False, False]),
        _case("fixed: H above 5 times the free courses", [[1.0] * 6, SAME], _rise(5), 0.1, 12, [True, False]),
    ]
    return cases


def _random(rng: random.Random, i: int, *, grid: bool) -> dict:
    """Instance i of a sweep over 1 to 5 courses and H from 0 to 12; p is not monotone, s rises or falls."""
    n, H, lam = 1 + i % 5, i % 13, LAMS[i % 3]
    top = min(H, ACTIONS[-1] * n)
    shape = "rising" if i % 2 == 0 else "falling"
    if grid:  # small binary fractions: sums are exact, so exact ties are common
        p = [[rng.randrange(3) / 2 for _ in ACTIONS] for _ in range(n)]
        s = [rng.randrange(3) / 2 for _ in range(top + 1)]
        return _case(f"grid sweep {i}: {n} courses, H {H}, tie-heavy", p, s, lam, H)
    p = [[rng.random() for _ in ACTIONS] for _ in range(n)]
    s = sorted((rng.random() for _ in range(top + 1)), reverse=shape == "falling")
    return _case(f"random sweep {i}: {n} courses, H {H}, stress {shape}", p, s, lam, H)


def build() -> dict:
    rng = random.Random(191)
    cases = _hand_built()
    cases += [_random(rng, i, grid=False) for i in range(26)]  # 26 = 2 * 13: every H, twice with other course counts
    cases += [_random(rng, i, grid=True) for i in range(26)]
    return {"tie_tol": 1e-9, "lambda_presets": LAMBDA_PRESETS, "cases": cases}


def render(data: dict) -> str:
    """One case per line, so a changed case shows up as one changed line in a diff."""
    head = json.dumps({k: v for k, v in data.items() if k != "cases"})[:-1]
    return head + ', "cases": [\n' + ",\n".join(json.dumps(c) for c in data["cases"]) + "\n]}\n"


if __name__ == "__main__":
    data = build()
    OUT.write_text(render(data))
    print(f"wrote {len(data['cases'])} cases to {OUT}")
