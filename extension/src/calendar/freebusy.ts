import { availableHours, DEFAULTS } from "../planner/availability";
import type { Availability, OwnBlock } from "../storage/db";
import { EVENTS_SCOPE } from "./events";

export const FREEBUSY_SCOPE = "https://www.googleapis.com/auth/calendar.freebusy";
export const FREEBUSY_URL ="https://www.googleapis.com/calendar/v3/freeBusy";
const HOUR = 3_600_000;

export interface Identity {
  getAuthToken(o: { interactive: boolean; scopes: string[] }): Promise<{ token?: string } | string>;
  removeCachedAuthToken?(o: { token: string }): Promise<void>;
}

/** Google answered 401: the token is no longer valid (expired or revoked). */
export class TokenRejected extends Error {}
export const SIGNED_OUT = "Your Google sign-in has expired. Choose Connect Google Calendar to sign in again.";

/** Drops a token Google rejected from Chrome's cache, so the next Connect gets a fresh one. Never prompts; never throws. */
export async function dropToken(
  token: string,
  identity: Identity | undefined = (globalThis as unknown as { chrome?: { identity?: Identity } }).chrome?.identity,
): Promise<void> {
  try {
    await identity?.removeCachedAuthToken?.({ token });
  } catch {
    // Nothing more to do: the token is unusable either way.
  }
}

/** Starts Google sign-in for free/busy and for the planner's own study blocks. Only called from the Connect button, so nothing reaches Google before a click. */
export async function connectCalendar(
  identity: Identity = (globalThis as unknown as { chrome: { identity: Identity } }).chrome.identity,
): Promise<string> {
  const r = await identity.getAuthToken({ interactive: true, scopes: [FREEBUSY_SCOPE, EVENTS_SCOPE] });
  const token = typeof r === "string" ? r : r.token;
  if (!token) throw new Error("Google sign-in did not return a token");
  return token;
}

/**
 * A token for the nightly job, without any prompt (`interactive: false`): Chrome returns it only while the grant the
 * student gave by clicking Connect still stands, refreshing it silently when it expires. null when there is none.
 */
export async function silentToken(
  identity: Identity = (globalThis as unknown as { chrome: { identity: Identity } }).chrome.identity,
): Promise<string | null> {
  try {
    const r = await identity.getAuthToken({ interactive: false, scopes: [FREEBUSY_SCOPE, EVENTS_SCOPE] });
    return (typeof r === "string" ? r : r.token) || null;
  } catch {
    return null;
  }
}

/** Busy intervals [start, end) in ms inside [lo, hi]. The query asks for free/busy only, so no titles or details come back. */
export async function busyIntervals(token: string, lo: number, hi: number, fetchFn: typeof fetch = fetch) {
  const res = await fetchFn(FREEBUSY_URL, {
    method: "POST",
    headers: { Authorization: `Bearer ${token}`, "Content-Type": "application/json" },
    body: JSON.stringify({ timeMin: new Date(lo).toISOString(), timeMax: new Date(hi).toISOString(), items: [{ id: "primary" }] }),
  });
  if (res.status === 401) throw new TokenRejected("Google Calendar error 401");
  if (!res.ok) throw new Error(`Google Calendar error ${res.status}`);
  const body = (await res.json()) as { calendars?: { primary?: { busy?: { start: string; end: string }[] } } };
  return (body.calendars?.primary?.busy ?? []).map((b) => [Date.parse(b.start), Date.parse(b.end)] as const);
}

type Interval = readonly [number, number];

/** Each interval minus the union of the cuts (same as `_subtract` in eval/bsp_eval/demo/calendar.py). */
function subtract(intervals: readonly Interval[], cuts: readonly Interval[]): Interval[] {
  let out = [...intervals];
  for (const [cs, ce] of cuts) {
    out = out.flatMap(([s, e]): Interval[] =>
      ce <= s || cs >= e ? [[s, e]] : [...(s < cs ? [[s, cs] as const] : []), ...(ce < e ? [[ce, e] as const] : [])],
    );
  }
  return out;
}

/**
 * Free intervals of at least 1 hour inside `window`, in time order. The planner's own stored blocks are cut out of
 * the busy intervals first, so a re-plan can reuse its own slots; they are subtracted by overlap, not matched
 * exactly, because free/busy may merge an own block with a neighbouring event.
 */
export function freeBlocks(busy: readonly Interval[], window: Interval, ownBlocks: readonly OwnBlock[] = []): Interval[] {
  const own = ownBlocks.map((b) => [Date.parse(b.start), Date.parse(b.end)] as const);
  return subtract([window], subtract(busy, own))
    .filter(([s, e]) => e - s >= HOUR)
    .sort((a, b) => a[0] - b[0]);
}

/** H = min(whole free hours summed over the blocks, cap). Each block is floored to whole hours. */
export function budgetHours(free: readonly Interval[], cap: number = DEFAULTS.max_hours): number {
  return Math.min(free.reduce((n, [s, e]) => n + Math.floor((e - s) / HOUR), 0), cap);
}

export type Hours = {
  hours: number;
  source: "free/busy" | "manual";
  note?: string;
  /** The free blocks (ms) behind a free/busy H, from the same single query; absent for manual hours or a closed window (none). */
  free?: Interval[];
  /** Today's study window had already closed (or had no time left), so Google was not asked and the budget is 0 h. */
  closed?: true;
  /** Google rejected the token (401): the caller drops it (dropToken) and asks the student to Connect again. */
  expired?: true;
};

/**
 * The study window [lo, hi] in ms on the local day of `date`. For today, `now` is given and the window starts no earlier
 * than `now`; for any other day it is null and the window starts at `window_start`. Shared by the free/busy query and
 * the .ics export (ics.ts), so both place study time by the same rule.
 */
export function studyWindow(a: Availability, date: Date, now: Date | null): Interval {
  const at = (min: number) => new Date(date.getFullYear(), date.getMonth(), date.getDate(), 0, min).getTime();
  return [Math.max(at(a.window_start ?? DEFAULTS.window_start), now?.getTime() ?? -Infinity), at(a.window_end ?? DEFAULTS.window_end)];
}

/**
 * The hours budget H for `day`. Today counts from `now` to the end of the study window, tomorrow the whole window.
 * Without a token (not connected) or when Google fails, H is the manual hours for that weekday and `source` says so.
 */
export async function dayBudget(
  token: string | null,
  a: Availability,
  day: "today" | "tomorrow",
  now: Date,
  ownBlocks: readonly OwnBlock[] = [],
  fetchFn: typeof fetch = fetch,
): Promise<Hours> {
  const date = new Date(now.getFullYear(), now.getMonth(), now.getDate() + (day === "tomorrow" ? 1 : 0));
  const manual: Hours = { hours: availableHours(a, date), source: "manual" };
  if (!token) return manual;
  const [lo, hi] = studyWindow(a, date, day === "today" ? now : null);
  if (lo >= hi) return { hours: 0, source: "free/busy", ...(day === "today" && { closed: true as const }) };
  try {
    const free = freeBlocks(await busyIntervals(token, lo, hi, fetchFn), [lo, hi], ownBlocks);
    return { hours: budgetHours(free, a.max_hours ?? DEFAULTS.max_hours), source: "free/busy", free };
  } catch (e) {
    if (e instanceof TokenRejected) return { ...manual, note: `${SIGNED_OUT} Using your manual hours.`, expired: true };
    return { ...manual, note: "Could not reach Google Calendar; using your manual hours." };
  }
}
