import type { OwnBlock } from "../storage/db";

/**
 * Study blocks on Google Calendar. A port of eval/bsp_eval/demo/calendar.py (`place`, `title`, `plan_to_events`,
 * `sync_requests`); docs/design-v3.md, "Calendar". Privacy rule 1: the planner only creates events, and only patches
 * or deletes events whose id it stored in `own_block`. It never lists or reads events, so this directory builds no request
 * that reads the calendar's events or its calendar list. Titles carry a course code and hours only.
 */

export const EVENTS_SCOPE = "https://www.googleapis.com/auth/calendar.events";
/** Host permission for the events endpoint of the student's primary calendar (create, patch, delete of the planner's own blocks). */
export const EVENTS_HOST = "https://www.googleapis.com/calendar/v3/calendars/primary/events*";
export const DEFAULT_TZ = "America/Vancouver";
const API = "https://www.googleapis.com/calendar/v3";
const HOUR = 3_600_000;

type Interval = readonly [number, number];
/** Hours per course for one day, each in A = {0, 1, 2, 3, 4, 5}. Course order is plan order. */
export type Plan = Readonly<Record<string, number>>;

export interface CalendarEvent {
  summary: string;
  start: { dateTime: string; timeZone: string };
  end: { dateTime: string; timeZone: string };
  transparency: "opaque" | "transparent";
}

/** The state entry a request leaves behind. `eventId` is null for a POST until Google returns one. */
export type PendingBlock = Omit<OwnBlock, "eventId"> & { eventId: string | null };

export interface SyncRequest {
  method: "POST" | "PATCH" | "DELETE";
  url: string;
  body: CalendarEvent | null;
  /** The `own_block` entry to keep; for a DELETE, the one to drop. */
  record: PendingBlock;
}

interface Block {
  course: string;
  start: number;
  end: number;
  hoursAction: number;
}

/** Thrown when the plan needs more whole hours than the free blocks hold (budgetHours should prevent it). */
export class InsufficientFreeTime extends Error {}

/** Course code and hours only (privacy rule 1). */
export function title(course: string, pieceHours: number, hoursAction: number): string {
  if (hoursAction === 1) return `${course}: 1 h review`;
  const text = `${course}: ${pieceHours} h study`;
  return hoursAction === 5 ? `${text} (mandatory)` : text;
}

// --- time zones: instants are ms; a day is a local date "YYYY-MM-DD" in `tz` ---------------------------------------

/** Offset of `tz` from UTC at instant `ms`, in ms. */
function offsetMs(ms: number, tz: string): number {
  const parts = Object.fromEntries(
    new Intl.DateTimeFormat("en-US", {
      timeZone: tz, hourCycle: "h23", year: "numeric", month: "2-digit", day: "2-digit",
      hour: "2-digit", minute: "2-digit", second: "2-digit",
    }).formatToParts(new Date(ms)).map((p) => [p.type, Number(p.value)]),
  );
  const wall = Date.UTC(parts.year, parts.month - 1, parts.day, parts.hour, parts.minute, parts.second);
  return wall - Math.floor(ms / 1000) * 1000;
}

/** Local midnight at the start of `date` in `tz`, as an instant. */
function midnight(date: string, tz: string): number {
  const [y, m, d] = date.split("-").map(Number);
  const wall = Date.UTC(y, m - 1, d);
  return wall - offsetMs(wall - offsetMs(wall, tz), tz);
}

function nextDay(date: string): string {
  const [y, m, d] = date.split("-").map(Number);
  return new Date(Date.UTC(y, m - 1, d + 1)).toISOString().slice(0, 10);
}

/**
 * ISO 8601 with the offset of `tz`, like Python's `isoformat()`: 2026-12-02T08:00:00-08:00.
 *
 * Events are sent as instants with an explicit offset, not as bare wall-clock times that Google would resolve with its
 * own time zone database. Free/busy reports free time as instants, and the planner places blocks inside those
 * instants. An offset computed here always names the same instant as the free block, so a block can never land
 * outside free time, even when this runtime's tz database disagrees with Google's about a zone's current rules
 * (for example America/Vancouver after the 2026 change). Only the label in the calendar UI could differ, not the time.
 */
function iso(ms: number, tz: string): string {
  const off = offsetMs(ms, tz);
  const abs = Math.abs(off) / 60_000;
  const hh = String(Math.floor(abs / 60)).padStart(2, "0");
  const mm = String(abs % 60).padStart(2, "0");
  return `${new Date(ms + off).toISOString().slice(0, 19)}${off < 0 ? "-" : "+"}${hh}:${mm}`;
}

// --- placement -----------------------------------------------------------------------------------------------------

function checkPlan(plan: Plan): void {
  for (const [course, h] of Object.entries(plan)) {
    if (!Number.isInteger(h) || h < 0 || h > 5) throw new Error(`${course}: hours must be a whole number 0 to 5, got ${h}`);
  }
}

/** Free blocks clipped to `date` in `tz`, in time order. */
function onDay(free: readonly Interval[], date: string, tz: string): Interval[] {
  const lo = midnight(date, tz);
  const hi = midnight(nextDay(date), tz);
  return free
    .map(([s, e]) => [Math.max(s, lo), Math.min(e, hi)] as const)
    .filter(([s, e]) => s < e)
    .sort((a, b) => a[0] - b[0] || a[1] - b[1]);
}

/**
 * Deterministic placement in whole hours, in time order. Courses go in plan order. A course takes the earliest free
 * block that still holds all its hours; when none does, it is split across free blocks in time order, each piece at
 * least 1 h. Each block fills from its start, so pieces never overlap.
 */
function place(plan: Plan, free: readonly Interval[]): Block[] {
  checkPlan(plan);
  const cursors = free.map(([s, e]) => ({ s, e }));
  const room = (c: { s: number; e: number }) => Math.floor((c.e - c.s) / HOUR);
  const need = Object.values(plan).reduce((a, b) => a + b, 0);
  const have = cursors.reduce((a, c) => a + room(c), 0);
  if (need > have) {
    throw new InsufficientFreeTime(
      `plan needs ${need} h but free time holds only ${have} whole hours; keep the plan within budgetHours(free)`,
    );
  }
  const blocks: Block[] = [];
  for (const [course, h] of Object.entries(plan)) {
    if (h === 0) continue;
    const whole = cursors.find((c) => room(c) >= h);
    let left = h;
    for (const c of whole ? [whole] : cursors) {
      const take = Math.min(left, room(c));
      if (take) {
        blocks.push({ course, start: c.s, end: c.s + take * HOUR, hoursAction: h });
        c.s += take * HOUR;
        left -= take;
      }
      if (!left) break;
    }
  }
  return blocks.sort((a, b) => a.start - b.start);
}

const eventOf = (b: Block, tz: string): CalendarEvent => ({
  summary: title(b.course, (b.end - b.start) / HOUR, b.hoursAction),
  start: { dateTime: iso(b.start, tz), timeZone: tz },
  end: { dateTime: iso(b.end, tz), timeZone: tz },
  transparency: b.hoursAction === 5 ? "opaque" : "transparent",
});

/** Google Calendar event resources for the plan on `date`, in time order (empty on a rest day). `free` is in ms. */
export function planToEvents(plan: Plan, free: readonly Interval[], date: string, tz: string = DEFAULT_TZ): CalendarEvent[] {
  return place(plan, onDay(free, date, tz)).map((b) => eventOf(b, tz));
}

// --- re-plan -------------------------------------------------------------------------------------------------------

const eventsUrl = (eventId?: string) => {
  const url = `${API}/calendars/primary/events`;
  return eventId === undefined ? url : `${url}/${encodeURIComponent(eventId)}`;
};

const recordOf = (b: Block, date: string, tz: string, eventId: string | null): PendingBlock => ({
  eventId, course: b.course, date, start: iso(b.start, tz), end: iso(b.end, tz), hoursAction: b.hoursAction,
});

/**
 * Requests that move the planner's own blocks on `date` from `stored` to the new plan. Only records dated `date` are
 * touched, and only by their stored event id. A planned block whose (course, start) matches a stored record needs
 * nothing when its end and action are unchanged, otherwise a PATCH. Unmatched planned blocks reuse the course's
 * unmatched stored blocks in time order (PATCH), then are inserted (POST). Stored blocks left over, including every
 * block of a course at 0 h and all blocks on a rest day, are deleted.
 */
export function syncRequests(
  plan: Plan,
  free: readonly Interval[],
  date: string,
  stored: readonly OwnBlock[],
  tz: string = DEFAULT_TZ,
): SyncRequest[] {
  const blocks = place(plan, onDay(free, date, tz));
  const today = stored.filter((r) => r.date === date);
  const byKey = new Map(today.map((r) => [`${r.course}|${Date.parse(r.start)}`, r]));
  const used = new Set<OwnBlock>();
  const out: SyncRequest[] = [];

  const patch = (r: OwnBlock, b: Block) => {
    used.add(r);
    out.push({ method: "PATCH", url: eventsUrl(r.eventId), body: eventOf(b, tz), record: recordOf(b, date, tz, r.eventId) });
  };

  const unmatched: Block[] = [];
  for (const b of blocks) {
    const r = byKey.get(`${b.course}|${b.start}`);
    if (!r) unmatched.push(b);
    else if (Date.parse(r.end) !== b.end || r.hoursAction !== b.hoursAction) patch(r, b);
    else used.add(r);
  }
  const spare = today.filter((r) => !used.has(r)).sort((a, b) => Date.parse(a.start) - Date.parse(b.start));
  for (const b of unmatched) {
    const r = spare.find((s) => s.course === b.course && !used.has(s));
    if (r) patch(r, b);
    else out.push({ method: "POST", url: eventsUrl(), body: eventOf(b, tz), record: recordOf(b, date, tz, null) });
  }
  for (const r of spare) {
    if (!used.has(r)) out.push({ method: "DELETE", url: eventsUrl(r.eventId), body: null, record: r });
  }
  return out;
}

// --- sending -------------------------------------------------------------------------------------------------------

/** The part of the `own_block` store `applySync` uses (see `stores(db).own_block`). */
export interface OwnBlockStore {
  put(rec: OwnBlock): Promise<void>;
  get(key: IDBValidKey): Promise<OwnBlock | undefined>;
  delete(key: IDBValidKey): Promise<unknown>;
}

/**
 * Sends the requests in order and keeps the `own_block` store in step: POST stores the id Google returns, PATCH
 * updates the record, DELETE removes it. A 404 or 410 on PATCH or DELETE means the student removed the block, so the
 * record is dropped and the sync carries on. Any other failure throws; requests already applied stay applied.
 * A request whose URL is not the one built from its method and stored id is refused before anything is sent.
 * Call only with a token from Connect.
 */
export async function applySync(
  token: string,
  requests: readonly SyncRequest[],
  store: OwnBlockStore,
  fetchFn: typeof fetch = fetch,
): Promise<void> {
  // Privacy backstop: the bearer token only goes to a URL this module builds, and only to events the planner stored.
  // Every request is checked before the first one is sent.
  for (const { method, url, record } of requests) {
    if (method !== "POST" && (!record.eventId || !(await store.get(record.eventId)))) {
      throw new Error(`Refusing to ${method} an event the planner did not store`);
    }
    if (url !== (method === "POST" ? eventsUrl() : eventsUrl(record.eventId ?? undefined))) {
      throw new Error(`Refusing to send ${method} to a URL the planner did not build`);
    }
  }
  for (const { method, url, body, record } of requests) {
    const res = await fetchFn(url, {
      method,
      headers: { Authorization: `Bearer ${token}`, ...(body ? { "Content-Type": "application/json" } : {}) },
      body: body ? JSON.stringify(body) : undefined,
    });
    if (res.status === 404 || res.status === 410) {
      if (method === "POST") throw new Error(`Google Calendar error ${res.status}`);
      await store.delete(record.eventId as string);
      continue;
    }
    if (!res.ok) throw new Error(`Google Calendar error ${res.status}`);
    if (method === "DELETE") await store.delete(record.eventId as string);
    else if (method === "PATCH") await store.put({ ...record, eventId: record.eventId as string });
    else {
      const { id } = (await res.json()) as { id?: string };
      if (!id) throw new Error("Google Calendar did not return an event id");
      await store.put({ ...record, eventId: id });
    }
  }
}
