"""Sensitivity sweeps of the v3 assumed numbers (invariant 5f, issue #210).

SIMULATED DATA ONLY (see `bsp_eval.personas`). Every assumed number of `bsp_priors.constants_v3`
(listed in `ASSUMED_CONSTANTS`) is varied one at a time over the range stated in design-v3's
assumed-numbers table (Decision layer), for the three personas, the far-below-target student and the
mixed multi-course day (`bsp_eval.scenarios`), and the file `eval/results/sensitivity_v3.md` reports
whether the chosen hours change. This module REPORTS; it never chooses, tunes or changes a constant,
a table, a persona or a scenario. A sweep that finds no change anywhere in its range says so: that is
a finding, not a failure.

Method: one-at-a-time sensitivity analysis (Saltelli et al., Global Sensitivity Analysis: The
Primer, 2008, ch. 1), here on the decision, not on a probability: each variant is planned by the
real demo pipeline (`bsp_eval.demo.pipeline.decide`: bounds, pgmpy variable elimination on both
networks, the exact DP) on a copy of the committed `priors/tables/cpts-v3.json` in which only the
varied table, cut point or setting differs. The committed file is never rewritten, the module-level
dicts of `bsp_priors` are never mutated (the hand-built generators take keyword overrides).

How each kind of number is varied:
- hand-built tables #7 and #17 (THETA, CRAM, PREP_*): regenerated with `preparation_table(...)` and
  `load_tomorrow_table(...)` overrides and swapped into a copy of the cpts dict;
- LEARNED tables that the committed CSVs can rebuild in memory (MASTERY_RANK_SCOPE through
  `publish_v3.build(variant="within_assessment")`, LINKING_MIN_STUDENTS through
  `linking_v3.build_linking_counts` into a scratch copy of the CSVs): rebuilt;
- numbers that need the raw datasets (PREP_WINDOW_DAYS, MODULE_DIFFICULTY_POINTS): not swept here,
  said so in the file, with the command that would;
- settings (lambda, DAILY_CAP_HOURS, STRESS_WEIGHTS) and the persona-side load counting (W, LOAD_CUTS):
  the grade side is reused and the decision or the stress evidence is recomputed.

CLI: python -m bsp_eval.sensitivity_v3 --out eval/results/sensitivity_v3.md
"""

from __future__ import annotations

import argparse
import contextlib
import io
import itertools
import shutil
import statistics
import tempfile
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import NamedTuple

from bsp_priors import constants_v3 as constants
from bsp_priors.constants_v3 import (
    ASSUMED_CONSTANTS,
    CRAM,
    DAILY_CAP_HOURS,
    LAMBDA_PRESETS,
    LEVELS3,
    LOAD_WINDOW_DAYS,
    PREP_SPACING,
    STRESS_WEIGHTS,
    THETA,
)
from bsp_priors.hand_built_v3 import load_tomorrow_table, preparation_table
from bsp_priors.linking_v3 import build_linking_counts
from bsp_priors.publish_v3 import BINS_CSV, LINKING_YEARS, V3
from bsp_priors.publish_v3 import build as build_cpts

from bsp_eval.decision import compare
from bsp_eval.demo.pipeline import (
    CPTS_PATH,
    DEFAULT_DATE,
    budget,
    decide,
    persona_busy,
    stored_records,
)
from bsp_eval.network_v3 import (
    build_stress_network,
    load_cpts,
    query_stress,
    stress_curve,
)
from bsp_eval.personas import PERSONAS, Persona
from bsp_eval.scenarios import FAR_BELOW, MIXED, SWEEP_LAMBDAS, sweep_thresholds

STUDENTS: dict[str, Persona] = {**PERSONAS, FAR_BELOW.name: FAR_BELOW, MIXED.name: MIXED}
MAIN = tuple(PERSONAS)  # struggling, typical, advanced
PRESET_NAMES = {"grades": "Grades first", "balanced": "Balanced", "wellbeing": "Well-being first"}
NO_CHANGE = "no plan changes anywhere in the range"
RAW_OULAD = "not swept here: needs the raw OULAD rebuild"
OUTSIDE = "outside the design's range, shown for the lambda decision"

# The design's stated ranges (docs/design-v3.md, Decision layer, "Assumed numbers"), values only.
THETAS = (0.0, 0.1, 0.2, 0.3)
CRAM_STEP = 0.5
PREP_RANGES = {"PREP_BASE": (0.5, 1.0), "PREP_GAIN": (1.0, 2.0), "PREP_DIMINISH": (0.5, 0.9)}
CAPS = (4, 6, 8)
WINDOWS = (1, 2, 3, 5, 7)
WEIGHT_SETS = ((0.0, 0.25, 1.0), (0.0, 0.75, 1.0))
LINKING_MINS = (100, 1000)
# "By grade weight" (design-v3, Grade network): the sweep's own rule, since the personas' other
# deadlines carry no weight. An exam worth w of the final grade counts as round(w / reference)
# deadlines (at least 1); every other deadline counts 1. Two references are shown.
WEIGHT_REFERENCES = (0.10, 0.25)
JOINT_LAMBDAS = (0.5, 1.0, 2.0, 5.0, 20.0)  # 0.5, 1 and 2 are the presets (#286); 5 and 20 are the previous Balanced and Well-being first (#269)
JOINT_THETAS = (0.2, 0.3, 0.5, 1.0)  # 0.5 and 1.0 are beyond the design's 0.3
OUT_OF_RANGE = "outside the design's range"
LAMBDAS_IN = tuple(x for x in JOINT_LAMBDAS if x in LAMBDA_PRESETS.values())  # (0.5, 1.0, 2.0)
THETAS_IN = tuple(x for x in JOINT_THETAS if x <= max(THETAS))  # (0.2, 0.3)
LAMBDAS_OUT = tuple(x for x in JOINT_LAMBDAS if x not in LAMBDA_PRESETS.values())  # (5.0, 20.0)
BALANCED = LAMBDA_PRESETS["balanced"]


def _nums(xs) -> str:
    """Numbers as prose: 0.5, 1 and 2."""
    t = [f"{x:g}" for x in xs]
    return t[0] if len(t) == 1 else ", ".join(t[:-1]) + " and " + t[-1]


def lambda_label(x: float) -> str:
    """A lambda as a table label: a number outside the three presets says so."""
    return f"{x:g}" if x in LAMBDA_PRESETS.values() else f"{x:g} ({OUT_OF_RANGE})"


class Cell(NamedTuple):
    """One student's chosen plan under one variant."""

    plan: dict[str, int]  # hours per course, in exam order
    H: int  # hours budget the plan was chosen within
    load: str  # "load now / base load tomorrow" levels the stress network was given
    s0: float  # E[stress next] at 0 h total, under the weights the plan was chosen with
    s5: float  # E[stress next] at 5 h total

    @property
    def total(self) -> int:
        return sum(self.plan.values())

    @property
    def dstress(self) -> float:
        """Change in E[stress next] from 0 h to 5 h, with its sign."""
        return self.s5 - self.s0


Variant = Callable[[Persona], Cell]


@dataclass
class Sweep:
    """One assumed number's table: rows of values tried, each with every student's plan."""

    constant: str  # a name in ASSUMED_CONSTANTS
    title: str
    range_text: str  # the values tried, for the summary table
    varied: str  # exactly what was varied, and what was held fixed
    rows: list[tuple[str, dict[str, Cell]]] = field(default_factory=list)
    baseline: dict[str, Cell] = field(default_factory=dict)  # each student's plan at the committed value
    show_h: bool = False  # print the hours budget H in each cell
    show_load: bool = False  # print the load levels in each cell
    show_stress: bool = False  # print the change in E[stress next] from 0 h to 5 h in each cell
    extra: list[str] = field(default_factory=list)  # lines (a small table) printed after the notes
    design_range: bool = True  # False for a table beyond the design's stated range
    not_swept: str | None = None  # why this number is not swept here, with the command that would
    caveat: str = ""  # said next to the constant wherever its result is summarised
    vacuous: str = ""  # when no plan changed because the sweep could not move the evidence: why, in one clause
    notes: list[str] = field(default_factory=list)


class Ctx(NamedTuple):
    """P(final >= t) and E[stress next] at 0 and 5 h for one planned course on the committed tables."""

    student: str
    course: str
    p0: float
    p5: float
    s0: float
    s5: float
    falls: bool  # P(final >= t) is lower at some hour than at the hour before


@dataclass
class Report:
    sweeps: list[Sweep]
    joint: dict[str, list[tuple[float, list[Cell]]]]  # persona -> [(lambda, [Cell per JOINT_THETAS])]
    joint_baseline: dict[str, Cell]
    context: list[Ctx]
    stress_rise: dict[str, list[float]]  # Base load tomorrow -> rise in E[stress next], 0 h to 5 h, one per evidence cell


# ------------------------------------------------------------------ one plan under one variant


def _weighted_curve(cpts: dict, evidence: dict[str, str], top: int, weights: Sequence[float]) -> list[float]:
    """E[stress next] for 0..top hours with `weights` on low / med / high (network_v3 fixes them at the committed ones)."""
    net = build_stress_network(cpts)
    return [sum(w * p for w, p in zip(weights, query_stress(net, evidence, h), strict=True)) for h in range(top + 1)]


def plan_cell(persona: Persona, cpts: dict, *, cap: int = DAILY_CAP_HOURS, lam: float | None = None,
              weights: Sequence[float] | None = None) -> Cell:
    """The persona's plan on `cpts`, planned the way `scenarios.plan_day` does, with optional overrides.

    `cap` is the daily cap in the hours budget. `lam` is a number in place of the persona's preset and
    `weights` replace STRESS_WEIGHTS in E[stress next]; for either, the day's own P and S queries are
    reused and only the DP is run again (stress never changes P(grade), invariant 5e).
    """
    busy = persona_busy(persona, DEFAULT_DATE) or None
    H, _, source = budget(DEFAULT_DATE, busy, persona.hours, stored_records(persona, DEFAULT_DATE), cap=cap)
    day = decide(persona, cpts, DEFAULT_DATE, H, persona.lam, source)
    load = f"{day.stress_evidence['load_now']} / {day.stress_evidence['base_load_tomorrow']}"
    s = day.s if weights is None else _weighted_curve(cpts, day.stress_evidence, len(day.s) - 1, weights)
    if lam is None and weights is None:
        return Cell(day.plan, H, load, s[0], s[5])
    fixed = [b is not None for b in day.bounds]
    plan = compare(day.p, s, day.lam if lam is None else lam, H, fixed=fixed).dp.hours
    return Cell(dict(zip(day.codes, plan, strict=True)), H, load, s[0], s[5])


def _run(cpts: dict, *, persona_fn: Callable[[Persona], Persona] | None = None, **kw) -> Variant:
    """A variant: plan every student on `cpts`, after `persona_fn` has changed the student, with `plan_cell` options."""
    return lambda p: plan_cell(persona_fn(p) if persona_fn else p, cpts, **kw)


def _rows(variants: Sequence[tuple[str, Variant]]) -> list[tuple[str, dict[str, Cell]]]:
    return [(label, {n: fn(p) for n, p in STUDENTS.items()}) for label, fn in variants]


# ------------------------------------------------------------------ copies of the committed tables


def _copy(cpts: dict, tables: dict | None = None, constants_: dict | None = None, cut_points: dict | None = None) -> dict:
    """A copy of `cpts` with some tables' `values`, constants and cut points replaced. Nothing is mutated."""
    tbl = {**cpts["tables"]}
    for name, values in (tables or {}).items():
        tbl[name] = {**tbl[name], "values": values.tolist()}
    return {**cpts, "tables": tbl, "constants": {**cpts["constants"], **(constants_ or {})},
            "cut_points": {**cpts["cut_points"], **(cut_points or {})}}


def with_load_tomorrow(cpts: dict, *, theta: float = THETA, cram: dict[str, float] = CRAM) -> dict:
    """#17 regenerated with `theta` and `cram`."""
    return _copy(cpts, {"load_tomorrow": load_tomorrow_table(theta=theta, cram=cram)}, {"THETA": theta, "CRAM": cram})


def with_preparation(cpts: dict, **overrides) -> dict:
    """#7 regenerated with `base`, `gain`, `diminish` or `spacing` overrides (the keywords of `preparation_table`)."""
    names = {"base": "PREP_BASE", "gain": "PREP_GAIN", "diminish": "PREP_DIMINISH", "spacing": "PREP_SPACING"}
    return _copy(cpts, {"preparation": preparation_table(**overrides)},
                 {names[k]: v for k, v in overrides.items()})


def with_window(cpts: dict, W: int) -> dict:
    """The same tables with the persona-side load windows W days long. The StudentLife tables stay as learned at W = 3."""
    return _copy(cpts, constants_={"LOAD_WINDOW_DAYS": W}, cut_points={"load_deadlines_window_days": W})


def with_linking_min(min_students: int) -> dict:
    """Rebuild the cpts in memory with LINKING_MIN_STUDENTS = min_students, from a scratch copy of the committed CSVs."""
    with tempfile.TemporaryDirectory() as tmp:
        scratch = Path(tmp) / "v3"
        shutil.copytree(V3, scratch)
        with contextlib.redirect_stdout(io.StringIO()):  # build_linking_counts prints how many courses qualify
            counts = build_linking_counts(BINS_CSV, LINKING_YEARS, min_students)
        counts.to_csv(scratch / "ubc_linking_counts.csv", index=False, float_format="%.10g", lineterminator="\n")
        cpts = build_cpts(scratch, BINS_CSV, built_at="in memory")
    cpts["constants"]["LINKING_MIN_STUDENTS"] = min_students
    return cpts


# ------------------------------------------------------------------ persona-side changes


def study_shifted(persona: Persona, step: int) -> Persona:
    """Every observed Study so far moved `step` levels (clamped to low..high); an unobserved one stays unobserved."""
    def one(level: str | None) -> str | None:
        return None if level is None else LEVELS3[min(max(LEVELS3.index(level) + step, 0), len(LEVELS3) - 1)]
    return replace(persona, courses=tuple(replace(c, study_so_far=one(c.study_so_far)) for c in persona.courses))


def exams_counted_twice(persona: Persona) -> Persona:
    """Each exam is one more entry in the persona's dated items, so the pipeline's load count sees it twice."""
    return replace(persona, deadlines=(*persona.deadlines, *(c.exam_in_days for c in persona.courses)))


def exams_by_grade_weight(persona: Persona, reference: float) -> Persona:
    """Each exam counts round(w / reference) deadlines (at least 1); other dated items still count 1 each."""
    extra = [c.exam_in_days for c in persona.courses for _ in range(max(1, int(c.w / reference + 0.5 + 1e-9)) - 1)]
    return replace(persona, deadlines=(*persona.deadlines, *extra))


# ------------------------------------------------------------------ the sweeps


def _label(value: float, committed: float) -> str:
    return f"{value:g} (committed)" if value == committed else f"{value:g}"


def _sweep(constant: str, title: str, range_text: str, varied: str, variants: Sequence[tuple[str, Variant]],
           base: Variant, **kw) -> Sweep:
    return Sweep(constant, title, range_text, varied, _rows(variants), {n: base(p) for n, p in STUDENTS.items()}, **kw)


def _scalar(cpts: dict, constant: str, values: Sequence[float], committed: float, make: Callable[[dict, float], dict],
            varied: str) -> Sweep:
    """One scalar constant over `values` plus its committed value, regenerated by `make(cpts, value)`."""
    tried = sorted({*values, committed})
    return _sweep(constant, constant, ", ".join(f"{v:g}" for v in values), varied,
                  [(_label(v, committed), _run(make(cpts, v))) for v in tried], _run(cpts))


def cram_variants() -> list[tuple[str, dict[str, float]]]:
    """The committed factors, all 1.0, and each factor +/- 0.5 with the others committed."""
    out = [("committed", dict(CRAM)), ("all 1.0", dict.fromkeys(CRAM, 1.0))]
    out += [(f"{k} {'+' if sign > 0 else '-'}{CRAM_STEP:g}", {**CRAM, k: CRAM[k] + sign * CRAM_STEP})
            for k in CRAM for sign in (-1, 1)]
    return out


def not_swept(constant: str, range_text: str, why: str, command: str) -> Sweep:
    return Sweep(constant, constant, range_text, "", not_swept=f"{RAW_OULAD}. {why} To run it: {command}")


def _oulad_command(constant: str, values: str) -> str:
    return (f"in a scratch checkout set `{constant}` in `priors/bsp_priors/constants_v3.py` to each of {values}; run "
            "`python -m bsp_priors.oulad_v3 --raw <OULAD csv dir> --out <scratch dir>`, then "
            "`python -m bsp_priors.publish_v3 --tables <scratch dir> --out <scratch dir>/cpts-v3.json`, then plan "
            "each student with `bsp_eval.scenarios.plan_day(persona, load_cpts(<scratch dir>/cpts-v3.json))`. "
            "The raw OULAD files are not in the repository, so CI cannot run it")


def build_sweeps(base: dict) -> list[Sweep]:
    """Every sweep, on the committed tables `base`, in the order of design-v3's assumed-numbers table."""
    run = _run(base)
    sweeps = [
        _scalar(base, "THETA", THETAS, THETA, lambda c, v: with_load_tomorrow(c, theta=v),
                "#17 regenerated with `load_tomorrow_table(theta=...)`; CRAM and everything else committed."),
        _sweep("CRAM", "CRAM", "all 1.0; each of le2 / d3_7 / gt7 +/- 0.5",
               "#17 regenerated with `load_tomorrow_table(cram=...)`; THETA committed. The value is the cram factor "
               "for le2 / d3_7 / gt7.",
               [(f"{v['le2']:g} / {v['d3_7']:g} / {v['gt7']:g} ({name})", _run(with_load_tomorrow(base, cram=v)))
                for name, v in cram_variants()], run),
    ]
    for const, kw in (("PREP_BASE", "base"), ("PREP_GAIN", "gain"), ("PREP_DIMINISH", "diminish")):
        committed = getattr(constants, const)
        sweeps.append(_scalar(base, const, PREP_RANGES[const], committed,
                              lambda c, v, kw=kw: with_preparation(c, **{kw: v}),
                              f"#7 regenerated with `preparation_table({kw}=...)`; the other three preparation "
                              "constants committed."))
    sweeps.append(_sweep("PREP_SPACING", "PREP_SPACING", "all 1.0 (no spacing effect)",
                         "#7 regenerated with `preparation_table(spacing=...)`; value is m for le2 / d3_7 / gt7.",
                         [(" / ".join(f"{PREP_SPACING[k]:g}" for k in PREP_SPACING) + " (committed)", run),
                          ("1 / 1 / 1 (all 1.0)", _run(with_preparation(base, spacing=dict.fromkeys(PREP_SPACING, 1.0))))],
                         run))
    sweeps.append(not_swept("PREP_WINDOW_DAYS", "7 and 28 days",
                            "It sets the days of VLE activity that stand in for Preparation in the counted OULAD table "
                            "#10, so a different window needs the raw OULAD files, which are not available here.",
                            _oulad_command("PREP_WINDOW_DAYS", "7 and 28")))
    sweeps.append(_lambda_presets(base))
    sweeps.append(_lambda_wide(base))
    sweeps.append(_sweep("DAILY_CAP_HOURS", "DAILY_CAP_HOURS", "4, 6, 8 hours",
                         "The cap in H = min(free time, cap); the persona's free or manual hours are unchanged, so a "
                         "cap above a student's own hours changes nothing by construction (H is shown).",
                         [(_label(c, DAILY_CAP_HOURS), _run(base, cap=c)) for c in CAPS], run, show_h=True))
    sweeps.append(_load_window(base))
    sweeps.append(_load_cuts(base))
    sweeps.append(_sweep("STRESS_WEIGHTS", "STRESS_WEIGHTS", "0 / 0.25 / 1 and 0 / 0.75 / 1",
                         "The weights on Stress next = low / med / high in E[stress next]; the stress network and "
                         "every probability are the committed ones, and the DP is run again. Each cell also gives the "
                         "change in E[stress next] from 0 h to 5 h with its sign: a plus sign means more study raises "
                         "E[stress next], a minus sign means it lowers it.",
                         [("0 / 0.5 / 1 (committed)", run)]
                         + [(" / ".join(f"{w:g}" for w in ws), _run(base, weights=ws)) for ws in WEIGHT_SETS], run,
                         show_stress=True, extra=why_table(base)))
    sweeps.append(not_swept("MODULE_DIFFICULTY_POINTS", "3 and 8 points",
                            "It cuts class means into easy / med / hard when the OULAD module-difficulty table #5 is "
                            "counted and for the extension's evidence; the personas carry difficulty levels directly.",
                            _oulad_command("MODULE_DIFFICULTY_POINTS", "3 and 8")))
    sweeps.append(_study_cuts(base))
    sweeps.append(_linking(base))
    sweeps.append(_sweep("MASTERY_RANK_SCOPE", "MASTERY_RANK_SCOPE", '"course_relative" and "within_assessment"',
                         "`publish_v3.build(variant=\"within_assessment\")` in memory, the default before issue #270: "
                         "Mastery ranked within each assessment, and Exam standing counted from the six real exams, "
                         "tied across Exam difficulty (the variant changes both, as in `eval/results/personas_v3.md`).",
                         [('"course_relative" (committed)', run),
                          ('"within_assessment"', _run(build_cpts(variant="within_assessment")))], run,
                         caveat="the variant also swaps the exam-standing table to the real exams, so this is not Mastery "
                                "ranking alone"))
    return sweeps


def _lambda_presets(base: dict) -> Sweep:
    run = _run(base)
    sw = _sweep("LAMBDA_PRESETS", "LAMBDA_PRESETS", ", ".join(f"{PRESET_NAMES[k]} {v:g}" for k, v in LAMBDA_PRESETS.items()),
                "Each student's `lam` set to each preset and planned through the full pipeline. Each student's "
                "committed plan is the one under the preset written in `personas.py` and `scenarios.py`: Balanced "
                "for every student except far-below, which is Well-being first.",
                [(f"{PRESET_NAMES[name]} ({lam:g})", _run(base, persona_fn=lambda p, name=name: replace(p, lam=name)))
                 for name, lam in LAMBDA_PRESETS.items()], run)
    sw.notes.append("Committed: " + "; ".join(f"{n} {PRESET_NAMES[p.lam]}" for n, p in STUDENTS.items()) + ".")
    return sw


def _lambda_wide(base: dict) -> Sweep:
    inside = ", ".join(f"{x:g}" for x in SWEEP_LAMBDAS if x in LAMBDA_PRESETS.values())
    beyond = ", ".join(f"{x:g}" for x in SWEEP_LAMBDAS if x not in LAMBDA_PRESETS.values())
    sw = _sweep("LAMBDA_PRESETS", "LAMBDA_PRESETS, wider sweep",
                f"lambda {inside} (the three presets) and {beyond} ({OUT_OF_RANGE})",
                "lambda as a number, the day's own P and S queries reused and the DP run again (the sweep of "
                "`bsp_eval.scenarios.lambda_sweep`, which `eval/results/personas_v3.md` also reports, on the five "
                f"students). Lambda {beyond} are {OUT_OF_RANGE} (the design's range is the three presets).",
                [(lambda_label(x), _run(base, lam=float(x))) for x in SWEEP_LAMBDAS], _run(base), design_range=False)
    for name in STUDENTS:
        series = [(float(x), {c: h for c, h in cell[name].plan.items()}) for x, (_, cell) in zip(SWEEP_LAMBDAS, sw.rows,
                                                                                               strict=True)]
        changes, rests = sweep_thresholds(series)
        sw.notes.append(f"{name}: plan first differs from the plan at lambda 0.1 at "
                        f"{'never in this range' if changes is None else f'lambda {lambda_label(changes)}'}; every course "
                        f"at 0 h from {'never in this range' if rests is None else f'lambda {lambda_label(rests)}'}.")
    return sw


def _load_window(base: dict) -> Sweep:
    sw = _sweep("LOAD_WINDOW_DAYS", "LOAD_WINDOW_DAYS (W)", "W in 1, 2, 3, 5, 7",
                "Only the persona-side load counting: Load now counts the student's deadlines and exams in "
                "[day, day + W - 1] and Base load tomorrow in [day + 1, day + W]. The StudentLife tables #16 and #18 "
                "stay as learned at W = 3: they cannot be rebuilt for another W without the raw StudentLife files "
                "(`validate_window` has not been run on real data), so this shows the effect of the evidence only.",
                [(_label(W, LOAD_WINDOW_DAYS), _run(with_window(base, W))) for W in WINDOWS], _run(base), show_load=True,
                caveat="persona-side load counting only: the StudentLife tables #16 and #18 stay as learned at W = 3, and "
                       "there is no command to rebuild them for another W yet, because issue #185 needs the raw "
                       "StudentLife download")
    return sw


def _load_cuts(base: dict) -> Sweep:
    run = _run(base)
    sw = _sweep("LOAD_CUTS", "LOAD_CUTS (how deadlines are counted)",
                  "exams counted as 2 deadlines; deadlines counted by grade weight",
                  "The cut points (0 / 1 / 2+) and W = 3 stay committed; the persona's deadline counts change, through "
                  "the pipeline's own `load_level`. Exams as 2: every exam is counted twice. By grade weight: an exam "
                  "worth w of the final grade counts round(w / reference) deadlines (at least 1), with a reference of "
                  "10% or 25% of the final grade; every other dated item counts 1, because the personas give no weight "
                  "for them. The reference is this sweep's own assumption, not a design number.",
                  [("unweighted count (committed)", run), ("exams counted as 2 deadlines", _run(base, persona_fn=exams_counted_twice))]
                  + [(f"by grade weight, reference {r:.0%}", _run(base, persona_fn=lambda p, r=r: exams_by_grade_weight(p, r)))
                     for r in WEIGHT_REFERENCES], run, show_load=True)
    moved = evidence_moved(sw)
    stuck = [n for n in STUDENTS if n not in moved]
    sw.notes.append(f"The load evidence itself changed for {len(moved)} of {len(STUDENTS)} students ({', '.join(moved) or 'none'}); "
                    f"for {', '.join(stuck) or 'none'} the load levels are identical in every row, so this sweep could not "
                    "change their plan.")
    if stuck:
        sw.vacuous = (f"sweep could not move the evidence for {len(stuck)} of {len(STUDENTS)} students; the load evidence "
                      f"changed only for {', '.join(moved) or 'no student'}" + (", and that plan did not change" if moved else ""))
    return sw


def evidence_moved(sw: Sweep) -> list[str]:
    """The students whose load levels differ from their committed ones in at least one row of the sweep."""
    return [n for n in STUDENTS if any(cells[n].load != sw.baseline[n].load for _, cells in sw.rows)]


def _study_cuts(base: dict) -> Sweep:
    run = _run(base)
    sw = _sweep("STUDY_SPACING_CUTS", "STUDY_SPACING_CUTS", "each cut +/- 1",
                "The personas carry Study so far as a level, not as a spacing count, so a cut cannot be moved here. "
                "What moving a cut does is put a student who sits next to it in the neighbouring level, so every "
                "observed Study so far is moved one level (low stays low, high stays high). That is the largest effect "
                "a +/- 1 shift can have on a persona, not the effect for one particular count.",
                [("one level lower", _run(base, persona_fn=lambda p: study_shifted(p, -1))),
                 ("committed levels", run),
                 ("one level higher", _run(base, persona_fn=lambda p: study_shifted(p, 1)))], run,
                caveat="a whole level for every observed course at once, an upper bound for a +/- 1 shift of a cut")
    return sw


def _linking(base: dict) -> Sweep:
    run = _run(base)
    tried = sorted({*LINKING_MINS, constants.LINKING_MIN_STUDENTS})
    cpts = {m: base if m == constants.LINKING_MIN_STUDENTS else with_linking_min(m) for m in tried}
    sw = _sweep("LINKING_MIN_STUDENTS", "LINKING_MIN_STUDENTS", "100 and 1,000 students",
                "Table #11 rebuilt in memory by `linking_v3.build_linking_counts` and `publish_v3.build` from the "
                "committed UBC bins in a scratch copy of the CSVs; everything else committed.",
                [(_label(m, constants.LINKING_MIN_STUDENTS), _run(cpts[m])) for m in tried], run)
    own = {m: {c.code for p in STUDENTS.values() for c in p.courses if c.code in cpts[m]["tables"]["exam_pct"]["by_course"]}
           for m in tried}
    used = {c.code for p in STUDENTS.values() for c in p.courses}
    kept = {m: {c for c in used if (c in own[m]) == (c in own[constants.LINKING_MIN_STUDENTS])} for m in tried}
    moved_courses = sorted(used - set.intersection(*kept.values()))
    if not moved_courses:
        sw.vacuous = (f"sweep could not move the evidence: all {len(used)} persona courses keep their own table at "
                      f"{', '.join(f'{m:,}' for m in tried[:-1])} and {tried[-1]:,}, so no table a persona uses changed; not "
                      "informative for these students")
    sw.notes.append("Courses of the five students with their own table: " + "; ".join(
        f"min {m:,}: {len(own[m])} of {len(used)}" + ("" if own[m] == used else f" (pooled: {', '.join(sorted(used - own[m]))})")
        for m in tried) + ". " + "Courses in the whole file with their own table: "
        + "; ".join(f"min {m:,}: {len(cpts[m]['tables']['exam_pct']['by_course'])}" for m in tried) + ".")
    return sw


def stress_direction(d: float) -> str:
    """The sign of a change in E[stress next], at the four decimals the file prints."""
    return "rises" if d >= 5e-5 else "falls" if d <= -5e-5 else "is flat"


def why_table(base: dict, stress_now: str = "high") -> list[str]:
    """Why the sign of the hours effect depends on the weights: the learned P(Stress next | Stress now, Load tomorrow).

    One row per Load tomorrow level for one Stress now level, with E[stress next] under each weights setting.
    More study moves Load tomorrow up (#17), so reading down the rows is what more study does to E[stress next].
    """
    t = base["tables"]["stress_next"]
    assert t["parents"] == ["stress_now", "load_tomorrow"]
    i = t["parent_states"]["stress_now"].index(stress_now)
    sets = [tuple(STRESS_WEIGHTS), *WEIGHT_SETS]
    names = [" / ".join(f"{w:g}" for w in ws) for ws in sets]
    intro = (
        f"Why the sign depends on the weights: the learned table #18, P(Stress next | Stress now = {stress_now}, Load "
        "tomorrow), as Load tomorrow goes low, med, high (more study moves load tomorrow up, #17), and E[stress next] "
        f"under each weights setting ({stress_now} is the tap of the far-below and struggling students)."
    )
    out = [intro, "",
           "| Load tomorrow | " + " | ".join(f"P({x})" for x in t["states"]) + " | "
           + " | ".join(f"E at {n}" for n in names) + " |",
           "| --- | " + " | ".join("---" for _ in [*t["states"], *names]) + " |"]
    es = []
    for j, load in enumerate(t["parent_states"]["load_tomorrow"]):
        probs = t["values"][i][j]
        es.append([sum(w * p for w, p in zip(ws, probs, strict=True)) for ws in sets])
        out.append(f"| {load} | " + " | ".join(f"{p:.4f}" for p in probs) + " | " + " | ".join(f"{e:.4f}" for e in es[-1])
                   + " |")
    mono = ["non-decreasing" if all(es[k + 1][c] >= es[k][c] - 1e-12 for k in range(len(es) - 1)) else "not monotone"
            for c in range(len(sets))]
    out += ["", "E[stress next] as Load tomorrow goes low to med to high is "
            + "; ".join(f"{m} at {n}" for m, n in zip(mono, names, strict=True)) + ".", ""]
    return out


def build_joint(base: dict) -> tuple[dict, dict]:
    """The lambda x theta table for the three personas: plan at each pair, and the plan at Balanced (lambda 1), theta 0.2."""
    per_theta = {t: with_load_tomorrow(base, theta=t) for t in JOINT_THETAS}
    joint = {n: [(lam, [plan_cell(p, per_theta[t], lam=lam) for t in JOINT_THETAS]) for lam in JOINT_LAMBDAS]
             for n, p in PERSONAS.items()}
    return joint, {n: plan_cell(p, base) for n, p in PERSONAS.items()}


def build_context(base: dict) -> list[Ctx]:
    """P(final >= t) at 0 and 5 h per course and E[stress next] at 0 and 5 h, on the committed tables."""
    out = []
    for name, persona in STUDENTS.items():
        busy = persona_busy(persona, DEFAULT_DATE) or None
        H, _, source = budget(DEFAULT_DATE, busy, persona.hours, stored_records(persona, DEFAULT_DATE))
        day = decide(persona, base, DEFAULT_DATE, H, persona.lam, source)
        out += [Ctx(name, c.code, day.p[i][0], day.p[i][5], day.s[0], day.s[5],
                    any(b < a - 1e-12 for a, b in zip(day.p[i], day.p[i][1:], strict=False)))
                for i, c in enumerate(day.courses)]
    return out


def stress_rise_by_base_load(base: dict) -> dict[str, list[float]]:
    """The rise in E[stress next] from 0 h to 5 h (committed weights) in every stress-evidence cell, by Base load tomorrow.

    A cell is one combination of Days left x Load now x Base load tomorrow x Stress now, with Stress now at each
    of its levels or unobserved: 3 x 3 x 3 x 4 = 108 cells, each queried by variable elimination on the stress
    network of `base` (the same queries the planner makes, `network_v3.stress_curve`). Reports only: issue #286.
    """
    t, net = base["tables"], build_stress_network(base)
    out: dict[str, list[float]] = {level: [] for level in t["base_load_tomorrow"]["states"]}
    for days, load, tomorrow, now in itertools.product(t["days_left"]["states"], t["load_now"]["states"],
                                                       t["base_load_tomorrow"]["states"], [*t["stress_now"]["states"], None]):
        ev = {"days_left": days, "load_now": load, "base_load_tomorrow": tomorrow}
        s = stress_curve(net, ev if now is None else {**ev, "stress_now": now}, 5)
        out[tomorrow].append(s[5] - s[0])
    return out


def compute(base: dict | None = None) -> Report:
    """All sweeps, the joint table and the context, on the committed tables unless `base` is given."""
    base = base or load_cpts(CPTS_PATH)
    joint, joint_base = build_joint(base)
    return Report(build_sweeps(base), joint, joint_base, build_context(base), stress_rise_by_base_load(base))


def stress_rise_rows(report: Report) -> list[tuple[str, int, float, float, float]]:
    """(Base load tomorrow, cells, min, median, max) of the rise in E[stress next] from 0 h to 5 h."""
    return [(level, len(xs), min(xs), statistics.median(xs), max(xs)) for level, xs in report.stress_rise.items()]


# ------------------------------------------------------------------ what changed


def differing(sw: Sweep) -> list[tuple[str, str]]:
    """(student, value tried) wherever the plan differs from the student's plan at the committed value."""
    return [(n, label) for label, cells in sw.rows for n, c in cells.items() if c.plan != sw.baseline[n].plan]


def covered_constants(sweeps: Sequence[Sweep]) -> set[str]:
    return {s.constant for s in sweeps}


def _who(changes: list[tuple[str, str]]) -> str:
    by: dict[str, list[str]] = {}
    for n, label in changes:
        by.setdefault(n, []).append(label.removesuffix(" (committed)"))
    return "; ".join(f"{n} at {', '.join(v)}" for n, v in by.items())


# ------------------------------------------------------------------ the results file


def _cell(c: Cell, base: Cell, sw: Sweep) -> str:
    text = "/".join(str(h) for h in c.plan.values()) + f" = {c.total} h"
    if sw.show_h:
        text += f" (H {c.H})"
    if sw.show_load:
        text += f" (load {c.load})"
    if sw.show_stress:
        text += f" (E[stress] 0 to 5 h {c.dstress:+.4f})"
    return text + (" **[differs]**" if c.plan != base.plan else "")


def _header(sw: Sweep) -> list[str]:
    heads = [f"{n} ({' / '.join(sw.baseline[n].plan)})" for n in STUDENTS]
    return ["| Value tried | " + " | ".join(heads) + " |", "| --- | " + " | ".join("---" for _ in heads) + " |"]


def _sweep_text(sw: Sweep) -> list[str]:
    out = [f"### {sw.title}", ""]
    if sw.not_swept:
        return out + [f"**{sw.not_swept}**", ""]
    out += [f"What was varied: {sw.varied}", "", *_header(sw)]
    out += [f"| {label} | " + " | ".join(_cell(cells[n], sw.baseline[n], sw) for n in STUDENTS) + " |"
            for label, cells in sw.rows]
    changes = differing(sw)
    out += ["", ("Result: " + (f"the plan differs from the committed one for {_who(changes)}." if changes else NO_CHANGE + "."))
            + ("" if sw.design_range else " (A table beyond the three presets: outside the design's range.)")]
    out += [""] + [f"- {n}" for n in sw.notes] + ([""] if sw.notes else [])
    return out + sw.extra


def _joint_text(report: Report) -> list[str]:
    intro = (
        "The single-constant sweeps cannot show how the two interact, so this varies both at once for the three "
        "personas: the plan (hours per course, in exam order) and total hours, with every other number committed. "
        f"theta 0.2 is committed and 0.3 is the top of the design's range; theta 0.5 and 1.0 are {OUTSIDE}. "
        f"Lambda {_nums(LAMBDAS_IN)} are the presets; lambda {_nums(LAMBDAS_OUT)} is {OUT_OF_RANGE} (the design's range is "
        f"the three presets). A plan that differs from the persona's committed plan (Balanced, lambda {BALANCED:g}, "
        "theta 0.2) is marked. "
        "This reports; it does not recommend a setting."
    )
    out = ["## Joint table: lambda x theta (for the lambda decision)", "", intro, ""]
    heads = [f"theta {t:g}" + (" (committed)" if t == THETA else "" if t <= 0.3 else f" ({OUTSIDE})") for t in JOINT_THETAS]
    for n in MAIN:
        courses = " / ".join(report.joint_baseline[n].plan)
        out += [f"### {n} ({courses})", "", "| lambda | " + " | ".join(heads) + " |",
                "| --- | " + " | ".join("---" for _ in heads) + " |"]
        for lam, cells in report.joint[n]:
            texts = ["/".join(str(h) for h in c.plan.values()) + f" = {c.total} h"
                     + (" **[differs]**" if c.plan != report.joint_baseline[n].plan else "") for c in cells]
            out.append(f"| {lambda_label(lam)}" + (" (committed Balanced)" if lam == LAMBDA_PRESETS["balanced"] else "")
                       + " | " + " | ".join(texts) + " |")
        out.append("")
    return out


class JointStats(NamedTuple):
    """Where theta, and where lambda, changes a plan, split by the design's ranges."""

    theta_in_range: list[tuple[str, float]]  # (persona, lambda) rows where theta 0.2 vs 0.3 changes the plan
    theta_all: list[tuple[str, float]]  # the same over all four thetas, two of them outside the design's range
    lambda_presets: list[tuple[str, float]]  # (persona, theta) cells where the lambda presets 0.5, 1 and 2 do not all give the same plan
    lambda_all: list[tuple[str, float]]  # the same over all four lambdas, two of them outside the design's range
    corner: list[tuple[str, float, float]]  # (persona, lambda, theta) differing from the committed plan, both in range
    rows: int  # (persona, lambda) rows
    cols: int  # (persona, theta) cells
    corner_total: int


def _distinct(report: Report, persona: str, lambdas: Sequence[float], thetas: Sequence[float]) -> int:
    cells = dict(report.joint[persona])
    return len({tuple(cells[lam][JOINT_THETAS.index(t)].plan.values()) for lam in lambdas for t in thetas})


def joint_stats(report: Report) -> JointStats:
    """Where theta, and where lambda, changes a plan in the joint table, within the ranges and over all values."""
    th_in, th_all, la_in, la_all, corner = [], [], [], [], []
    for n in MAIN:
        for lam in JOINT_LAMBDAS:
            if _distinct(report, n, [lam], THETAS_IN) > 1:
                th_in.append((n, lam))
            if _distinct(report, n, [lam], JOINT_THETAS) > 1:
                th_all.append((n, lam))
        for t in JOINT_THETAS:
            if _distinct(report, n, LAMBDAS_IN, [t]) > 1:
                la_in.append((n, t))
            if _distinct(report, n, JOINT_LAMBDAS, [t]) > 1:
                la_all.append((n, t))
        cells = dict(report.joint[n])
        corner += [(n, lam, t) for lam in LAMBDAS_IN for t in THETAS_IN
                   if cells[lam][JOINT_THETAS.index(t)].plan != report.joint_baseline[n].plan]
    return JointStats(th_in, th_all, la_in, la_all, corner, len(MAIN) * len(JOINT_LAMBDAS),
                      len(MAIN) * len(JOINT_THETAS), len(MAIN) * len(LAMBDAS_IN) * len(THETAS_IN))


def null_text(sw: Sweep) -> str:
    """Why a sweep with no change is a real null, or why it could not have shown one."""
    return sw.vacuous or "real null: the variants do change the table, and no plan changed"


def summary_rows(report: Report) -> list[tuple[str, str, str]]:
    out = []
    for sw in report.sweeps:
        name = sw.title
        if sw.not_swept:
            out.append((name, sw.range_text, "not swept here: needs the raw OULAD rebuild"))
            continue
        changes = differing(sw)
        verdict = f"yes: {_who(changes)}" if changes else f"no ({null_text(sw)})"
        out.append((name, sw.range_text, verdict + (f" ({sw.caveat})" if changes and sw.caveat else "")))
    return out


def _rows_text(pairs: list[tuple[str, float]]) -> str:
    return "; ".join(f"{n} at {x:g}" for n, x in pairs) or "none"


STRESS_SIDE = ("THETA", "CRAM", "STRESS_WEIGHTS", "LOAD_WINDOW_DAYS", "LOAD_CUTS")


def _stress_sign_text(sw: Sweep) -> str:
    """For each weights setting, the direction of E[stress next] from 0 h to 5 h, and whether a plan change is a flip."""
    parts = []
    for label, cells in sw.rows:
        groups = {k: [n for n, c in cells.items() if stress_direction(c.dstress) == k] for k in ("rises", "falls", "is flat")}
        parts.append(f"at {label} from 0 h to 5 h E[stress next] "
                     + ", ".join(f"{k} for {', '.join(v)}" for k, v in groups.items() if v))
    text = "STRESS_WEIGHTS, direction of the hours effect: " + "; ".join(parts) + ". "
    for label, cells in sw.rows:
        changed = [n for n, c in cells.items() if c.plan != sw.baseline[n].plan]
        if not changed:
            continue
        flipped = [n for n in changed if stress_direction(cells[n].dstress) != stress_direction(sw.baseline[n].dstress)]
        moves = "; ".join(f"{n} {sw.baseline[n].s0:.4f} to {sw.baseline[n].s5:.4f} at the committed weights, "
                          f"{cells[n].s0:.4f} to {cells[n].s5:.4f} here" for n in flipped)
        text += (f"At {label} the plan changes for {', '.join(changed)}; the direction of the hours effect differs from the "
                 f"committed weights for {', '.join(flipped) or 'none of them'}" + (f" ({moves})" if flipped else "")
                 + (". So the plan changes because the direction of the stress effect flips, not because the stress cost "
                    "is larger." if flipped == changed else
                    f". The plan changes without a flip for {', '.join(n for n in changed if n not in flipped)}."))
    return text


def findings(report: Report) -> list[str]:
    """The headline findings, computed from the tables so they cannot disagree with them."""
    swept = {s.constant: s for s in report.sweeps if not s.not_swept and s.design_range}
    moved = {c: differing(s) for c, s in swept.items()}
    who = {c: list(dict.fromkeys(n for n, _ in ch)) for c, ch in moved.items()}
    caveat = {c: f" [{s.caveat}]" if s.caveat else "" for c, s in swept.items()}
    yes = sorted((c for c in swept if moved[c]), key=lambda c: -len(moved[c]))
    none = [c for c in swept if not moved[c]]
    out = [f"Of the {len(swept)} assumed numbers swept here over the design's stated ranges, {len(yes)} change at least one "
           "student's plan. Ordered by how many (student, value) cells differ from the committed plan: "
           + "; ".join(f"{c} {len(moved[c])} ({', '.join(who[c])}){caveat[c]}" for c in yes)
           + (". No plan changes for any of the five students under: "
              + "; ".join(f"{c} ({null_text(swept[c])})" for c in none) if none else "")
           + ". PREP_WINDOW_DAYS and MODULE_DIFFICULTY_POINTS are not swept here: they need the raw OULAD rebuild."]

    wide = next(s for s in report.sweeps if not s.design_range)
    presets = next(s for s in report.sweeps if s.constant == "LAMBDA_PRESETS" and s.design_range)
    same = [n for n in MAIN if len({tuple(cells[n].plan.values()) for _, cells in presets.rows}) == 1]
    first = {n: sweep_thresholds([(float(x), cells[n].plan) for x, (_, cells) in zip(SWEEP_LAMBDAS, wide.rows, strict=True)])
             for n in MAIN}
    never = "never in 0.1 to 50"
    movers = [n for n in STUDENTS if len({tuple(cells[n].plan.values()) for _, cells in presets.rows}) > 1]
    moved_by_presets = "; ".join(
        f"{n} ({' / '.join(f'{cells[n].total} h' for _, cells in presets.rows)} at "
        f"{' / '.join(PRESET_NAMES[k] for k in LAMBDA_PRESETS)})" for n in movers) or "none"
    beyond = ", ".join(f"{x:g}" for x in SWEEP_LAMBDAS if x not in LAMBDA_PRESETS.values())
    dS = [x.s5 - x.s0 for x in report.context]
    gains = [x.p5 - x.p0 for x in report.context if x.p0 not in (0.0, 1.0) or x.p5 != x.p0]
    falls = [x for x in report.context if x.falls]
    out.append(
        f"The three lambda presets ({', '.join(f'{x:g}' for x in LAMBDA_PRESETS.values())}) give the same plan for "
        f"{len(same)} of the {len(MAIN)} main personas. "
        f"The students among the five that they do move: {moved_by_presets}. "
        "Smallest lambda in the wider sweep at which the plan differs from the plan at 0.1 / at which every course gets 0 h: "
        + "; ".join(f"{n} {never if a is None else f'{a:g}'} / {never if b is None else f'{b:g}'}" for n, (a, b) in first.items())
        + f". Lambda {beyond} are {OUT_OF_RANGE} (the design's range is the three presets "
        f"{', '.join(f'{x:g}' for x in LAMBDA_PRESETS.values())}), so a threshold at one of them is outside it too. "
        f"Why the presets are small: E[stress next] rises with study mainly when tomorrow's load is light. Over every "
        f"stress-evidence cell, the rise from 0 h to 5 h (committed weights 0 / 0.5 / 1) has median / max "
        + "; ".join(f"{lvl} {med:.4f} / {mx:.4f}" for lvl, _, _, med, mx in stress_rise_rows(report))
        + f" by Base load tomorrow (table below). For the five students here, whose Base load tomorrow is "
        f"{', '.join(sorted({c.load.split(' / ')[1] for c in presets.baseline.values()}))}, it rises by only "
        f"{min(dS):.4f} to {max(dS):.4f} (about {max(dS) / 5:.4f} per hour at most): the previous presets 1 / 5 / 20 "
        "(#269) were set on these students, where the stress curve is nearly flat. P(final >= t) changes by "
        f"{min(gains):+.4f} to {max(gains):+.4f} for the courses the bounds do not settle, and is lower at some hour than at the "
        f"hour before for {len(falls)} of the {len(report.context)} planned courses of these five students. At lambda {BALANCED:g} (Balanced) the stress cost of 5 h is at most "
        f"{BALANCED * max(dS):.4f}, and at lambda {max(LAMBDA_PRESETS.values()):g} (Well-being first) "
        f"{max(LAMBDA_PRESETS.values()) * max(dS):.4f}.")

    side = {c: who[c] for c in STRESS_SIDE if c in who}
    hit = [n for n in MAIN if any(n in w for w in side.values())]
    out.append("Stress-side assumptions, each over its own range, change the plan of: "
               + "; ".join(f"{c} ({', '.join(w) or 'no student'})" for c, w in side.items())
               + f". Main personas whose plan any of them changes: {', '.join(hit) or 'none'}. "
               + _stress_sign_text(swept["STRESS_WEIGHTS"]))

    j = joint_stats(report)
    out.append(
        f"Joint lambda x theta (three personas; lambda {', '.join(f'{x:g}' for x in JOINT_LAMBDAS)} by theta "
        f"{', '.join(f'{x:g}' for x in JOINT_THETAS)}). "
        f"Lambda within the presets ({_nums(LAMBDAS_IN)}) changes the plan in {len(j.lambda_presets)} of {j.cols} (persona, theta) "
        f"cells ({_rows_text(j.lambda_presets)}); including lambda {_nums(LAMBDAS_OUT)}, {OUT_OF_RANGE}, in {len(j.lambda_all)} of "
        f"{j.cols}. Theta within 0.2 to 0.3 changes the plan in {len(j.theta_in_range)} of {j.rows} (persona, lambda) rows "
        f"({_rows_text(j.theta_in_range)}); including theta 0.5 and 1.0, {OUT_OF_RANGE}, in {len(j.theta_all)} of {j.rows} "
        f"({_rows_text(j.theta_all)}). Within both ranges (lambda {_nums(LAMBDAS_IN)}, theta 0.2 and 0.3) {len(j.corner)} of "
        f"{j.corner_total} cells differ from the persona's committed plan.")
    return out


def render(report: Report) -> str:
    """The results file, deterministic: no time, no path, no random number."""
    L = ["# Sensitivity sweeps of the assumed numbers (v3): findings first, then the tables", ""]
    L += [f"- {f}" for f in findings(report)]
    owner = (
        "These are reports for the project owner's decisions on the lambda presets and the stress model's assumed "
        "strength. Nothing in this file was tuned: no constant, table, persona or scenario was changed, and no range "
        "was widened to make a sweep show a change. A sweep that shows none is the result."
    )
    how = (
        "Simulated students only (`eval/bsp_eval/personas.py`, `eval/bsp_eval/scenarios.py`). Regenerate with "
        "`python -m bsp_eval.sensitivity_v3 --out eval/results/sensitivity_v3.md`; `eval/tests/test_sensitivity_v3.py` "
        "regenerates it and compares. Planned day 2026-12-07, tables `priors/tables/cpts-v3.json`. One assumed number "
        "is varied at a time (ranges: docs/design-v3.md, Decision layer, Assumed numbers) and everything else stays at "
        "its committed value; each student keeps the lambda preset it is written with. A cell is the hours per course, "
        "in the order of the header, then the total hours; **[differs]** marks a plan that differs from the same "
        "student's plan at the committed value. The students are the three personas, the far-below-target student and "
        "the mixed three-course day."
    )
    L += [f"- {owner}", "", how, "", "## Summary", "",
          "| Constant | Range tried | Changes a plan? (yes/no, which student, at which value) |", "| --- | --- | --- |"]
    L += [f"| {a} | {b} | {c} |" for a, b, c in summary_rows(report)]
    j = joint_stats(report)
    joint = (f"| joint lambda x theta | lambda {_nums(LAMBDAS_IN)} (presets) and {_nums(LAMBDAS_OUT)} ({OUT_OF_RANGE}) by theta 0.2, 0.3 and "
             f"0.5, 1.0 ({OUT_OF_RANGE}) | "
             f"lambda: {len(j.lambda_presets)} of {j.cols} cells within the presets, {len(j.lambda_all)} of {j.cols} "
             f"including {_nums(LAMBDAS_OUT)}; theta: {len(j.theta_in_range)} of {j.rows} rows within 0.2 to 0.3, {len(j.theta_all)} of "
             f"{j.rows} including 0.5 and 1.0 |")
    L += [joint, ""]
    covered = sorted(covered_constants(report.sweeps))
    context = (
        "P(final >= t) at 0 h and 5 h for each planned course, and E[stress next] at 0 h and 5 h total (the student's "
        "stress curve is flat above 5 h). A course settled by bounds shows 0 or 1 at both."
    )
    L += [f"Constants covered: {len(covered)} of {len(ASSUMED_CONSTANTS)} in `ASSUMED_CONSTANTS` ({', '.join(covered)}).",
          "", "## Context: what the utility is made of (committed tables, each student at its own lambda)", "",
          context, "", "| Student | Course | P at 0 h | P at 5 h | E[stress next] at 0 h | at 5 h | P falls at some hour? |",
          "| --- | --- | --- | --- | --- | --- | --- |"]
    L += [f"| {x.student} | {x.course} | {x.p0:.4f} | {x.p5:.4f} | {x.s0:.4f} | {x.s5:.4f} | {'yes' if x.falls else 'no'} |"
          for x in report.context]
    L += ["", "## Rise in E[stress next] from 0 h to 5 h, by Base load tomorrow (every stress-evidence cell)", "",
          ("E[stress next] at 5 h minus at 0 h (committed weights 0 / 0.5 / 1), on the committed tables, in every "
           "combination of Days left x Load now x Base load tomorrow x Stress now (low, med, high or unobserved): "
           f"{sum(len(x) for x in report.stress_rise.values())} cells, grouped by Base load tomorrow. Issue #286."), "",
          "| Base load tomorrow | Cells | Min | Median | Max |", "| --- | --- | --- | --- | --- |"]
    L += [f"| {lvl} | {n} | {lo:.4f} | {med:.4f} | {hi:.4f} |" for lvl, n, lo, med, hi in stress_rise_rows(report)]
    L += ["", "## One number at a time", ""]
    for sw in report.sweeps:
        L += _sweep_text(sw)
    L += _joint_text(report)
    return "\n".join(L).rstrip("\n") + "\n"


def results_text() -> str:
    """The whole results file, from the committed tables."""
    return render(compute())


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m bsp_eval.sensitivity_v3", description=__doc__.split("\n")[0])
    ap.add_argument("--out", type=Path, default=Path("eval/results/sensitivity_v3.md"))
    a = ap.parse_args(argv)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(results_text())
    print(f"Wrote {a.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
