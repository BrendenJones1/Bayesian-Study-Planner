"""The v3 demo pipeline: persona -> bounds -> pgmpy inference -> EU table -> DP plan -> calendar requests.

Pure orchestration of code that lives elsewhere (docs/design-v3.md, "Python demo pipeline"):
`bsp_eval.network_v3` runs pgmpy's VariableElimination on the grade and stress networks,
`bsp_eval.decision` does the arithmetic (maximum expected utility, Russell & Norvig, "Making Simple
Decisions"; exact DP over courses and hours, Bellman 1957; greedy for comparison, Fox 1966), and
`bsp_eval.demo.calendar` turns the plan into Google Calendar requests. Nothing here sends anything.

Invariants: bounds first (5g), so a course whose target is locked in or out of reach is never
queried and gets 0 hours; stress never changes P(grade) (5e), it only enters the EU; every course
has all six actions (5i).
"""

from __future__ import annotations

import datetime as dt
import json
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

from bsp_priors.constants_v3 import DAILY_CAP_HOURS, LAMBDA_PRESETS, PCT_BINS, PCT_EDGES

from bsp_eval.decision import (
    ACTIONS,
    Bound,
    Comparison,
    apply_bounds,
    compare,
    format_eu_table,
    snap,
)
from bsp_eval.demo.calendar import (
    DEFAULT_TZ,
    WINDOW_START,
    budget_hours,
    free_blocks,
    study_window,
)
from bsp_eval.network_v3 import (
    build_grade_network,
    build_stress_network,
    p_final_at_least,
    stress_curve,
)
from bsp_eval.personas import Course, Persona

CPTS_PATH = Path(__file__).parents[3] / "priors" / "tables" / "cpts-v3.json"
DEFAULT_DATE = dt.date(2026, 12, 7)  # the fixed planned day, so the demo's output is reproducible
HORIZON_DAYS = 14  # a course is planned when its exam is 1 to 14 days after the planned day (design-v3)


def days_left_state(days: int) -> str:
    """Days left: 1-2 is le2, 3-7 is d3_7, 8 or more is gt7 (design-v3, Inputs and evidence)."""
    if days < 1:
        raise ValueError(f"an exam {days} days away is not planned")
    return "le2" if days <= 2 else "d3_7" if days <= 7 else "gt7"


def pct_bin(score: float) -> str:
    """The UBC percent bin holding a score given as a fraction (0.62 -> '60-63').

    Bins are half-open, [lo, hi), the last closed at 100. The percent is snapped (``decision.snap``, 9
    decimals) before it meets an edge, so a grade on an edge lands in the bin above it whatever the
    float sum: 71.99999999999999 is 72. ``pctBin`` in extension/src/model/v3/evidence.ts does the same.
    """
    pct = snap(min(score, 1.0) * 100)
    return next(b for b, hi in zip(PCT_BINS, PCT_EDGES[1:]) if pct < hi or hi == PCT_EDGES[-1])


def load_level(count: int, cuts: dict) -> str:
    """Load from a deadline count: at most low_max is low, at most med_max is med, more is high."""
    return "low" if count <= cuts["low_max"] else "med" if count <= cuts["med_max"] else "high"


def planned_courses(persona: Persona) -> list[Course]:
    """Courses with an exam 1 to 14 days after the planned day, in exam date, then course code, order."""
    return sorted((c for c in persona.courses if 1 <= c.exam_in_days <= HORIZON_DAYS),
                  key=lambda c: (c.exam_in_days, c.code))


def grade_evidence(course: Course, cpts: dict) -> dict[str, str]:
    """Evidence for one course's grade network (design-v3, Inference: evidence sets)."""
    ev = {"days_left": days_left_state(course.exam_in_days), "coursework_pct": pct_bin(course.coursework_score)}
    if course.code in cpts["courses"]:
        ev["course_difficulty"] = cpts["courses"][course.code]["course_difficulty"]
    if course.study_so_far is not None:
        ev["study_so_far"] = course.study_so_far
    ev |= {f"mastery_{i}": m for i, m in enumerate(course.mastery, 1) if m is not None}
    ev |= {f"module_difficulty_{i}": d for i, d in enumerate(course.difficulty, 1) if d is not None}
    return ev


def stress_evidence(persona: Persona, courses: Sequence[Course], cpts: dict) -> dict[str, str]:
    """Evidence for the stress network: the nearest exam, the two load windows and today's tap.

    Days left is the nearest exam among all of the persona's courses that are still ahead, planned or not
    (issue #272, Q34), as the extension does; `courses`, the planned ones, is not what it is taken from.

    Load now counts deadlines (exams included) in [day, day + W - 1], Base load tomorrow in
    [day + 1, day + W] (design-v3, Inputs and evidence: load windows).
    """
    W, cuts = cpts["cut_points"]["load_deadlines_window_days"], cpts["cut_points"]["load"]
    due = [*persona.deadlines, *(c.exam_in_days for c in persona.courses)]
    ev = {
        "days_left": days_left_state(min(c.exam_in_days for c in persona.courses if c.exam_in_days >= 1)),
        "load_now": load_level(sum(0 <= d <= W - 1 for d in due), cuts),
        "base_load_tomorrow": load_level(sum(1 <= d <= W for d in due), cuts),
    }
    if persona.stress_tap is not None:
        ev["stress_now"] = persona.stress_tap
    return ev


@dataclass(frozen=True)
class Day:
    """Everything the decision stage produced for one planned day."""

    persona: str
    date: dt.date
    lam_name: str
    lam: float
    H: int
    budget_source: str
    courses: tuple[Course, ...]  # planned courses, in course order
    bounds: tuple[Bound | None, ...]
    p: tuple[tuple[float, ...], ...]  # P(final >= t) for the six actions, per course
    s: tuple[float, ...]  # E[stress next] for total hours 0..len(s) - 1
    result: Comparison
    evidence: tuple[dict[str, str], ...]  # grade evidence per course; empty for a course settled by bounds
    stress_evidence: dict[str, str]

    @property
    def codes(self) -> tuple[str, ...]:
        return tuple(c.code for c in self.courses)

    @property
    def plan(self) -> dict[str, int]:
        return dict(zip(self.codes, self.result.dp.hours))


def decide(persona: Persona, cpts: dict, date: dt.date, H: int, lam_name: str, budget_source: str) -> Day:
    """Bounds, then inference for all six actions per course and the stress curve, then the DP plan."""
    courses = planned_courses(persona)
    if not courses:
        raise ValueError(f"{persona.name}: no exam 1 to {HORIZON_DAYS} days after {date}")
    bounds = apply_bounds([{"score": min(c.coursework_score, 1.0), "graded_weight": c.graded_weight,
                            "target": c.target} for c in courses])
    p, evidence = [], []
    for c, b in zip(courses, bounds):
        if b is not None:  # bounds first (5g): no network query for a settled course
            p.append(b.p)
            evidence.append({})
            continue
        model = build_grade_network(cpts, c.K, c.w, list(c.coverage) if c.coverage else None, c.code)
        evidence.append(grade_evidence(c, cpts))
        p.append(tuple(p_final_at_least(model, evidence[-1], a, round(c.target * 100, 9)) for a in ACTIONS))
    lam = LAMBDA_PRESETS[lam_name]
    fixed = [b is not None for b in bounds]
    top = max(ACTIONS[-1], min(H, ACTIONS[-1] * sum(not f for f in fixed)))
    sev = stress_evidence(persona, courses, cpts)
    s = stress_curve(build_stress_network(cpts), sev, top)
    return Day(persona.name, date, lam_name, lam, H, budget_source, tuple(courses),
               tuple(bounds), tuple(p), tuple(s), compare(p, s, lam, H, fixed=fixed), tuple(evidence), sev)


def at(date: dt.date, hour: float, tz: str = DEFAULT_TZ) -> dt.datetime:
    """A local time on `date` from fractional hours (9.5 = 09:30)."""
    midnight = dt.datetime.combine(date, dt.time(0), ZoneInfo(tz))
    return midnight + dt.timedelta(hours=hour)


def stored_records(persona: Persona, date: dt.date, tz: str = DEFAULT_TZ) -> list[dict[str, Any]]:
    """The persona's simulated planner state for `date`, shaped like the live state file's records."""
    return [{"event_id": f"demo-event-{i}", "course": course, "date": date.isoformat(),
             "start": at(date, a, tz).isoformat(), "end": at(date, b, tz).isoformat(), "hours_action": h}
            for i, (course, a, b, h) in enumerate(persona.stored, 1)]


def persona_busy(persona: Persona, date: dt.date, tz: str = DEFAULT_TZ) -> list[dict[str, str]]:
    """The persona's busy intervals on `date`, shaped like freeBusy busy entries."""
    return [{"start": at(date, a, tz).isoformat(), "end": at(date, b, tz).isoformat()} for a, b in persona.busy]


def parse_busy(text: str) -> list[dict[str, str]]:
    """Busy intervals from --busy: inline JSON or a path to a JSON file.

    Either a list of {"start", "end"} ISO 8601 datetimes with a timezone, or a freeBusy response
    ({"calendars": {id: {"busy": [...]}}}), whose busy lists are merged.
    """
    path = Path(text)
    data = json.loads(path.read_text() if path.is_file() else text)
    if isinstance(data, dict):
        return [b for cal in data["calendars"].values() for b in cal.get("busy", [])]
    return list(data)


def budget(date: dt.date, busy: Sequence[Any] | None, hours: int, stored: Sequence[dict],
           cap: int = DAILY_CAP_HOURS, tz: str = DEFAULT_TZ, start: dt.time = WINDOW_START) -> tuple[int, list, str]:
    """H, the free blocks to place the plan in, and where H came from.

    With busy intervals, H = min(whole free hours in the study window after removing the planner's
    own stored blocks, cap). Without them, H = min(manual hours, cap) and the blocks are placed
    from the start of the study window (design-v3, Calendar). `start` moves the window start (for
    today, to the next whole hour).
    """
    window = study_window(date, tz, start)
    if busy is None:
        if hours < 0:
            raise ValueError(f"manual hours must be >= 0, got {hours}")
        return min(hours, cap), [window], f"manual hours ({hours} h, cap {cap} h)"
    free = free_blocks(busy, *window, own_blocks=stored)
    return budget_hours(free, cap), free, f"free/busy ({len(free)} free blocks, cap {cap} h)"


def _ev_text(ev: dict[str, str]) -> str:
    return ", ".join(f"{k}={v}" for k, v in ev.items())


def _plan_text(codes: Sequence[str], hours: Sequence[int]) -> str:
    return ", ".join(f"{c} = {h} h" for c, h in zip(codes, hours))


def rest_reason(day: Day) -> str:
    """One line saying what produced an all-zero plan: bounds, expected utility, or a budget of 0 h.

    A course settled by bounds was never queried (5g); any other course went through the network and
    the EU table, so a 0 for it is the EU's choice, unless H = 0 left no hours to give.
    """
    settled = [f"{c.code} ({b.reason})" for c, b in zip(day.courses, day.bounds) if b is not None]
    asked = [c.code for c, b in zip(day.courses, day.bounds) if b is None]
    if not asked:
        return "Rest day produced by bounds: every course was settled before any inference: " + "; ".join(settled) + "."
    if day.H == 0:
        return "Rest day produced by the hours budget: H = 0 h, so no hours could be given."
    line = ("Rest day produced by expected utility: the network was asked about " + ", ".join(asked)
            + " and the EU table chose 0 h for each")
    return line + ("; bounds settled " + "; ".join(settled) if settled else "") + "."


def report(day: Day) -> str:
    """The EU table for every course and action, the DP plan, the greedy plan and the EU difference."""
    lines = [f"Persona: {day.persona} (simulated data)   planned day: {day.date}   lambda: {day.lam_name} ({day.lam})",
             f"Hours budget H = {day.H} h, from {day.budget_source}",
             f"Stress evidence: {_ev_text(day.stress_evidence)}", ""]
    for c, b, ev in zip(day.courses, day.bounds, day.evidence):
        lines.append(f"{c.code}: exam in {c.exam_in_days} days, K = {c.K}, w = {c.w:.0%}, target {c.target:.0%}, "
                     f"coursework {c.coursework_score:.0%} on {c.graded_weight:.0%} graded")
        lines.append(f"  grade evidence: {_ev_text(ev)}" if b is None else
                     f"  bounds first, P = {b.p[0]:.0f} for every action, no network query: {b.reason}")
    lines += ["", format_eu_table(day.p, day.s, day.lam, day.result.dp.hours, day.codes), "",
              f"DP plan:     {_plan_text(day.codes, day.result.dp.hours)}  (EU {day.result.dp.eu:.4f})",
              f"Greedy plan: {_plan_text(day.codes, day.result.greedy.hours)}  (EU {day.result.greedy.eu:.4f})",
              f"EU difference (DP - greedy): {day.result.greedy_loss:.4f}"]
    if not any(day.result.dp.hours):
        lines += ["Rest day: no study blocks.", rest_reason(day)]
    return "\n".join(lines)


def format_request(req: dict[str, Any]) -> str:
    """Method, URL and JSON body of one Google Calendar API request."""
    head = f"{req['method']} {req['url']}"
    return head if req["body"] is None else f"{head}\n{json.dumps(req['body'], indent=2)}"
