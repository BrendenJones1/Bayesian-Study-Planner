"""Issue #208: the seven-day simulation, one test per acceptance criterion (named after it).

Everything runs on the published priors/tables/cpts-v3.json with pgmpy, offline, on simulated personas.
The weeks for seed 0 are built once and shared.
"""

import datetime as dt
import functools
import re
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

import pytest
from bsp_eval import simulate as sim
from bsp_eval.decision import ACTIONS
from bsp_eval.demo.calendar import sync_requests
from bsp_eval.demo.pipeline import CPTS_PATH, days_left_state
from bsp_eval.network_v3 import load_cpts
from bsp_eval.personas import PERSONAS
from bsp_priors.constants_v3 import LAMBDA_PRESETS

ROOT = Path(__file__).parents[2]
COMMITTED = ROOT / "eval" / "results" / "sim_v3"
CPTS = load_cpts(CPTS_PATH)
NAMES = [*PERSONAS, sim.REST_WEEK.name]


@functools.cache
def rest_week_with_the_old_grades_first() -> list[sim.DayRecord]:
    """The rest-week scenario with lambda 0.1 (the old Grades first), run here and never committed.

    At every committed preset (1 / 5 / 20, #269) the rest-week student rests by expected utility before day 4
    (Balanced from day 1, Grades first from day 3), so no block exists for the day-4 bounds to delete. Setting the
    "grades" preset to 0.1 inside this test only (the dict is restored) gives blocks on days 1 to 3 and keeps the
    calendar checks below meaningful. Nothing in `personas.py`, `simulate.py` or the constants module was changed.
    """
    marks = [sim.Event(sim.REST_WEEK_MARKS_DAY, "marks", c, value=v) for c, v in sim.REST_WEEK_MARKS.items()]
    with patch.dict(LAMBDA_PRESETS, {"grades": 0.1}):
        return sim.simulate(replace(sim.REST_WEEK, lam="grades"), seed=0, cpts=CPTS, extra_events=marks)


@pytest.fixture(scope="module")
def weeks() -> dict[str, list[sim.DayRecord]]:
    return {n: sim.simulate_named(n, 0, CPTS) for n in NAMES}


@pytest.fixture(scope="module")
def cli_out(tmp_path_factory) -> Path:
    out = tmp_path_factory.mktemp("sim_v3")
    assert sim.main(["--persona", "all", "--out", str(out), "--seed", "0"]) == 0
    return out


def test_simulate_replans_each_night_for_the_seven_days_before_an_exam_revealing_grades_timer_sessions_deadlines_and_taps(
        weeks):
    for name, week in weeks.items():
        assert [r.index for r in week] == list(range(1, 8)), name
        assert [r.date for r in week] == [sim.DEFAULT_DATE + dt.timedelta(days=i) for i in range(7)]
        assert all(r.night.kind == "night" for r in week)
        first = [min(c.exam_in_days for c in r.night.day.courses) for r in week]
        assert first == [7, 6, 5, 4, 3, 2, 1], name  # the first exam is 7 days away on day 1, 1 day on day 7
    seen = {e.kind for week in weeks.values() for e in sim.all_events(week)}
    assert {"grade", "timer", "deadline", "tap"} <= seen
    states = {days_left_state(c.exam_in_days) for r in weeks["struggling"] for c in r.night.day.courses}
    assert states == {"gt7", "d3_7", "le2"}  # Days left walks gt7 -> d3_7 -> le2
    for week in weeks.values():  # each day returns its evidence, EU table and plan
        for r in week:
            assert r.events is not None and r.evidence["stress"] and r.eu_table and r.plan
            assert list(r.plan) == [c.code for c in r.final.day.courses]
            assert r.final.day.evidence and all(ev for ev, b in zip(r.final.day.evidence, r.final.day.bounds) if b is None)


def test_the_same_seed_gives_the_same_week_and_another_seed_a_different_one(weeks):
    again = sim.simulate_named("struggling", 0, CPTS)
    assert again == weeks["struggling"]
    assert sim.week_md(PERSONAS["struggling"], again, 0) == sim.week_md(PERSONAS["struggling"], weeks["struggling"], 0)
    assert sim.week_ics(again) == sim.week_ics(weeks["struggling"])
    other = sim.simulate_named("struggling", 1, CPTS)
    assert sim.all_events(other) != sim.all_events(weeks["struggling"])


def test_each_nights_plan_uses_only_evidence_dated_before_that_night_a_grade_revealed_on_day_4_does_not_affect_days_1_to_3(
        weeks):
    persona, code = PERSONAS["typical"], "MATH 200"
    base = [e for e in sim.all_events(weeks["typical"])
            if not (e.kind == "grade" and e.course == code and e.module == 4)]  # module 4 is ungraded at the start
    low, high = (base + [sim.Event(4, "grade", code, 4, level)] for level in ("low", "high"))

    def p_of(events, k, on_demand):
        day, _ = sim.plan_day(persona, events, k, CPTS, on_demand=on_demand)
        return day.p[day.codes.index(code)], day.plan

    for k in range(1, 8):
        for on_demand in (False, True):
            same = p_of(low, k, on_demand) == p_of(high, k, on_demand)
            sees_day_4 = k > 4 or (k == 4 and on_demand)  # the night before day 4 predates the grade
            assert same != sees_day_4, (k, on_demand)
    # The weeks themselves: every recorded run is reproduced from the events dated before it alone.
    for name, week in weeks.items():
        p = sim.REST_WEEK if name == sim.REST_WEEK.name else PERSONAS[name]
        events = sim.all_events(week)
        for r in week:
            for run in filter(None, (r.night, r.on_demand)):
                day, _ = sim.plan_day(p, events, r.index, CPTS, on_demand=run.kind == "on-demand")
                assert (day.p, day.s, day.plan) == (run.day.p, run.day.s, run.day.plan), (name, r.index, run.kind)


def test_each_days_calendar_requests_come_from_sync_requests_so_replanned_days_patch_or_delete_earlier_blocks(
        monkeypatch):
    calls = []

    def spy(*args, **kwargs):
        calls.append(out := sync_requests(*args, **kwargs))
        return out

    monkeypatch.setattr(sim, "sync_requests", spy)
    kinds = {}
    for name in NAMES:
        calls.clear()
        week = sim.simulate_named(name, 0, CPTS)
        runs = [x for r in week for x in (r.night, r.on_demand) if x]
        assert len(calls) == len(runs)  # one sync_requests call per planning run, nothing else makes requests
        for run, out in zip(runs, calls):
            assert [(q["method"], q["url"], q["body"]) for q in run.requests] == [
                (q["method"], q["url"], q["body"]) for q in out]
        kinds[name] = {q["method"] for x in runs for q in x.requests}
        # The week's final blocks are what the stored state holds after every request was applied.
        stored = []
        for x in runs:
            stored = sim.apply_requests(stored, x.requests)
        want = {(e["summary"].split(":")[0], dt.datetime.fromisoformat(e["start"]["dateTime"]),
                 dt.datetime.fromisoformat(e["end"]["dateTime"])) for e in sim.week_events(week)}
        have = {(r["course"], dt.datetime.fromisoformat(r["start"]), dt.datetime.fromisoformat(r["end"]))
                for r in stored}
        assert have == want and len(stored) == len(want), name
    assert "PATCH" in set().union(*kinds.values())  # a re-planned day moved an earlier block
    assert not kinds[sim.REST_WEEK.name]  # at Balanced (5) the rest-week student rests by EU from day 1: no requests
    runs = [x for r in rest_week_with_the_old_grades_first() for x in (r.night, r.on_demand) if x]
    assert "DELETE" in {q["method"] for x in runs for q in x.requests}  # with lambda 0.1 the bounds delete blocks


def test_the_rest_week_scenario_rests_by_expected_utility_on_days_1_to_3_at_the_committed_balanced_preset(weeks):
    """Recorded (#269): at lambda 5 the scenario no longer has blocks for the day-4 bounds to delete."""
    week = weeks[sim.REST_WEEK.name]
    assert [sum(r.plan.values()) for r in week] == [0] * 7
    assert [sim.rest_source(r).split(",")[0] for r in week] == ["expected utility"] * 3 + ["bounds"] * 4
    assert not any(x.requests for r in week for x in (r.night, r.on_demand) if x)


def test_a_rest_day_inside_the_week_produces_only_deletes_of_the_blocks_stored_for_it(weeks):
    week = rest_week_with_the_old_grades_first()
    day = week[sim.REST_WEEK_MARKS_DAY - 1]
    assert day.night.requests and {q["method"] for q in day.night.requests} == {"POST"}  # blocks existed for it
    assert sum(day.plan.values()) == 0 and day.on_demand is not None
    methods = [q["method"] for q in day.on_demand.requests]
    assert methods and set(methods) == {"DELETE"}
    assert {q["record"]["event_id"] for q in day.on_demand.requests} == {q["record"]["event_id"] for q in
                                                                          day.night.requests}
    assert sim.rest_source(day).startswith("bounds")  # settled by bounds, not by expected utility
    assert all(b is not None for b in day.final.day.bounds)
    for later in week[sim.REST_WEEK_MARKS_DAY:]:  # nothing stored, so nothing to send afterwards
        assert sum(later.plan.values()) == 0 and not any(x.requests for x in (later.night, later.on_demand) if x)
    for name in PERSONAS:  # and a rest day in any persona's week also sends only deletes
        for r in weeks[name]:
            if sum(r.plan.values()) == 0:
                assert {q["method"] for q in r.final.requests} <= {"DELETE"}


def test_at_least_one_persona_has_three_courses_and_at_least_one_day_with_different_hours_per_course(weeks):
    three = [n for n, p in PERSONAS.items() if len(p.courses) >= 3]
    assert three
    assert any(len(set(r.final.day.result.dp.hours)) > 1 and len(r.plan) >= 3 for n in three for r in weeks[n])


def test_cli_writes_per_persona_a_day_by_day_table_and_one_ics_for_the_week(cli_out):
    for name in PERSONAS:
        md = (cli_out / f"week-{name}.md").read_text()
        header = next(x for x in md.splitlines() if x.startswith("| Day |"))
        for col in ("Days left", "Study so far", "Load now / base tomorrow", "Why the hours changed", "H (source)", "Hours per course", "Total", "P(final>=t) at chosen hours",
                    "E[stress next]", "Evidence revealed"):
            assert col in header
        rows = [x for x in md.splitlines() if re.match(r"\| [1-7] \| 2026-12-", x)]
        assert len(rows) == 7
        ics = (cli_out / f"week-{name}.ics").read_bytes().decode()
        assert ics.count("BEGIN:VCALENDAR") == 1 and ics.count("BEGIN:VEVENT") >= 7
        assert "DTSTAMP:20261201T000000Z" in ics  # a fixed stamp: the same bytes every run
    assert (cli_out / "summary.md").exists()


def test_summary_shows_the_three_weeks_side_by_side_and_states_from_the_numbers_whether_struggling_studies_more_than_advanced(
        weeks, cli_out):
    text = (cli_out / "summary.md").read_text()
    total = {n: sum(sum(r.plan.values()) for r in weeks[n]) for n in PERSONAS}
    table = next(x for x in text.splitlines() if x.startswith("| Day |"))
    assert all(n in table for n in PERSONAS)
    assert len([x for x in text.splitlines() if re.match(r"\| [1-7] \| 2026-12-", x)]) == 7
    assert f"The struggling persona studies {total['struggling']} h over the week and the advanced persona " \
           f"{total['advanced']} h (typical: {total['typical']} h)" in text
    word = ("more hours than" if total["struggling"] > total["advanced"] else
            "fewer hours than" if total["struggling"] < total["advanced"] else "the same number of hours as")
    assert f"so the struggling persona studies {word} the advanced persona" in text
    for needle in ("Days on which the courses", "Rest days (0 h in total)", "Daily profile of each persona"):
        assert needle in text


def test_summary_describes_each_personas_daily_profile_and_states_each_expectation_as_observed_or_not(weeks, cli_out):
    text = (cli_out / "summary.md").read_text()
    stats = {n: sim._stats(weeks[n]) for n in PERSONAS}
    for n, x in stats.items():
        assert (f"- {n}: hours per day {' '.join(map(str, x['totals']))}; days 1-3 hold {x['early'] / x['total']:.0%} of "
                f"the hours; at the ceiling H on {x['budget_days']} of 7 days.") in text
    assert "gives 43%" in text  # the uniform week: 3 of 7 days
    s = stats["struggling"]
    front = s["early"] / s["total"] > 3 / 7 + 0.05
    assert f"The struggling student front-loads study: {'observed' if front else 'not observed'}." in text
    rest = [sum(why == "expected utility" for _, why in stats[n]["rest"]) for n in ("advanced", "struggling")]
    assert f"The advanced student rests more: {'observed' if rest[0] > rest[1] else 'not observed'}." in text
    assert "Hard modules pull hours earlier: not testable in this simulation." in text
    assert "holds" not in text.split("What the numbers show")[1].split("## Across seeds")[0]  # no verdict wording
    assert "(seed 0)" in text.split("Courses that get 0 h on all 7 days")[1].split(":")[0]  # a one-seed fact is labelled


def test_summary_has_an_across_seeds_table_for_seeds_0_1_and_2_and_says_what_is_stable_and_what_varies(
        weeks, cli_out):
    text = (cli_out / "summary.md").read_text()
    section = text.split("## Across seeds 0, 1, 2")[1].split("## Rest-week")[0]
    rows = [x for x in section.splitlines() if re.match(r"\| (struggling|typical|advanced) \| [012] \|", x)]
    assert len(rows) == 9
    for row in rows:
        name, seed, total, eu_rest, bounds_rest, ceiling, share = (c.strip() for c in row.strip("|").split("|"))
        week = weeks[name] if seed == "0" else sim.simulate_named(name, int(seed), CPTS)
        x = sim._stats(week)
        assert (int(total), int(eu_rest), int(bounds_rest), ceiling, share) == (
            x["total"], sim._rest_counts(x)[0], sim._rest_counts(x)[1], f"{x['budget_days']} of 7",
            f"{x['early'] / x['total']:.0%}")
    assert "What is stable across seeds 0, 1, 2:" in section and "What varies:" in section
    assert "Only seed 0 has detailed outputs" in section


def test_week_tables_show_the_evidence_state_and_why_the_hours_changed_on_a_day_they_do(weeks, cli_out):
    for name in PERSONAS:
        rows = [x for x in (cli_out / f"week-{name}.md").read_text().splitlines()
                if re.match(r"\| [1-7] \| 2026-12-", x)]
        cells = [[c.strip() for c in r.strip("|").split(" | ")] for r in rows]
        plans = [r.plan for r in weeks[name]]
        assert cells[0][-1] == "-"
        for i in range(1, 7):
            assert (cells[i][-1] == "-") == (plans[i] == plans[i - 1]), (name, i + 1)
            if plans[i] != plans[i - 1]:
                assert "evidence that differs from the day before:" in cells[i][-1]
        assert all(re.search(r"(low|med|high|unobserved|bounds)", c[3]) and " / " in c[4] for c in cells)


def test_every_days_eu_table_has_six_actions_per_course(weeks):
    for week in weeks.values():
        for r in week:
            for run in filter(None, (r.night, r.on_demand)):
                assert all(len(row) == 6 for row in run.day.p) and len(run.day.s) >= 6
            assert len(r.eu_table) == len(r.final.day.courses)
            assert all([row.hours for row in rows] == list(ACTIONS) for rows in r.eu_table)


def test_the_committed_results_for_seed_0_are_what_the_cli_regenerates(cli_out):
    files = sorted(p.name for p in cli_out.iterdir())
    assert files == sorted(p.name for p in COMMITTED.iterdir())
    for name in files:
        assert (cli_out / name).read_bytes() == (COMMITTED / name).read_bytes(), name


def test_study_so_far_follows_the_spacing_rule_from_the_timer_sessions():
    f = sim.study_level
    assert f(None, 0, 3, CPTS) is None  # no level and no session: unobserved
    assert f(None, 1, 3, CPTS) == "low" and f(None, 3, 5, CPTS) == "med"
    assert f("low", 0, 1, CPTS) == "low" and f("low", 3, 4, CPTS) == "med"  # 4 days / 1.43 weeks
    assert f("high", 0, 7, CPTS) == "med" and f("high", 0, 1, CPTS) == "high"  # a week without study lowers it
