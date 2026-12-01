"""Issue #192: the demo calendar layer, one test per acceptance criterion."""

import datetime as dt
import itertools
import re
from zoneinfo import ZoneInfo

import pytest
from bsp_eval.demo.calendar import (
    API,
    FREEBUSY_URL,
    InsufficientFreeTime,
    budget_hours,
    free_blocks,
    freebusy_request,
    plan_to_events,
    study_window,
    sync_requests,
)
from bsp_eval.demo.ics import to_ics

TZ = ZoneInfo("America/Vancouver")
DAY = dt.date(2026, 12, 2)
EVENTS = f"{API}/calendars/primary/events"


def at(hour: int, minute: int = 0, day: dt.date = DAY) -> dt.datetime:
    return dt.datetime.combine(day, dt.time(hour, minute), TZ)


def utc_z(t: dt.datetime) -> str:
    return t.astimezone(dt.UTC).isoformat().replace("+00:00", "Z")


def hours(e: dict) -> float:
    span = dt.datetime.fromisoformat(e["end"]["dateTime"]) - dt.datetime.fromisoformat(e["start"]["dateTime"])
    return span / dt.timedelta(hours=1)


def store(requests: list[dict], stored: list[dict] = ()) -> list[dict]:
    """Apply requests to the planner state the way the pipeline would after Google replies."""
    state = {r["event_id"]: r for r in stored}
    for req in requests:
        rec = dict(req["record"])
        if req["method"] == "DELETE":
            del state[rec["event_id"]]
        else:
            rec["event_id"] = rec["event_id"] or f"{rec['course']}@{rec['start']}"
            state[rec["event_id"]] = rec
    return list(state.values())


WHOLE_DAY = [(at(8), at(22))]


def test_free_blocks_returns_free_intervals_of_at_least_1_hour_after_removing_own_blocks():
    lo, hi = study_window(DAY)
    assert (lo, hi) == (at(8), at(22))
    busy = [
        {"start": utc_z(at(9)), "end": utc_z(at(10, 30))},  # a freeBusy entry, in UTC
        (at(11), at(11, 30)),  # leaves 10:30-11:00, under an hour: dropped
        (at(13), at(16)),  # own 5 h block 13-16 merged by freeBusy with an event 15-16
        (at(21), at(23)),  # runs past the window
    ]
    own = [{"event_id": "e1", "course": "MATH 100", "date": "2026-12-02",
            "start": at(13).isoformat(), "end": at(15).isoformat(), "hours_action": 5}]
    assert free_blocks(busy, lo, hi, own) == [(at(8), at(9)), (at(11, 30), at(15)), (at(16), at(21))]
    assert free_blocks(busy, lo, hi, []) == [(at(8), at(9)), (at(11, 30), at(13)), (at(16), at(21))]


def test_budget_hours_is_min_of_whole_free_hours_in_blocks_of_at_least_1_hour_and_cap_default_6():
    free = [(at(8), at(9, 45)), (at(10), at(10, 50)), (at(12), at(14))]  # 1 + 0 + 2 whole hours
    assert budget_hours(free) == 3
    assert budget_hours(WHOLE_DAY) == 6
    assert budget_hours(WHOLE_DAY, cap=8) == 8
    assert budget_hours([]) == 0


@pytest.mark.parametrize("h", range(6))
def test_plan_to_events_writes_h_whole_hours_for_each_of_the_six_actions(h):
    events = plan_to_events({"MATH 100": h}, WHOLE_DAY, DAY)
    assert sum(hours(e) for e in events) == h
    assert all(hours(e) >= 1 and hours(e).is_integer() for e in events)
    assert len(events) == (1 if h else 0)


def test_plan_to_events_splits_across_free_blocks_of_at_least_1_hour_when_no_single_block_fits():
    free = [(at(8), at(10)), (at(12), at(13, 30)), (at(15), at(17))]  # 2 h, 1 h, 2 h whole
    events = plan_to_events({"MATH 100": 5}, free, DAY)
    assert [(e["start"]["dateTime"], hours(e)) for e in events] == [
        (at(8).isoformat(), 2), (at(12).isoformat(), 1), (at(15).isoformat(), 2)]
    # When one block holds all the hours, the action is not split.
    events = plan_to_events({"MATH 100": 2}, [(at(8), at(9)), (at(12), at(14))], DAY)
    assert [(e["start"]["dateTime"], hours(e)) for e in events] == [(at(12).isoformat(), 2)]


def test_plan_to_events_raises_when_the_plan_exceeds_free_whole_hours():
    with pytest.raises(InsufficientFreeTime, match="needs 4 h"):
        plan_to_events({"MATH 100": 3, "CPSC 110": 1}, [(at(8), at(11, 59))], DAY)
    with pytest.raises(ValueError, match="0 to 5"):
        plan_to_events({"MATH 100": 6}, WHOLE_DAY, DAY)


def test_titles_course_and_hours_only_review_for_1_h_mandatory_on_every_5_h_piece():
    one_block = {h: plan_to_events({"MATH 100": h}, WHOLE_DAY, DAY) for h in range(1, 6)}
    assert [e["summary"] for h in range(1, 6) for e in one_block[h]] == [
        "MATH 100: 1 h review", "MATH 100: 2 h study", "MATH 100: 3 h study",
        "MATH 100: 4 h study", "MATH 100: 5 h study (mandatory)"]
    split = plan_to_events({"MATH 100": 5}, [(at(8), at(10)), (at(12), at(15))], DAY)
    assert [e["summary"] for e in split] == ["MATH 100: 2 h study (mandatory)", "MATH 100: 3 h study (mandatory)"]
    titles = [e["summary"] for es in one_block.values() for e in es] + [e["summary"] for e in split]
    for t in titles:
        assert re.fullmatch(r"MATH 100: [1-5] h (review|study)( \(mandatory\))?", t)
        assert "%" not in t and not re.search(r"\d\.\d|\bp\s*=|probab|grade|stress", t, re.IGNORECASE)


def test_five_hour_action_is_opaque_and_one_to_four_hour_actions_are_transparent():
    free = [(at(6), at(11)), (at(12), at(23))]
    events = plan_to_events({"A 1": 5, "B 2": 1, "C 3": 2, "D 4": 3, "E 5": 4}, free, DAY)
    for e in events:
        expected = "opaque" if e["summary"].startswith("A 1") else "transparent"
        assert e["transparency"] == expected, e["summary"]
    assert {e["summary"][:3] for e in events} == {"A 1", "B 2", "C 3", "D 4", "E 5"}


def test_sync_requests_inserts_new_patches_changed_deletes_removed_addressing_only_stored_ids():
    stored = [
        {"event_id": "keep", "course": "MATH 100", "date": "2026-12-02",
         "start": at(8).isoformat(), "end": at(10).isoformat(), "hours_action": 2},
        {"event_id": "grow", "course": "CPSC 110", "date": "2026-12-02",
         "start": at(10).isoformat(), "end": at(11).isoformat(), "hours_action": 1},
        {"event_id": "gone", "course": "PHYS 117", "date": "2026-12-02",
         "start": at(14).isoformat(), "end": at(16).isoformat(), "hours_action": 2},
        {"event_id": "other-day", "course": "PHYS 117", "date": "2026-12-03",
         "start": at(8, day=DAY + dt.timedelta(1)).isoformat(),
         "end": at(10, day=DAY + dt.timedelta(1)).isoformat(), "hours_action": 2},
    ]
    plan = {"MATH 100": 2, "CPSC 110": 3, "PHYS 117": 0, "BIOL 112": 1}
    reqs = sync_requests(plan, WHOLE_DAY, DAY, stored)
    assert [(r["method"], r["url"]) for r in reqs] == [
        ("PATCH", f"{EVENTS}/grow"), ("POST", EVENTS), ("DELETE", f"{EVENTS}/gone")]
    patch, post, delete = reqs
    assert patch["body"]["summary"] == "CPSC 110: 3 h study"
    assert patch["body"]["end"]["dateTime"] == at(13).isoformat()
    assert post["body"]["summary"] == "BIOL 112: 1 h review" and post["record"]["event_id"] is None
    assert post["record"]["start"] == at(13).isoformat()
    assert delete["body"] is None
    stored_ids = {r["event_id"] for r in stored}
    for r in reqs:
        assert r["method"] in {"POST", "PATCH", "DELETE"}
        tail = r["url"].removeprefix(EVENTS)
        assert tail == "" if r["method"] == "POST" else tail.lstrip("/") in stored_ids
    url = sync_requests({"A 1": 1}, WHOLE_DAY, DAY, [], calendar_id="abc@group.calendar.google.com")[0]["url"]
    assert url == f"{API}/calendars/abc%40group.calendar.google.com/events"


def test_course_at_0_hours_gets_a_delete_for_each_stored_block_that_day_and_no_insert():
    stored = [
        {"event_id": f"m{i}", "course": "MATH 100", "date": "2026-12-02",
         "start": at(s).isoformat(), "end": at(s + 1).isoformat(), "hours_action": 2}
        for i, s in enumerate((8, 12))
    ] + [{"event_id": "c0", "course": "CPSC 110", "date": "2026-12-02",
          "start": at(9).isoformat(), "end": at(10).isoformat(), "hours_action": 1}]
    reqs = sync_requests({"MATH 100": 0, "CPSC 110": 1}, [(at(9), at(10))], DAY, stored)
    assert [(r["method"], r["url"]) for r in reqs] == [("DELETE", f"{EVENTS}/m0"), ("DELETE", f"{EVENTS}/m1")]
    assert plan_to_events({"MATH 100": 0}, WHOLE_DAY, DAY) == []


def test_rest_day_produces_only_deletes_of_the_planners_own_blocks_for_that_day_and_no_insert():
    stored = [
        {"event_id": "a", "course": "MATH 100", "date": "2026-12-02",
         "start": at(8).isoformat(), "end": at(13).isoformat(), "hours_action": 5},
        {"event_id": "b", "course": "CPSC 110", "date": "2026-12-02",
         "start": at(14).isoformat(), "end": at(15).isoformat(), "hours_action": 1},
        {"event_id": "tomorrow", "course": "MATH 100", "date": "2026-12-03",
         "start": at(8, day=DAY + dt.timedelta(1)).isoformat(),
         "end": at(9, day=DAY + dt.timedelta(1)).isoformat(), "hours_action": 1},
    ]
    reqs = sync_requests({"MATH 100": 0, "CPSC 110": 0}, WHOLE_DAY, DAY, stored)
    assert [(r["method"], r["url"], r["body"]) for r in reqs] == [
        ("DELETE", f"{EVENTS}/a", None), ("DELETE", f"{EVENTS}/b", None)]
    assert sync_requests({"MATH 100": 0}, [], DAY, []) == []
    assert plan_to_events({"MATH 100": 0, "CPSC 110": 0}, WHOLE_DAY, DAY) == []


def test_rerunning_sync_requests_with_an_unchanged_plan_produces_no_requests():
    free = [(at(8), at(10)), (at(12), at(15))]
    plan = {"MATH 100": 4, "CPSC 110": 0, "PHYS 117": 1}
    first = sync_requests(plan, free, DAY, [])
    assert {r["method"] for r in first} == {"POST"}
    stored = store(first)
    assert sync_requests(plan, free, DAY, stored) == []
    # After a changed plan is applied, re-running that plan is also a no-op.
    changed = {"MATH 100": 2, "CPSC 110": 3, "PHYS 117": 0}
    second = sync_requests(changed, free, DAY, stored)
    assert second
    assert sync_requests(changed, free, DAY, store(second, stored)) == []


def parse_ics(text: str) -> tuple[list[str], list[dict]]:
    """Unfold content lines (RFC 5545 3.1) and collect each VEVENT's properties."""
    assert text.endswith("\r\n") and "\n" not in text.replace("\r\n", "")
    lines = text.replace("\r\n ", "").split("\r\n")[:-1]
    events, cur = [], None
    for line in lines:
        if line == "BEGIN:VEVENT":
            cur = {}
        elif line == "END:VEVENT":
            events.append(cur)
            cur = None
        elif cur is not None:
            name, _, value = line.partition(":")
            cur[name] = value
    return lines, events


def test_to_ics_returns_a_valid_vcalendar_with_one_vevent_per_block_and_nothing_for_a_rest_day():
    free = [(at(8), at(10)), (at(12), at(15))]
    events = plan_to_events({"MATH 100": 5, "CPSC 110": 0}, free, DAY)
    text = to_ics(events, stamp=dt.datetime(2026, 12, 1, tzinfo=dt.UTC))
    lines, parsed = parse_ics(text)
    assert lines[0] == "BEGIN:VCALENDAR" and lines[-1] == "END:VCALENDAR"
    assert "VERSION:2.0" in lines and any(x.startswith("PRODID:") for x in lines)
    assert lines.count("BEGIN:VEVENT") == lines.count("END:VEVENT") == len(events) == 2
    assert all(len(x.encode()) <= 75 for x in text.split("\r\n"))
    for e, v in zip(events, parsed):
        assert {"UID", "DTSTAMP", "DTSTART", "DTEND", "SUMMARY", "TRANSP"} <= v.keys()
        start = dt.datetime.strptime(v["DTSTART"], "%Y%m%dT%H%M%SZ").replace(tzinfo=dt.UTC)
        end = dt.datetime.strptime(v["DTEND"], "%Y%m%dT%H%M%SZ").replace(tzinfo=dt.UTC)
        assert start == dt.datetime.fromisoformat(e["start"]["dateTime"])
        assert end == dt.datetime.fromisoformat(e["end"]["dateTime"])
        assert v["SUMMARY"] == e["summary"] and v["TRANSP"] == "OPAQUE"
    assert len({v["UID"] for v in parsed}) == 2
    assert to_ics(events, stamp=dt.datetime(2027, 1, 1, tzinfo=dt.UTC)).count("UID:") == 2
    assert [v["UID"] for v in parse_ics(to_ics(events))[1]] == [v["UID"] for v in parsed]
    long_code = "INTERDISCIPLINARY STUDIES WITH A VERY LONG COURSE CODE 501"
    folded = to_ics(plan_to_events({long_code: 2}, free, DAY))
    assert all(len(x.encode()) <= 75 for x in folded.split("\r\n"))
    assert parse_ics(folded)[1][0]["SUMMARY"] == f"{long_code}: 2 h study"
    assert to_ics(plan_to_events({"MATH 100": 0, "CPSC 110": 0}, free, DAY)) == ""


def test_multi_course_day_with_different_hours_produces_non_overlapping_events_inside_free_time():
    busy = [(at(10), at(11)), (at(13), at(14, 30))]
    free = free_blocks(busy, *study_window(DAY))
    events = plan_to_events({"MATH 100": 3, "CPSC 110": 0, "PHYS 117": 2}, free, DAY)
    spans = sorted((dt.datetime.fromisoformat(e["start"]["dateTime"]),
                    dt.datetime.fromisoformat(e["end"]["dateTime"])) for e in events)
    assert all(a[1] <= b[0] for a, b in itertools.pairwise(spans))
    assert all(any(fs <= s and e <= fe for fs, fe in free) for s, e in spans)
    assert sorted((e["summary"], hours(e)) for e in events) == [
        ("MATH 100: 3 h study", 3), ("PHYS 117: 2 h study", 2)]
    assert not any(e["summary"].startswith("CPSC 110") for e in events)


def test_freebusy_request_covers_the_study_window_default_8_to_22_local():
    req = freebusy_request(DAY)
    assert req["method"] == "POST" and req["url"] == FREEBUSY_URL
    assert req["body"] == {
        "timeMin": at(8).isoformat(), "timeMax": at(22).isoformat(),
        "timeZone": "America/Vancouver", "items": [{"id": "primary"}]}
    utc = freebusy_request(DAY, ["primary", "x"], tz="UTC", start=dt.time(9), end=dt.time(17))["body"]
    assert (utc["timeMin"], utc["timeMax"]) == ("2026-12-02T09:00:00+00:00", "2026-12-02T17:00:00+00:00")
    assert utc["items"] == [{"id": "primary"}, {"id": "x"}]
