"""Issue #193: the Python demo pipeline, one test per acceptance criterion (named after it).

Everything runs on the published priors/tables/cpts-v3.json with pgmpy, offline: the network is
blocked, no Google library is imported and no credential exists.
"""

import contextlib
import datetime as dt
import functools
import io
import json
import os
import re
import shlex
import socket
import subprocess
import sys
import tempfile
import types
from dataclasses import replace
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest
from bsp_eval.decision import ACTIONS, compare
from bsp_eval.demo import __main__ as demo
from bsp_eval.demo import google_client, pipeline
from bsp_eval.demo.calendar import DEFAULT_TZ, FREEBUSY_URL
from bsp_eval.network_v3 import build_grade_network, load_cpts, query_final
from bsp_eval.personas import PERSONAS, SCENARIOS, Course
from bsp_eval.scenarios import build_scenarios, plan_day
from bsp_priors.constants_v3 import LAMBDA_PRESETS
from bsp_priors.hand_built_v3 import p_at_least
from pgmpy.inference import VariableElimination

ROOT = Path(__file__).parents[2]
CPTS = load_cpts(pipeline.CPTS_PATH)
CALENDAR = "demo-test-calendar@group.calendar.google.com"
EVENTS_URL = "https://www.googleapis.com/calendar/v3/calendars/"
ROW = re.compile(r"^(.+?)\s+(\d)\s+(\d\.\d{4})\s+(\d\.\d{4})\s+(-?\d+\.\d{4})(  <- chosen)?$")


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    """No network and no credentials in any test."""
    def refuse(*args, **kwargs):
        raise AssertionError("the demo tried to open a network connection")
    monkeypatch.setattr(socket.socket, "connect", refuse)
    monkeypatch.setattr(socket, "create_connection", refuse)
    monkeypatch.delenv("BSP_GOOGLE_CLIENT_SECRETS", raising=False)
    monkeypatch.delenv("BSP_GOOGLE_CALENDAR_ID", raising=False)
    # The clock: long before every planned day, so today's-window logic never depends on the test's real time.
    monkeypatch.setattr(demo, "_now", lambda: dt.datetime(2020, 1, 1, 6, 30, tzinfo=ZoneInfo(DEFAULT_TZ)))


def iso(hour: float, day: str = "2026-12-07") -> str:
    """A local time in the demo's timezone, whatever offset the installed tz database gives it."""
    return pipeline.at(dt.date.fromisoformat(day), hour).isoformat()


def run(capsys, *args: str) -> tuple[int, str, str]:
    code = demo.main(list(args))
    out = capsys.readouterr()
    return code, out.out, out.err


def eu_rows(out: str) -> dict[str, list[tuple]]:
    """Course -> its EU table rows (hours, P, E[stress], EU, chosen) from the printed table."""
    rows: dict[str, list[tuple]] = {}
    for line in out.splitlines():
        if m := ROW.match(line):
            rows.setdefault(m[1].strip(), []).append((int(m[2]), float(m[3]), float(m[4]), float(m[5]), bool(m[6])))
    return rows


def dp_plan(out: str) -> dict[str, int]:
    line = next(x for x in out.splitlines() if x.startswith("DP plan:"))
    return {c: int(h) for c, h in re.findall(r"([A-Z]{4} \d{3}) = (\d) h", line)}


def printed_requests(out: str) -> list[tuple[str, str]]:
    """(method, url) of every printed API request, in order."""
    return re.findall(r"^(POST|PATCH|DELETE) (https://\S+)$", out, flags=re.MULTILINE)


@pytest.mark.parametrize("persona", sorted(PERSONAS))
def test_demo_runs_with_no_credentials_and_no_network_in_dry_run_by_default_and_exits_0(persona, capsys, tmp_path):
    code, out, _ = run(capsys, "--persona", persona, "--out", str(tmp_path))
    assert code == 0
    assert "DRY RUN" in out and "LIVE" not in out
    assert not [m for m in sys.modules if m.startswith(("googleapiclient", "google_auth_oauthlib"))]
    # The real command line, in a fresh interpreter with no BSP_GOOGLE_* variables.
    env = {k: v for k, v in os.environ.items() if not k.startswith("BSP_GOOGLE")}
    proc = subprocess.run([sys.executable, "-m", "bsp_eval.demo", "--persona", persona, "--out", str(tmp_path)],
                          check=False, capture_output=True, text=True, env=env, timeout=300)
    assert proc.returncode == 0, proc.stderr
    assert proc.stdout == out


@pytest.mark.parametrize("persona", sorted(PERSONAS))
def test_prints_the_eu_table_with_all_six_actions_for_every_course_from_pgmpy_ve_on_cpts_v3(
        persona, capsys, tmp_path, monkeypatch):
    calls = []
    real = VariableElimination.query
    monkeypatch.setattr(VariableElimination, "query", lambda self, *a, **k: calls.append(a[0]) or real(self, *a, **k))
    _, out, _ = run(capsys, "--persona", persona, "--out", str(tmp_path))
    rows = eu_rows(out)
    courses = pipeline.planned_courses(PERSONAS[persona])
    assert list(rows) == [c.code for c in courses]
    assert {"final_pct"} <= {v for q in calls for v in q} and {"stress_next"} <= {v for q in calls for v in q}
    lam = LAMBDA_PRESETS["balanced"]  # every persona is Balanced
    for c in courses:
        assert [r[0] for r in rows[c.code]] == list(ACTIONS)
        model = build_grade_network(CPTS, c.K, c.w, None, c.code)  # rebuilt independently from cpts-v3.json
        ev = pipeline.grade_evidence(c, CPTS)
        for hours, p, s, eu, _ in rows[c.code]:
            assert p == pytest.approx(p_at_least(query_final(model, ev, hours), c.target * 100), abs=5e-5)
            assert eu == pytest.approx(p - lam * s, abs=(1 + lam) * 5e-5 + 1e-6)  # p and s are printed to 4 decimals; lam scales s's rounding
    assert "P(final>=t)" in out and "E[stress next]" in out and "EU" in out


@pytest.mark.parametrize("persona", sorted(PERSONAS))
def test_prints_the_dp_plan_the_greedy_plan_and_the_eu_difference(persona, capsys, tmp_path):
    _, out, _ = run(capsys, "--persona", persona, "--out", str(tmp_path))
    p = PERSONAS[persona]
    H, _, src = pipeline.budget(pipeline.DEFAULT_DATE, pipeline.persona_busy(p, pipeline.DEFAULT_DATE) or None,
                                p.hours, [])
    day = pipeline.decide(p, CPTS, pipeline.DEFAULT_DATE, H, p.lam, src)
    want = compare(day.p, day.s, day.lam, H, fixed=[b is not None for b in day.bounds])
    assert dp_plan(out) == dict(zip(day.codes, want.dp.hours))
    greedy = next(x for x in out.splitlines() if x.startswith("Greedy plan:"))
    assert greedy.startswith("Greedy plan: " + ", ".join(f"{c} = {h} h" for c, h in zip(day.codes, want.greedy.hours)))
    assert f"EU difference (DP - greedy): {want.greedy_loss:.4f}" in out
    chosen = {c: next(r[0] for r in rs if r[4]) for c, rs in eu_rows(out).items()}
    assert chosen == dp_plan(out)


def test_dry_run_prints_one_freebusy_query_then_inserts_patches_and_deletes_and_writes_the_ics(
        capsys, tmp_path, monkeypatch):
    # An earlier run left one block of the first course at 21:00 (to be moved) and one of a course no
    # longer planned (to be deleted); the other courses' blocks are new.
    typical = PERSONAS["typical"]
    first = pipeline.planned_courses(typical)[0].code
    variant = replace(typical, stored=((first, 21, 22, 1), ("CPSC 100", 12, 13, 1)))
    monkeypatch.setitem(demo.PERSONAS, "typical", variant)
    monkeypatch.setenv("BSP_GOOGLE_CALENDAR_ID", CALENDAR)  # a dry run may name the test calendar; it sends nothing
    code, out, _ = run(capsys, "--persona", "typical", "--hours", "6", "--out", str(tmp_path))
    assert code == 0
    reqs = printed_requests(out)
    assert reqs[0] == ("POST", FREEBUSY_URL)
    assert sum(url == FREEBUSY_URL for _, url in reqs) == 1
    events = reqs[1:]
    assert all(url.startswith(EVENTS_URL + "demo-test-calendar%40group.calendar.google.com/events") for _, url in events)
    assert {m for m, _ in events} == {"POST", "PATCH", "DELETE"}
    assert [m for m, _ in events if m == "DELETE"] == ["DELETE"] and events[-1][0] == "DELETE"
    assert events[-1][1].endswith("/demo-event-2")  # the CPSC 100 block, addressed by its stored id
    bodies = [json.loads(b) for b in re.findall(r"^(\{\n.*?\n\})$", out, flags=re.MULTILINE | re.DOTALL)]
    assert bodies[0]["items"] == [{"id": "primary"}, {"id": CALENDAR}]
    assert all(set(b) == {"summary", "start", "end", "transparency"} for b in bodies[1:])
    ics = (tmp_path / "bsp-typical-2026-12-07.ics").read_text()
    assert ics.count("BEGIN:VEVENT") == len(bodies) - 1 and f"Wrote {tmp_path}" in out


def test_budget_h_comes_from_hours_without_free_busy_data_and_from_busy_intervals_with_busy(capsys, tmp_path):
    _, out, _ = run(capsys, "--persona", "struggling", "--hours", "3", "--out", str(tmp_path))
    assert "Hours budget H = 3 h, from manual hours" in out
    assert sum(dp_plan(out).values()) <= 3
    busy = [{"start": iso(8), "end": iso(20)}]  # free 20:00-22:00
    _, out, _ = run(capsys, "--persona", "struggling", "--hours", "6", "--busy", json.dumps(busy), "--out", str(tmp_path))
    assert "Hours budget H = 2 h, from free/busy" in out
    assert sum(dp_plan(out).values()) <= 2
    path = tmp_path / "busy.json"  # a freeBusy reply saved to a file works too
    path.write_text(json.dumps({"calendars": {"primary": {"busy": busy}}}))
    _, out, _ = run(capsys, "--persona", "struggling", "--busy", str(path), "--out", str(tmp_path))
    assert "Hours budget H = 2 h, from free/busy" in out


@pytest.mark.parametrize("env", [
    {},
    {"BSP_GOOGLE_CLIENT_SECRETS": "/x/client.json"},
    {"BSP_GOOGLE_CALENDAR_ID": CALENDAR},
    {"BSP_GOOGLE_CLIENT_SECRETS": "/x/client.json", "BSP_GOOGLE_CALENDAR_ID": "primary"},
    {"BSP_GOOGLE_CLIENT_SECRETS": "/x/client.json", "BSP_GOOGLE_CALENDAR_ID": " Primary "},
])
def test_live_refuses_unless_both_env_vars_are_set_and_refuses_calendar_id_primary(env, capsys, monkeypatch):
    for k, v in env.items():
        monkeypatch.setenv(k, v)
    monkeypatch.setattr(google_client, "build_service", lambda *a: pytest.fail("must refuse before any Google call"))
    code, out, err = run(capsys, "--persona", "typical", "--live")
    assert code == 2 and err.startswith("error: ") and out == ""
    with pytest.raises(google_client.LiveConfigError):
        google_client.live_config(env)


class FakeEvents:
    def __init__(self, log: list, gone: set[str]):
        self.log, self.gone, self.n = log, gone, 0

    def _call(self, name: str, **kw):
        self.log.append((name, kw))
        if kw.get("eventId") in self.gone:
            err = Exception("not found")
            err.resp = types.SimpleNamespace(status=404)
            return types.SimpleNamespace(execute=lambda: (_ for _ in ()).throw(err))
        self.n += 1
        return types.SimpleNamespace(execute=lambda: {"id": f"new-{self.n}"})

    def insert(self, **kw):
        return self._call("events.insert", **kw)

    def patch(self, **kw):
        return self._call("events.patch", **kw)

    def delete(self, **kw):
        return self._call("events.delete", **kw)

    def list(self, **kw):
        self.log.append(("events.list", kw))
        raise AssertionError("events.list must never be called")

    def get(self, **kw):
        self.log.append(("events.get", kw))
        raise AssertionError("events.get must never be called")


class FakeService:
    """Stands in for googleapiclient's Calendar v3 Resource; records every call."""

    def __init__(self, busy: list, gone: set[str] = frozenset(), errors: dict[str, list] | None = None,
                 fail: Exception | None = None):
        self.log: list = []
        self.fail = fail  # raised by the freeBusy call itself, like a dropped connection
        self._events = FakeEvents(self.log, set(gone))
        self.busy = busy
        self.errors = errors or {}  # calendar id -> the `errors` Google returns for it

    def freebusy(self):
        def query(body):
            self.log.append(("freebusy.query", {"body": body}))
            if self.fail:
                return types.SimpleNamespace(execute=lambda: (_ for _ in ()).throw(self.fail))
            return types.SimpleNamespace(execute=lambda: {"calendars": {
                i["id"]: {"errors": self.errors[i["id"]], "busy": []} if i["id"] in self.errors
                else {"busy": self.busy} for i in body["items"]}})
        return types.SimpleNamespace(query=query)

    def events(self):
        return self._events


def fake_google_modules(monkeypatch, seen: dict):
    """Fake google-auth / oauthlib / api-client modules that record the scopes asked for."""
    class Creds:
        valid, expired, refresh_token = True, False, None

        def to_json(self):
            return "{}"

    class Flow:
        @staticmethod
        def from_client_secrets_file(path, scopes):
            seen["flow"] = list(scopes)
            return types.SimpleNamespace(run_local_server=lambda port: Creds())

    mods = {
        "google": types.ModuleType("google"),
        "google.auth": types.ModuleType("google.auth"),
        "google.auth.transport": types.ModuleType("google.auth.transport"),
        "google.auth.transport.requests": types.SimpleNamespace(Request=object),
        "google.oauth2": types.ModuleType("google.oauth2"),
        "google.oauth2.credentials": types.SimpleNamespace(Credentials=types.SimpleNamespace(
            from_authorized_user_file=lambda f, scopes: seen.setdefault("token", list(scopes)) and Creds())),
        "google_auth_oauthlib": types.ModuleType("google_auth_oauthlib"),
        "google_auth_oauthlib.flow": types.SimpleNamespace(InstalledAppFlow=Flow),
        "googleapiclient": types.ModuleType("googleapiclient"),
        "googleapiclient.discovery": types.SimpleNamespace(
            build=lambda *a, **k: seen.setdefault("build", (a, sorted(k))) and "service"),
    }
    for name, mod in mods.items():
        monkeypatch.setitem(sys.modules, name, mod)


def test_live_mode_asks_only_freebusy_and_events_scopes_and_touches_only_its_state_file_ids_never_list_or_get(
        capsys, tmp_path, monkeypatch):
    scopes = ["https://www.googleapis.com/auth/calendar.freebusy", "https://www.googleapis.com/auth/calendar.events"]
    assert list(google_client.SCOPES) == scopes
    seen: dict = {}
    fake_google_modules(monkeypatch, seen)
    assert google_client.build_service("/x/client.json", tmp_path / "token.json") == "service"
    assert seen["flow"] == scopes  # first run: the consent screen asks for these two scopes only
    google_client.build_service("/x/client.json", tmp_path / "token.json")
    assert seen["token"] == scopes  # later runs: the cached token is loaded with the same two

    # The planner's own state: one block on the planned day (at a time the new plan moves), one that
    # Google no longer knows, and one on another day that must be left alone.
    state_path = tmp_path / "demo-state.json"
    first = pipeline.planned_courses(PERSONAS["typical"])[0].code
    stored = [
        {"event_id": "own-1", "course": first, "date": "2026-12-07", "start": iso(21), "end": iso(22),
         "hours_action": 1},
        {"event_id": "own-gone", "course": "CPSC 100", "date": "2026-12-07", "start": iso(12), "end": iso(13),
         "hours_action": 1},
        {"event_id": "own-other-day", "course": first, "date": "2026-12-08", "start": iso(8, "2026-12-08"),
         "end": iso(9, "2026-12-08"), "hours_action": 1},
    ]
    state_path.write_text(json.dumps(stored))
    service = FakeService(busy=[{"start": iso(9), "end": iso(18)}],
                          gone={"own-gone"})
    monkeypatch.setattr(google_client, "STATE_PATH", state_path)
    monkeypatch.setattr(google_client, "build_service", lambda secrets: service)
    monkeypatch.setenv("BSP_GOOGLE_CLIENT_SECRETS", str(tmp_path / "client.json"))
    monkeypatch.setenv("BSP_GOOGLE_CALENDAR_ID", CALENDAR)

    code, out, _ = run(capsys, "--persona", "typical", "--live", "--date", "2026-12-07", "--out", str(tmp_path))
    assert code == 0 and "LIVE" in out
    names = [n for n, _ in service.log]
    assert names[0] == "freebusy.query" and names.count("freebusy.query") == 1
    assert not {"events.list", "events.get"} & set(names)
    assert set(names) <= {"freebusy.query", "events.insert", "events.patch", "events.delete"}
    touched = [kw["eventId"] for n, kw in service.log if n in ("events.patch", "events.delete")]
    assert touched and set(touched) <= {"own-1", "own-gone"}
    assert all(kw["calendarId"] == CALENDAR for n, kw in service.log if n.startswith("events."))
    after = json.loads(state_path.read_text())
    ids = {r["event_id"] for r in after}
    assert "own-gone" not in ids and "own-other-day" in ids and "own-1" in ids
    assert all(i.startswith(("own-", "new-")) for i in ids)

    # Re-running the unchanged plan sends the freeBusy query and nothing else: no duplicates.
    service.log.clear()
    run(capsys, "--persona", "typical", "--live", "--date", "2026-12-07", "--out", str(tmp_path))
    assert [n for n, _ in service.log] == ["freebusy.query"]

    # An id that is not in the state file is refused before anything is sent.
    bad = [{"method": "DELETE", "url": "x", "body": None, "record": {"event_id": "someone-elses"}}]
    with pytest.raises(ValueError, match="state file"):
        google_client.execute(service, CALENDAR, bad, after)
    assert [n for n, _ in service.log] == ["freebusy.query"]


def plans_under_balanced(capsys, tmp_path) -> dict[str, dict[str, int]]:
    return {name: dp_plan(run(capsys, "--persona", name, "--lambda", "balanced", "--out", str(tmp_path))[1])
            for name in PERSONAS}


def test_three_personas_give_at_least_two_different_plans_under_balanced_and_struggling_differs_from_advanced(
        capsys, tmp_path):
    plans = plans_under_balanced(capsys, tmp_path)
    assert len({tuple(sorted(p.items())) for p in plans.values()}) >= 2
    s, a = plans["struggling"], plans["advanced"]
    assert s != a
    assert sum(s.values()) != sum(a.values())  # not only different courses: a different amount of study


def test_a_persona_with_at_least_three_courses_gets_different_hours_for_at_least_two_of_them(capsys, tmp_path):
    plans = plans_under_balanced(capsys, tmp_path)
    three = [n for n, p in PERSONAS.items() if len(pipeline.planned_courses(p)) >= 3]
    assert three
    assert any(len(set(plans[n].values())) >= 2 for n in three)


def test_rest_day_scenario_prints_only_deletes(capsys, tmp_path):
    code, out, _ = run(capsys, "--scenario", "rest-day", "--out", str(tmp_path))
    assert code == 0
    assert set(dp_plan(out).values()) == {0}
    reqs = printed_requests(out)
    assert reqs[0] == ("POST", FREEBUSY_URL)  # the query that sets H, sent before every plan
    events = reqs[1:]
    assert events and {m for m, _ in events} == {"DELETE"}
    assert sorted(u.rsplit("/", 1)[1] for _, u in events) == ["demo-event-1", "demo-event-2"]
    assert "Rest day" in out and not list(tmp_path.glob("*.ics"))


def test_bounds_first_a_course_settled_by_bounds_is_never_queried_and_gets_0_hours(monkeypatch):
    queried = []
    real = pipeline.build_grade_network
    monkeypatch.setattr(pipeline, "build_grade_network",
                        lambda cpts, K, w, cov=None, course=None: queried.append(course) or real(cpts, K, w, cov, course))
    typical = PERSONAS["typical"]
    locked = Course("ECON 101", exam_in_days=4, K=3, w=0.3, target=0.5, coursework_score=0.8, graded_weight=0.7,
                    mastery=("med",) * 3, difficulty=(None,) * 3, study_so_far="low")
    day = pipeline.decide(replace(typical, courses=(*typical.courses, locked)), CPTS, pipeline.DEFAULT_DATE, 6,
                          "grades", "manual")
    assert "ECON 101" not in queried and len(queried) == len(typical.courses)
    assert day.plan["ECON 101"] == 0 and day.p[day.codes.index("ECON 101")] == (1.0,) * 6
    reason = day.bounds[day.codes.index("ECON 101")].reason  # the printed report says why, not just 0 h
    printed = pipeline.report(day)
    assert reason and "bounds first" in printed and f"no network query: {reason}" in printed
    day = pipeline.decide(SCENARIOS["rest-day"], CPTS, pipeline.DEFAULT_DATE, 6, "grades", "manual")
    assert queried == [c.code for c in pipeline.planned_courses(typical)] and set(day.plan.values()) == {0}


@pytest.mark.parametrize("hours", ["0", "1", "6"])
def test_no_path_test_or_default_reduces_the_action_set_below_six_values(hours, capsys, tmp_path):
    assert ACTIONS == (0, 1, 2, 3, 4, 5)
    for args in [*(("--persona", n) for n in PERSONAS), *(("--scenario", n) for n in SCENARIOS)]:
        _, out, _ = run(capsys, *args, "--hours", hours, "--out", str(tmp_path))
        rows = eu_rows(out)
        assert rows and all([r[0] for r in rs] == list(ACTIONS) for rs in rows.values())
    for p in [*PERSONAS.values(), *SCENARIOS.values()]:
        day = pipeline.decide(p, CPTS, pipeline.DEFAULT_DATE, int(hours), p.lam, "manual")
        assert all(len(row) == 6 for row in day.p) and len(day.s) >= 6


def test_eval_readme_documents_the_commands_the_environment_variables_and_the_dry_run_output():
    text = (ROOT / "eval" / "README.md").read_text()
    for needle in ["python -m bsp_eval.demo --persona", "--persona struggling|typical|advanced", "--scenario rest-day",
                   "--hours", "--busy", "--out", "--date", "--lambda", "--live", 'pip install -e "eval[calendar]"',
                   "BSP_GOOGLE_CLIENT_SECRETS", "BSP_GOOGLE_CALENDAR_ID", "BSP_GOOGLE_ACCOUNT_EMAIL", "primary", "~/.config/bsp/token.json",
                   "~/.config/bsp/demo-state.json", "calendar.freebusy", "calendar.events",
                   "DRY RUN", "P(final>=t)", "DP plan:", "Greedy plan:", "EU difference", FREEBUSY_URL]:
        assert needle in text, needle


# --- #236: hardening of live mode ---------------------------------------------------------------------


def test_the_oauth_token_file_is_created_with_mode_0600_from_the_start(monkeypatch, tmp_path):
    fake_google_modules(monkeypatch, {})
    old_umask = os.umask(0)  # a permissive umask: only an explicit mode keeps the file private
    created: list[tuple[str, int]] = []
    real_open = os.open
    monkeypatch.setattr(os, "open", lambda path, flags, mode=0o777, **kw: created.append((str(path), mode))
                        or real_open(path, flags, mode, **kw))
    try:
        token = tmp_path / "cfg" / "token.json"  # the directory does not exist yet
        google_client.build_service("/x/client.json", token)
        state = tmp_path / "cfg" / "demo-state.json"
        google_client.save_state([{"event_id": "e1"}], state)
        token.chmod(0o644)  # a loose file left by an older run is narrowed on the next write
        google_client.build_service("/x/client.json", token)
    finally:
        os.umask(old_umask)
    assert (token.stat().st_mode & 0o777, state.stat().st_mode & 0o777) == (0o600, 0o600)
    assert (tmp_path / "cfg").stat().st_mode & 0o777 == 0o700
    assert [(Path(p).name, m) for p, m in created] == [("token.json", 0o600), ("demo-state.json", 0o600),
                                                       ("token.json", 0o600)]


def test_a_per_calendar_error_in_the_freebusy_reply_stops_the_run_with_a_clear_message(capsys, tmp_path, monkeypatch):
    service = FakeService(busy=[], errors={CALENDAR: [{"domain": "global", "reason": "notFound"}]})
    monkeypatch.setattr(google_client, "STATE_PATH", tmp_path / "demo-state.json")
    monkeypatch.setattr(google_client, "build_service", lambda secrets: service)
    monkeypatch.setenv("BSP_GOOGLE_CLIENT_SECRETS", str(tmp_path / "client.json"))
    monkeypatch.setenv("BSP_GOOGLE_CALENDAR_ID", CALENDAR)
    code, out, err = run(capsys, "--persona", "typical", "--live", "--hours", "4", "--out", str(tmp_path))
    assert code == 2 and "Hours budget" not in out
    assert err.startswith("error: ") and CALENDAR in err and "notFound" in err and "Nothing was written" in err
    assert [n for n, _ in service.log] == ["freebusy.query"]  # no event was written, no manual-hours fallback
    assert not (tmp_path / "demo-state.json").exists()


def test_a_failed_live_freebusy_call_falls_back_to_manual_hours_and_says_so_and_without_hours_stops(
        capsys, tmp_path, monkeypatch):
    service = FakeService(busy=[], fail=ConnectionError("network is down"))
    monkeypatch.setattr(google_client, "STATE_PATH", tmp_path / "demo-state.json")
    monkeypatch.setattr(google_client, "build_service", lambda secrets: service)
    monkeypatch.setenv("BSP_GOOGLE_CLIENT_SECRETS", str(tmp_path / "client.json"))
    monkeypatch.setenv("BSP_GOOGLE_CALENDAR_ID", CALENDAR)

    code, out, err = run(capsys, "--persona", "typical", "--live", "--hours", "3", "--out", str(tmp_path))
    assert code == 0
    assert "Hours budget H = 3 h, from manual hours (3 h" in out  # the source that set the budget
    assert "warning:" in err and "ConnectionError" in err and "--hours 3" in err
    names = [n for n, _ in service.log]
    assert names[0] == "freebusy.query" and "events.insert" in names  # the plan was still written
    assert not {"events.list", "events.get"} & set(names)

    service.log.clear()
    code, out, err = run(capsys, "--persona", "typical", "--live", "--out", str(tmp_path))
    assert code == 2 and err.startswith("error: ") and "--hours" in err and "Nothing was written" in err and "Hours budget" not in out
    assert [n for n, _ in service.log] == ["freebusy.query"]  # nothing was written


def test_live_without_date_plans_today_and_says_the_date_before_sending_any_request_and_dry_run_keeps_the_fixed_day(
        capsys, tmp_path, monkeypatch):
    today = dt.date(2026, 12, 2)
    monkeypatch.setattr(demo, "_today", lambda: today)
    service = FakeService(busy=[])
    said_before_build: list[str] = []

    def build(secrets):  # runs before the first request: what was printed by now
        said_before_build.append(capsys.readouterr().out)
        return service

    monkeypatch.setattr(google_client, "STATE_PATH", tmp_path / "demo-state.json")
    monkeypatch.setattr(google_client, "build_service", build)
    monkeypatch.setenv("BSP_GOOGLE_CLIENT_SECRETS", str(tmp_path / "client.json"))
    monkeypatch.setenv("BSP_GOOGLE_CALENDAR_ID", CALENDAR)
    code, out, _ = run(capsys, "--persona", "typical", "--live", "--out", str(tmp_path))
    assert code == 0 and service.log[0][0] == "freebusy.query"
    assert "2026-12-02" in said_before_build[0] and "today" in said_before_build[0]
    assert f"planned day: {today}" in out and service.log[0][1]["body"]["timeMin"].startswith("2026-12-02")

    service.log.clear()  # an explicit --date wins and is said to come from --date
    said_before_build.clear()
    run(capsys, "--persona", "typical", "--live", "--date", "2026-12-09", "--out", str(tmp_path))
    assert "2026-12-09" in said_before_build[0] and "--date" in said_before_build[0]
    assert service.log[0][1]["body"]["timeMin"].startswith("2026-12-09")

    _, out, _ = run(capsys, "--persona", "typical", "--out", str(tmp_path))  # dry-run: still the fixed day
    assert f"planned day: {pipeline.DEFAULT_DATE}" in out and "2026-12-02" not in out


def test_readme_states_that_the_three_lambda_presets_give_the_same_plan_for_all_three_personas_and_it_is_true(
        capsys, tmp_path):
    """Measured at 0.5 / 1 / 2 (#286) on the committed course_relative tables: every persona keeps one plan."""
    totals = {}
    for name in PERSONAS:
        plans = [dp_plan(run(capsys, "--persona", name, "--lambda", lam, "--out", str(tmp_path))[1])
                 for lam in ("grades", "balanced", "wellbeing")]
        totals[name] = [sum(p.values()) for p in plans]
        assert plans[0] == plans[1] == plans[2], name
    assert totals == {"struggling": [6, 6, 6], "typical": [5, 5, 5], "advanced": [2, 2, 2]}
    day = pipeline.decide(SCENARIOS["rest-day"], CPTS, pipeline.DEFAULT_DATE, 6, "balanced", "manual")
    assert all(b is not None for b in day.bounds) and set(day.plan.values()) == {0}  # bounds, not the EU
    text = " ".join((ROOT / "eval" / "README.md").read_text().split())
    assert "the three lambda presets give the same plan for all three personas" in text
    assert "rest-day scenario comes from the bounds" in text


def test_a_calendar_missing_from_the_freebusy_reply_stops_the_run_instead_of_reading_as_free_all_day(
        capsys, tmp_path, monkeypatch):
    service = FakeService(busy=[])
    reply_for = service.freebusy

    def freebusy():  # Google's reply leaves out the test calendar
        q = reply_for().query
        return types.SimpleNamespace(query=lambda body: types.SimpleNamespace(execute=lambda: {
            "calendars": {k: v for k, v in q(body).execute()["calendars"].items() if k != CALENDAR}}))

    service.freebusy = freebusy
    monkeypatch.setattr(google_client, "STATE_PATH", tmp_path / "demo-state.json")
    monkeypatch.setattr(google_client, "build_service", lambda secrets: service)
    monkeypatch.setenv("BSP_GOOGLE_CLIENT_SECRETS", str(tmp_path / "client.json"))
    monkeypatch.setenv("BSP_GOOGLE_CALENDAR_ID", CALENDAR)
    code, out, err = run(capsys, "--persona", "typical", "--live", "--hours", "4", "--out", str(tmp_path))
    assert code == 2 and "Hours budget" not in out
    assert CALENDAR in err and "no entry" in err and "Nothing was written" in err
    assert [n for n, _ in service.log] == ["freebusy.query"] and not (tmp_path / "demo-state.json").exists()


def test_live_for_today_starts_the_window_at_the_next_whole_hour_and_stops_when_no_whole_hour_is_left(
        capsys, tmp_path, monkeypatch):
    def clock(hour: int, minute: int):
        monkeypatch.setattr(demo, "_now", lambda: dt.datetime(2026, 12, 2, hour, minute, tzinfo=ZoneInfo(DEFAULT_TZ)))

    service = FakeService(busy=[])
    builds: list[int] = []
    monkeypatch.setattr(demo, "_today", lambda: dt.date(2026, 12, 2))
    monkeypatch.setattr(google_client, "STATE_PATH", tmp_path / "demo-state.json")
    monkeypatch.setattr(google_client, "build_service", lambda secrets: builds.append(1) or service)
    monkeypatch.setenv("BSP_GOOGLE_CLIENT_SECRETS", str(tmp_path / "client.json"))
    monkeypatch.setenv("BSP_GOOGLE_CALENDAR_ID", CALENDAR)

    def starts() -> list[str]:  # the start of every event the run wrote
        return [kw["body"]["start"]["dateTime"] for n, kw in service.log if n == "events.insert"]

    clock(14, 20)  # 14:20 rounds up to 15:00: nothing may start before then
    code, out, _ = run(capsys, "--persona", "typical", "--live", "--hours", "4", "--out", str(tmp_path))
    assert code == 0 and "window starts at 15:00" in out
    assert service.log[0][1]["body"]["timeMin"].startswith("2026-12-02T15:00")
    assert starts() and min(starts()) >= "2026-12-02T15:00"

    service.log.clear()
    clock(15, 0)  # exactly on the hour: not rounded up further
    run(capsys, "--persona", "typical", "--live", "--out", str(tmp_path))
    assert service.log[0][1]["body"]["timeMin"].startswith("2026-12-02T15:00")

    service.log.clear()
    clock(6, 5)  # before the window opens: the usual 08:00 start
    run(capsys, "--persona", "typical", "--live", "--out", str(tmp_path))
    assert service.log[0][1]["body"]["timeMin"].startswith("2026-12-02T08:00")

    service.log.clear()  # an explicit date other than today is unchanged, whatever the clock says
    clock(14, 20)
    run(capsys, "--persona", "typical", "--live", "--date", "2026-12-09", "--out", str(tmp_path))
    assert service.log[0][1]["body"]["timeMin"].startswith("2026-12-09T08:00")

    service.log.clear()
    builds.clear()
    clock(21, 10)  # rounds up to 22:00: no whole hour is left before the window closes
    code, out, err = run(capsys, "--persona", "typical", "--live", "--out", str(tmp_path))
    assert code == 2 and "whole hour" in err and "Nothing was written" in err
    assert service.log == [] and builds == []  # no sign-in, no request


@pytest.mark.parametrize("account, calendar, refused", [
    (None, "primary", True),
    ("student@gmail.com", "student@gmail.com", True),
    ("Student@Gmail.com", " student@gmail.COM ", True),
    ("student@gmail.com", CALENDAR, False),
    ("student@gmail.com", "other@gmail.com", False),
    (None, "student@gmail.com", False),  # not caught: without the variable the account's address is unknown
])
def test_live_refuses_the_primary_calendar_under_either_name_when_the_account_email_is_known(
        account, calendar, refused, capsys, monkeypatch):
    monkeypatch.setenv("BSP_GOOGLE_CLIENT_SECRETS", "/x/client.json")
    monkeypatch.setenv("BSP_GOOGLE_CALENDAR_ID", calendar)
    if account:
        monkeypatch.setenv("BSP_GOOGLE_ACCOUNT_EMAIL", account)
    monkeypatch.setattr(google_client, "build_service", lambda *a: pytest.fail("reached Google"))
    if refused:
        code, out, err = run(capsys, "--persona", "typical", "--live")
        assert code == 2 and "primary calendar" in err and out == ""
    else:
        assert google_client.live_config(os.environ) == ("/x/client.json", calendar)


# --- #246: any named scenario, so the video shows every action -----------------------------------------


@functools.cache
def cached(*args: str) -> tuple[str, str]:
    """(stdout, the .ics text or "") of one dry-run command, run once per test session."""
    with tempfile.TemporaryDirectory() as out_dir, contextlib.redirect_stdout(io.StringIO()) as buf:
        assert demo.main([*args, "--out", out_dir]) == 0
        files = list(Path(out_dir).glob("*.ics"))
        return buf.getvalue(), files[0].read_text() if files else ""


def video_commands() -> list[list[str]]:
    """The commands of the README's "Video sequence" block as argument lists, without `--out`."""
    block = (ROOT / "eval" / "README.md").read_text().split("## Video sequence")[1].split("```sh")[1].split("```")[0]
    cmds = [shlex.split(x.split("#")[0])[3:] for x in block.splitlines() if x.startswith("python -m bsp_eval.demo")]
    return [c[:c.index("--out")] + c[c.index("--out") + 2:] if "--out" in c else c for c in cmds]


def ics_hours(ics: str) -> dict[str, float]:
    """Course -> hours written to the .ics, from each event's SUMMARY, DTSTART and DTEND."""
    hours: dict[str, float] = {}
    for ev in ics.split("BEGIN:VEVENT")[1:]:
        f = {k: v for k, _, v in (line.partition(":") for line in ev.replace("\r\n ", "").splitlines())}
        t = [dt.datetime.strptime(f[k], "%Y%m%dT%H%M%SZ") for k in ("DTSTART", "DTEND")]
        course = f["SUMMARY"].split(":")[0]
        hours[course] = hours.get(course, 0) + (t[1] - t[0]).total_seconds() / 3600
    return hours


def normalized(out: str, label: str) -> str:
    """The output with the .ics path and the installed tz database's UTC offsets replaced."""
    out = re.sub(r"^Wrote .*$", f"Wrote <OUT>/bsp-{label}-2026-12-07.ics", out, flags=re.MULTILINE)
    return re.sub(r'[+-]\d\d:\d\d(?=")', "<offset>", out)


def test_scenario_accepts_every_scenario_name_and_list_scenarios_prints_them_one_line_each(capsys):
    names = {s.name: s.what for s in build_scenarios()}  # includes rest-day
    assert len(names) == 46 and set(SCENARIOS) <= set(names) and "far-below-grades" in names
    code, out, _ = run(capsys, "--list-scenarios")
    assert code == 0
    lines = out.splitlines()
    assert sorted(lines) == sorted(f"{n} \u2014 {what}" for n, what in names.items())
    for name in names:  # every name parses; a mistyped one is refused
        assert demo._args(["--scenario", name]).scenario == name
    with pytest.raises(SystemExit):
        demo._args(["--scenario", "no-such-scenario"])
    assert dp_plan(cached("--scenario", "persona-typical")[0]) == dp_plan(cached("--persona", "typical")[0])


def test_a_5_hour_day_gives_a_mandatory_opaque_block_in_the_log_and_the_ics():
    for args in (("--scenario", "days-left-struggling-le2"), ("--scenario", "days-left-struggling-gt7", "--lambda", "grades")):
        out, ics = cached(*args)
        assert dp_plan(out) == {"MATH 100": 5}
        event = out.split('"summary": "MATH 100: 5 h study (mandatory)"')[1].split("\n}")[0]  # that event's body
        assert '"transparency": "opaque"' in event
        assert "SUMMARY:MATH 100: 5 h study (mandatory)" in ics and "TRANSP:OPAQUE" in ics
        assert ics_hours(ics) == {"MATH 100": 5}


def test_a_rest_day_chosen_by_expected_utility_says_so_and_far_below_at_well_being_first_now_gets_3_h():
    """Measured at 0.5 / 1 / 2 (#286): far-below-wellbeing plans 3 h (it rested at lambda 20, #269), so the EU rest day
    is shown by the unreachable-in-network scenario, whose network query gives P = 0 at every hour."""
    assert dp_plan(cached("--scenario", "far-below-wellbeing")[0]) == {"MATH 100": 3}
    out, ics = cached("--scenario", "unreachable-in-network-wellbeing")
    assert dp_plan(out) == {"MATH 100": 0} and not ics
    assert "Rest day produced by expected utility: the network was asked about MATH 100" in out
    assert "bounds first" not in out and "produced by bounds" not in out  # the network was queried, nothing settled it
    assert [h for h, *_ in eu_rows(out)["MATH 100"]] == list(ACTIONS)  # a real EU table, all six actions
    assert printed_requests(out) == [("POST", FREEBUSY_URL)]  # nothing to write on an empty calendar
    assert "produced by the hours budget" in cached("--scenario", "unreachable-in-network-wellbeing", "--hours", "0")[0]
    bounds_out, _ = cached("--scenario", "rest-day")  # the other kind of rest day says it is bounds, with reasons
    assert "Rest day produced by bounds: every course was settled before any inference" in bounds_out
    assert "already locked in" in bounds_out and "out of reach" in bounds_out


def test_readme_sequence_of_at_most_four_commands_shows_every_action_a_multi_course_day_and_a_rest_day():
    cmds = video_commands()
    assert 1 <= len(cmds) <= 4
    plans, written = [], set()
    for args in cmds:
        out, ics = cached(*args)
        plans.append(dp_plan(out))
        hours = ics_hours(ics)
        assert all(hours[c] == h for c, h in plans[-1].items() if h)  # every planned hour is on the calendar
        written |= {h for h in plans[-1].values() if h}
    assert {h for p in plans for h in p.values()} == set(ACTIONS) and written == set(ACTIONS) - {0}
    assert any(len(set(p.values())) >= 3 for p in plans)  # a multi-course day with different hours per course
    assert any(set(p.values()) == {0} for p in plans)  # a rest day
    assert "(mandatory)" in "".join(cached(*a)[1] for a in cmds)


def test_every_plan_in_the_sequence_is_the_models_own_choice_and_no_flag_overrides_the_plan(capsys, monkeypatch):
    monkeypatch.setenv("COLUMNS", "300")  # so --help does not wrap an option name
    scenarios = {s.name: s for s in build_scenarios()}
    for args in video_commands():
        assert args[0] == "--scenario" and set(args[2:]) <= {"--lambda", "grades", "balanced", "wellbeing"}
        persona = scenarios[args[1]].persona
        persona = replace(persona, lam=args[args.index("--lambda") + 1]) if "--lambda" in args else persona
        assert dp_plan(cached(*args)[0]) == plan_day(persona, CPTS).plan
    with pytest.raises(SystemExit):
        demo._args(["--help"])
    flags = set(re.findall(r"--[a-z-]+", capsys.readouterr().out))
    assert flags == {"--help", "--persona", "--scenario", "--list-scenarios", "--hours", "--busy", "--out", "--date",
                     "--lambda", "--live"}  # nothing that names hours per course


@pytest.mark.parametrize("label, args", [("typical", ("--persona", "typical")), ("rest-day", ("--scenario", "rest-day"))])
def test_persona_and_rest_day_output_stay_identical_to_main_apart_from_the_rest_reason_line(label, args):
    kind = "persona" if args[0] == "--persona" else "scenario"
    got = normalized(cached(*args)[0], label)
    if label == "rest-day":  # the one line this issue adds: why the day is a rest day
        got = "".join(x for x in got.splitlines(keepends=True) if not x.startswith("Rest day produced by"))
    assert got == (Path(__file__).parent / "expected" / f"demo-{kind}-{label}.txt").read_text()


# --- issue #250: a grade on a bin edge lands in the bin the edge opens ---

PCT_BIN_CASES = json.loads((ROOT / "shared" / "fixtures" / "pct-bin-edges.json").read_text())["cases"]


@pytest.mark.parametrize("case", PCT_BIN_CASES, ids=lambda c: c["name"])
def test_issue_250_pct_bin_matches_the_shared_edge_table_that_extension_evidence_test_also_reads(case):
    assert pipeline.pct_bin(case["score"]) == case["bin"]


def test_issue_250_three_items_at_72_percent_give_the_72_75_bin_though_the_mean_is_71_99999999999997():
    share = 0.2  # three items worth 20% each, each scored 72%, summed and divided the way courseStanding does
    graded = earned = 0.0
    for _ in range(3):
        graded += share
        earned += share * 0.72
    current = earned / graded
    assert current * 100 < 72  # the float error this guards against
    assert pipeline.pct_bin(current) == "72-75"


def test_issue_272_q34_days_left_for_stress_is_the_nearest_exam_of_any_course_planned_or_not():
    """Mirrors extension/src/planner/planDay.test.ts (Q34): a course the planner leaves out still sets Days left."""
    cpts = CPTS
    persona = PERSONAS["typical"]
    first = persona.courses[0]
    assert first.exam_in_days >= 3  # so a nearer exam is a different Days left state
    tomorrow = replace(first, code="ANTH 100", exam_in_days=1)
    state = lambda courses: pipeline.stress_evidence(replace(persona, courses=courses), pipeline.planned_courses(persona), cpts)["days_left"]
    base = pipeline.days_left_state(min(c.exam_in_days for c in persona.courses))
    assert state(persona.courses) == base
    assert state((*persona.courses, tomorrow)) == "le2"
    # An exam today or earlier is not ahead, and an exam beyond the 14 day horizon is not planned but would still count.
    assert state((*persona.courses, replace(first, code="ANTH 200", exam_in_days=0))) == base
    far = replace(persona, courses=(replace(first, exam_in_days=20),))
    assert pipeline.stress_evidence(far, [], cpts)["days_left"] == "gt7"
