"""v3 tables that are not learned: hand-built (#4, #7, #17) and deterministic (#8, #9, #12).

Node numbers are those of docs/overview-v3.md. Nothing here is counted from data, so nothing is
smoothed and entries may be exactly 0 or 1 (invariant 5a covers learned and linking tables only).
Every assumed number comes from `constants_v3` (invariant 5f).

Conventions, the same for every function:
- Each table is a numpy float64 array. Axes are the parents in the order named in the docstring,
  then the child state last, so `table[parent states...]` is one distribution that sums to 1.
  `table.tolist()` gives the nested list stored in cpts-v3.json.
- States are indexed in the order of the lists in `constants_v3` (index 0 first).
- Three-level nodes have levels 0, 1, 2 (low/med/high or easy/med/hard).
"""

import math
from collections.abc import Mapping, Sequence

import numpy as np

from bsp_priors.constants_v3 import (
    CRAM,
    DAYS_LEFT,
    HOURS,
    PCT_BINS,
    PCT_EDGES,
    PREP_BASE,
    PREP_DIMINISH,
    PREP_GAIN,
    PREP_SPACING,
    ROUND_EPS,
    THETA,
)

_N_LEVELS = 3


# --- Hand-built tables ---------------------------------------------------------------------------


def study_hours_prior() -> np.ndarray:
    """#4 Study hours prior: shape (6,), 1/6 for each of 0, 1, 2, 3, 4, 5 hours.

    Basis: the principle of indifference. Study hours is not a random outcome to predict but the
    option the decision layer sets as evidence, one value at a time, so the prior never affects a
    query; a uniform one says so (overview-v3: "Set by the EU to each option in turn").
    """
    return np.full(len(HOURS), 1.0 / len(HOURS))


def preparation_table(*, base: float = PREP_BASE, gain: float = PREP_GAIN, diminish: float = PREP_DIMINISH,
                      spacing: Mapping[str, float] = PREP_SPACING) -> np.ndarray:
    """#7 P(Preparation | Study so far, Study hours, Days left): shape (3, 6, 3, 3).

    Rule: a latent preparation score on the level scale,
        z = B * s + G * m(days left) * (1 - rho^h) / (1 - rho^5),   clamped to [0, 2],
    with s the Study so far level (0, 1, 2), h the hours (0..5), B = `base`, G = `gain`,
    rho = `diminish` and m = `spacing`. The mass is split linearly between the two levels next to z:
    P(floor z) = 1 - frac, P(floor z + 1) = frac, so the expected level equals z.

    Basis: B < 1 scales what past study alone is worth, so that even with Study so far = high
    (z = 1.5 before any hours) today's hours still change Preparation; with B = 1 that row would sit
    at the top of the scale for every action. (1 - rho^h) is the sum of a geometric series, so each extra hour adds rho times the
    gain of the hour before (diminishing returns to massed practice in one day; the form is an
    assumption). m rises with days left because the same study spread over more days is retained
    better (the spacing effect; the rule and its assumed cut points: docs/design-v3.md, Inputs and
    evidence, Study so far evidence order). The values of B, G, rho and m are assumed, not fitted; the keyword
    arguments exist so the sensitivity sweep (#210) can vary them one at a time.
    """
    if not 0.0 < diminish < 1.0:
        raise ValueError("diminish (rho) must be strictly between 0 and 1")
    table = np.zeros((_N_LEVELS, len(HOURS), len(DAYS_LEFT), _N_LEVELS))
    full = 1.0 - diminish ** HOURS[-1]
    for s in range(_N_LEVELS):
        for hi, h in enumerate(HOURS):
            for di, days in enumerate(DAYS_LEFT):
                z = base * s + gain * spacing[days] * (1.0 - diminish**h) / full
                z = min(max(z, 0.0), float(_N_LEVELS - 1))
                lo = min(int(z), _N_LEVELS - 2)  # z = 2 is written as level 1 plus frac 1
                frac = z - lo
                table[s, hi, di, lo] = 1.0 - frac
                table[s, hi, di, lo + 1] = frac
    return table


def load_tomorrow_table(*, theta: float = THETA, cram: Mapping[str, float] = CRAM) -> np.ndarray:
    """#17 P(Load tomorrow | Base load tomorrow, Study hours, Days left): shape (3, 6, 3, 3).

    Rule: tomorrow's load is the base load (deadlines already in Canvas) moved up one level with
    chance p = min(1, theta * hours * cram(days left)) and unchanged otherwise. High stays high,
    and 0 hours changes nothing (p = 0).

    Basis: overview-v3, Stress network #17. Study time is workload that carries into tomorrow, and
    an hour of last-minute cramming (2 days or fewer left) adds more of it than an hour studied
    early. No dataset in hand measures this, so theta and the cram factors are stated assumptions
    ("the study effect on load is assumed, not learned") with sweeps in #210; the keyword arguments
    exist for those sweeps.
    """
    table = np.zeros((_N_LEVELS, len(HOURS), len(DAYS_LEFT), _N_LEVELS))
    for hi, h in enumerate(HOURS):
        for di, days in enumerate(DAYS_LEFT):
            p = min(1.0, theta * h * cram[days])
            table[0, hi, di] = [1.0 - p, p, 0.0]
            table[1, hi, di] = [0.0, 1.0 - p, p]
            table[2, hi, di] = [0.0, 0.0, 1.0]
    return table


# --- Deterministic tables ------------------------------------------------------------------------


def _one_hot(level: np.ndarray) -> np.ndarray:
    """Turn an integer array of levels into a table with a one-hot child axis appended."""
    return np.eye(_N_LEVELS)[level]


def _level_grid(K: int) -> np.ndarray:
    """Levels of the K parents for every parent combination: shape (K, 3, ..., 3)."""
    if K < 1:
        raise ValueError("K must be at least 1")
    return np.indices((_N_LEVELS,) * K)


def _half_up_mean_table(K: int, units: np.ndarray) -> np.ndarray:
    """One-hot table of round-half-up(weighted mean level of K parents) for whole-number weights.

    floor(mean + 1/2) with mean = sum(u_i * level_i) / sum(u_i) is (2 * sum(u_i * level_i) + sum(u_i))
    // (2 * sum(u_i)) in integer arithmetic. No floating-point mean is formed, so a mean of exactly
    x.5 always rounds up. Python's round() is never used (it rounds halves to the nearest even number).
    """
    total = np.tensordot(units, _level_grid(K), axes=1)
    return _one_hot((2 * total + units.sum()) // (2 * units.sum()))


def exam_difficulty_table(K: int) -> np.ndarray:
    """#8 P(Exam difficulty | D_1, ..., D_K): shape (3,) * K + (3,), 3^K one-hot rows.

    Rule: the exam is as hard as its modules on average, level = floor(mean(D_1..D_K) + 0.5)
    (round half up, in integer arithmetic). Parents are ordered D_1..D_K. Deterministic
    (overview-v3, Grade network #8); the node only summarises its parents so that Exam standing
    (#10) has three parents, not K + 2.
    """
    return _half_up_mean_table(K, np.ones(K, dtype=np.int64))


def overall_mastery_table(K: int, weights: Sequence[float] | None = None) -> np.ndarray:
    """#9 P(Overall mastery | M_1, ..., M_K): shape (3,) * K + (3,), 3^K one-hot rows.

    Rule: level = floor(mean + 0.5) (round half up), where mean is the mean level of M_1..M_K,
    weighted by `weights` (each module's coverage of the exam, on any scale) when given and
    unweighted for `weights=None`. Parents are ordered M_1..M_K, `weights` in the same order.
    Deterministic (overview-v3, Grade network #9: "mean of levels (weighted by exam coverage when
    known), rounded").

    Coverage weights are whole numbers in design-v3 (default 1 each), and for whole numbers the
    half-way test is exact integer arithmetic: level k is reached when
    2 * sum(u_i * level_i) + sum(u_i) >= 2 * k * sum(u_i). Equal whole weights therefore reproduce
    the unweighted table exactly.

    Weights that are not whole numbers (shares such as 0.5, 0.25, 0.25) are also accepted. Their
    mean sum(w_i * level_i) / sum(w_i) is a float, so the tie rule is: a mean within ROUND_EPS
    (1e-9) below x.5 counts as x.5 and rounds up, level = floor(mean + 0.5 + ROUND_EPS). This keeps
    a true half from rounding down through floating-point error (0.3 / (0.1 + 0.2 + 0.3) is just
    below 0.5 in floats).
    """
    if weights is None:
        return _half_up_mean_table(K, np.ones(K, dtype=np.int64))
    w = np.asarray(weights, dtype=float)
    if w.shape != (K,) or not np.all(np.isfinite(w)) or np.any(w < 0) or w.sum() <= 0:
        raise ValueError("weights must be K finite, non-negative numbers with a positive sum")
    if np.all(w == np.floor(w)) and w.sum() < 2**50:  # whole numbers, small enough for int64
        return _half_up_mean_table(K, w.astype(np.int64))
    mean = np.tensordot(w, _level_grid(K), axes=1) / w.sum()
    return _one_hot(np.floor(mean + 0.5 + ROUND_EPS).astype(int))


def _uniform_sum_cdf(u: float, a: float, b: float) -> float:
    """P(X + Y <= u) for independent X ~ Uniform[0, a] and Y ~ Uniform[0, b], with 0 <= a <= b, b > 0.

    The density of the sum is a trapezoid: it rises on [0, a], is flat at 1/b on [a, b] and falls on
    [b, a + b] (a triangle when a = b, a rectangle when a = 0). Integrating it gives the three pieces
    below. When a = 0 only the middle piece is ever reached, so there is no division by zero.
    """
    if u <= 0.0:
        return 0.0
    if u >= a + b:
        return 1.0
    if u < a:
        return u * u / (2.0 * a * b)
    if u <= b:
        return (u - a / 2.0) / b
    r = a + b - u
    return 1.0 - r * r / (2.0 * a * b)


def final_pct_table(w: float) -> np.ndarray:
    """#12 P(Final % bin | Coursework % bin, Exam % bin) for exam weight w: shape (11, 11, 11).

    Rule: final = (1 - w) * coursework + w * exam, the syllabus formula, with w in [0, 1]. A parent
    bin says only that the percent lies in its interval ([0, 50), [50, 55), ..., [90, 100]), so its
    mass is spread uniformly over the interval (the usual grouped-data assumption; Kolen & Brennan,
    Test Equating, Scaling, and Linking, use the same within-interval uniformity for percentile
    ranks) and the two parents are independent given their bins.

    Method (exact, closed form, no sampling and no grid): for coursework in [c0, c1] and exam in
    [e0, e1], final = L + X + Y with L = (1 - w) * c0 + w * e0, X ~ Uniform[0, p], Y ~ Uniform[0, q],
    p = (1 - w) * (c1 - c0), q = w * (e1 - e0). The sum of two independent uniforms has a trapezoidal
    density, so with a = min(p, q), b = max(p, q) and u = f - L its CDF is
        0                              for u <= 0
        u^2 / (2ab)                    for 0 < u < a
        (u - a/2) / b                  for a <= u <= b
        1 - (a + b - u)^2 / (2ab)      for b < u < a + b
        1                              for u >= a + b.
    The CDF is evaluated at the 12 bin edges, in order, and P(final bin k) is the difference between
    consecutive edges. The TypeScript port repeats these same floating-point operations.

    This is the same function as design-v3's one-line form, with g(u) = max(0, u)^2 / 2:
    [g(u) - g(u - p) - g(u - q) + g(u - p - q)] / (p * q). It is written piecewise here because the
    one-line form is 0 / 0 at w = 0 and w = 1 and loses digits to cancellation as w nears them; the
    piecewise form returns the coursework bin at w = 0 and the exam bin at w = 1 exactly, with no
    special case. The two agree to 1e-10 for w in [0.01, 0.99] (tested).
    """
    if not 0.0 <= w <= 1.0:
        raise ValueError("w (the exam's share of the final grade) must be between 0 and 1")
    n = len(PCT_BINS)
    table = np.zeros((n, n, n))
    for c in range(n):
        for e in range(n):
            start = (1.0 - w) * PCT_EDGES[c] + w * PCT_EDGES[e]
            p = (1.0 - w) * (PCT_EDGES[c + 1] - PCT_EDGES[c])
            q = w * (PCT_EDGES[e + 1] - PCT_EDGES[e])
            a, b = min(p, q), max(p, q)
            cdf = [_uniform_sum_cdf(edge - start, a, b) for edge in PCT_EDGES]
            table[c, e] = np.diff(cdf)
    return table


def p_at_least(dist: Sequence[float], t: float) -> float:
    """P(final >= t) from a distribution over the 11 percent bins (`dist`, in PCT_BINS order).

    Rule: bins wholly at or above t count in full, bins wholly below count nothing, and the bin
    that contains t is spread uniformly over its interval [lo, hi), contributing the share
    (hi - t) / (hi - lo) (linear interpolation of the grouped CDF; the same uniform-within-bin
    assumption as `final_pct_table`). So t = 50, 72 and 90, which are bin edges, cut exactly between
    bins. Returns a float.
    """
    d = np.asarray(dist, dtype=float)
    if d.shape != (len(PCT_BINS),) or not math.isfinite(t):
        raise ValueError(f"dist must hold {len(PCT_BINS)} probabilities and t must be finite")
    lo, hi = np.array(PCT_EDGES[:-1]), np.array(PCT_EDGES[1:])
    return float(d @ np.clip((hi - t) / (hi - lo), 0.0, 1.0))
