"""Live mode of the demo: send the dry-run's request descriptions to the Google Calendar API.

Privacy (CLAUDE.md rule 1, design-v3 "Calendar"): the only scopes are calendar.freebusy and
calendar.events; free/busy returns busy times only; events are inserted, patched or deleted only
by the ids this planner stored in its own state file when it created them. events.list and
events.get are never called, so nothing the planner did not write is read or touched. The token
cache and the state file live under ~/.config/bsp/, outside the repo; credentials are never
committed. The Google libraries are the optional extra `eval[calendar]`, imported only when a
live service is built, so the dry-run and CI need none of them.

Request shapes: Google Calendar API v3 reference (Freebusy: query; Events: insert, patch, delete).
"""

from __future__ import annotations

import json
import os
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

SCOPES = (
    "https://www.googleapis.com/auth/calendar.freebusy",
    "https://www.googleapis.com/auth/calendar.events",
)
CONFIG_DIR = Path.home() / ".config" / "bsp"
TOKEN_PATH = CONFIG_DIR / "token.json"
STATE_PATH = CONFIG_DIR / "demo-state.json"
GONE = (404, 410)  # Google no longer knows the id: the student deleted the block


class LiveConfigError(ValueError):
    """The environment does not allow a live run."""


class FreeBusyError(RuntimeError):
    """Google answered the free/busy query but could not read one of the calendars asked."""


def refuse_primary(calendar_id: str, account_email: str | None) -> None:
    """Refuse the account's primary calendar: the literal 'primary', or an id equal to its email address.

    Honest limit: Google gives no way to ask for the account's email without another scope or call,
    so the email comes from BSP_GOOGLE_ACCOUNT_EMAIL or from an id token on the credentials (present
    only if the token was issued with an identity scope, which this demo does not ask for). Without
    either, an id that is the account's email address is not caught.
    """
    cid = calendar_id.strip().lower()
    if cid == "primary" or (account_email and cid == account_email.strip().lower()):
        raise LiveConfigError(f"BSP_GOOGLE_CALENDAR_ID is {calendar_id.strip()!r}, the account's primary calendar; "
                              "--live writes only to a dedicated test calendar, so give that calendar's id")


def live_config(env: Mapping[str, str] = os.environ) -> tuple[str, str]:
    """(client secrets path, calendar id) from BSP_GOOGLE_CLIENT_SECRETS and BSP_GOOGLE_CALENDAR_ID.

    Refuses when either is missing, and refuses the primary calendar (see refuse_primary): the demo
    writes only to a dedicated test calendar. The optional BSP_GOOGLE_ACCOUNT_EMAIL names the
    account's email address so that an id equal to it is refused too.
    """
    secrets, calendar = env.get("BSP_GOOGLE_CLIENT_SECRETS"), env.get("BSP_GOOGLE_CALENDAR_ID")
    missing = [n for n, v in (("BSP_GOOGLE_CLIENT_SECRETS", secrets), ("BSP_GOOGLE_CALENDAR_ID", calendar)) if not v]
    if missing:
        raise LiveConfigError(f"--live needs {' and '.join(missing)} set; nothing was sent")
    refuse_primary(calendar, env.get("BSP_GOOGLE_ACCOUNT_EMAIL"))
    return secrets, calendar


def _write_private(path: Path, text: str) -> None:
    """Write `text` to `path` readable by the owner only, from the first byte.

    The file is created with mode 0600 (never world-readable even briefly; an existing file is
    narrowed to 0600 too) and a missing parent directory is created with mode 0700.
    """
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        os.fchmod(f.fileno(), 0o600)
        f.write(text)


def build_service(secrets: str, token_path: Path = TOKEN_PATH, calendar_id: str | None = None) -> Any:
    """An authorised Calendar v3 service with exactly SCOPES, the token cached at token_path.

    With `calendar_id`, refuses it when it equals the email in the credentials' id token, if there is one.

    Returns googleapiclient's Resource; typed Any because the library is an optional extra.
    """
    try:
        from google.auth.transport.requests import Request
        from google.oauth2.credentials import Credentials
        from google_auth_oauthlib.flow import InstalledAppFlow
        from googleapiclient.discovery import build
    except ImportError as e:
        raise LiveConfigError('--live needs the Google client libraries: pip install -e "eval[calendar]"') from e
    creds = Credentials.from_authorized_user_file(str(token_path), list(SCOPES)) if token_path.exists() else None
    if creds and creds.expired and creds.refresh_token:
        creds.refresh(Request())
    if not creds or not creds.valid:
        creds = InstalledAppFlow.from_client_secrets_file(secrets, list(SCOPES)).run_local_server(port=0)
    _write_private(token_path, creds.to_json())
    id_token = getattr(creds, "id_token", None)
    if calendar_id:
        refuse_primary(calendar_id, id_token.get("email") if isinstance(id_token, dict) else None)
    return build("calendar", "v3", credentials=creds, cache_discovery=False)


def load_state(path: Path = STATE_PATH) -> list[dict[str, Any]]:
    """The planner's own event records. A record without an event id is dropped (never sent)."""
    if not path.exists():
        return []
    return [r for r in json.loads(path.read_text()) if r.get("event_id")]


def save_state(records: Sequence[Mapping[str, Any]], path: Path = STATE_PATH) -> None:
    _write_private(path, json.dumps(list(records), indent=2))


def query_busy(service: Any, request: Mapping[str, Any]) -> list[dict[str, str]]:
    """Send the freeBusy query; return the busy intervals of every calendar asked, merged.

    Raises FreeBusyError naming the calendar when the reply carries `errors` for it (a mistyped id,
    or a calendar the account cannot read): that is not "free all day".
    """
    reply = service.freebusy().query(body=request["body"]).execute()
    for cal_id, cal in reply.get("calendars", {}).items():
        if cal.get("errors"):
            reasons = ", ".join(str(e.get("reason", e)) for e in cal["errors"])
            raise FreeBusyError(f"Google could not read calendar {cal_id!r} ({reasons}); check the calendar id "
                                "and that this account can see it. Nothing was sent")
    return [b for cal in reply.get("calendars", {}).values() for b in cal.get("busy", [])]


def _gone(e: Exception) -> bool:
    return getattr(getattr(e, "resp", None), "status", None) in GONE


def execute(service: Any, calendar_id: str, requests: Sequence[Mapping[str, Any]],
            state: Sequence[Mapping[str, Any]], state_path: Path | None = None) -> list[dict[str, Any]]:
    """Send the inserts, patches and deletes from sync_requests; return the new state.

    A PATCH or DELETE whose id is not in `state` is refused before anything is sent. An id Google
    no longer knows (404 or 410) is dropped from the state; for a PATCH the block is inserted again.
    With `state_path`, the state is saved there even when a request fails part way, so no created
    event is ever forgotten.
    """
    records = {r["event_id"]: dict(r) for r in state}
    for req in requests:
        if req["method"] in ("PATCH", "DELETE") and req["record"]["event_id"] not in records:
            raise ValueError(f"refusing {req['method']} {req['url']}: not an id in the planner's state file")
    events = service.events()
    try:
        _send(events, calendar_id, requests, records)
    finally:
        if state_path is not None:
            save_state(list(records.values()), state_path)
    return list(records.values())


def _send(events: Any, calendar_id: str, requests: Sequence[Mapping[str, Any]], records: dict[str, dict]) -> None:
    for req in requests:
        rec, method = dict(req["record"]), req["method"]
        try:
            if method == "DELETE":
                events.delete(calendarId=calendar_id, eventId=rec["event_id"]).execute()
            elif method == "PATCH":
                events.patch(calendarId=calendar_id, eventId=rec["event_id"], body=req["body"]).execute()
            elif method == "POST":
                rec["event_id"] = events.insert(calendarId=calendar_id, body=req["body"]).execute()["id"]
            else:
                raise ValueError(f"unexpected request method {method}")
        except Exception as e:
            if method == "POST" or not _gone(e):
                raise
            records.pop(rec["event_id"], None)
            if method == "PATCH":
                rec["event_id"] = events.insert(calendarId=calendar_id, body=req["body"]).execute()["id"]
            else:
                continue
        if method == "DELETE":
            records.pop(rec["event_id"], None)
        else:
            records[rec["event_id"]] = rec
