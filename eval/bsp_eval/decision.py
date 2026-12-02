"""Decision layer of the v3 design (docs/design-v3.md, "Decision layer"; docs/overview-v3.md).

It sits outside the Bayesian networks and never imports pgmpy. The networks supply two sets of
numbers and this module only does arithmetic on them:

- ``p[c][a]`` = P(final >= t_c | evidence, hours = a) for course ``c`` and every action ``a`` in
  ``ACTIONS`` (six values per course, index = hours);
- ``s[h]`` = E[stress next | evidence, total hours = h] for every total ``h`` the call can reach.

The expected utility of a day's plan (one action per course) is

    EU(plan) = sum_c p[c][h_c] - lam * s[sum_c h_c]

where ``lam`` is the student's setting, never fitted (invariant 5f). The plan is the one that
maximises EU within the hours budget ``H`` (maximum expected utility: Russell & Norvig,
Artificial Intelligence: A Modern Approach, "Making Simple Decisions").

Research basis for the solvers:

- ``solve_dp`` is the resource-allocation dynamic programme over courses and total hours
  (Bellman, 1957, Dynamic Programming; the problem is a multiple-choice knapsack, Kellerer,
  Pferschy & Pisinger, 2004, Knapsack Problems). It is exact for any ``p``, monotone or not.
- ``solve_greedy`` is marginal allocation (Fox, 1966, "Discrete optimization via marginal
  analysis", Management Science 13(3)). It is optimal only when returns per hour diminish.
  P(final >= t) is a threshold, so they need not, and greedy is here as a comparison only: it
  is never used to choose the plan (invariant 5k).

Tie rule, shared by both solvers and by the TypeScript port. Two EUs are tied when they differ
by at most ``TIE_TOL`` = 1e-9. That is the tolerance to which pgmpy and the TypeScript port
must agree on p and s, so the two pipelines break a tie the same way, and sums that are equal
on paper but differ in the last floating-point bit are still ties. Among tied plans the one
with fewer total hours wins. Among tied plans with the same total, the hours go to the earlier
course: the plan that is lexicographically largest when read in course order wins, e.g. (1, 0)
beats (0, 1) and (2, 0, 0) beats (1, 1, 0). Course order is the order of the rows of ``p``:
callers sort the courses by exam date, then by course code, before calling.

Stress never changes P(grade) (invariant 5e): ``s`` only enters through ``lam * s[h]``.
"""

from collections.abc import Mapping, Sequence
from operator import index
from typing import NamedTuple

ACTIONS = (0, 1, 2, 3, 4, 5)  # hours per course per day; all six are first-class (invariant 5i)
TIE_TOL = 1e-9  # EUs this close are a tie: the tolerance to which pgmpy and the TypeScript port must agree
# One rounding rule for comparing a percent or fraction with a bin edge or a target, the same in the TypeScript
# port (``snap`` in extension/src/model/shared.ts): round to 9 decimals first, so a value within 1e-9 below the
# edge counts as on it. Three items at 72% sum to 71.99999999999999, which is on the 72 edge, not under it.
SNAP_DECIMALS = 9


def snap(x: float) -> float:
    """``x`` rounded to ``SNAP_DECIMALS`` places: the value to compare with a bin edge or a target."""
    return round(x, SNAP_DECIMALS)


class EuRow(NamedTuple):
    """One course taking one action alone, every other course at 0 h."""

    hours: int
    p: float  # P(final >= t | hours)
    e_stress: float  # E[stress next | total hours = hours]
    stress_term: float  # lam * e_stress
    eu: float  # p - stress_term


class Plan(NamedTuple):
    hours: tuple[int, ...]  # one action per course, in course order
    total: int
    eu: float


class Comparison(NamedTuple):
    dp: Plan  # the plan to act on
    greedy: Plan  # reported only
    greedy_loss: float  # dp.eu - greedy.eu, >= 0 up to float rounding


class Bound(NamedTuple):
    p: tuple[float, ...]  # six values, all 0.0 or all 1.0
    reason: str


def _check(p: Sequence[Sequence[float]], s: Sequence[float], top: int) -> None:
    """Every course has all six actions and s covers total hours 0..top."""
    for c, row in enumerate(p):
        if len(row) != len(ACTIONS):
            raise ValueError(f"course {c} has {len(row)} values; every course needs six, hours 0 to 5 (invariant 5i)")
    if len(s) <= top:
        raise ValueError(f"s must give E[stress next] for total hours 0..{top}; got {len(s)} values")


def _budget(p: Sequence[Sequence[float]], s: Sequence[float], H: int,
            fixed: Sequence[bool] | None) -> tuple[int, Sequence[bool]]:
    """The largest total the plan can use, min(H, 5 * courses not fixed), and fixed with its default filled in."""
    if isinstance(H, bool):  # True is an int in Python and would pass as 1 hour
        raise TypeError(f"H must be a whole number of hours, not {H!r}")
    if index(H) < 0:  # index() also rejects a fractional H: the caller floors free time to whole hours
        raise ValueError(f"H must be a whole number of hours >= 0; got {H}")
    fixed = [False] * len(p) if fixed is None else fixed
    if len(fixed) != len(p):
        raise ValueError(f"fixed needs one flag per course; got {len(fixed)} for {len(p)} courses")
    top = min(index(H), ACTIONS[-1] * sum(not f for f in fixed))
    _check(p, s, top)
    return top, fixed


def plan_eu(p: Sequence[Sequence[float]], s: Sequence[float], lam: float, hours: Sequence[int]) -> float:
    """EU of a plan: the sum of p[c][h_c], added in course order, minus lam * s[total hours]."""
    if len(hours) != len(p) or any(h not in ACTIONS for h in hours):
        raise ValueError(f"a plan is one action from {ACTIONS} per course; got {tuple(hours)} for {len(p)} courses")
    _check(p, s, sum(hours))
    return sum(row[h] for row, h in zip(p, hours, strict=True)) - lam * s[sum(hours)]


def eu_table(p: Sequence[Sequence[float]], s: Sequence[float], lam: float) -> list[list[EuRow]]:
    """For every course, six rows (one per action): P(final >= t), the stress term and the EU.

    Each row is that course taking that action alone, so its stress is s[hours] and its EU is
    p - lam * s[hours]. The other courses' P at 0 h is the same in every row and is left out.
    Needs s[0..5] whatever the budget, because all six actions are always shown (invariant 5i).
    """
    _check(p, s, ACTIONS[-1])
    return [[EuRow(a, row[a], s[a], lam * s[a], row[a] - lam * s[a]) for a in ACTIONS] for row in p]


_Cell = tuple[float, tuple[int, ...]]  # a grade sum and the allocation (one action per course so far) reaching it


def _lead(cands: list[_Cell]) -> _Cell | None:
    """Among the candidates tied for the largest grade sum, the one that favours the earlier course."""
    if not cands:
        return None
    high = max(g for g, _ in cands)
    return max((c for c in cands if c[0] >= high - TIE_TOL), key=lambda c: c[1])  # lexicographically largest


def solve_dp(p: Sequence[Sequence[float]], s: Sequence[float], lam: float, H: int, *,
             fixed: Sequence[bool] | None = None) -> Plan:
    """The plan maximising sum_c p[c][h_c] - lam * s[sum h_c] subject to sum h_c <= H. Exact.

    Dynamic programme over courses and total hours (Bellman 1957): after each course,
    best[h] holds the largest grade sum the courses so far can reach with exactly h hours and
    the allocation that reaches it. Then EU*(h) = G(h) - lam * s[h] and the best h <= H is
    taken. O(n * H * 6) states and transitions. p may be non-monotone. Ties follow the
    module's tie rule: fewer total hours, then the earlier course. Because ties use TIE_TOL,
    the EU returned is within n * TIE_TOL of the maximum.

    ``fixed`` has one flag per course; a fixed course takes 0 h whatever p and s say. Pass
    ``fixed=[b is not None for b in apply_bounds(courses)]`` so that a course whose target is
    locked in or out of reach never receives hours (invariant 5g), even where more hours would
    lower lam * s. s must cover total hours 0..min(H, 5 * courses not fixed).
    """
    top, fixed = _budget(p, s, H, fixed)
    best: list[_Cell | None] = [(0.0, ())] + [None] * top  # None: no allocation uses exactly h hours
    for row, held in zip(p, fixed):
        nxt: list[_Cell | None] = []
        for h in range(top + 1):  # this course takes a hours, the courses before it the other h - a
            acts = ACTIONS[:1] if held else ACTIONS
            cands = [(prev[0] + row[a], (*prev[1], a)) for a in acts if a <= h and (prev := best[h - a])]
            nxt.append(_lead(cands))
        best = nxt
    reach = [(cell[0] - lam * s[h], h, cell[1]) for h, cell in enumerate(best) if cell]
    high = max(eu for eu, _, _ in reach)
    _, total, hours = min((r for r in reach if r[0] >= high - TIE_TOL), key=lambda r: r[1])  # fewer total hours
    return Plan(hours, total, plan_eu(p, s, lam, hours))


def solve_greedy(p: Sequence[Sequence[float]], s: Sequence[float], lam: float, H: int, *,
                 fixed: Sequence[bool] | None = None) -> Plan:
    """Marginal allocation (Fox 1966). A comparison only: never used to choose the plan (5k).

    Starts from 0 h everywhere and adds one hour at a time to the course whose next hour has
    the largest marginal EU gain, p[c][h_c + 1] - p[c][h_c] - lam * (s[total + 1] - s[total]),
    the earlier course on a tie. It stops when the budget is spent or no single hour raises EU
    by more than TIE_TOL. Fox shows this is optimal when every course's gains per hour diminish;
    a threshold-shaped p breaks that, which is why the plan comes from solve_dp. A course
    flagged in ``fixed`` is skipped and stays at 0 h, as in solve_dp.
    """
    top, fixed = _budget(p, s, H, fixed)
    hours = [0] * len(p)
    for total in range(top):  # total < 5 * courses not fixed, so one of them still has an hour to take
        cost = lam * (s[total + 1] - s[total])
        gains = {c: p[c][h + 1] - p[c][h] - cost for c, h in enumerate(hours) if h < ACTIONS[-1] and not fixed[c]}
        high = max(gains.values())
        if high <= TIE_TOL:
            break
        hours[min(c for c, g in gains.items() if g >= high - TIE_TOL)] += 1
    return Plan(tuple(hours), sum(hours), plan_eu(p, s, lam, hours))


def compare(p: Sequence[Sequence[float]], s: Sequence[float], lam: float, H: int, *,
            fixed: Sequence[bool] | None = None) -> Comparison:
    """The DP plan, the greedy plan and the EU greedy loses. The plan to act on is always .dp.

    ``fixed`` is passed to both solvers: those courses stay at 0 h in both plans.
    """
    dp, greedy = solve_dp(p, s, lam, H, fixed=fixed), solve_greedy(p, s, lam, H, fixed=fixed)
    return Comparison(dp, greedy, dp.eu - greedy.eu)


def _bound(score: float, graded_weight: float, target: float) -> Bound | None:
    """bound(c, G, target) of extension/src/model/bounds.ts: c * G + R < t gives 0, c * G >= t gives 1, R = 1 - G."""
    if not (0 <= score <= 1 and 0 <= graded_weight <= 1 and 0 <= target <= 1):
        raise ValueError("score, graded_weight and target are fractions (0.8, not 80); "
                         f"got {score}, {graded_weight}, {target}")
    floor = snap(score * graded_weight)  # final grade with 0 on everything still ungraded
    ceiling = snap(score * graded_weight + (1 - graded_weight))  # full marks on everything still ungraded
    target = snap(target)
    if ceiling < target:
        return Bound((0.0,) * len(ACTIONS), f"out of reach: full marks on everything still ungraded puts the final "
                                            f"grade at {ceiling:.1%}, below the {target:.1%} target")
    if floor >= target:
        return Bound((1.0,) * len(ACTIONS), f"already locked in: graded work so far is worth {floor:.1%} of the "
                                            f"final grade, at or above the {target:.1%} target")
    return None


def apply_bounds(courses: Sequence[Mapping[str, float]]) -> list[Bound | None]:
    """Bounds first (invariant 5g): settle the courses that need no inference, with the reason.

    Each course is a mapping with ``score`` (c, the weighted mean score on graded work),
    ``graded_weight`` (G, the share of the final grade already graded) and ``target`` (t), all
    fractions in [0, 1]; other keys are ignored. Whatever happens on the ungraded share
    R = 1 - G, the final grade lies in [c G, c G + R]. A target above that range is out of
    reach (P = 0 for all six actions); one at or below it is already locked in (P = 1 for all
    six). This is v2's arithmetic (``bound`` in extension/src/model/bounds.ts), on the graded
    weight and not on the exam weight: coursework that is not graded yet can still go either
    way. The result has one entry per course: a Bound, or None when the target lies inside the
    range and the grade network has to be asked.

    A bounded course gets 0 hours: pass ``fixed=[b is not None for b in apply_bounds(courses)]``
    to solve_dp, solve_greedy or compare. Its flat row alone is not enough, because the learned
    stress table need not rise with hours, and where lam * s falls an hour that buys no grade
    would still raise EU. The EU table still shows all six rows for it (invariant 5i).
    """
    return [_bound(c["score"], c["graded_weight"], c["target"]) for c in courses]


def format_eu_table(p: Sequence[Sequence[float]], s: Sequence[float], lam: float, hours: Sequence[int],
                    names: Sequence[str] | None = None) -> str:
    """The EU table as text: one row per course and action, the chosen action marked.

    ``hours`` is the chosen plan (``Plan.hours``); ``names`` are course labels, "course 1", ...
    when omitted. Columns: hours, P(final >= t), E[stress next], EU, as in ``eu_table``. The
    last line gives the plan's own totals, where stress is taken at the total hours.
    """
    plan = plan_eu(p, s, lam, hours)  # first: it refuses a plan that is not one action from ACTIONS per course
    table = eu_table(p, s, lam)
    names = names or [f"course {c + 1}" for c in range(len(p))]
    width = max([len("course"), *map(len, names)])
    lines = [f"{'course':<{width}}  hours  P(final>=t)  E[stress next]       EU"]
    for name, rows, chosen in zip(names, table, hours, strict=True):
        for r in rows:
            mark = "  <- chosen" if r.hours == chosen else ""
            lines.append(f"{name:<{width}}  {r.hours:>5}  {r.p:>11.4f}  {r.e_stress:>14.4f}  {r.eu:>7.4f}{mark}")
    total = sum(hours)
    lines.append(f"plan: {total} h in total, E[stress next] {s[total]:.4f}, EU {plan:.4f}")
    return "\n".join(lines)
