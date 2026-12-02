import "fake-indexeddb/auto";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { openDb, stores, type OwnBlock, type PlanRun, type Settings } from "../storage/db";
import { LAMBDA_PRESETS } from "../model/v3/constants";
import { buildStressEvidence } from "../model/v3/evidence";
import { expectedStressNext } from "../model/v3/infer";
import { bundledCptsV3 } from "../model/v3/loadCpts";
import { ACTIONS, planEu } from "./dp";
import { course as fixtureCourse, NOW } from "./planDay.fixture";
import { planDay, type DayInput } from "./planDay";
import { doneHours, replanDay } from "./replan";
import { course, GOOGLE, World } from "./replan.fixture";

/**
 * Issue 271 (#218 Q36): an action is the course's TOTAL hours for the day. The planner's own blocks that started before
 * now count as done, so that course's options are done..5, both networks are evaluated at totals, and only the extra
 * hours are written. The clock is pinned (Date only) and the dates are local, so the tests hold in any time zone.
 */

/** Local noon on Thursday Dec 3 2026; the fixture's dates (20:00Z) fall on the same local days in UTC and North America. */
const NOON = new Date(2026, 11, 3, 12);
beforeEach(() => {
  vi.useFakeTimers({ toFake: ["Date"] });
  vi.setSystemTime(NOON);
});
afterEach(() => vi.useRealTimers());

let n = 0;
const fresh = async (settings: Partial<Settings> = {}) => {
  const db = await openDb(`hours-done-${n++}`);
  await stores(db).settings.put({ id: "default", lambda_preset: "wellbeing", ...settings });
  return db;
};
const MATH = () => course(1, "MATH_O 100 001 2026W1", "2026-12-10");
const STAT = () => course(2, "STAT_O 230 001 2026W1", "2026-12-08");
const local = (day: number, h: number) => new Date(2026, 11, day, h).getTime();
const range = (day: number, from: number, to: number) => ({ start: new Date(local(day, from)).toISOString(), end: new Date(local(day, to)).toISOString() });
const block = (eventId: string, course: string, day: number, from: number, to: number): OwnBlock => ({
  eventId, course, date: `2026-12-0${day}`, ...range(day, from, to), hoursAction: to - from,
});
const today = (db: IDBDatabase, w: World, token: string | null = "tok") => replanDay({ day: "today", now: new Date(), token, deps: { db, fetchFn: w.fetch } });
const posts = (w: World) =>
  w.calls
    .filter((c) => c.method === "POST" && c.url === `${GOOGLE}/calendars/primary/events`)
    .map((c) => {
      const b = c.body as { summary: string; start: { dateTime: string }; end: { dateTime: string } };
      return { summary: b.summary, start: Date.parse(b.start.dateTime), end: Date.parse(b.end.dateTime) };
    });
const hoursOf = (ps: { start: number; end: number }[]) => ps.reduce((a, p) => a + (p.end - p.start) / 3_600_000, 0);
const byCode = (run: PlanRun, code: string) => run.courses.find((c) => c.code === code)!;

describe("issue 271: Plan today counts hours already studied today", () => {
  // 4 h started since issue #270: on the course_relative tables MATH gets 3 h with nothing started, so a 3 h floor
  // would not change its plan.
  it("criterion 1: with 4 h of a course's block started, Plan today offers totals 4 and 5 only, evaluated at those totals, and the started block is untouched", async () => {
    const started = block("bsp-started", "MATH 100", 3, 8, 12);
    const db = await fresh();
    await stores(db).own_block.put(started);
    const w = new World([MATH(), STAT()]);
    w.events.set("bsp-started", {});
    const run = await today(db, w);

    const math = byCode(run, "MATH 100");
    expect(math.done).toBe(4);
    expect([4, 5]).toContain(math.hours); // options 4..5 only: never 0 to 3
    expect(math.rows!.map((r) => r.hours)).toEqual([0, 1, 2, 3, 4, 5]); // all six actions stay evaluated, at totals
    expect(byCode(run, "STAT 230").done).toBe(0);
    // The same MATH rows as a plan with nothing started: P and E[stress next] are per total, not per extra hour.
    const none = await today(await fresh(), new World([MATH(), STAT()]));
    expect(math.rows).toEqual(byCode(none, "MATH 100").rows);
    expect(byCode(none, "MATH 100").hours).toBeLessThan(4); // so the floor really changed the plan
    // H budgets only the extra hours: the budget is still the whole free time (capped at 6 h).
    expect(run.H).toBe(6);
    expect(run.total).toBe(run.courses.reduce((a, c) => a + c.hours, 0));
    expect(run.total! - 4).toBeLessThanOrEqual(run.H);
    // Only extra hours are written, from now; the started block is not patched, deleted or re-sent.
    expect(hoursOf(posts(w))).toBe(run.total! - 4);
    for (const p of posts(w)) expect(p.start).toBeGreaterThanOrEqual(NOON.getTime());
    expect(w.calls.some((c) => c.url.includes("bsp-started"))).toBe(false);
    expect(await stores(db).own_block.get("bsp-started")).toEqual(started);
  });

  it("criterion 1: planDay evaluates the grade and stress queries at totals; the stress query uses the sum of totals; the plan is the best plan within the floors", () => {
    const cpts = bundledCptsV3();
    const math = fixtureCourse(1, "MATH_O 100 001 2026W1", "2026-12-10");
    const stat = fixtureCourse(2, "STAT_O 230 001 2026W1", "2026-12-08");
    const input = (o: Partial<DayInput> = {}): DayInput => ({
      cpts, courses: [math.course, stat.course], submissions: [...math.submissions, ...stat.submissions], now: new Date(NOW), planned: new Date(NOW),
      targets: {}, lambda: "balanced", budget: { hours: 4, source: "manual" }, studySoFar: null, ...o,
    });
    const day = planDay(input({ done: { 1: 3 } }));
    const base = planDay(input());
    expect(day.courses.map((c) => c.course.course_code)).toEqual(["STAT_O 230 001 2026W1", "MATH_O 100 001 2026W1"]);
    // Rows are per total, so they are the rows of a day with nothing started.
    expect(day.courses.map((c) => c.rows)).toEqual(base.courses.map((c) => c.rows));
    const [s, m] = day.courses;
    expect([s.done, m.done]).toEqual([0, 3]);
    expect(day.H).toBe(4); // the extra-hours budget, as given

    // Reference: enumerate every total plan with MATH >= 3 and (total - 3) <= H, stress at the sum of totals.
    const sev = buildStressEvidence([math.course, stat.course], day.courses.map((c) => c.exam.due_at!), new Date(NOW), cpts, null, new Date(NOW))!;
    const st = Array.from({ length: 8 }, (_, h) => expectedStressNext(cpts, sev, h));
    const p = day.courses.map((c) => c.rows!.map((r) => r.p));
    const lam = LAMBDA_PRESETS.balanced;
    let best = -Infinity;
    for (const a of ACTIONS) for (const b of ACTIONS) if (b >= 3 && a + b - 3 <= 4) best = Math.max(best, planEu(p, st, lam, [a, b]));
    expect(day.plan!.hours[1]).toBeGreaterThanOrEqual(3);
    expect(day.plan!.total).toBe(day.plan!.hours[0] + day.plan!.hours[1]);
    expect(day.plan!.total - 3).toBeLessThanOrEqual(4);
    expect(Math.abs(day.plan!.eu - best)).toBeLessThan(1e-8);
    expect(day.plan!.eu).toBeCloseTo(planEu(p, st, lam, day.plan!.hours), 12);
    // A course that has already had 5 h has one option: 5.
    expect(planDay(input({ done: { 1: 7 } })).courses.find((c) => c.course.canvas_course_id === 1)!.hours).toBe(5);
  });

  it("criterion 1 (floor wiring): with 3 h done and H = 0 or 1, planDay keeps that course at its total of 3 (or 3 to 4) and gives the other hours only within H", () => {
    const cpts = bundledCptsV3();
    const math = fixtureCourse(1, "MATH_O 100 001 2026W1", "2026-12-10");
    const stat = fixtureCourse(2, "STAT_O 230 001 2026W1", "2026-12-08");
    const input = (o: Partial<DayInput> = {}): DayInput => ({
      cpts, courses: [math.course, stat.course], submissions: [...math.submissions, ...stat.submissions], now: new Date(NOW), planned: new Date(NOW),
      targets: {}, lambda: "wellbeing", budget: { hours: 0, source: "manual" }, studySoFar: null, ...o,
    });
    const hoursOf = (day: ReturnType<typeof planDay>, id: number) => day.courses.find((c) => c.course.canvas_course_id === id)!.hours;
    for (const H of [0, 1]) {
      // Without the floor the same budget leaves MATH below 3: this is what the floor changes.
      expect(hoursOf(planDay(input({ budget: { hours: H, source: "manual" } })), 1)).toBeLessThan(3);
      for (const lambda of ["grades", "balanced", "wellbeing"] as const) {
        const day = planDay(input({ lambda, budget: { hours: H, source: "manual" }, done: { 1: 3 } }));
        const m = hoursOf(day, 1);
        expect(m, `H=${H} ${lambda}`).toBeGreaterThanOrEqual(3);
        expect(day.plan!.total - 3).toBeLessThanOrEqual(H);
        expect(day.plan!.total).toBe(day.courses.reduce((a, c) => a + c.hours, 0));
        if (H === 0) expect([m, hoursOf(day, 2), day.plan!.total]).toEqual([3, 0, 3]); // nothing new: the floors are the plan
        else expect(m).toBeLessThanOrEqual(4);
      }
    }
  });

  it("criterion 2: a course with nothing started keeps options 0..5, so the plan is the same as without any record of today's hours", async () => {
    const cpts = bundledCptsV3();
    const math = fixtureCourse(1, "MATH_O 100 001 2026W1", "2026-12-10");
    const stat = fixtureCourse(2, "STAT_O 230 001 2026W1", "2026-12-08");
    const input = (o: Partial<DayInput> = {}): DayInput => ({
      cpts, courses: [math.course, stat.course], submissions: [...math.submissions, ...stat.submissions], now: new Date(NOW), planned: new Date(NOW),
      targets: {}, lambda: "wellbeing", budget: { hours: 6, source: "manual" }, studySoFar: null, ...o,
    });
    const plain = planDay(input());
    expect(planDay(input({ done: {} }))).toEqual(plain);
    expect(planDay(input({ done: { 1: 0, 2: 0 } }))).toEqual(plain);
    expect(plain.courses.every((c) => c.done === 0)).toBe(true);
    // Through replanDay with no block stored for today: done is 0 for every course and the hours are planDay's.
    const run = await today(await fresh(), new World([MATH(), STAT()]));
    expect(run.courses.map((c) => c.done)).toEqual([0, 0]);
    expect(run.courses.map((c) => [c.code, c.hours])).toEqual(planDay(input({ budget: { hours: 6, source: "free/busy" } })).courses.map((c) => [c.course.course_code.replace("_O", "").replace(" 001 2026W1", ""), c.hours]));
    // A block of another day, or one that has not started, is not done.
    const db = await fresh();
    await stores(db).own_block.put(block("yesterday", "MATH 100", 2, 9, 12));
    await stores(db).own_block.put(block("later", "MATH 100", 3, 15, 17));
    const w = new World([MATH(), STAT()]);
    w.events.set("yesterday", {});
    w.events.set("later", {});
    expect(byCode(await today(db, w), "MATH 100").done).toBe(0);
  });

  it("doneHours sums the whole length of the started blocks of a course, caps it at 5 and ignores other course keys", () => {
    const blocks = [block("a", "MATH 100", 3, 8, 10), block("b", "MATH 100", 3, 10, 12), block("c", "STAT 230", 3, 8, 9)];
    expect(doneHours(blocks, [{ id: 1, key: "MATH 100" }, { id: 2, key: "STAT 230" }, { id: 3, key: "COSC 121" }])).toEqual({ 1: 4, 2: 1, 3: 0 });
    expect(doneHours([...blocks, block("d", "MATH 100", 3, 12, 14)], [{ id: 1, key: "MATH 100" }])).toEqual({ 1: 5 });
  });

  it("criterion 3: a block in progress at the moment of re-planning is neither deleted nor duplicated", async () => {
    const running = block("bsp-running", "MATH 100", 3, 11, 14); // 11:00 to 14:00, now is 12:00
    const db = await fresh({ lambda_preset: "grades" });
    await stores(db).own_block.put(running);
    const w = new World([MATH(), STAT()]);
    w.events.set("bsp-running", {});
    w.busy = [range(3, 11, 14)]; // free/busy reports it as busy
    const run = await today(db, w);

    expect(byCode(run, "MATH 100").done).toBe(3);
    expect(w.calls.some((c) => c.url.includes("bsp-running"))).toBe(false); // never patched, deleted or fetched
    expect(await stores(db).own_block.get("bsp-running")).toEqual(running);
    expect(w.events.has("bsp-running")).toBe(true);
    // Not duplicated: new blocks begin after it ends and add only the hours beyond the 3 already under way.
    const fresh2 = posts(w).filter((p) => p.summary.startsWith("MATH 100"));
    for (const p of posts(w)) expect(p.start).toBeGreaterThanOrEqual(local(3, 14));
    expect(3 + hoursOf(fresh2)).toBe(byCode(run, "MATH 100").hours);
    const stored = (await stores(db).own_block.getAll()).filter((b) => b.course === "MATH 100");
    expect(stored.map((b) => b.eventId)).toContain("bsp-running");
    expect(stored.reduce((a, b) => a + (Date.parse(b.end) - Date.parse(b.start)) / 3_600_000, 0)).toBe(byCode(run, "MATH 100").hours);
    // Only the planner's own stored ids can be touched: the foreign event is still there, unasked about.
    expect(w.events.get("foreign-1")).toEqual({ summary: "Dentist" });
    expect(w.calls.some((c) => c.url.includes("foreign-1"))).toBe(false);
    // A second run changes nothing: the plan for the rest of the day is already on the calendar.
    w.calls = [];
    const again = await today(db, w);
    expect(w.calendarWrites()).toEqual([]);
    expect(again.message).toBe("Google Calendar already matched this plan, so nothing was sent.");
  });

  it("criterion 4: the nightly plan for tomorrow is unaffected by today's started blocks", async () => {
    const db = await fresh();
    await stores(db).own_block.put(block("bsp-started", "MATH 100", 3, 9, 12));
    const w = new World([MATH(), STAT()]);
    w.events.set("bsp-started", {});
    const run = await replanDay({ day: "tomorrow", now: new Date(), token: "tok", deps: { db, fetchFn: w.fetch } });

    const base = await replanDay({ day: "tomorrow", now: new Date(), token: "tok", deps: { db: await fresh(), fetchFn: new World([MATH(), STAT()]).fetch } });
    expect(run.courses.map((c) => c.done)).toEqual([0, 0]);
    expect(run.courses.map((c) => [c.code, c.hours, c.rows])).toEqual(base.courses.map((c) => [c.code, c.hours, c.rows]));
    expect([run.H, run.total, run.eu]).toEqual([base.H, base.total, base.eu]);
    expect(hoursOf(posts(w))).toBe(run.total);
    expect(w.calls.some((c) => c.url.includes("bsp-started"))).toBe(false);
  });
});

describe("issue 271, Q28: the popup says when the study window is closed", () => {
  it("after the window closes Plan today asks Google for nothing, stores window_closed with H = 0 and says the study window is closed", async () => {
    vi.setSystemTime(new Date(2026, 11, 3, 22, 30));
    const db = await fresh();
    const w = new World([MATH(), STAT()]);
    const run = await today(db, w);
    expect(w.calls.some((c) => c.url === `${GOOGLE}/freeBusy`)).toBe(false);
    expect(run).toMatchObject({ day: "today", H: 0, window_closed: true });
    expect(run.message).toMatch(/^Today's study window is closed, so no more study time is planned today\./);
    expect(w.calendarWrites()).toEqual([]);
    // Tomorrow's run is not "closed".
    const tomorrow = await replanDay({ day: "tomorrow", now: new Date(), token: "tok", deps: { db, fetchFn: w.fetch } });
    expect(tomorrow.window_closed).toBeUndefined();
  });
});
