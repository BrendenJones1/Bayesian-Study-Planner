"""Seven-day simulation per persona: nightly re-planning on the evidence revealed so far (issue #208).

SIMULATED DATA ONLY, seeded. docs/design-v3.md, "Evaluation and demonstration" (multi-day simulation),
"Inputs and evidence" (what counts as evidence and when) and "Calendar" (re-plan). This module calls
the demo pipeline (`bsp_eval.demo.pipeline.decide`, `budget`) and the calendar layer
(`sync_requests`, `plan_to_events`, `to_ics`); it re-implements none of them.

The week. Planned day k = 1..days is `start + k - 1`. Persona exam dates are shifted so that the
first exam is `days` days after planned day 1 (so its Days left runs d3_7 -> le2, and a later exam
starts at gt7 and walks down), then every exam is one day closer each day.

Two plans per day, both from the same pure function `plan_day`:
- the NIGHT plan, made the evening before planned day k, sees only events dated before day k;
- the ON-DEMAND plan, made at 08:00 on day k (so "today's remaining free time" is the whole study
  window), sees events dated up to day k except the day's timer sessions, which happen afterwards.
  It runs only on days when something new arrived that morning (a grade, a tap, a new deadline).
The on-demand plan, when there is one, is the plan the student follows. No leakage (invariant 5b):
`snapshot` builds each plan's persona from the event list filtered by date, and the event list is a
separate value, so a test can change an event and replay.

What is revealed, as `Event`s dated by planned day (all draws come from one `random.Random(seed)`):
- Grades. Each module that is ungraded at the start is graded on one day drawn uniformly from
  1..days. Its mastery level is drawn from THE NETWORK'S OWN PREDICTIVE DISTRIBUTION for that
  student, P(Mastery_i | everything observed that morning), by pgmpy VariableElimination. The
  simulated world therefore agrees with the model by construction: this tests the plumbing
  and the adaptation, not calibration (calibration is the held-out evaluation).
- Timer sessions. After a day's plan the student studies each planned course for its planned hours
  with probability ADHERENCE (a simulation parameter, not a model number); a session is dated
  that day. Study so far for a course is then the design's spacing rule, in `study_level`: days
  with a session of at least 30 min, plus the persona's starting level read as one earlier week at
  1 / 3 / 5 study days (low / med / high), divided by the weeks elapsed (at least one), cut at the
  published `study_spacing_days_per_week` points. A course starting with no level stays unobserved
  until its first session.
- Deadlines. Each day, with probability DEADLINE_PROB, a new Canvas item is posted that is due 1 to
  3 days later. Exam dates are known from the start (they come from the Canvas calendar).
- Stress taps. The persona's own tap is dated day 1; each day, with probability TAP_PROB, another
  tap is drawn from the stress network's P(Stress now | Load now). A tap is evidence only for the
  plan of its own day, so only the on-demand plan uses it.
- Coursework marks stay fixed except in the rest-week scenario (`REST_WEEK`), where the last marks
  arrive on a fixed day.
"""

from __future__ import annotations

import argparse
import datetime as dt
import random
import sys
from collections import Counter
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any

from pgmpy.inference import VariableElimination

from bsp_eval.decision import EuRow, eu_table, format_eu_table
from bsp_eval.demo.calendar import Record, Request, plan_to_events, sync_requests
from bsp_eval.demo.ics import to_ics
from bsp_eval.demo.pipeline import (
    CPTS_PATH,
    DEFAULT_DATE,
    Day,
    budget,
    days_left_state,
    decide,
    grade_evidence,
    persona_busy,
    planned_courses,
    stress_evidence,
)
from bsp_eval.network_v3 import build_grade_network, build_stress_network, load_cpts
from bsp_eval.personas import PERSONAS, Course, Persona

ADHERENCE = 0.85  # chance the student studies a planned course for its planned hours
TAP_PROB = 0.25  # chance of an extra stress tap on a day
DEADLINE_PROB = 0.30  # chance a new deadline is posted on a day
MIN_SESSION_MINUTES = 30  # a session counts as a study day from this length (design-v3, Inputs and evidence)
PRIOR_STUDY_DAYS = {"low": 1, "med": 3, "high": 5}  # study days in the week before, for a starting level
CALENDAR_ID = "sim-calendar"
STAMP = dt.datetime(2026, 12, 1, tzinfo=dt.UTC)  # DTSTAMP of every .ics, so outputs are reproducible

# A scenario, not a persona. The last coursework marks arrive on day 4 and settle both targets by
# bounds (5g): strong marks (91% on the last 30% of the grade) lock in ECON 101's 62% (floor 62.4%),
# and a bad one (14% on the last 15%) puts MATH 101's 75% out of reach (ceiling 73.6%). Before the
# marks both targets are reachable and uncertain, so there is a plan to take apart. The inputs
# were written for that purpose, before any plan was computed; what happens on day 4 follows from
# the bounds arithmetic, not from expected utility. (A first draft with targets of 50% and 85% was
# discarded because both were already near-certain or near-impossible before the marks, so no
# blocks ever existed to delete. At lambda 5 (#269) the same happened to this one; at Balanced = 1
# (#286) it has blocks on days 1 to 3 again: see summary.md.)
REST_WEEK = Persona(
    name="rest-week",
    description="Scenario: the last coursework marks arrive on day 4 and settle both targets by bounds.",
    courses=(
        Course("ECON 101", exam_in_days=3, K=4, w=0.2, target=0.62, coursework_score=0.70, graded_weight=0.5,
               mastery=("med", "high", None, None), difficulty=(None, None, None, None), study_so_far="med"),
        Course("MATH 101", exam_in_days=5, K=5, w=0.4, target=0.75, coursework_score=0.70, graded_weight=0.45,
               mastery=("med", "med", None, None, None), difficulty=(None, None, None, None, None),
               study_so_far="med"),
    ),
    deadlines=(),
    stress_tap=None,
    lam="balanced",
    hours=6,
)
REST_WEEK_MARKS_DAY = 4
REST_WEEK_MARKS = {"ECON 101": (0.78, 0.8), "MATH 101": (0.56, 0.6)}  # (score, graded weight) after the marks


@dataclass(frozen=True)
class Event:
    """One thing that became known on planned day `day`.

    kind and value: grade (course, module 1-based, mastery level), timer (course, minutes),
    tap (stress level), deadline (the day index it is due), marks (course, (score, graded weight)).
    """

    day: int
    kind: str
    course: str | None = None
    module: int | None = None
    value: Any = None

    def text(self) -> str:
        if self.kind == "grade":
            return f"{self.course} module {self.module} graded: {self.value}"
        if self.kind == "timer":
            return f"timer: {self.course} {self.value / 60:g} h"
        if self.kind == "tap":
            return f"stress tap: {self.value}"
        if self.kind == "deadline":
            return f"new deadline due day {self.value}"
        score, graded = self.value
        return f"coursework marks: {self.course} now {score:.0%} on {graded:.0%} graded"


@dataclass(frozen=True)
class Run:
    """One planning run for a day: the decision and the calendar requests that carry it out."""

    kind: str  # "night" or "on-demand"
    day: Day
    free: tuple
    requests: tuple[Request, ...]


@dataclass(frozen=True)
class DayRecord:
    """One planned day of the week: its evidence, EU table and plan, and its calendar requests."""

    index: int
    date: dt.date
    events: tuple[Event, ...]  # everything dated this day, morning events first, then timer sessions
    night: Run
    on_demand: Run | None

    @property
    def final(self) -> Run:
        return self.on_demand or self.night

    @property
    def plan(self) -> dict[str, int]:
        return self.final.day.plan

    @property
    def eu_table(self) -> list[list[EuRow]]:
        d = self.final.day
        return eu_table(d.p, d.s, d.lam)

    @property
    def evidence(self) -> dict[str, dict[str, str]]:
        d = self.final.day
        return {**{c.code: ev for c, ev in zip(d.courses, d.evidence)}, "stress": d.stress_evidence}


def study_level(initial: str | None, session_days: int, k: int, cpts: dict) -> str | None:
    """Study so far from the timer: spacing days per week, cut at the published points (design-v3).

    `session_days` days with a session of at least 30 min before planned day k; `initial` is the
    persona's starting level, read as one earlier week at PRIOR_STUDY_DAYS study days. None stays
    None until the first session.
    """
    if initial is None and session_days == 0:
        return None
    weeks = max(1.0, (1 if initial else 0) + (k - 1) / 7)
    per_week = ((PRIOR_STUDY_DAYS[initial] if initial else 0) + session_days) / weeks
    cuts = cpts["cut_points"]["study_spacing_days_per_week"]
    return "low" if per_week <= cuts["low_max"] else "med" if per_week <= cuts["med_max"] else "high"


def visible(events: Iterable[Event], k: int, on_demand: bool) -> list[Event]:
    """The events a plan for day k may use: dated before k; for an on-demand plan also this morning's."""
    return [e for e in events if e.day < k or (on_demand and e.day == k and e.kind != "timer")]


def exam_offset(persona: Persona, days: int) -> int:
    """Days added to every exam date so the first exam is `days` days after planned day 1."""
    return days - min(c.exam_in_days for c in persona.courses)


def snapshot(persona: Persona, events: Sequence[Event], k: int, days: int, cpts: dict, on_demand: bool) -> Persona:
    """The persona as planned day k's plan sees it: only events visible to that plan are applied."""
    vis = visible(events, k, on_demand)
    offset = exam_offset(persona, days)
    courses = []
    for c in persona.courses:
        mastery, score, graded = list(c.mastery), c.coursework_score, c.graded_weight
        for e in sorted((e for e in vis if e.course == c.code), key=lambda e: e.day):
            if e.kind == "grade":
                mastery[e.module - 1] = e.value
            elif e.kind == "marks":
                score, graded = e.value
        sessions = {e.day for e in vis if e.kind == "timer" and e.course == c.code and e.value >= MIN_SESSION_MINUTES}
        courses.append(replace(c, exam_in_days=c.exam_in_days + offset - (k - 1), mastery=tuple(mastery),
                               coursework_score=score, graded_weight=graded,
                               study_so_far=study_level(c.study_so_far, len(sessions), k, cpts)))
    due = [1 + d for d in persona.deadlines] + [e.value for e in vis if e.kind == "deadline"]
    taps = [e.value for e in vis if e.kind == "tap" and e.day == k]
    return replace(persona, courses=tuple(courses), deadlines=tuple(d - k for d in due),
                   stress_tap=taps[-1] if taps else None)


def plan_day(persona: Persona, events: Sequence[Event], k: int, cpts: dict, *, days: int = 7,
             start: dt.date = DEFAULT_DATE, on_demand: bool = False,
             stored: Sequence[Record] = ()) -> tuple[Day, list]:
    """Plan day k from the visible events: (decision, free blocks). Pure: no randomness, no state."""
    date = start + dt.timedelta(days=k - 1)
    snap = snapshot(persona, events, k, days, cpts, on_demand)
    busy = persona_busy(snap, date) or None  # busy intervals when the persona has them, else manual hours
    H, free, source = budget(date, busy, snap.hours, list(stored))
    return decide(snap, cpts, date, H, snap.lam, source), free


def _draw(rng: random.Random, states: Sequence[str], probs: Sequence[float]) -> str:
    return rng.choices(list(states), weights=list(probs))[0]


def draw_mastery(rng: random.Random, cpts: dict, course: Course, module: int) -> str:
    """A mastery level for an ungraded module from P(Mastery_i | the course's evidence)."""
    model = build_grade_network(cpts, course.K, course.w, list(course.coverage) if course.coverage else None,
                                course.code)
    node = f"mastery_{module}"
    f = VariableElimination(model).query([node], grade_evidence(course, cpts), show_progress=False)
    return _draw(rng, f.state_names[node], f.values)


def draw_tap(rng: random.Random, cpts: dict, snap: Persona) -> str:
    """A stress tap from P(Stress now | Load now) of the stress network, with the day's load evidence."""
    ev = stress_evidence(snap, planned_courses(snap), cpts)
    f = VariableElimination(build_stress_network(cpts)).query(["stress_now"], {"load_now": ev["load_now"]},
                                                              show_progress=False)
    return _draw(rng, f.state_names["stress_now"], f.values)


def apply_requests(stored: Sequence[Record], requests: Sequence[Request]) -> list[Record]:
    """The planner's stored state after the requests: inserts add, patches replace, deletes drop."""
    by_id = {r["event_id"]: r for r in stored}
    for q in requests:
        if q["method"] == "DELETE":
            del by_id[q["record"]["event_id"]]
        else:
            by_id[q["record"]["event_id"]] = q["record"]
    return list(by_id.values())


def simulate(persona: Persona, days: int = 7, seed: int = 0, cpts: dict | None = None,
             start: dt.date | None = None, extra_events: Sequence[Event] = ()) -> list[DayRecord]:
    """Re-plan each night for `days` days before the first exam; return each day's record.

    Deterministic for a given seed: one random.Random(seed) makes every draw, in a fixed order.
    `extra_events` are scheduled in advance (the rest-week scenario's marks).
    """
    cpts = cpts or load_cpts(CPTS_PATH)
    start = start or DEFAULT_DATE
    rng = random.Random(seed)
    events: list[Event] = list(extra_events)
    if persona.stress_tap is not None:
        events.append(Event(1, "tap", value=persona.stress_tap))
    reveal = {(c.code, i): rng.randint(1, days) for c in persona.courses
              for i, m in enumerate(c.mastery, 1) if m is None}
    stored: list[Record] = []
    n_ids = 0
    records: list[DayRecord] = []

    def run(kind: str, k: int) -> Run:
        nonlocal stored, n_ids
        date = start + dt.timedelta(days=k - 1)
        day, free = plan_day(persona, events, k, cpts, days=days, start=start, on_demand=kind == "on-demand",
                             stored=stored)
        reqs = []
        for q in sync_requests(day.plan, free, date, [r for r in stored if r["date"] == date.isoformat()],
                               calendar_id=CALENDAR_ID):
            if q["method"] == "POST":  # the id Google would assign
                n_ids += 1
                q = {**q, "record": {**q["record"], "event_id": f"sim-{persona.name}-{n_ids:03d}"}}
            reqs.append(q)
        stored = apply_requests(stored, reqs)
        return Run(kind, day, tuple(free), tuple(reqs))

    for k in range(1, days + 1):
        night = run("night", k)
        for (code, i), when in reveal.items():  # morning: grades come back, a tap, a new posting
            if when == k:
                snap = snapshot(persona, events, k, days, cpts, on_demand=True)
                course = next(c for c in snap.courses if c.code == code)
                events.append(Event(k, "grade", code, i, draw_mastery(rng, cpts, course, i)))
        if rng.random() < TAP_PROB and not any(e.kind == "tap" and e.day == k for e in events):
            events.append(Event(k, "tap", value=draw_tap(rng, cpts, snapshot(persona, events, k, days, cpts, True))))
        if rng.random() < DEADLINE_PROB:
            events.append(Event(k, "deadline", value=k + rng.randint(1, 3)))
        morning = any(e.day == k and e.kind != "timer" for e in events)
        on_demand = run("on-demand", k) if morning else None
        final = on_demand or night
        for code, h in final.day.plan.items():  # the student follows the plan, most of the time
            if h and rng.random() < ADHERENCE:
                events.append(Event(k, "timer", code, value=60 * h))
        records.append(DayRecord(k, start + dt.timedelta(days=k - 1), tuple(e for e in events if e.day == k),
                                 night, on_demand))
    return records


def all_events(records: Sequence[DayRecord]) -> list[Event]:
    """Every event of the week, in the order it became known."""
    return [e for r in records for e in r.events]


def simulate_named(name: str, seed: int = 0, cpts: dict | None = None) -> list[DayRecord]:
    """The week of a persona by name, or of the rest-week scenario."""
    if name == REST_WEEK.name:
        marks = [Event(REST_WEEK_MARKS_DAY, "marks", c, value=v) for c, v in REST_WEEK_MARKS.items()]
        return simulate(REST_WEEK, seed=seed, cpts=cpts, extra_events=marks)
    return simulate(PERSONAS[name], seed=seed, cpts=cpts)


# ----- outputs -----

def week_events(records: Sequence[DayRecord]) -> list[dict[str, Any]]:
    """The week's final calendar: Google event resources of each day's followed plan."""
    return [e for r in records for e in plan_to_events(r.plan, r.final.free, r.date)]


def week_ics(records: Sequence[DayRecord]) -> str:
    """One .ics for the week (empty when every day is a rest day)."""
    return to_ics(week_events(records), stamp=STAMP)


def _hhmm(iso: str) -> str:
    return dt.datetime.fromisoformat(iso).strftime("%H:%M")


def describe_request(q: Request) -> str:
    """One calendar request as text: method, event id (when it has one) and the block."""
    r, body = q["record"], q["body"]
    if q["method"] == "DELETE":
        return f"DELETE {r['event_id']} ({r['course']} {_hhmm(r['start'])}-{_hhmm(r['end'])})"
    block = f"{body['summary']} {_hhmm(body['start']['dateTime'])}-{_hhmm(body['end']['dateTime'])}"
    return f"{q['method']} {r['event_id']} {block}"


def _count(requests: Iterable[Request]) -> str:
    c = Counter(q["method"] for q in requests)
    return ", ".join(f"{m} {c[m]}" for m in ("POST", "PATCH", "DELETE") if c[m]) or "no requests"


def _hours(d: Day, h: Sequence[int]) -> str:
    return ", ".join(f"{c} {x}" + (" (bounds)" if b else "") for c, x, b in zip(d.codes, h, d.bounds))


def _study_state(d: Day) -> str:
    return ", ".join(f"{c} {ev.get('study_so_far', 'unobserved')}" if b is None else f"{c} bounds"
                     for c, ev, b in zip(d.codes, d.evidence, d.bounds))


def _load_state(d: Day) -> str:
    se = d.stress_evidence
    return f"{se['load_now']} / {se['base_load_tomorrow']}" + (f", tap {se['stress_now']}" if "stress_now" in se else "")


def _why_changed(prev: Day | None, d: Day) -> str:
    """When a course's hours differ from the day before: the evidence that differs between the two days.

    Days left is left out (it changes every day and has its own column).
    """
    if prev is None or prev.plan == d.plan:
        return "-"
    moved = ", ".join(f"{c} {prev.plan[c]} to {h}" for c, h in d.plan.items() if c in prev.plan and prev.plan[c] != h)
    old = {c.code: ev for c, ev in zip(prev.courses, prev.evidence)}
    diffs = []
    for c, ev, b in zip(d.codes, d.evidence, d.bounds):
        if b is not None:
            if old.get(c):
                diffs.append(f"{c} settled by bounds")
            continue
        before = old.get(c, {})
        diffs += [f"{c} {k} {before.get(k, 'unobserved')} to {v}" for k, v in ev.items()
                  if k != "days_left" and before.get(k) != v]
    diffs += [f"{k} {prev.stress_evidence.get(k, 'none')} to {v}" for k, v in d.stress_evidence.items()
              if k not in ("days_left",) and prev.stress_evidence.get(k) != v]
    return f"{moved or 'hours rearranged'}; evidence that differs from the day before: " + (
        "; ".join(diffs) if diffs else "none besides days left")


def week_md(persona: Persona, records: Sequence[DayRecord], seed: int) -> str:
    """The day-by-day table, the calendar requests of every run, and every day's EU table."""
    first = records[0].final.day
    lines = [f"# Week simulation: {persona.name} (simulated data, seed {seed})", "", persona.description, "",
             (f"Lambda: {first.lam_name} ({first.lam}). Each night plans tomorrow from events dated before it; "
              "on a day with new morning evidence the day is re-planned on demand and that plan is followed. "
              "The `.ics` holds the week's final blocks."), "",
             ("| Day | Date | Days left | Study so far | Load now / base tomorrow | H (source) | Hours per course "
              "| Total | P(final>=t) at chosen hours | E[stress next] | Re-plan | Evidence revealed "
              "| Why the hours changed |"),
             "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    prev: Day | None = None
    for r in records:
        d = r.final.day
        h = d.result.dp.hours
        left = ", ".join(f"{c.code} {c.exam_in_days} ({days_left_state(c.exam_in_days)})" for c in d.courses)
        p = ", ".join(f"{c} {d.p[i][h[i]]:.3f}" for i, c in enumerate(d.codes))
        replan = "night only" if r.on_demand is None else (
            "night + on demand, hours " + ("unchanged" if r.on_demand.day.plan == r.night.day.plan else "changed"))
        ev = "; ".join(e.text() for e in r.events) or "none"
        lines.append(f"| {r.index} | {r.date} {r.date:%a} | {left} | {_study_state(d)} | {_load_state(d)} | "
                     f"{d.H} ({d.budget_source.split(' (')[0]}) | {_hours(d, h)} | {sum(h)} | {p} | "
                     f"{d.s[sum(h)]:.3f} | {replan} | {ev} | {_why_changed(prev, d)} |")
        prev = d
    lines += ["", "## Calendar requests", ""]
    for r in records:
        lines.append(f"**Day {r.index} ({r.date})**")
        for run in filter(None, (r.night, r.on_demand)):
            hrs = _hours(run.day, run.day.result.dp.hours)
            lines.append(f"- {run.kind} plan: {hrs}; requests: {_count(run.requests)}")
            lines += [f"  - {describe_request(q)}" for q in run.requests]
        lines.append("")
    lines += ["## EU tables of the plan followed each day", ""]
    for r in records:
        d = r.final.day
        lines += [f"Day {r.index} ({r.date}), lambda {d.lam}", "```",
                  format_eu_table(d.p, d.s, d.lam, d.result.dp.hours, d.codes), "```", ""]
    return "\n".join(lines)


def rest_source(r: DayRecord) -> str:
    """Why a day has 0 h in total: no free time, every course settled by bounds, or expected utility."""
    d = r.final.day
    if d.H == 0:
        return "budget (H = 0)"
    if all(b is not None for b in d.bounds):
        return f"bounds, all {len(d.bounds)} courses settled"
    return "expected utility"


def _hours_by_course(records: Sequence[DayRecord]) -> dict[str, int]:
    out: dict[str, int] = {}
    for r in records:
        for c, h in r.plan.items():
            out[c] = out.get(c, 0) + h
    return out


def _stats(records: Sequence[DayRecord]) -> dict[str, Any]:
    totals = [sum(r.plan.values()) for r in records]
    runs = [x for r in records for x in (r.night, r.on_demand) if x]
    mixed = [r.index for r in records if len({h for h, b in zip(r.final.day.result.dp.hours, r.final.day.bounds)
                                               if b is None}) > 1]
    return {"totals": totals, "total": sum(totals), "per_course": _hours_by_course(records), "mixed_days": mixed,
            "rest": [(r.index, rest_source(r)) for r, t in zip(records, totals) if t == 0],
            "early": sum(totals[:3]), "n_courses": max(len(r.final.day.courses) for r in records),
            "course_days": sum(len(r.final.day.courses) for r in records),
            "greedy_equal": sum(abs(x.day.result.greedy_loss) <= 1e-9 for x in runs), "runs": len(runs),
            "greedy_worst": max(x.day.result.greedy_loss for x in runs),
            "budget_days": sum(t == r.final.day.H for r, t in zip(records, totals)),
            "on_demand": [r.index for r in records if r.on_demand],
            "changed": [r.index for r in records if r.on_demand and r.on_demand.day.plan != r.night.day.plan],
            "kinds": Counter(q["method"] for r in records for x in (r.night, r.on_demand) if x
                             for q in x.requests)}


def _cmp(a: float, b: float, more: str, less: str) -> str:
    return more if a > b else less if a < b else "the same as"


UNIFORM_EARLY = 3 / 7  # the share of a week's hours that days 1 to 3 hold when every day has the same hours
FRONT_LOAD_MARGIN = 0.05  # "front-loads" is observed when the days 1-3 share beats the uniform share by more than this
ACROSS_SEEDS = (0, 1, 2)
PERSONA_NAMES = ("struggling", "typical", "advanced")


def _early_share(st: dict[str, Any]) -> float:
    return st["early"] / st["total"] if st["total"] else 0.0


def _rest_counts(st: dict[str, Any]) -> tuple[int, int]:
    """Rest days from expected utility, rest days from bounds (a day with H = 0 is in neither)."""
    return (sum(why == "expected utility" for _, why in st["rest"]),
            sum(why.startswith("bounds") for _, why in st["rest"]))


def _range(values: Sequence[float]) -> str:
    return f"{min(values)}" if min(values) == max(values) else f"{min(values)} to {max(values)}"


def across_seeds_md(across: dict[int, dict[str, list[DayRecord]]]) -> list[str]:
    """The table over seeds and one sentence on what is stable and what varies, all computed."""
    seeds = list(across)
    st = {(s, n): _stats(across[s][n]) for s in seeds for n in PERSONA_NAMES}
    lines = [f"## Across seeds {', '.join(map(str, seeds))}", "",
             ("Each seed redraws the grade days and levels, taps, deadlines and whether the student follows each "
              "block. Only seed 0 has detailed outputs (the week files)."), "",
             ("| Persona | Seed | Total hours | Rest days from expected utility | Rest days from bounds "
              "| Days at the budget ceiling | Share of hours on days 1-3 |"),
             "| --- | --- | --- | --- | --- | --- | --- |"]
    for n in PERSONA_NAMES:
        for s in seeds:
            x = st[(s, n)]
            eu_rest, b_rest = _rest_counts(x)
            lines.append(f"| {n} | {s} | {x['total']} | {eu_rest} | {b_rest} | {x['budget_days']} of "
                         f"{len(across[s][n])} | {_early_share(x):.0%} |")
    more = all(st[(s, "struggling")]["total"] > st[(s, "advanced")]["total"] for s in seeds)
    eu_rests = sum(_rest_counts(st[(s, n)])[0] for s in seeds for n in PERSONA_NAMES)
    front = [s for s in seeds if _early_share(st[(s, "struggling")]) > UNIFORM_EARLY + FRONT_LOAD_MARGIN]
    totals = "; ".join(f"{n} {_range([st[(s, n)]['total'] for s in seeds])} h" for n in PERSONA_NAMES)
    ceil = "; ".join(f"{n} {_range([st[(s, n)]['budget_days'] for s in seeds])} of 7" for n in PERSONA_NAMES)
    stable = ["the struggling persona studies more hours than the advanced persona in "
              + ("all seeds" if more else "only some of the seeds")]
    stable.append("no persona has a rest day from expected utility in any seed" if not eu_rests else
                  f"rest days from expected utility appear ({eu_rests} in total over the seeds and personas)")
    lines += ["", f"What is stable across seeds {', '.join(map(str, seeds))}: " + "; ".join(stable) + ". "
              f"The struggling persona's days 1-3 share beats the uniform {UNIFORM_EARLY:.0%} by more than "
              f"{FRONT_LOAD_MARGIN * 100:.0f} points in {'seeds ' + ', '.join(map(str, front)) if front else 'no seed'}. "
              f"What varies: total hours by persona ({totals}) and days at the budget ceiling ({ceil}).", ""]
    return lines


def summary_md(weeks: dict[str, list[DayRecord]], seed: int,
               across: dict[int, dict[str, list[DayRecord]]] | None = None) -> str:
    """The personas side by side, each one's daily profile, and statements computed from the numbers.

    Statements about one week are labelled with its seed; `across` (the weeks of the three personas for
    several seeds) adds the across-seeds table.
    """
    names = [n for n in weeks if n in PERSONAS]
    st = {n: _stats(weeks[n]) for n in weeks}
    lines = [f"# Seven-day simulation: personas side by side (simulated data, seed {seed})", "",
             "Hours per day followed (each day: the on-demand plan if there was one, else the night plan).", "",
             "| Day | " + " | ".join(f"{n} (date, total, per course)" for n in names) + " |",
             "| --- | " + " | ".join("---" for _ in names) + " |"]
    for i in range(len(weeks[names[0]])):
        cells = []
        for n in names:
            r = weeks[n][i]
            cells.append(f"{r.date}, {sum(r.plan.values())} h: " + ", ".join(f"{c} {h}" for c, h in r.plan.items()))
        lines.append(f"| {i + 1} | " + " | ".join(cells) + " |")
    lines += ["", "| Total over the week | " + " | ".join(names) + " |", "| --- | " + " | ".join("---" for _ in names) + " |",
              "| All courses (h) | " + " | ".join(str(st[n]["total"]) for n in names) + " |",
              "| Hours per day | " + " | ".join(" ".join(map(str, st[n]["totals"])) for n in names) + " |",
              "| Per course (h) | " + " | ".join(", ".join(f"{c} {h}" for c, h in st[n]["per_course"].items())
                                                 for n in names) + " |", ""]
    s, t, a = (st[n] for n in PERSONA_NAMES)
    rel = _cmp(s["total"], a["total"], "more hours than", "fewer hours than")
    rel = "the same number of hours as" if rel == "the same as" else rel
    lines += [f"## What the numbers show (seed {seed})", "",
              (f"The struggling persona studies {s['total']} h over the week and the advanced persona {a['total']} h "
               f"(typical: {t['total']} h), so the struggling persona studies {rel} the advanced persona. "
               f"The struggling persona has {s['n_courses']} planned courses and the advanced persona "
               f"{a['n_courses']}; per planned course and day that is {s['total'] / s['course_days']:.2f} h "
               f"against {a['total'] / a['course_days']:.2f} h."), ""]
    lines += [("Daily profile of each persona: hours per day, the share of the week's hours on days 1 to 3 (a week "
               f"with the same hours every day gives {UNIFORM_EARLY:.0%}) and the days at the budget ceiling H:"), ""]
    for n in names:
        lines.append(f"- {n}: hours per day {' '.join(map(str, st[n]['totals']))}; days 1-3 hold "
                     f"{_early_share(st[n]):.0%} of the hours; at the ceiling H on {st[n]['budget_days']} of "
                     f"{len(weeks[n])} days.")
    lines.append("")
    diff = "; ".join(f"{n}: {len(st[n]['mixed_days'])} of {len(weeks[n])} days" + (
        f" (days {', '.join(map(str, st[n]['mixed_days']))})" if st[n]["mixed_days"] else "") for n in names)
    lines += [f"Days on which the courses that were not settled by bounds get different hours: {diff}.", ""]
    rest = "; ".join(f"{n}: {len(st[n]['rest'])}" + (
        " (" + ", ".join(f"day {d}: {why}" for d, why in st[n]["rest"]) + ")" if st[n]["rest"] else "") for n in names)
    lines += [f"Rest days (0 h in total) and where each came from: {rest}.", ""]
    zero = "; ".join(f"{n}: {', '.join(c for c, h in st[n]['per_course'].items() if h == 0) or 'none'}" for n in names)
    lines += [f"Courses that get 0 h on all {len(weeks[names[0]])} days (seed {seed}): {zero}.", ""]
    front = _early_share(s)
    front_seen = front > UNIFORM_EARLY + FRONT_LOAD_MARGIN
    rests = (_rest_counts(a)[0], _rest_counts(s)[0])
    lines += [f"The overview's three expectations, one by one (seed {seed}):", "",
              (f"- The struggling student front-loads study: {'observed' if front_seen else 'not observed'}. Rule: "
               f"observed when days 1-3 hold more than {UNIFORM_EARLY + FRONT_LOAD_MARGIN:.0%} of the week's hours "
               f"(the uniform {UNIFORM_EARLY:.0%} plus {FRONT_LOAD_MARGIN * 100:.0f} points). Struggling: "
               f"{front:.0%}; hours per day {' '.join(map(str, s['totals']))}; at the ceiling H on "
               f"{s['budget_days']} of {len(weeks['struggling'])} days."),
              (f"- The advanced student rests more: {'observed' if rests[0] > rests[1] else 'not observed'}. Rest days "
               f"from expected utility: advanced {rests[0]}, struggling {rests[1]}."),
              ("- Hard modules pull hours earlier: not testable in this simulation. Each persona's module difficulty "
               "is fixed for the week; the difficulty scenarios test it."), ""]
    lines += ["Re-planning: " + "; ".join(
        f"{n} re-planned on demand on {len(st[n]['on_demand'])} days "
        f"({', '.join(map(str, st[n]['on_demand'])) or 'none'}), changing the hours on {len(st[n]['changed'])}; "
        f"calendar requests over the week: {_count_total(st[n]['kinds'])}" for n in weeks) + ".", ""]
    lines += ["Days on which the plan used the whole hours budget H: " + "; ".join(
        f"{n} {st[n]['budget_days']} of {len(weeks[n])}" for n in weeks) + ".", ""]
    lines += ["Greedy against the DP on the week's plans: " + "; ".join(
        f"{n} {st[n]['greedy_equal']} of {st[n]['runs']} runs equal (largest EU loss {st[n]['greedy_worst']:.4f})"
        for n in weeks) + ".", ""]
    if across:
        lines += across_seeds_md(across)
    if REST_WEEK.name in weeks:
        rw = weeks[REST_WEEK.name]
        eu_days = [r.index for r in rw if not sum(r.plan.values()) and rest_source(r) == "expected utility"]
        bounds_days = [r.index for r in rw if not sum(r.plan.values()) and rest_source(r).startswith("bounds")]
        n_requests = sum(len(x.requests) for r in rw for x in (r.night, r.on_demand) if x)
        shows = (f"In this run the scenario has {len(eu_days)} rest days from expected utility "
                 f"({', '.join(map(str, eu_days)) or 'none'}) and {len(bounds_days)} from bounds "
                 f"({', '.join(map(str, bounds_days)) or 'none'}), and sends {n_requests} calendar requests over the week. "
                 + ("Because expected utility already rests before the marks arrive, no block exists for the bounds "
                    "to delete, so the scenario does not show the calendar delete path at this lambda."
                    if eu_days and not n_requests else
                    "The bounds days show the calendar behaviour; they say nothing about the model's tendency to rest."))
        lines += ["## Rest-week scenario", "",
                  (f"Not a persona. The last coursework marks arrive on day {REST_WEEK_MARKS_DAY} and settle both "
                   "targets by arithmetic (ECON 101's 62% locked in, MATH 101's 75% out of reach), so the rest days "
                   f"after the marks come from the bounds. {shows}"), ""]
        for r in rw:
            lines.append(f"- Day {r.index}: {sum(r.plan.values())} h"
                         + (f", rest day from {rest_source(r)}" if not sum(r.plan.values()) else "")
                         + "; requests, night: " + _count(r.night.requests)
                         + ("; on demand: " + _count(r.on_demand.requests) if r.on_demand else ""))
        lines.append("")
    return "\n".join(lines)


def _count_total(c: Counter) -> str:
    return ", ".join(f"{m} {c[m]}" for m in ("POST", "PATCH", "DELETE") if c[m]) or "none"


def write_outputs(weeks: dict[str, list[DayRecord]], out: Path, seed: int,
                  across: dict[int, dict[str, list[DayRecord]]] | None = None) -> list[Path]:
    """week-<name>.md and week-<name>.ics for each week, and summary.md when the three personas are there."""
    out.mkdir(parents=True, exist_ok=True)
    paths = []
    for name, records in weeks.items():
        persona = REST_WEEK if name == REST_WEEK.name else PERSONAS[name]
        (md := out / f"week-{name}.md").write_text(week_md(persona, records, seed) + "\n")
        paths.append(md)
        if ics := week_ics(records):
            (p := out / f"week-{name}.ics").write_bytes(ics.encode())
            paths.append(p)
    if all(n in weeks for n in ("struggling", "typical", "advanced")):
        (p := out / "summary.md").write_text(summary_md(weeks, seed, across) + "\n")
        paths.append(p)
    return paths


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m bsp_eval.simulate", description=__doc__.splitlines()[0])
    ap.add_argument("--persona", required=True, choices=["all", *sorted(PERSONAS), REST_WEEK.name],
                    help="a persona, the rest-week scenario, or all (the three personas and the scenario)")
    ap.add_argument("--out", type=Path, required=True, help="output directory, e.g. eval/results/sim_v3")
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args(argv)
    cpts = load_cpts(CPTS_PATH)
    names = [*PERSONAS, REST_WEEK.name] if a.persona == "all" else [a.persona]
    weeks = {n: simulate_named(n, a.seed, cpts) for n in names}
    across = None
    if a.persona == "all":  # the summary's across-seeds table: seeds 0, 1, 2 of the three personas
        across = {s: {n: weeks[n] if s == a.seed else simulate_named(n, s, cpts) for n in PERSONAS}
                  for s in ACROSS_SEEDS}
    for p in write_outputs(weeks, a.out, a.seed, across):
        print(f"Wrote {p}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
