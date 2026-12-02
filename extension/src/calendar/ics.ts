import { localDay } from "../model/shared";
import type { Availability, PlanRun } from "../storage/db";
import { studyWindow } from "./freebusy";
import { planToEvents, type CalendarEvent, type Plan } from "./events";

/**
 * iCalendar (RFC 5545) export of the planner's study blocks, for students who have not connected Google. A port of
 * eval/bsp_eval/demo/ics.py; docs/design-v3.md, "Calendar". The file is a one-time import, not a live sync. It is built
 * in memory from blocks `planToEvents` already placed, so it makes no network request and carries the same titles as
 * the Google blocks (course code and hours only, privacy rule 1). Times are UTC with a Z, so no VTIMEZONE is needed.
 */

export const PRODID = "-//Bayesian Study Planner//v3//EN";
const UID_DOMAIN = "bayesian-study-planner";

/** An ISO instant as an iCalendar UTC date-time: 2026-12-03T16:00:00-08:00 becomes 20261204T000000Z. */
const utc = (iso: string): string => new Date(Date.parse(iso)).toISOString().replace(/[-:]|\.\d{3}/g, "");

/** Escapes a TEXT value (RFC 5545 section 3.3.11): backslash, semicolon, comma and line breaks. */
export function escapeText(s: string): string {
  return s.replace(/\\/g, "\\\\").replace(/;/g, "\\;").replace(/,/g, "\\,").replace(/\r\n|\r|\n/g, "\\n");
}

const encoder = new TextEncoder();

/** Folds a content line at 75 octets, never inside a UTF-8 character (RFC 5545 section 3.1). */
export function fold(line: string): string {
  const parts: string[] = [];
  let cur = "";
  let octets = 0;
  for (const ch of line) {
    const n = encoder.encode(ch).length;
    const limit = parts.length ? 74 : 75; // a continuation line starts with one space
    if (octets + n > limit) {
      parts.push(cur);
      cur = ch;
      octets = n;
    } else {
      cur += ch;
      octets += n;
    }
  }
  parts.push(cur);
  return parts.join("\r\n ");
}

/**
 * One VEVENT per event, in the order given; no VEVENT on a rest day. `date` is the planned local day and `courses` the
 * plan's course keys. A block's UID is date + percent-encoded course key + the block's order within that course that
 * day, so the same block keeps its UID when the plan is exported again, and calendars that match on UID can update it
 * instead of adding a second copy. Different keys always give different UIDs (the encoding is injective and the order
 * is the final number). The block's course is the longest key that its summary starts with, followed by ": ".
 */
export function eventsToIcs(events: readonly CalendarEvent[], date: string, stamp: Date, courses: readonly string[]): string {
  const seen = new Map<string, number>();
  const lines = ["BEGIN:VCALENDAR", "VERSION:2.0", `PRODID:${PRODID}`, "CALSCALE:GREGORIAN"];
  for (const e of events) {
    const course = [...courses].sort((x, y) => y.length - x.length).find((c) => e.summary.startsWith(`${c}: `));
    if (course === undefined) throw new Error(`No course of the plan matches the block "${e.summary}"`);
    const i = (seen.get(course) ?? 0) + 1;
    seen.set(course, i);
    lines.push(
      "BEGIN:VEVENT",
      `UID:${date}-${encodeURIComponent(course)}-${i}@${UID_DOMAIN}`,
      `DTSTAMP:${utc(stamp.toISOString())}`,
      `DTSTART:${utc(e.start.dateTime)}`,
      `DTEND:${utc(e.end.dateTime)}`,
      `SUMMARY:${escapeText(e.summary)}`,
      `TRANSP:${e.transparency.toUpperCase()}`,
      "END:VEVENT",
    );
  }
  lines.push("END:VCALENDAR");
  return lines.map((l) => `${fold(l)}\r\n`).join("");
}

/** True when the run's planned day has already passed on `now`'s local calendar: its blocks would all be in the past. */
export const isPastRun = (run: PlanRun, now: Date, tz: string): boolean => run.date < localDay(now.toISOString(), tz);

/**
 * The .ics text for a stored plan run (the same plan, course keys and extra hours the Google path writes: hours already
 * studied today, `done`, are not placed again), exported at `now`.
 * There is no free/busy data, so `planToEvents` is given the study window of the run's day as one free block, from
 * `studyWindow` as the free/busy query uses it: for today it starts no earlier than `now`, for a later day at the
 * window start. Throws InsufficientFreeTime when the plan needs more whole hours than that window holds, and an Error
 * for a run whose day has passed.
 */
export function planRunToIcs(run: PlanRun, availability: Availability, tz: string, now: Date): string {
  if (isPastRun(run, now, tz)) throw new Error(`the plan for ${run.date} is out of date`);
  const [y, m, d] = run.date.split("-").map(Number);
  const window = studyWindow(availability, new Date(y, m - 1, d), run.date === localDay(now.toISOString(), tz) ? now : null);
  const plan: Plan = Object.fromEntries(run.courses.flatMap((c) => (c.rows ? [[c.code, c.hours - (c.done ?? 0)]] : [])));
  return eventsToIcs(planToEvents(plan, [window], run.date, tz), run.date, now, Object.keys(plan));
}

/** Saves the text as an .ics file through the browser's download (a Blob and an object URL: no permission, no request). */
export function downloadIcs(text: string, date: string): void {
  const url = URL.createObjectURL(new Blob([text], { type: "text/calendar" }));
  const a = document.createElement("a");
  a.href = url;
  a.download = `study-plan-${date}.ics`;
  a.click();
  URL.revokeObjectURL(url);
}
