/**
 * Re-plan one day and keep the student's Google Calendar in step (docs/design-v3.md, Calendar: "When: nightly for
 * tomorrow, and on demand for today using today's remaining free time"). The TypeScript mirror of the demo's
 * decide -> budget -> sync_requests -> execute (eval/bsp_eval/demo/pipeline.py). Orchestration only: every number comes
 * from planDay, every request from calendar/events.ts, and only calendar/ talks to Google.
 *
 * Order: Canvas (GET only) into the stores -> one free/busy query for the day -> planDay -> syncRequests against the
 * planner's own stored blocks -> applySync -> the run is stored for the popup. Without a token nothing goes to Google.
 */
import type { CourseCache } from "../canvas/load";
import { applySync, InsufficientFreeTime, syncRequests, type OwnBlockStore, type Plan } from "../calendar/events";
import { dayBudget, dropToken, SIGNED_OUT, type Identity } from "../calendar/freebusy";
import { courseKey, type StressTap } from "../model/v3/evidence";
import { bundledCptsV3, type CptsV3File } from "../model/v3/loadCpts";
import { stores, type Availability, type OwnBlock, type PlanRun, type Settings } from "../storage/db";
import { loadCanvasToDb } from "../ui/open";
import { visibleCourses } from "../ui/visibleCourses";
import { planDay, plannedExams, type DayInput } from "./planDay";

export type Day = "today" | "tomorrow";

export interface ReplanDeps {
  db: IDBDatabase;
  /** Used for Canvas (through the GET-only client) and for Google (through calendar/ only). */
  fetchFn?: typeof fetch;
  cpts?: CptsV3File;
  /** Study so far per canvas_course_id (planner/studySoFar.ts studySoFarFromStorage: override, then timer, else none). Omitted: none. */
  studySoFar?: () => Promise<DayInput["studySoFar"]>;
  /** The stress tap (planner/stressTap.ts stressTapFromStorage); only one dated today is evidence. Omitted: none. */
  tap?: () => Promise<StressTap | null>;
  /** Where a token Google rejects is dropped from (dropToken); default Chrome's identity API. */
  identity?: Identity;
}

const msg = (e: unknown) => (e instanceof Error ? e.message : String(e));
const pad = (n: number) => String(n).padStart(2, "0");
const ymd = (d: Date) => `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
const NO_AVAILABILITY: Availability = { id: "default", weekly_defaults: [], busy_blocks: [] };
const HOUR = 3_600_000;
const NO_SETTINGS: Settings = { id: "default", lambda_preset: "balanced" };

/**
 * The one key per course used for the plan, the event titles, own_block.course and the stored run: the short code
 * from courseKey ("MATH_O 100 001 2026W1" -> "MATH 100"), or the full Canvas code when there is none or when two of
 * the day's courses would share it. A block stored under another key (an older full code) is not matched, so the
 * re-plan deletes it and inserts the block under the new key: replaced, never duplicated.
 */
export function calendarKeys(codes: readonly string[]): string[] {
  const short = codes.map((c) => courseKey(c) ?? c);
  return short.map((k, i) => (short.filter((x) => x === k).length > 1 ? codes[i] : k));
}

/**
 * Hours already studied today per canvas_course_id: the whole length of the planner's own blocks (matched by course key)
 * that started before `now`, a block in progress included, capped at 5. Pure; reads nothing from Google.
 */
export function doneHours(started: readonly OwnBlock[], ids: readonly { id: number; key: string }[]): Record<number, number> {
  const hours = (key: string) => started.filter((b) => b.course === key).reduce((a, b) => a + (Date.parse(b.end) - Date.parse(b.start)) / HOUR, 0);
  return Object.fromEntries(ids.map(({ id, key }) => [id, Math.min(5, Math.max(0, Math.floor(hours(key))))]));
}

/**
 * Hours already studied on the local day of `planned` per canvas_course_id, from the planner's own stored blocks: the
 * one function Plan today (replanDay) and the popup's live plan (Tonight) both call, so they cannot disagree. The keys
 * are the plan's own (calendarKeys over the courses planned that day), so a block matches only its own course.
 */
export function doneToday(ownBlocks: readonly OwnBlock[], courses: readonly CourseCache[], planned: Date, now: Date): Record<number, number> {
  const date = ymd(planned);
  const started = ownBlocks.filter((b) => b.date === date && Date.parse(b.start) < now.getTime());
  const { picked } = plannedExams(courses, planned);
  const keys = calendarKeys(picked.map((x) => x.course.course_code));
  return doneHours(started, picked.map((x, i) => ({ id: x.course.canvas_course_id, key: keys[i] })));
}

/**
 * Plans `day` and, with a token, writes it to Google Calendar. `why` says why there is no token (shown when nothing is
 * written). Blocks that have already started are left as they are: only the planner's blocks for that day that start
 * after `now` are moved, patched or deleted, and the started ones stay busy in free/busy. The hours of the started
 * blocks count as done: a course's options today are its totals from those hours to 5, and only the extra hours are
 * written, from now (design-v3, Decision layer, "Hours already studied today"). The returned run is stored.
 */
export async function replanDay(args: ReplanArgs): Promise<PlanRun> {
  // One run at a time across the popup and the worker (same extension origin), so two runs for a day cannot both
  // insert its blocks. Web Locks need no permission; where they are missing (Node tests) the run goes straight through.
  const locks = (globalThis as { navigator?: { locks?: LockManager } }).navigator?.locks;
  return locks ? await locks.request(REPLAN_LOCK, { mode: "exclusive" }, () => replanUnlocked(args)) : replanUnlocked(args);
}

export const REPLAN_LOCK = "bsp-replan";
interface ReplanArgs {
  day: Day;
  now: Date;
  token: string | null;
  why?: string;
  deps: ReplanDeps;
}

async function replanUnlocked({ day, now, token, why, deps }: ReplanArgs): Promise<PlanRun> {
  const s = stores(deps.db);
  const errors: string[] = [];
  try {
    errors.push(...(await loadCanvasToDb(deps.db, deps.fetchFn)));
  } catch (e) {
    errors.push(`Canvas did not load (${msg(e)}); the last saved copy was used.`);
  }
  const settings = (await s.settings.get("default")) ?? NO_SETTINGS;
  const availability = (await s.availability.get("default")) ?? NO_AVAILABILITY;
  const planned = day === "today" ? now : new Date(now.getFullYear(), now.getMonth(), now.getDate() + 1);
  const date = ymd(planned);
  const tz = Intl.DateTimeFormat().resolvedOptions().timeZone; // dayBudget's study window is in this same local time
  const own = (await s.own_block.getAll()).filter((b) => b.date === date);
  const stored = own.filter((b) => Date.parse(b.start) >= now.getTime());
  const visible = visibleCourses(await s.course_cache.getAll(), settings, now);
  // Blocks that started before now are kept as they are (never patched or deleted); their hours are done.
  const done = doneToday(own, visible, planned, now);
  // The same keys the plan will carry: one per planned course, in plan order (calendarKeys checks the day's courses against each other).
  const keys = calendarKeys(plannedExams(visible, planned).picked.map((x) => x.course.course_code));

  const budget = await dayBudget(token, availability, day, now, stored, deps.fetchFn);
  const plan = planDay({
    cpts: deps.cpts ?? bundledCptsV3(),
    courses: visible,
    submissions: await s.submission_history.getAll(),
    now,
    planned,
    targets: settings.targets ?? {},
    lambda: settings.lambda_preset,
    budget: { hours: budget.hours, source: budget.source },
    studySoFar: (await deps.studySoFar?.()) ?? null,
    tap: (await deps.tap?.()) ?? null,
    done,
  });
  // Plan order (exam date, then code), as the event writer expects; a day with no plannable course is a rest day.
  const hours: Plan = Object.fromEntries(plan.courses.flatMap((c, i) => (c.rows ? [[keys[i], c.hours - c.done]] : [])));

  let written: PlanRun["written"] = null;
  let message: string;
  if (!token) {
    message = `The plan is shown here, but nothing was written to a calendar: ${why ?? "Google Calendar is not connected. Choose Connect Google Calendar first"}.`;
  } else if (budget.source !== "free/busy") {
    message = `${budget.note ?? "Free/busy was not available."} Nothing was written to Google Calendar, so it still shows the earlier blocks.`;
  } else {
    written = { created: 0, updated: 0, removed: 0 };
    const count = written;
    // The real store, counting only what went through, so the run reports what Google actually has.
    const own: OwnBlockStore = {
      get: (k) => s.own_block.get(k),
      put: async (r) => {
        const had = await s.own_block.get(r.eventId);
        await s.own_block.put(r);
        if (had) count.updated++;
        else count.created++;
      },
      delete: async (k) => {
        await s.own_block.delete(k);
        count.removed++;
      },
    };
    try {
      const requests = syncRequests(hours, budget.free ?? [], date, stored, tz);
      await applySync(token, requests, own, deps.fetchFn);
      message = !requests.length
        ? "Google Calendar already matched this plan, so nothing was sent."
        : `Google Calendar updated: ${count.created} created, ${count.updated} updated, ${count.removed} removed.`;
    } catch (e) {
      // syncRequests throws before anything is sent, applySync after the requests that went through (kept in `own`).
      const done = `${count.created} created, ${count.updated} updated, ${count.removed} removed`;
      if (e instanceof InsufficientFreeTime) message = "Nothing was written: the plan needs more whole hours than your free time holds.";
      else if (msg(e) === "Google Calendar error 401") {
        await dropToken(token, deps.identity);
        message = `${SIGNED_OUT} Google Calendar stopped after ${done}; those changes were kept and recorded, and the next plan sends the rest.`;
      } else message = `Google Calendar stopped with an error (${msg(e)}) after ${done}. Those changes were kept and recorded; the next plan sends the rest.`;
    }
  }
  if (budget.expired && token) await dropToken(token, deps.identity);
  // With H = 0 the zeros come from the budget, not the plan, so it is not called a rest day.
  if (plan.H > 0 && !plan.courses.some((c) => c.rows && c.hours > 0)) message = `Rest day: no study blocks. ${message}`;
  if (budget.closed) message = `Today's study window is closed, so no more study time is planned today. ${message}`;

  const run: PlanRun = {
    id: "last",
    ran_at: now.toISOString(),
    day,
    date,
    H: plan.H,
    source: plan.source,
    ...(budget.closed && { window_closed: true as const }),
    lambda: plan.lambda,
    eu: plan.plan?.eu ?? null,
    total: plan.plan?.total ?? null,
    courses: plan.courses.map((c, i) => ({
      code: keys[i],
      exam_date: c.exam.due_at!,
      days_to_exam: c.daysToExam,
      target: c.target,
      hours: c.hours,
      done: c.done,
      rows: c.rows,
      bound: c.bound?.reason ?? null,
      notes: c.notes,
    })),
    written,
    message,
    errors,
  };
  await s.plan_run.put(run);
  return run;
}
