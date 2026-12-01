"""iCalendar export of the planner's study blocks (RFC 5545), for students without Google.

The .ics file is a one-time import, not a live sync (docs/overview-v3.md, "Calendar provider").
Times are written in UTC so no VTIMEZONE component is needed (RFC 5545 section 3.3.5, form #2).
"""

from __future__ import annotations

import datetime as dt
import hashlib
from collections.abc import Iterable, Mapping
from typing import Any

PRODID = "-//Bayesian Study Planner//v3 demo//EN"


def _utc(t: dt.datetime | str) -> str:
    when = t if isinstance(t, dt.datetime) else dt.datetime.fromisoformat(t)
    return when.astimezone(dt.UTC).strftime("%Y%m%dT%H%M%SZ")


def _text(s: str) -> str:
    """Escape a TEXT value (RFC 5545 section 3.3.11)."""
    return s.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


def _fold(line: str) -> str:
    """Fold a content line at 75 octets (RFC 5545 section 3.1)."""
    parts, cur = [], ""
    for ch in line:
        limit = 74 if parts else 75  # a continuation line starts with one space
        if len((cur + ch).encode()) > limit:
            parts.append(cur)
            cur = ch
        else:
            cur += ch
    parts.append(cur)
    return "\r\n ".join(parts)


def _uid(event: Mapping[str, Any]) -> str:
    key = f"{event['summary']}|{_utc(event['start']['dateTime'])}|{_utc(event['end']['dateTime'])}"
    return f"{hashlib.sha256(key.encode()).hexdigest()[:32]}@bayesian-study-planner"


def to_ics(events: Iterable[Mapping[str, Any]], stamp: dt.datetime | None = None) -> str:
    """A VCALENDAR with one VEVENT per event, or "" when there are none (a rest day).

    RFC 5545 requires at least one component in a VCALENDAR, so a rest day yields no file
    content at all rather than an empty calendar. UIDs are deterministic, so re-exporting an
    unchanged plan gives the same UIDs. `stamp` (DTSTAMP) defaults to now.
    """
    events = list(events)
    if not events:
        return ""
    now = _utc(stamp or dt.datetime.now(dt.UTC))
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", f"PRODID:{PRODID}", "CALSCALE:GREGORIAN"]
    for e in events:
        lines += [
            "BEGIN:VEVENT",
            f"UID:{_uid(e)}",
            f"DTSTAMP:{now}",
            f"DTSTART:{_utc(e['start']['dateTime'])}",
            f"DTEND:{_utc(e['end']['dateTime'])}",
            f"SUMMARY:{_text(e['summary'])}",
            f"TRANSP:{e['transparency'].upper()}",
            "END:VEVENT",
        ]
    lines.append("END:VCALENDAR")
    return "".join(f"{_fold(line)}\r\n" for line in lines)
