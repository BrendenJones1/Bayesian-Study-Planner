"""Calendar layer of the v3 demo: from a day's plan and free time to Google Calendar requests.

Pure functions, no network and no Google library. The pipeline (`bsp_eval.demo` CLI) prints or
sends the request descriptions built here. Rules (docs/overview-v3.md, "Decision layer"):

- Hours budget H = min(whole free hours in blocks of at least 1 h, cap), study window 08:00-22:00.
- h = 1..5 for a course: h whole hours of blocks, split across free blocks only when no single
  block fits. A 5-hour action is opaque (busy) and every piece says "(mandatory)"; a 1-hour action
  is a review; 1-4 h are transparent.
- h = 0: the course's stored blocks for that day are deleted. A rest day deletes all of them and
  writes nothing.
- Privacy rule 1: titles carry a course code and hours only, and the planner addresses only the
  event ids it stored when it created its own blocks. It never lists or reads other events.

Request shapes follow the Google Calendar API v3 reference (Events: insert, patch, delete;
Freebusy: query), https://developers.google.com/calendar/api/v3/reference.
"""

from __future__ import annotations

import datetime as dt
from collections.abc import Iterable, Mapping, Sequence
from typing import Any, NamedTuple
from urllib.parse import quote
from zoneinfo import ZoneInfo

DEFAULT_TZ = "America/Vancouver"
DEFAULT_CAP = 6
WINDOW_START = dt.time(8)
WINDOW_END = dt.time(22)
ACTIONS = range(6)  # hours per course per day: {0, 1, 2, 3, 4, 5}
API = "https://www.googleapis.com/calendar/v3"
FREEBUSY_URL = f"{API}/freeBusy"
HOUR = dt.timedelta(hours=1)

Interval = tuple[dt.datetime, dt.datetime]
Request = dict[str, Any]
Record = dict[str, Any]


class InsufficientFreeTime(ValueError):
    """The plan asks for more whole hours than the free blocks hold."""


class Block(NamedTuple):
    """One placed study block. Its client key is (course, start) on the plan's date."""

    course: str
    start: dt.datetime
    end: dt.datetime
    hours_action: int


def _when(x: dt.datetime | str) -> dt.datetime:
    t = x if isinstance(x, dt.datetime) else dt.datetime.fromisoformat(x)
    if t.tzinfo is None:
        raise ValueError(f"datetime {x!r} has no timezone")
    return t


def _interval(x: Sequence[Any] | Mapping[str, Any]) -> Interval:
    """(start, end) from a pair or from a dict with start/end (freeBusy busy entry, stored record)."""
    if isinstance(x, Mapping):
        return _when(x["start"]), _when(x["end"])
    start, end = x
    return _when(start), _when(end)


def _subtract(intervals: Iterable[Interval], cuts: Iterable[Interval]) -> list[Interval]:
    """Each interval minus the union of the cuts."""
    out = list(intervals)
    for cs, ce in cuts:
        kept: list[Interval] = []
        for s, e in out:
            if ce <= s or cs >= e:
                kept.append((s, e))
                continue
            if s < cs:
                kept.append((s, cs))
            if ce < e:
                kept.append((ce, e))
        out = kept
    return out


def _whole_hours(block: Interval) -> int:
    return (block[1] - block[0]) // HOUR


def study_window(
    date: dt.date,
    tz: str = DEFAULT_TZ,
    start: dt.time = WINDOW_START,
    end: dt.time = WINDOW_END,
) -> Interval:
    """The study window on `date`, local time in `tz` (default 08:00-22:00)."""
    zone = ZoneInfo(tz)
    return dt.datetime.combine(date, start, zone), dt.datetime.combine(date, end, zone)


def window_start_from(
    date: dt.date,
    now: dt.datetime,
    tz: str = DEFAULT_TZ,
    start: dt.time = WINDOW_START,
    end: dt.time = WINDOW_END,
) -> dt.time | None:
    """Window start for planning `date` when it is today: `now` rounded up to a whole hour, not before `start`.

    Design-v3, Calendar: "For today, the window starts now". Rounding up to the hour means no block
    starts in the past. None when less than one whole hour is left before `end` (nothing can be placed).
    """
    lo, hi = study_window(date, tz, start, end)
    local = now.astimezone(ZoneInfo(tz))
    top = local.replace(minute=0, second=0, microsecond=0)
    lo = max(lo, top if top == local else top + dt.timedelta(hours=1))
    return lo.time() if hi - lo >= dt.timedelta(hours=1) else None


def freebusy_request(
    date: dt.date,
    calendar_ids: Sequence[str] = ("primary",),
    tz: str = DEFAULT_TZ,
    start: dt.time = WINDOW_START,
    end: dt.time = WINDOW_END,
) -> Request:
    """POST freeBusy for the study window on `date`. Returns busy times only, never titles."""
    lo, hi = study_window(date, tz, start, end)
    body = {
        "timeMin": lo.isoformat(),
        "timeMax": hi.isoformat(),
        "timeZone": tz,
        "items": [{"id": c} for c in calendar_ids],
    }
    return {"method": "POST", "url": FREEBUSY_URL, "body": body}


def free_blocks(
    busy: Iterable[Sequence[Any] | Mapping[str, Any]],
    window_start: dt.datetime | str,
    window_end: dt.datetime | str,
    own_blocks: Iterable[Sequence[Any] | Mapping[str, Any]] = (),
) -> list[Interval]:
    """Free intervals of at least 1 h inside the window, in time order.

    Busy and own blocks are (start, end) pairs or dicts with start/end (a freeBusy busy entry or
    a stored record). The planner's own blocks are cut out of the busy intervals first, so its
    earlier study blocks never shrink the time it can re-plan; freeBusy may merge an own block
    with an adjacent event, which is why this subtracts rather than drops exact matches.
    """
    lo, hi = _when(window_start), _when(window_end)
    others = _subtract((_interval(b) for b in busy), [_interval(b) for b in own_blocks])
    free = _subtract([(lo, hi)], others)
    zone = lo.tzinfo  # report in the window's timezone, whatever zone freeBusy answered in
    return sorted((s.astimezone(zone), e.astimezone(zone)) for s, e in free if e - s >= HOUR)


def budget_hours(free: Iterable[Sequence[Any] | Mapping[str, Any]], cap: int = DEFAULT_CAP) -> int:
    """H = min(whole free hours in blocks of at least 1 h, cap)."""
    return min(sum(_whole_hours(_interval(b)) for b in free), cap)


def title(course: str, piece_hours: int, hours_action: int) -> str:
    """Course code and hours only (privacy rule 1)."""
    if hours_action == 1:
        return f"{course}: 1 h review"
    text = f"{course}: {piece_hours} h study"
    return f"{text} (mandatory)" if hours_action == 5 else text


def _check_plan(plan: Mapping[str, int]) -> None:
    for course, h in plan.items():
        if isinstance(h, bool) or not isinstance(h, int) or h not in ACTIONS:
            raise ValueError(f"{course}: hours must be a whole number 0 to 5, got {h!r}")


def _on_day(free: Iterable[Sequence[Any] | Mapping[str, Any]], date: dt.date, tz: str) -> list[Interval]:
    """Free blocks clipped to `date` in `tz`, in time order."""
    day_lo, day_hi = study_window(date, tz, dt.time(0), dt.time(0))
    day_hi += dt.timedelta(days=1)
    clipped = ((max(s, day_lo), min(e, day_hi)) for s, e in map(_interval, free))
    return sorted((s, e) for s, e in clipped if s < e)


def place(plan: Mapping[str, int], free: Iterable[Interval]) -> list[Block]:
    """Deterministic placement in whole hours, returned in time order.

    Courses go in plan order. A course takes the earliest free block that still holds all its
    hours; when none does, it is split across free blocks in time order, each piece at least 1 h.
    Each block fills from its start, so pieces never overlap. Raises InsufficientFreeTime when
    the plan needs more whole hours than the free blocks hold (budget_hours should prevent it).
    """
    _check_plan(plan)
    cursors = [[s, e] for s, e in sorted(free)]  # [next free start, end] per free block

    def room(c: list[dt.datetime]) -> int:
        return (c[1] - c[0]) // HOUR

    need, have = sum(plan.values()), sum(room(c) for c in cursors)
    if need > have:
        raise InsufficientFreeTime(
            f"plan needs {need} h but free time holds only {have} whole hours; "
            "keep the plan within budget_hours(free)"
        )
    blocks: list[Block] = []
    for course, h in plan.items():
        if h == 0:
            continue
        whole = next((c for c in cursors if room(c) >= h), None)
        left = h
        for c in [whole] if whole else cursors:
            take = min(left, room(c))
            if take:
                blocks.append(Block(course, c[0], c[0] + take * HOUR, h))
                c[0] += take * HOUR
                left -= take
            if not left:
                break
    return sorted(blocks, key=lambda b: b.start)


def _event(b: Block, tz: str) -> dict[str, Any]:
    zone = ZoneInfo(tz)
    return {
        "summary": title(b.course, (b.end - b.start) // HOUR, b.hours_action),
        "start": {"dateTime": b.start.astimezone(zone).isoformat(), "timeZone": tz},
        "end": {"dateTime": b.end.astimezone(zone).isoformat(), "timeZone": tz},
        "transparency": "opaque" if b.hours_action == 5 else "transparent",
    }


def plan_to_events(
    plan: Mapping[str, int],
    free: Iterable[Sequence[Any] | Mapping[str, Any]],
    date: dt.date,
    tz: str = DEFAULT_TZ,
) -> list[dict[str, Any]]:
    """Google Calendar event resources for the plan on `date`, in time order (empty on a rest day)."""
    return [_event(b, tz) for b in place(plan, _on_day(free, date, tz))]


def _record(b: Block, date: dt.date, tz: str, event_id: str | None) -> Record:
    zone = ZoneInfo(tz)
    return {
        "event_id": event_id,
        "course": b.course,
        "date": date.isoformat(),
        "start": b.start.astimezone(zone).isoformat(),
        "end": b.end.astimezone(zone).isoformat(),
        "hours_action": b.hours_action,
    }


def _events_url(calendar_id: str, event_id: str | None = None) -> str:
    url = f"{API}/calendars/{quote(calendar_id, safe='')}/events"
    return url if event_id is None else f"{url}/{quote(event_id, safe='')}"


def sync_requests(
    plan: Mapping[str, int],
    free: Iterable[Sequence[Any] | Mapping[str, Any]],
    date: dt.date,
    stored: Iterable[Record],
    calendar_id: str = "primary",
    tz: str = DEFAULT_TZ,
) -> list[Request]:
    """Requests that move the planner's own blocks on `date` from `stored` to the new plan.

    `stored` is the planner's state: records {event_id, course, date, start, end, hours_action}
    for blocks it created. Only records dated `date` are touched, and only by their event_id.
    A planned block whose client key (course, date, start) matches a stored record needs nothing
    when its end and action are unchanged, otherwise a PATCH. Unmatched planned blocks reuse the
    course's unmatched stored blocks in time order (PATCH), then are inserted (POST). Stored
    blocks left over, including every block of a course at 0 h and all blocks on a rest day, are
    deleted. Each request is {method, url, body, record}; `record` is the state entry to keep
    (event_id None until Google returns one for an insert) or, for a DELETE, the one to drop.
    """
    blocks = place(plan, _on_day(free, date, tz))
    today = [r for r in stored if str(r["date"]) == date.isoformat()]
    by_key = {(r["course"], _when(r["start"])): r for r in today}
    used: set[int] = set()
    out: list[Request] = []

    def patch(r: Record, b: Block) -> None:
        used.add(id(r))
        out.append({
            "method": "PATCH",
            "url": _events_url(calendar_id, r["event_id"]),
            "body": _event(b, tz),
            "record": _record(b, date, tz, r["event_id"]),
        })

    unmatched: list[Block] = []
    for b in blocks:
        r = by_key.get((b.course, b.start))
        if r is None:
            unmatched.append(b)
        elif _when(r["end"]) != b.end or r["hours_action"] != b.hours_action:
            patch(r, b)
        else:
            used.add(id(r))
    spare = sorted((r for r in today if id(r) not in used), key=lambda r: _when(r["start"]))
    for b in unmatched:
        r = next((r for r in spare if r["course"] == b.course and id(r) not in used), None)
        if r is not None:
            patch(r, b)
        else:
            out.append({
                "method": "POST",
                "url": _events_url(calendar_id),
                "body": _event(b, tz),
                "record": _record(b, date, tz, None),
            })
    for r in spare:
        if id(r) not in used:
            out.append({
                "method": "DELETE",
                "url": _events_url(calendar_id, r["event_id"]),
                "body": None,
                "record": r,
            })
    return out
