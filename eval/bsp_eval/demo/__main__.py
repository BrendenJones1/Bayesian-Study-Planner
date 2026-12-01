"""`python -m bsp_eval.demo`: the v3 demo on a simulated student (docs/design-v3.md, "Python demo pipeline").

Dry-run by default: prints the EU table, the DP and greedy plans and every Google Calendar API request
it would send, writes an .ics of the plan, and sends nothing. `--live` sends the same requests to a
dedicated test calendar (see eval/README.md).
"""

from __future__ import annotations

import argparse
import datetime as dt
import os
import sys
from collections.abc import Sequence
from pathlib import Path
from zoneinfo import ZoneInfo

from bsp_priors.constants_v3 import LAMBDA_PRESETS

from bsp_eval.demo import google_client
from bsp_eval.demo.calendar import (
    DEFAULT_TZ,
    WINDOW_START,
    freebusy_request,
    plan_to_events,
    sync_requests,
    window_start_from,
)
from bsp_eval.demo.ics import to_ics
from bsp_eval.demo.pipeline import (
    CPTS_PATH,
    DEFAULT_DATE,
    budget,
    decide,
    format_request,
    parse_busy,
    persona_busy,
    report,
    stored_records,
)
from bsp_eval.network_v3 import load_cpts
from bsp_eval.personas import PERSONAS, SCENARIOS, Persona
from bsp_eval.scenarios import build_scenarios

DRY_RUN_CALENDAR = "test-calendar"  # stands in for BSP_GOOGLE_CALENDAR_ID in a dry run when it is not set


def _today() -> dt.date:
    return dt.date.today()


def _now() -> dt.datetime:
    return dt.datetime.now(ZoneInfo(DEFAULT_TZ))


def _args(argv: Sequence[str] | None) -> argparse.Namespace:
    ap = argparse.ArgumentParser(prog="python -m bsp_eval.demo", description=__doc__.splitlines()[0])
    who = ap.add_mutually_exclusive_group()
    who.add_argument("--persona", choices=sorted(PERSONAS), help="which simulated student")
    who.add_argument("--scenario", choices=sorted(_scenarios()), metavar="NAME",
                     help="a named scenario instead of a persona (see --list-scenarios)")
    who.add_argument("--list-scenarios", action="store_true", help="print every scenario name and exit")
    ap.add_argument("--hours", type=int, help="manual hours budget, used when there is no free/busy data")
    ap.add_argument("--busy", help="busy intervals (inline JSON or a JSON file) to compute H from")
    ap.add_argument("--out", type=Path, default=Path("."), help="directory for the .ics file (default: .)")
    ap.add_argument("--date", type=dt.date.fromisoformat,
                    help=f"the planned day, YYYY-MM-DD (default: {DEFAULT_DATE}, fixed so the output is "
                         "reproducible; with --live, today's local date)")
    ap.add_argument("--lambda", dest="lam", choices=list(LAMBDA_PRESETS), help="override the persona's setting")
    ap.add_argument("--live", action="store_true", help="send the requests to Google (needs the env variables)")
    a = ap.parse_args(argv)
    if not (a.persona or a.scenario or a.list_scenarios):
        ap.error("one of --persona, --scenario or --list-scenarios is required")
    return a


def _scenarios() -> dict[str, tuple[str, Persona]]:
    """Every name --scenario accepts -> (what it is, the persona): `rest-day` and each scenario of
    `bsp_eval.scenarios.build_scenarios()`. The persona carries its own lambda preset."""
    out = {n: (p.description, p) for n, p in SCENARIOS.items()}
    return out | {s.name: (s.what, s.persona) for s in build_scenarios()}


def main(argv: Sequence[str] | None = None) -> int:
    a = _args(argv)
    if a.list_scenarios:
        for name, (what, _) in _scenarios().items():
            print(f"{name} \u2014 {what}")
        return 0
    persona = PERSONAS[a.persona] if a.persona else _scenarios()[a.scenario][1]
    label = a.persona or a.scenario  # names the .ics: scenarios share personas, so the persona's name would collide
    picked = a.date is not None
    a.date = a.date or (_today() if a.live else DEFAULT_DATE)
    start = WINDOW_START
    if a.live:
        try:
            secrets, calendar_id = google_client.live_config(os.environ)
            print(f"LIVE: planning {a.date} ({'from --date' if picked else 'today, local date'}); "
                  "nothing has been sent yet")
            if a.date == _today():  # for today the window starts at the next whole hour, never in the past
                start = window_start_from(a.date, _now())
                if start is None:
                    print("error: less than one whole hour of today's study window is left; plan another day "
                          "with --date. Nothing was written", file=sys.stderr)
                    return 2
                print(f"Today's study window starts at {start:%H:%M}: the next whole hour, or {WINDOW_START:%H:%M} "
                      "if later.")
            service = google_client.build_service(secrets)
        except google_client.LiveConfigError as e:
            print(f"error: {e}", file=sys.stderr)
            return 2
        state = google_client.load_state(google_client.STATE_PATH)
        stored = [r for r in state if r["date"] == a.date.isoformat()]
    else:
        calendar_id = os.environ.get("BSP_GOOGLE_CALENDAR_ID") or DRY_RUN_CALENDAR
        stored = stored_records(persona, a.date)
    freebusy = freebusy_request(a.date, ("primary", calendar_id), start=start)

    # Busy intervals: the live freeBusy reply; else --busy; else none if --hours is given; else the persona's.
    if a.live:
        try:
            busy = google_client.query_busy(service, freebusy)
        except google_client.FreeBusyError as e:  # a configuration mistake: falling back would hide it
            print(f"error: {e}", file=sys.stderr)
            return 2
        except Exception as e:  # noqa: BLE001 - any failure of the call itself (network, auth, quota)
            if a.hours is None:
                print(f"error: the live free/busy call failed ({type(e).__name__}: {e}); pass --hours N to plan "
                      "with a manual budget instead. Nothing was written", file=sys.stderr)
                return 2
            print(f"warning: the live free/busy call failed ({type(e).__name__}: {e}); the budget comes from "
                  f"--hours {a.hours} instead", file=sys.stderr)
            busy = None
    elif a.busy:
        busy = parse_busy(a.busy)
    else:
        busy = persona_busy(persona, a.date) if a.hours is None and persona.busy else None
    H, free, source = budget(a.date, busy, persona.hours if a.hours is None else a.hours, stored,
                         start=start)
    day = decide(persona, load_cpts(CPTS_PATH), a.date, H, a.lam or persona.lam, source)
    requests = [freebusy, *sync_requests(day.plan, free, a.date, stored, calendar_id=calendar_id)]

    print(report(day), end="\n\n")
    print("LIVE: sending these Google Calendar API requests:" if a.live
          else "DRY RUN: the Google Calendar API requests --live would send (nothing is sent):")
    for req in requests:
        print(format_request(req))
    if a.live:
        google_client.execute(service, calendar_id, requests[1:], state, google_client.STATE_PATH)
        print(f"Sent {len(requests)} requests; event ids saved to {google_client.STATE_PATH}")
        return 0
    ics = to_ics(plan_to_events(day.plan, free, a.date))
    if not ics:
        print("Rest day: every course is at 0 h, so no .ics file is written.")
        return 0
    a.out.mkdir(parents=True, exist_ok=True)
    path = a.out / f"bsp-{label}-{a.date}.ics"
    path.write_text(ics)
    print(f"Wrote {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
