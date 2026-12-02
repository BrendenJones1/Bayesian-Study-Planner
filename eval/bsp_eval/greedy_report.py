"""Greedy against the DP: how often marginal allocation finds the optimum, and what it loses (issue #211).

docs/design-v3.md, "Decision layer" (Greedy is a comparison only) and "Evaluation and demonstration"
(greedy vs DP). Greedy (Fox 1966, "Discrete optimization via marginal analysis") is optimal when every
course's return per hour is concave; the DP (Bellman 1957) is exact for any p. This module calls
`bsp_eval.decision.compare` on three sets of instances and counts; it re-implements neither solver.
Greedy never chooses a plan (invariant 5k): it appears in this file only as the thing being measured.

Three sources, reported separately and never pooled into one headline rate:

- A, every simulated run (night and on-demand) of the struggling, typical, advanced and rest-week weeks
  for seeds 0, 1 and 2 (`bsp_eval.simulate`): model-based, simulated students.
- B, the 46 named scenarios (`bsp_eval.scenarios`): model-based, simulated students.
- C, seeded random instances with p rows of three kinds (concave, threshold-shaped, arbitrary
  non-monotone) and rising or flat stress curves: SYNTHETIC stress tests of the solver, not model
  behaviour. They exist to show the failure mode the design describes, not to estimate how often it
  happens to a student.

A loss is DP EU minus greedy EU. Greedy found the optimum when the loss is within `TIE_TOL`; such a
loss is counted as 0, so "optimal" and "loss = 0" mean the same thing.

CLI: python -m bsp_eval.greedy_report --out eval/results/greedy_vs_dp.md
"""

from __future__ import annotations

import argparse
import random
from collections.abc import Sequence
from dataclasses import dataclass
from itertools import pairwise
from pathlib import Path

from bsp_priors.constants_v3 import LAMBDA_PRESETS

from bsp_eval.decision import (
    ACTIONS,
    TIE_TOL,
    Comparison,
    Plan,
    compare,
    format_eu_table,
    solve_greedy,
)
from bsp_eval.demo.pipeline import CPTS_PATH
from bsp_eval.network_v3 import load_cpts
from bsp_eval.scenarios import build_scenarios, plan_day
from bsp_eval.simulate import simulate_named

PERSONA_WEEKS = ("struggling", "typical", "advanced", "rest-week")
SEEDS = (0, 1, 2)
SYNTHETIC_COUNT = 2000
SYNTHETIC_SEED = 211
SYNTHETIC_LAMBDAS = tuple(dict.fromkeys((*LAMBDA_PRESETS.values(), 2.0, 5.0, 10.0)))  # the presets and 2, 5, 10, each once (#269)
KINDS = ("concave", "threshold", "arbitrary")
KIND_TEXT = {"concave": "concave (diminishing returns)", "threshold": "threshold-shaped (a late jump)",
             "arbitrary": "arbitrary non-monotone"}
SOURCES = {"A": "Simulated runs (night and on-demand), 4 weeks x 3 seeds",
           "B": "Named scenarios",
           "C": "Synthetic random instances (stress test of the solver, not model behaviour)"}


@dataclass(frozen=True)
class Instance:
    """One decision problem and both solvers' answers."""

    source: str  # "A", "B" or "C"
    label: str
    p: tuple[tuple[float, ...], ...]
    s: tuple[float, ...]
    lam: float
    H: int
    fixed: tuple[bool, ...]
    codes: tuple[str, ...]
    result: Comparison
    kind: str = ""  # source C: the kind of p rows
    group: str = ""  # source A: the simulated week, "persona seed n"

    @property
    def loss(self) -> float:
        """DP EU minus greedy EU; anything within TIE_TOL is a tie and counts as 0."""
        return self.result.greedy_loss if self.result.greedy_loss > TIE_TOL else 0.0

    @property
    def optimal(self) -> bool:
        return self.loss == 0.0


def _instance(source: str, label: str, p, s, lam: float, H: int, fixed, codes, kind: str = "",
              group: str = "") -> Instance:
    fixed = tuple(fixed)
    return Instance(source, label, tuple(map(tuple, p)), tuple(s), lam, H, fixed, tuple(codes),
                    compare(p, s, lam, H, fixed=fixed), kind, group)


# ------------------------------------------------------------------ the instances

def simulated_runs(cpts: dict) -> list[Instance]:
    """Source A: every night and on-demand run of the four weeks for each seed."""
    out = []
    for name in PERSONA_WEEKS:
        for seed in SEEDS:
            for record in simulate_named(name, seed, cpts):
                for run in filter(None, (record.night, record.on_demand)):
                    d = run.day
                    out.append(_instance("A", f"{name} seed {seed} day {record.index} {run.kind}", d.p, d.s, d.lam,
                                         d.H, [b is not None for b in d.bounds], d.codes,
                                         group=f"{name} seed {seed}"))
    return out


def named_scenarios(cpts: dict) -> list[Instance]:
    """Source B: the day of each of the named scenarios."""
    out = []
    for sc in build_scenarios():
        d = plan_day(sc.persona, cpts)
        out.append(_instance("B", sc.name, d.p, d.s, d.lam, d.H, [b is not None for b in d.bounds], d.codes))
    return out


def _concave_row(rng: random.Random) -> list[float]:
    """Gains per hour that shrink: P rises by a geometrically decaying amount."""
    p0 = rng.uniform(0.02, 0.6)
    total = rng.uniform(0.05, min(0.4, 0.98 - p0))
    ratio = rng.uniform(0.3, 0.9)
    steps = [ratio ** k for k in range(5)]
    row = [p0]
    for x in steps:
        row.append(row[-1] + total * x / sum(steps))
    return row


def _threshold_row(rng: random.Random) -> list[float]:
    """Nearly flat, then one large jump at hour 2 to 5, then nearly flat again."""
    jump_at = rng.randint(2, 5)
    row = [rng.uniform(0.02, 0.5)]
    for h in range(1, 6):
        gain = rng.uniform(0.15, 0.5) if h == jump_at else rng.uniform(0.0, 0.02)
        row.append(min(0.99, row[-1] + gain))
    return row


def _arbitrary_row(rng: random.Random) -> list[float]:
    return [rng.uniform(0.05, 0.95) for _ in ACTIONS]


ROW_MAKERS = {"concave": _concave_row, "threshold": _threshold_row, "arbitrary": _arbitrary_row}


def _stress_curve(rng: random.Random, top: int) -> list[float]:
    """E[stress next] for total hours 0..top: flat (one in four) or rising with a non-decreasing step.

    A convex rise keeps -lambda * s concave in total hours, so on concave p rows Fox's condition holds for
    the whole objective and greedy is exact; the other kinds of p row break it on their own.
    """
    s = [rng.uniform(0.05, 0.3)]
    rising = rng.random() < 0.75
    step, growth = rng.uniform(0.005, 0.04), rng.uniform(0.0, 0.01)
    for _ in range(top):
        s.append(s[-1] + (step if rising else 0.0))
        step += growth
    return s


def synthetic_instances(count: int = SYNTHETIC_COUNT, seed: int = SYNTHETIC_SEED) -> list[Instance]:
    """Source C: random instances, the kinds of p rows taken in turn so the three are balanced.

    1 to 5 courses, H from 0 to 12, lambda from the presets and 2, 5, 10; every course of an instance has
    p rows of the same kind. Seeded, so the same call gives the same instances.
    """
    rng = random.Random(seed)
    out = []
    for i in range(count):
        kind = KINDS[i % len(KINDS)]
        n, H, lam = rng.randint(1, 5), rng.randint(0, 12), rng.choice(SYNTHETIC_LAMBDAS)
        p = [ROW_MAKERS[kind](rng) for _ in range(n)]
        s = _stress_curve(rng, max(ACTIONS[-1], min(H, ACTIONS[-1] * n)))
        out.append(_instance("C", f"synthetic {i + 1}", p, s, lam, H, [False] * n, [f"course {c + 1}" for c in range(n)],
                             kind))
    return out


def worked_example() -> Comparison:
    """The design's example: p(0..3) = 0.30, 0.31, 0.33, 0.60, stress cost 0.04 per hour (lambda 1, s = 0.04 h)."""
    p = [[0.30, 0.31, 0.33, 0.60, 0.60, 0.60]]
    return compare(p, [0.04 * h for h in range(6)], 1.0, 5)


# ------------------------------------------------------------------ statistics

def stats(items: Sequence[Instance]) -> dict[str, float | int]:
    """Count, optimal count, optimality rate, mean loss over all and over the losing instances, worst loss."""
    losses = [x.loss for x in items]
    lost = [x for x in losses if x > 0]
    return {"n": len(items), "optimal": len(items) - len(lost), "rate": (len(items) - len(lost)) / len(items),
            "mean_all": sum(losses) / len(items), "mean_lost": sum(lost) / len(lost) if lost else 0.0,
            "worst": max(losses)}


def worst(items: Sequence[Instance]) -> Instance:
    """The instance with the largest loss (the first, when several tie)."""
    return max(items, key=lambda x: x.loss)


# ------------------------------------------------------------------ explaining one failure

def _plan_text(codes: Sequence[str], hours: Sequence[int]) -> str:
    return ", ".join(f"{c} {h} h" for c, h in zip(codes, hours, strict=True)) + f" ({sum(hours)} h)"


def explain(x: Instance) -> str:
    """Two sentences, computed from the numbers: where greedy refused or misallocated, and what the DP gained.

    Greedy's path is read off `solve_greedy` run with budgets 0, 1, 2, ...: it is deterministic, so a budget
    of k gives the allocation after k hours (or where it stopped).
    """
    p, s, lam, fixed = x.p, x.s, x.lam, x.fixed
    dp, greedy = x.result.dp, x.result.greedy
    if x.optimal:
        return "Greedy found the DP's optimum on this instance, so there is nothing to explain."
    path = [solve_greedy(p, s, lam, k, fixed=fixed).hours for k in range(greedy.total + 1)]

    def split(plan: Plan) -> str:
        """The plan's grade sum and its stress cost, whose difference is its EU."""
        return (f"P sum {sum(r[h] for r, h in zip(p, plan.hours, strict=True)):.4f} less stress cost "
                f"{lam * s[plan.total]:.4f}")

    def gain(hours: Sequence[int], c: int) -> tuple[float, float, float]:
        """(EU change, P change, stress cost) of one more hour for course c, from `hours`."""
        t = sum(hours)
        dprob, cost = p[c][hours[c] + 1] - p[c][hours[c]], lam * (s[t + 1] - s[t])
        return dprob - cost, dprob, cost

    over = next((k for k in range(1, len(path)) if any(a > b for a, b in zip(path[k], dp.hours))), None)
    if over is not None:  # misallocated: the hour went to a course the DP gives fewer hours
        c = next(i for i, (a, b) in enumerate(zip(path[over], dp.hours)) if a > b)
        eu, dpp, cost = gain(path[over - 1], c)
        first = (f"At hour {over} greedy gave {x.codes[c]} its hour {path[over][c]} for the largest single-hour gain on "
                 f"offer ({eu:+.4f} EU: P(final>=t) {dpp:+.4f}, stress cost {cost:.4f}), but the DP gives {x.codes[c]} "
                 f"only {dp.hours[c]} h.")
        second = (f"The DP's plan, {_plan_text(x.codes, dp.hours)}, has EU {dp.eu:.4f} ({split(dp)}) against greedy's "
                  f"{_plan_text(x.codes, greedy.hours)} at {greedy.eu:.4f} ({split(greedy)}), a gain of "
                  f"{x.result.greedy_loss:.4f} from allocating the hours differently.")
        return f"{first} {second}"
    # refused: greedy's hours are inside the DP's, and it stopped while the DP went on
    best = max((c for c in range(len(p)) if not fixed[c] and greedy.hours[c] < ACTIONS[-1]),
               key=lambda c: gain(greedy.hours, c)[0])
    eu, dpp, cost = gain(greedy.hours, best)
    first = (f"Greedy stopped at {greedy.total} h because the best next hour, {x.codes[best]} from {greedy.hours[best]} "
             f"to {greedy.hours[best] + 1} h, changes EU by {eu:+.4f} (P(final>=t) {dpp:+.4f} against a stress cost of "
             f"{cost:.4f}), so no single hour looked worth taking.")
    extra = [(x.codes[c], greedy.hours[c], d) for c, d in enumerate(dp.hours) if d > greedy.hours[c]]
    reached = "; ".join(f"{c} from {a} h to {b} h (P(final>=t) {p[x.codes.index(c)][a]:.4f} to {p[x.codes.index(c)][b]:.4f})"
                        for c, a, b in extra)
    second = (f"The DP went past it to {_plan_text(x.codes, dp.hours)}: {reached}. Its EU is {dp.eu:.4f} "
              f"({split(dp)}) against greedy's {greedy.eu:.4f} ({split(greedy)}), a gain of "
              f"{x.result.greedy_loss:.4f} that no single one-hour step shows.")
    return f"{first} {second}"


# ------------------------------------------------------------------ the results file

def _pct(x: float) -> str:
    return f"{x:.1%}"


def _loss(x: float) -> str:
    return f"{x:.8f}"


def _rate_line(label: str, st: dict) -> str:
    return (f"| {label} | {st['n']} | {st['optimal']} | {_pct(st['rate'])} | {_loss(st['mean_all'])} "
            f"| {_loss(st['mean_lost'])} | {_loss(st['worst'])} |")


SUMMARY_HEAD = [
    ("| Group | Instances | Greedy optimal | Optimality rate | Average loss, all instances "
     "| Average loss, where greedy loses | Worst loss |"),
    "| --- | --- | --- | --- | --- | --- | --- |"]


def _case(x: Instance, heading: str) -> list[str]:
    d, g = x.result.dp, x.result.greedy
    return [heading, "",
            f"{x.label}: lambda {x.lam:g}, H = {x.H} h. Loss {_loss(x.loss)} EU.", "", "```",
            format_eu_table(x.p, x.s, x.lam, d.hours, x.codes), "```", "",
            f"- DP plan: {_plan_text(x.codes, d.hours)}, EU {d.eu:.4f}",
            f"- Greedy plan: {_plan_text(x.codes, g.hours)}, EU {g.eu:.4f}", "",
            explain(x), ""]


def hour_gains(x: Instance) -> str:
    """The successive P(final>=t) gains of the course whose hours the DP and greedy disagree on most."""
    c = max(range(len(x.codes)), key=lambda i: abs(x.result.dp.hours[i] - x.result.greedy.hours[i]))
    g = [b - a for a, b in zip(x.p[c], x.p[c][1:])]
    grows = any(b > a + 1e-12 for a, b in pairwise(g))
    return (f"In the worst model-based case ({x.label}), {x.codes[c]}'s successive hours raise P(final>=t) by " + ", ".join(f"{v:+.4f}" for v in g)
            + (": the gains do not diminish (a later hour gains more than an earlier one), so Fox's condition fails "
               "and a step-by-step rule can stop before the hour that pays." if grows else
               ": the gains diminish here, so the shortfall comes from how the hours are split between courses."))


def _plan_cell(plan: Plan) -> str:
    return "/".join(map(str, plan.hours))


def render(a: list[Instance], b: list[Instance], c: list[Instance]) -> str:
    """The results file, deterministic: no time, no path, no unseeded random number."""
    model = a + b
    sa, sb, sc = stats(a), stats(b), stats(c)
    bad = worst(model)
    ex = worked_example()
    L = ["# Greedy versus the DP (v3)", "",
         ("Greedy (marginal allocation, Fox 1966) adds one hour at a time to the course whose next hour raises "
          "expected utility most and stops when no single hour helps; the DP (Bellman 1957) is exact. This file "
          "counts how often greedy finds the DP's optimum and how much EU it loses when it does not. Loss = DP EU "
          f"minus greedy EU; a loss within {TIE_TOL:g} is a tie and counts as 0. Greedy is a comparison only: it "
          "never chooses a plan (invariant 5k)."), "",
         ("Simulated students and synthetic instances only. The three sources are reported separately and are never "
          "pooled into one rate. Regenerate with `python -m bsp_eval.greedy_report --out "
          "eval/results/greedy_vs_dp.md`; `eval/tests/test_greedy_report.py` regenerates it and compares. Nothing "
          "here changes a persona, scenario, constant or table."), "",
         "## Summary", "",
         "Every number below is computed from the per-instance rows further down.", ""]
    L += SUMMARY_HEAD + [_rate_line(f"A: {SOURCES['A']}", sa), _rate_line(f"B: {SOURCES['B']}", sb),
                         _rate_line(f"C: {SOURCES['C']}", sc), ""]
    L += [f"- **Model-based sources (A and B).** Greedy found the DP's optimum on {sa['optimal']} of {sa['n']} simulated "
          f"runs (A) and on {sb['optimal']} of {sb['n']} named scenarios (B). "
          + (f"Where it lost, the largest loss was {_loss(bad.loss)} EU ({bad.label}); that is "
             f"{bad.loss / bad.result.dp.eu:.2%} of the DP plan's EU." if bad.loss > 0 else
             "It never lost, so there is no failure to show in the model-based sources.")
          + " These are the rates as found; nothing was tuned to move them.",
          ("- **Synthetic stress test (C).** The failure rate here depends on how the random instances were "
           "built (a third of them have threshold rows, a third arbitrary rows), so it is not a rate for students. "
           "What it shows is where greedy is exact and where it is not: see the table by kind of p row."), ""]
    L += ["## Why greedy can fail here", "",
          ("Greedy is exact when each course's return per hour diminishes (Fox 1966). The reward here is "
           "P(final >= t), the chance of crossing a threshold, and that need not diminish: the first hours can move "
           "the chance very little while a later hour moves it a lot. A greedy step looks one hour ahead, sees an "
           "EU change of (small gain in P) minus (stress cost of one more hour), and stops when that is not "
           "positive, before it reaches the hour where P jumps. The DP looks at every allocation, so it takes "
           "the hours together. The worked example and the failures below show it."), "",
          (hour_gains(bad) if bad.loss > 0 else "No model-based failure to tie this to; the synthetic threshold "
           "rows in the table by kind show it."), "",
         "## The design's own example, reproduced", "",
         ("p(0..3 h) = 0.30, 0.31, 0.33, 0.60 (0.60 at 4 and 5 h), one course, lambda 1 and E[stress next] = 0.04 per "
          "hour, H = 5 h. The first hour changes EU by 0.01 - 0.04 = -0.03, so greedy stops at 0 h."), "",
         f"- Greedy: {ex.greedy.hours[0]} h, EU {ex.greedy.eu:.2f}",
         f"- DP: {ex.dp.hours[0]} h, EU {ex.dp.eu:.2f}",
         f"- Loss: {ex.greedy_loss:.2f} EU", ""]
    if bad.loss > 0:
        L += _case(bad, "## Worst case in the model-based sources (A and B)")
    else:
        L += ["## Worst case in the model-based sources (A and B)", "",
              ("Greedy matched the DP on every run and scenario, so there is no model-based failure to show. "
               "The worst synthetic case follows, labelled as such."), ""]
        L += _case(worst(c), "### Worst synthetic case (source C, not model behaviour)")
    L += ["## Source C by kind of p row", "",
          ("Synthetic. Every course of an instance has p rows of one kind. Concave rows have gains per hour that "
           "shrink, so Fox's result says greedy is exact; threshold-shaped rows are nearly flat and then jump; "
           "arbitrary rows are random and non-monotone."), ""]
    L += SUMMARY_HEAD + [_rate_line(KIND_TEXT[k], stats([x for x in c if x.kind == k])) for k in KINDS]
    weeks = list(dict.fromkeys(x.group for x in a))
    L += ["", "## Source A by simulated week", ""] + SUMMARY_HEAD
    L += [_rate_line(w, stats([x for x in a if x.group == w])) for w in weeks]
    L += ["", "## Source A rows: every simulated run", "",
          "| Run | Courses | lambda | H | DP hours | Greedy hours | Greedy optimal | Loss |",
          "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    L += [f"| {x.label} | {', '.join(x.codes)} | {x.lam:g} | {x.H} | {_plan_cell(x.result.dp)} "
          f"| {_plan_cell(x.result.greedy)} | {'yes' if x.optimal else 'no'} | {_loss(x.loss)} |" for x in a]
    L += ["", "## Source B rows: the named scenarios", "",
          "| Scenario | Courses | lambda | H | DP hours | Greedy hours | Greedy optimal | Loss |",
          "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    L += [f"| {x.label} | {', '.join(x.codes)} | {x.lam:g} | {x.H} | {_plan_cell(x.result.dp)} "
          f"| {_plan_cell(x.result.greedy)} | {'yes' if x.optimal else 'no'} | {_loss(x.loss)} |" for x in b]
    lost = [x for x in c if not x.optimal]
    L += ["", "## Source C rows: the synthetic instances where greedy loses", "",
          (f"{len(lost)} of {len(c)} instances (seed {SYNTHETIC_SEED}); the other {len(c) - len(lost)} are optimal "
           "and are not listed. Hours are in course order."), "",
          "| Instance | Kind | Courses | lambda | H | DP hours | Greedy hours | Loss |",
          "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    L += [f"| {x.label} | {x.kind} | {len(x.codes)} | {x.lam:g} | {x.H} | {_plan_cell(x.result.dp)} "
          f"| {_plan_cell(x.result.greedy)} | {_loss(x.loss)} |" for x in lost]
    return "\n".join(L) + "\n"


def collect(cpts: dict | None = None) -> tuple[list[Instance], list[Instance], list[Instance]]:
    """The three sources, on the committed default tables."""
    cpts = cpts or load_cpts(CPTS_PATH)
    return simulated_runs(cpts), named_scenarios(cpts), synthetic_instances()


def results_text() -> str:
    return render(*collect())


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m bsp_eval.greedy_report", description=__doc__.split("\n")[0])
    ap.add_argument("--out", type=Path, default=Path("eval/results/greedy_vs_dp.md"))
    a = ap.parse_args(argv)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(results_text())
    print(f"Wrote {a.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
