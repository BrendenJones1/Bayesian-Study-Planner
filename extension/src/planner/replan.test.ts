import "fake-indexeddb/auto";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { openDb, stores, type OwnBlock, type Settings } from "../storage/db";
import { calendarKeys, replanDay, type ReplanDeps } from "./replan";
import { CANVAS, course, GOOGLE, World, type Call } from "./replan.fixture";

/** Local noon on Thursday Dec 3 2026; the fixture's dates (20:00Z) fall on the same local days in UTC and North America. */
const NOON = new Date(2026, 11, 3, 12);
beforeEach(() => {
  vi.useFakeTimers({ toFake: ["Date"] });
  vi.setSystemTime(NOON);
});
afterEach(() => vi.useRealTimers());

let n = 0;
const fresh = async (settings: Partial<Settings> = {}) => {
  const db = await openDb(`replan-${n++}`);
  // With the presets 1 / 5 / 20 (#269) the fixture's MATH 100 student gets study hours only at Grades first (lambda 1);
  // Balanced and Well-being first give a rest day, which would leave nothing to write to the calendar.
  await stores(db).settings.put({ id: "default", lambda_preset: "grades", ...settings });
  return db;
};
const MATH = () => course(1, "MATH_O 100 001 2026W1", "2026-12-10");
const STAT = () => course(2, "STAT_O 230 001 2026W1", "2026-12-08");
const local = (day: number, h: number) => new Date(2026, 11, day, h).getTime();
const range = (day: number, from: number, to: number) => ({ start: new Date(local(day, from)).toISOString(), end: new Date(local(day, to)).toISOString() });
const tomorrow = (db: IDBDatabase, w: World, token: string | null = "tok", deps: Partial<ReplanDeps> = {}) =>
  replanDay({ day: "tomorrow", now: new Date(), token, deps: { db, fetchFn: w.fetch, ...deps } });

/** Rule 1 and 2 on every request a run made: only the two hosts, Canvas GET only, and no request that reads events. */
function privacy(calls: Call[]) {
  for (const c of calls) {
    const host = new URL(c.url).host;
    expect(["canvas.ubc.ca", "www.googleapis.com"]).toContain(host);
    if (host === "canvas.ubc.ca") expect(c.method).toBe("GET");
    if (c.url.includes("/events")) expect(c.method).not.toBe("GET");
    expect(c.url).not.toMatch(/calendarList|\/calendars\/(?!primary\/events)/);
  }
}
const ids = async (db: IDBDatabase) => (await stores(db).own_block.getAll()).map((b) => b.eventId).sort();
const planned = (w: World) => [...w.events.keys()].filter((k) => k !== "foreign-1").sort();

describe("issue 205: re-plan today on demand and tomorrow nightly", () => {
  it("criterion 1 (replanDay for tomorrow): reads Canvas with GET only, one free/busy query for the whole window of tomorrow, plans six actions per course within H and inserts the blocks", async () => {
    const db = await fresh();
    const w = new World([MATH(), STAT()]);
    w.busy = [range(4, 8, 10)]; // the foreign event's slot
    const run = await tomorrow(db, w);

    expect(w.calls.filter((c) => c.url.startsWith(CANVAS)).length).toBeGreaterThan(0);
    const fb = w.calls.filter((c) => c.url === `${GOOGLE}/freeBusy`);
    expect(fb).toHaveLength(1);
    expect(fb[0].body).toMatchObject({ timeMin: new Date(local(4, 8)).toISOString(), timeMax: new Date(local(4, 22)).toISOString() });
    expect(run).toMatchObject({ day: "tomorrow", date: "2026-12-04", source: "free/busy", H: 6 });
    for (const c of run.courses) expect(c.rows!.map((r) => r.hours)).toEqual([0, 1, 2, 3, 4, 5]);
    expect(run.total).toBeLessThanOrEqual(run.H);
    // Balanced on the committed course_relative tables (#270): 3 h each.
    expect(run.courses.map((c) => [c.code, c.hours])).toEqual([["STAT 230", 3], ["MATH 100", 3]]);
    // Blocks go into tomorrow's free time after the busy 08:00-10:00, course codes and hours only in the titles.
    const posts = w.calls.filter((c) => c.method === "POST" && c.url === `${GOOGLE}/calendars/primary/events`);
    expect(posts.map((c) => c.body)).toMatchObject([
      { summary: "STAT 230: 3 h study", transparency: "transparent" },
      { summary: "MATH 100: 3 h study", transparency: "transparent" },
    ]);
    const times = posts.map((c) => {
      const b = c.body as { start: { dateTime: string }; end: { dateTime: string } };
      return [Date.parse(b.start.dateTime), Date.parse(b.end.dateTime)];
    });
    expect(times).toEqual([[local(4, 10), local(4, 13)], [local(4, 13), local(4, 16)]]);
    expect(await ids(db)).toEqual(planned(w));
    expect(run.written).toEqual({ created: 2, updated: 0, removed: 0 });
    privacy(w.calls);
  });

  it("criterion 2: 'Plan today' does the same for today using today's remaining free time (free/busy from now to the window end)", async () => {
    const db = await fresh();
    // A block from this morning has already been studied: it is left alone and stays busy.
    const morning: OwnBlock = { eventId: "bsp-morning", course: "MATH 100", date: "2026-12-03", ...range(3, 9, 11), hoursAction: 2 };
    await stores(db).own_block.put(morning);
    const w = new World([MATH(), STAT()]);
    w.events.set("bsp-morning", {});
    w.busy = [range(3, 9, 11), range(3, 13, 14)];
    const run = await replanDay({ day: "today", now: new Date(), token: "tok", deps: { db, fetchFn: w.fetch } });

    const fb = w.calls.filter((c) => c.url === `${GOOGLE}/freeBusy`);
    expect(fb).toHaveLength(1);
    expect(fb[0].body).toMatchObject({ timeMin: NOON.toISOString(), timeMax: new Date(local(3, 22)).toISOString() });
    expect(run).toMatchObject({ day: "today", date: "2026-12-03", H: 6 });
    // 12:00-13:00 holds 1 h, 14:00-22:00 the rest: every block starts at or after now and avoids 13:00-14:00.
    for (const c of w.calls.filter((c) => c.method === "POST" && c.url.endsWith("/events"))) {
      const b = c.body as { start: { dateTime: string }; end: { dateTime: string } };
      expect(Date.parse(b.start.dateTime)).toBeGreaterThanOrEqual(NOON.getTime());
      expect(Date.parse(b.end.dateTime) <= local(3, 13) || Date.parse(b.start.dateTime) >= local(3, 14)).toBe(true);
    }
    expect(w.calls.some((c) => c.url.includes("bsp-morning"))).toBe(false);
    expect(await stores(db).own_block.get("bsp-morning")).toEqual(morning);
    privacy(w.calls);
  });

  it("criterion 3: re-planning a day patches blocks whose time or hours changed, deletes blocks no longer in the plan and inserts new ones; unchanged blocks cause no request", async () => {
    const db = await fresh();
    const w = new World([MATH(), STAT()]);
    w.busy = [range(4, 8, 10)];
    await tomorrow(db, w); // STAT 10-13 (bsp-1), MATH 13-16 (bsp-2)
    expect(w.calendarWrites()).toEqual(["POST new", "POST new"]);

    w.calls = [];
    const same = await tomorrow(db, w);
    expect(w.calendarWrites()).toEqual([]);
    expect(same.message).toBe("Google Calendar already matched this plan, so nothing was sent.");

    // STAT is unticked, COSC is new, and 08:00-10:00 is free again. MATH moves (PATCH), STAT goes (DELETE), COSC is new (POST).
    await stores(db).settings.put({ id: "default", lambda_preset: "grades", ticked: { 2: false } });
    w.courses.push(course(3, "COSC_O 121 001 2026W1", "2026-12-08"));
    w.busy = [];
    w.calls = [];
    const run = await tomorrow(db, w);
    expect(run.courses.map((c) => [c.code, c.hours])).toEqual([["COSC 121", 3], ["MATH 100", 3]]); // #270 tables
    expect(w.calendarWrites().sort()).toEqual(["DELETE bsp-1", "PATCH bsp-2", "POST new"]);
    expect(w.events.get("bsp-2")).toMatchObject({ summary: "MATH 100: 3 h study" });
    expect(run.written).toEqual({ created: 1, updated: 1, removed: 1 });
    expect(await ids(db)).toEqual(planned(w));
    privacy(w.calls);
  });

  it("criterion 4: events not created by the planner are never patched or deleted; a foreign event id in the calendar is untouched", async () => {
    const db = await fresh();
    const w = new World([MATH(), STAT()]);
    w.busy = [range(4, 8, 10)]; // foreign-1 lives here
    // A planner block on another day is not this run's business either.
    const other: OwnBlock = { eventId: "bsp-other-day", course: "MATH 100", date: "2026-12-05", ...range(5, 8, 9), hoursAction: 1 };
    await stores(db).own_block.put(other);
    w.events.set("bsp-other-day", {});
    await tomorrow(db, w);
    await stores(db).settings.put({ id: "default", lambda_preset: "wellbeing" });
    await tomorrow(db, w);
    w.courses = [course(1, "MATH_O 100 001 2026W1", "2026-12-10", [0.1, 0.1, 0.1, 0.1, 0.1, 0.1])]; // rest day: deletes only
    await tomorrow(db, w);

    expect(w.calls.filter((c) => c.method === "PATCH" || c.method === "DELETE").length).toBeGreaterThan(0); // re-plans did patch and delete
    expect(w.events.get("foreign-1")).toEqual({ summary: "Dentist" });
    for (const c of w.calls) expect(c.url).not.toContain("foreign-1");
    for (const c of w.calls) expect(c.url).not.toContain("bsp-other-day");
    expect(await stores(db).own_block.get("bsp-other-day")).toEqual(other);
    // Every PATCH or DELETE named an id the planner had stored, and no request read the calendar's events.
    expect(w.calls.filter((c) => c.method === "GET" && c.url.startsWith(GOOGLE))).toEqual([]);
    privacy(w.calls);
  });

  it("a rest day deletes the planner's stored blocks for that day and writes nothing", async () => {
    const db = await fresh();
    const w = new World([MATH(), STAT()]);
    await tomorrow(db, w);
    // New grades put both targets out of reach: bounds settle both courses at 0 h.
    w.courses = w.courses.map((c) => ({ ...c, scores: [0.1, 0.1, 0.1, 0.1, 0.1, 0.1] }));
    w.calls = [];
    const run = await tomorrow(db, w);
    expect(run.courses.map((c) => [c.hours, c.bound])).toEqual([[0, "out of reach"], [0, "out of reach"]]);
    expect(w.calendarWrites().sort()).toEqual(["DELETE bsp-1", "DELETE bsp-2"]);
    expect(await ids(db)).toEqual([]);
    expect(planned(w)).toEqual([]);
    expect(run.message).toMatch(/^Rest day: no study blocks\. Google Calendar updated: 0 created, 0 updated, 2 removed\.$/);
  });

  it("not connected: the plan is made with the manual hours and stored, and no request goes to Google at all", async () => {
    const db = await fresh();
    await stores(db).availability.put({ id: "default", weekly_defaults: [{ day: 5, minutes: 240 }], busy_blocks: [] }); // Friday 4 h
    const w = new World([MATH(), STAT()]);
    const run = await tomorrow(db, w, null);
    expect(w.calls.filter((c) => !c.url.startsWith(CANVAS))).toEqual([]);
    expect(run).toMatchObject({ source: "manual", H: 4, written: null });
    expect(run.total).toBeGreaterThan(0);
    expect(run.message).toBe(
      "The plan is shown here, but nothing was written to a calendar: Google Calendar is not connected. Choose Connect Google Calendar first.",
    );
    expect(await stores(db).plan_run.get("last")).toEqual(run);
    privacy(w.calls);
  });

  it("free/busy fails: nothing is written and the run says the earlier blocks are still there", async () => {
    const db = await fresh();
    const w = new World([MATH(), STAT()]);
    await tomorrow(db, w);
    const down = (async (u: RequestInfo | URL, i?: RequestInit) =>
      String(u) === `${GOOGLE}/freeBusy` ? new Response("", { status: 503 }) : w.fetch(u, i)) as typeof fetch;
    w.calls = [];
    const run = await replanDay({ day: "tomorrow", now: new Date(), token: "tok", deps: { db, fetchFn: down } });
    expect(w.calendarWrites()).toEqual([]);
    expect(run.written).toBeNull();
    expect(run.message).toBe("Could not reach Google Calendar; using your manual hours. Nothing was written to Google Calendar, so it still shows the earlier blocks.");
    expect(await ids(db)).toEqual(planned(w));
  });

  it("a failure mid-sync keeps the stored blocks equal to what Google has, says what happened, and the next run finishes without duplicates", async () => {
    const db = await fresh();
    const w = new World([MATH(), STAT()]);
    w.failWrite = { n: 2, status: 500 };
    const run = await tomorrow(db, w);
    expect(run.written).toEqual({ created: 1, updated: 0, removed: 0 });
    expect(run.message).toBe(
      "Google Calendar stopped with an error (Google Calendar error 500) after 1 created, 0 updated, 0 removed. Those changes were kept and recorded; the next plan sends the rest.",
    );
    expect(await ids(db)).toEqual(planned(w));

    w.failWrite = null;
    w.calls = [];
    await tomorrow(db, w);
    expect(w.calendarWrites()).toEqual(["POST new"]);
    expect(await ids(db)).toEqual(planned(w));
    expect(planned(w)).toHaveLength(2);
  });

  it("criterion 6 (storage): the last plan, its EU table and the time it ran are stored locally", async () => {
    const db = await fresh();
    const w = new World([MATH(), STAT()]);
    const run = await tomorrow(db, w);
    const stored = await stores(db).plan_run.get("last");
    expect(stored).toEqual(run);
    expect(stored!.ran_at).toBe(NOON.toISOString());
    expect(stored!.courses.every((c) => c.rows!.length === 6 && c.rows!.every((r) => Number.isFinite(r.eu)))).toBe(true);
    expect(stored!.eu).toEqual(expect.any(Number));
  });
});

describe("a token Google rejects (401)", () => {
  const identity = () => ({ getAuthToken: vi.fn(), removeCachedAuthToken: vi.fn(async (o: { token: string }) => void o) });

  it("on free/busy: the token is removed from Chrome's cache, nothing is written, and the run says the sign-in expired", async () => {
    const db = await fresh();
    const w = new World([MATH(), STAT()]);
    w.freeBusyStatus = 401;
    const id = identity();
    const run = await tomorrow(db, w, "tok", { identity: id });
    expect(id.removeCachedAuthToken).toHaveBeenCalledWith({ token: "tok" });
    expect(w.calendarWrites()).toEqual([]);
    expect(run.written).toBeNull();
    expect(run.message).toBe(
      "Your Google sign-in has expired. Choose Connect Google Calendar to sign in again. Using your manual hours. " +
        "Nothing was written to Google Calendar, so it still shows the earlier blocks.",
    );
    expect(run.message).not.toMatch(/Could not reach/);
  });

  it("partway through a sync: the token is removed, the run says the sign-in expired, and what went through stays recorded", async () => {
    const db = await fresh();
    const w = new World([MATH(), STAT()]);
    w.failWrite = { n: 2, status: 401 };
    const id = identity();
    const run = await tomorrow(db, w, "tok", { identity: id });
    expect(id.removeCachedAuthToken).toHaveBeenCalledWith({ token: "tok" });
    expect(run.message).toBe(
      "Your Google sign-in has expired. Choose Connect Google Calendar to sign in again. Google Calendar stopped after 1 created, " +
        "0 updated, 0 removed; those changes were kept and recorded, and the next plan sends the rest.",
    );
    expect(await ids(db)).toEqual(planned(w));
  });
});

describe("no overlapping runs", () => {
  afterEach(() => vi.unstubAllGlobals());

  it("two concurrent today-runs on the same calendar create each block once (replanDay holds an exclusive Web Lock)", async () => {
    // A minimal exclusive LockManager: requests for one name run one after another, in order.
    const names: string[] = [];
    let tail: Promise<unknown> = Promise.resolve();
    const request = (name: string, opts: { mode: string }, cb: () => Promise<unknown>) => {
      names.push(`${name}:${opts.mode}`);
      const run = tail.then(cb);
      tail = run.catch(() => {});
      return run;
    };
    vi.stubGlobal("navigator", { locks: { request } });
    const db = await fresh();
    const w = new World([MATH(), STAT()]);
    const today = () => replanDay({ day: "today", now: new Date(), token: "tok", deps: { db, fetchFn: w.fetch } });
    await Promise.all([today(), today()]);
    expect(names).toEqual(["bsp-replan:exclusive", "bsp-replan:exclusive"]);
    expect(w.calendarWrites()).toEqual(["POST new", "POST new"]);
    expect(planned(w)).toHaveLength(2);
    expect(await ids(db)).toEqual(planned(w));
  });
});

describe("short course codes in the calendar", () => {
  it("calendarKeys gives the short code, and the full Canvas code when there is none or two courses of the day share one", () => {
    expect(calendarKeys(["MATH_O 100 001 2026W1", "STAT_O 230 001 2026W1", "CPSC_V 110 101 2026W1"])).toEqual(["MATH 100", "STAT 230", "CPSC_V 110 101 2026W1"]);
    expect(calendarKeys(["MATH_O 100 001 2026W1", "MATH_O 100 002 2026W1", "STAT_O 230 001 2026W1"])).toEqual([
      "MATH_O 100 001 2026W1", "MATH_O 100 002 2026W1", "STAT 230",
    ]);
  });

  it("titles, own_block.course and the stored run use the short code; a block stored earlier under the long code is replaced, never duplicated", async () => {
    const db = await fresh();
    const w = new World([MATH()]);
    // A block an earlier version wrote under the full Canvas code, in the slot the new plan uses.
    const old: OwnBlock = { eventId: "bsp-long", course: "MATH_O 100 001 2026W1", date: "2026-12-04", ...range(4, 8, 11), hoursAction: 3 };
    await stores(db).own_block.put(old);
    w.events.set("bsp-long", { summary: "MATH_O 100 001 2026W1: 3 h study" });
    w.busy = [range(4, 8, 11)];
    const run = await tomorrow(db, w);
    expect(run.courses.map((c) => c.code)).toEqual(["MATH 100"]);
    expect(w.calendarWrites().sort()).toEqual(["DELETE bsp-long", "POST new"]);
    expect([...w.events.values()].filter((e) => (e as { summary: string }).summary.includes("MATH"))).toMatchObject([
      { summary: `MATH 100: ${run.courses[0].hours} h ${run.courses[0].hours === 1 ? "review" : "study"}` },
    ]);
    expect((await stores(db).own_block.getAll()).map((b) => b.course)).toEqual(["MATH 100"]);
    // The next run matches the stored short-code block: no request.
    w.calls = [];
    await tomorrow(db, w);
    expect(w.calendarWrites()).toEqual([]);
  });
});

const ps = (run: Awaited<ReturnType<typeof tomorrow>>, code = "MATH") => run.courses.find((c) => c.code.startsWith(code))!.rows!.map((r) => r.p);
const stress = (run: Awaited<ReturnType<typeof tomorrow>>) => run.courses[0].rows!.map((r) => r.eStress);

// The timer-session and stress-tap halves of criterion 5 belong to #198 and #199 (PM ruling); #205 keeps these two.
describe("criterion 5: a new grade or a changed deadline changes the evidence used by the next plan", () => {

  it("a new grade (read from Canvas into storage) changes the next plan's evidence", async () => {
    const db = await fresh();
    const w = new World([MATH()]);
    const before = await tomorrow(db, w, null);
    w.courses[0].scores[7] = 0.2; // Assignment 8 (module 107, due Dec 1) is graded
    const after = await tomorrow(db, w, null);
    expect(ps(after)).not.toEqual(ps(before));
    expect((await stores(db).submission_history.getAll()).some((s) => s.item_id === "assignment:108")).toBe(true);
  });

  it("a changed deadline (read from Canvas into storage) changes the next plan's evidence", async () => {
    const db = await fresh();
    const w = new World([MATH()]);
    const before = await tomorrow(db, w, null);
    w.courses[0].examDay = "2026-12-06";
    const after = await tomorrow(db, w, null);
    expect([before.courses[0].days_to_exam, after.courses[0].days_to_exam]).toEqual([6, 2]);
    expect(ps(after)).not.toEqual(ps(before));
  });

});

// Plumbing only: these use stand-in callers; ui/studySoFar.test.tsx (#198) and ui/stressTap.test.tsx (#199) use real storage.
describe("replanDay inputs for #198 and #199", () => {
  it("replanDay passes a Study so far level through to the evidence when a caller supplies one", async () => {
    const db = await fresh();
    const w = new World([MATH()]);
    // A stand-in caller: any stored session for the course reads as high Study so far.
    const studySoFar = async () =>
      (await stores(db).study_session.getAll()).some((s) => s.course_id === 1) ? { 1: "high" as const } : null;
    const before = await tomorrow(db, w, null, { studySoFar });
    await stores(db).study_session.put({
      session_id: "s1", course_id: 1, module_id: 107, started_at: new Date(local(3, 9)).toISOString(),
      ended_at: new Date(local(3, 11)).toISOString(), active_minutes: 120,
    });
    const after = await tomorrow(db, w, null, { studySoFar });
    expect(ps(after)).not.toEqual(ps(before));
  });

  it("replanDay passes a stress tap through to the evidence when a caller supplies one", async () => {
    const db = await fresh();
    const w = new World([MATH()]);
    const before = await tomorrow(db, w, null);
    const after = await tomorrow(db, w, null, { tap: async () => ({ level: "high", at: new Date().toISOString() }) });
    expect(stress(after)).not.toEqual(stress(before));
    expect(ps(after)).toEqual(ps(before)); // 5e: stress never changes P(grade)
  });
});
