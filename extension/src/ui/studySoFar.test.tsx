// @vitest-environment jsdom
import "fake-indexeddb/auto";
import { cleanup, fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { NIGHTLY_ALARM, onNightlyAlarm } from "../planner/nightly";
import { replanDay } from "../planner/replan";
import { course, World } from "../planner/replan.fixture";
import { periodStart, planTodayFromStorage, studySoFarFromStorage } from "../planner/studySoFar";
import type { CourseCache } from "../canvas/load";
import { openDb, stores, type PlanRun, type StudySession } from "../storage/db";
import { App } from "./App";
import { loadCanvasToDb } from "./open";

/** Local noon on Thursday Dec 3 2026 (the fixture's dates fall on the same local days in UTC and North America). */
const NOON = new Date(2026, 11, 3, 12);
beforeEach(() => {
  vi.useFakeTimers({ toFake: ["Date"] });
  vi.setSystemTime(NOON);
});
afterEach(() => {
  cleanup();
  vi.useRealTimers();
  vi.unstubAllGlobals();
});

let n = 0;
/** A fresh database holding the fake Canvas's two courses (MATH 100 is id 1, STAT 230 id 2); each has a midterm on Oct 20. */
async function setup() {
  const db = await openDb(`study-so-far-${n++}`);
  const world = new World([course(1, "MATH_O 100 001 2026W1", "2026-12-10"), course(2, "STAT_O 230 001 2026W1", "2026-12-08")]);
  await loadCanvasToDb(db, world.fetch);
  await stores(db).availability.put({ id: "default", weekly_defaults: [{ day: 4, minutes: 180 }], busy_blocks: [] });
  return { db, world };
}
/** A finished timer session for a course, `minutes` long, started on Dec `day` at `hour` local. */
const session = (id: string, course_id: number, day: number, hour: number, minutes = 60): StudySession => ({
  session_id: id, course_id, module_id: 105, started_at: new Date(2026, 11, day, hour).toISOString(),
  ended_at: new Date(2026, 11, day, hour, minutes).toISOString(), active_minutes: minutes,
});
const pRows = (run: PlanRun, code: string) => run.courses.find((c) => c.code === code)!.rows!.map((r) => r.p);

describe("issue 198: Study so far from real storage reaches the plan", () => {
  it("a new timer session for a course changes the Study so far level in the evidence the next plan uses, and so can change P(final >= t) for that course", async () => {
    const { db, world } = await setup();
    const seen: unknown[] = [];
    const deps = (now = new Date()) => {
      const hook = studySoFarFromStorage(db, now);
      return { db, fetchFn: world.fetch, studySoFar: async () => (seen.push(await hook()), seen[seen.length - 1] as Awaited<ReturnType<typeof hook>>) };
    };
    const before = await replanDay({ day: "today", now: new Date(), token: null, deps: deps() });
    expect(seen[0]).toEqual({ 1: null, 2: null }); // no override, no session: unobserved, the network infers it

    // The student finishes a timer session for MATH 100 (stored as the popup stores it). The next plan reads it.
    await stores(db).study_session.put(session("s1", 1, 2, 18));
    const after = await replanDay({ day: "today", now: new Date(), token: null, deps: deps() });
    expect(seen[1]).toEqual({ 1: "low", 2: null }); // one study day since the Oct 20 midterm: well under 2 a week
    expect(pRows(after, "MATH 100")).not.toEqual(pRows(before, "MATH 100"));
    expect(pRows(after, "STAT 230")).toEqual(pRows(before, "STAT 230")); // another course's evidence is untouched
  });

  it("an override set after the last session wins, and a timer session after the override ends it", async () => {
    const { db } = await setup();
    const levels = async () => (await studySoFarFromStorage(db, new Date())())!;
    await stores(db).study_session.put(session("s1", 1, 2, 18));
    expect((await levels())[1]).toBe("low");
    await stores(db).study_override.put({ canvas_course_id: 1, level: "high", set_at: new Date().toISOString() });
    expect((await levels())[1]).toBe("high"); // set at noon today, after the Dec 2 session
    // A session for another course does not end it.
    await stores(db).study_session.put(session("s2", 2, 3, 13));
    expect((await levels())[1]).toBe("high");
    // A session for MATH 100 after the override does: the timer speaks again.
    await stores(db).study_session.put(session("s3", 1, 3, 14));
    expect((await levels())[1]).toBe("low");
    // Clearing the override (removing its record) also ends it.
    await stores(db).study_override.put({ canvas_course_id: 2, level: "med", set_at: new Date(2026, 11, 3, 15).toISOString() });
    expect((await levels())[2]).toBe("med");
    await stores(db).study_override.delete(2);
    expect((await levels())[2]).toBe("low"); // its Dec 3 13:00 session is the timer's evidence
  });

  it("with neither an override nor a timer session the hook returns null for the course", async () => {
    const { db } = await setup();
    expect(await studySoFarFromStorage(db, new Date())()).toEqual({ 1: null, 2: null });
  });

  it("the nightly worker supplies Study so far through deps.studySoFar: a session saved before the run is in the stored plan", async () => {
    const { db, world } = await setup();
    vi.stubGlobal("fetch", world.fetch);
    const alarms = { get: vi.fn(async () => undefined), create: vi.fn(async () => undefined) };
    const alarm = { name: NIGHTLY_ALARM, scheduledTime: new Date(2026, 11, 3, 21).getTime() };
    const night = new Date(2026, 11, 3, 21);
    const run1 = (await onNightlyAlarm(alarm, { alarms, now: night, openDb: async () => db }))!;
    await stores(db).study_session.put(session("s1", 1, 2, 18));
    const run2 = (await onNightlyAlarm(alarm, { alarms, now: night, openDb: async () => db }))!;
    expect(pRows(run2, "MATH 100")).not.toEqual(pRows(run1, "MATH 100"));
    expect(pRows(run2, "STAT 230")).toEqual(pRows(run1, "STAT 230"));
  });

  it("the popup's Plan today supplies Study so far through deps.studySoFar: a stored override is in the plan it stores", async () => {
    const { db, world } = await setup();
    const none = await planTodayFromStorage(db, null, { fetchFn: world.fetch });
    await stores(db).study_override.put({ canvas_course_id: 1, level: "high", set_at: new Date().toISOString() });
    const high = await planTodayFromStorage(db, null, { fetchFn: world.fetch });
    expect(pRows(high, "MATH 100")).not.toEqual(pRows(none, "MATH 100"));
    expect((await stores(db).plan_run.get("last"))!.courses.find((c) => c.code === "MATH 100")!.rows!.map((r) => r.p)).toEqual(pRows(high, "MATH 100"));
  });
});

describe("issue 198: the popup control", () => {
  /** The popup over a stored database; overrides and sessions go to real storage as main.tsx saves them. */
  async function popup(sessions: StudySession[] = []) {
    const { db } = await setup();
    for (const s of sessions) await stores(db).study_session.put(s);
    render(
      <App
        save={async () => {}}
        initial={await stores(db).course_cache.getAll()}
        submissions={await stores(db).submission_history.getAll()}
        availability={(await stores(db).availability.get("default"))!}
        initialSessions={sessions}
        putSession={stores(db).study_session.put}
        overrides={await stores(db).study_override.getAll()}
        putOverride={stores(db).study_override.put}
        removeOverride={stores(db).study_override.delete}
      />,
    );
    return db;
  }
  const control = (code: string) => screen.getByRole("group", { name: `Study so far, ${code}` });
  const eu = (code: string) => screen.getByRole("table", { name: `${code}: each action taken alone` }).textContent;

  it("shows the level in use and its source in text, lets the student set low, med or high, and clear it", async () => {
    const db = await popup();
    expect(control("MATH_O 100 001 2026W1").textContent).toContain("Level in use: none, left for the model to infer. Source: inferred from graded work.");
    expect(screen.getByRole("button", { name: "Clear the Study so far level you set for MATH_O 100 001 2026W1" })).toHaveProperty("disabled", true);
    const inferred = eu("MATH_O 100 001 2026W1");

    fireEvent.click(within(control("MATH_O 100 001 2026W1")).getByRole("button", { name: "Set Study so far for MATH_O 100 001 2026W1 to high" }));
    await waitFor(() => expect(control("MATH_O 100 001 2026W1").textContent).toContain("Level in use: high. Source: set by you."));
    expect(within(control("MATH_O 100 001 2026W1")).getByRole("button", { name: "Set Study so far for MATH_O 100 001 2026W1 to high" }).getAttribute("aria-pressed")).toBe("true");
    expect(within(control("MATH_O 100 001 2026W1")).getByRole("button", { name: "Set Study so far for MATH_O 100 001 2026W1 to low" }).getAttribute("aria-pressed")).toBe("false");
    expect(control("STAT_O 230 001 2026W1").textContent).toContain("Source: inferred from graded work."); // per course
    expect(eu("MATH_O 100 001 2026W1")).not.toBe(inferred); // the live plan uses it
    expect(await stores(db).study_override.get(1)).toMatchObject({ level: "high", set_at: NOON.toISOString() });

    fireEvent.click(within(control("MATH_O 100 001 2026W1")).getByRole("button", { name: "Set Study so far for MATH_O 100 001 2026W1 to med" }));
    await waitFor(() => expect(control("MATH_O 100 001 2026W1").textContent).toContain("Level in use: med. Source: set by you."));
    expect((await stores(db).study_override.getAll())).toHaveLength(1); // replaced, not added

    fireEvent.click(screen.getByRole("button", { name: "Clear the Study so far level you set for MATH_O 100 001 2026W1" }));
    await waitFor(() => expect(control("MATH_O 100 001 2026W1").textContent).toContain("Source: inferred from graded work."));
    expect(await stores(db).study_override.getAll()).toEqual([]);
    expect(eu("MATH_O 100 001 2026W1")).toBe(inferred);
  });

  it("shows the timer as the source when a course has timer sessions and no override", async () => {
    await popup([session("s1", 1, 2, 18), session("s2", 1, 3, 9)]);
    expect(control("MATH_O 100 001 2026W1").textContent).toMatch(/Level in use: low\. Source: from the timer\./);
    expect(control("MATH_O 100 001 2026W1").textContent).toMatch(/From the timer: 2 study days since the last exam on 2026-10-20, over 6\.4 weeks, is 0\.3 a week/);
  });

  it("a session saved with the popup's timer ends the override and changes the level the live plan uses", async () => {
    const db = await popup();
    const code = "MATH_O 100 001 2026W1";
    fireEvent.click(within(control(code)).getByRole("button", { name: `Set Study so far for ${code} to high` }));
    await waitFor(() => expect(control(code).textContent).toContain("Source: set by you."));
    const high = eu(code);
    vi.setSystemTime(new Date(2026, 11, 3, 12, 5)); // after the override
    fireEvent.change(screen.getByRole("combobox", { name: "Course" }), { target: { value: "1" } });
    fireEvent.change(screen.getByRole("combobox", { name: "Module" }), { target: { value: "105" } });
    fireEvent.click(screen.getByRole("button", { name: "Start studying" }));
    vi.setSystemTime(new Date(2026, 11, 3, 12, 45));
    fireEvent.click(screen.getByRole("button", { name: "Stop" }));
    await waitFor(() => expect(control(code).textContent).toContain("Level in use: low. Source: from the timer."));
    expect(await stores(db).study_session.getAll()).toHaveLength(1);
    expect(eu(code)).not.toBe(high);
  });

  it("the Study so far control's own text says 'students like you' and never 'you will' (rule 6), in each of its three sources", async () => {
    await popup([session("s1", 1, 2, 18)]);
    const math = "MATH_O 100 001 2026W1";
    const stat = "STAT_O 230 001 2026W1";
    const text = (code: string) => control(code).textContent!;
    const rule6 = (code: string) => {
      expect(text(code)).toMatch(/students like you/i);
      expect(text(code)).not.toMatch(/you will/i);
    };
    expect(text(math)).toContain("Source: from the timer."); // MATH has a session, no override
    expect(text(stat)).toContain("Source: inferred from graded work."); // STAT has neither
    rule6(math);
    rule6(stat);
    fireEvent.click(within(control(math)).getByRole("button", { name: `Set Study so far for ${math} to low` }));
    await waitFor(() => expect(text(math)).toContain("Source: set by you."));
    rule6(math);
    rule6(stat);
  });
});

describe("issue 198: where the counting period starts", () => {
  const exam = (due_at: string) => ({ item_id: "x", name: "x", type: "exam" as const, due_at } as CourseCache["items"][number]);
  const c = (o: Partial<CourseCache>): CourseCache => ({
    canvas_course_id: 1, course_code: "X 100", term: null, instructor: null, events: null, syllabus: null, announcements: null, modules: [], items: [], ...o,
  });
  const ses = [session("a", 1, 2, 18), session("b", 1, 1, 9)];

  it("is the last exam dated before now, ignoring later exams", () => {
    expect(periodStart(c({ start_at: "2026-09-01T00:00:00Z", items: [exam(new Date(2026, 9, 20, 12).toISOString()), exam(new Date(2026, 10, 10, 12).toISOString()), exam(new Date(2026, 11, 10, 12).toISOString())] }), ses, "2026-11-20", NOON))
      .toEqual({ day: "2026-11-10", from: "last exam" });
  });
  it("is the course start when there is no earlier exam", () => {
    expect(periodStart(c({ start_at: new Date(2026, 8, 1, 12).toISOString(), items: [exam(new Date(2026, 11, 10, 12).toISOString())] }), ses, "2026-11-20", NOON))
      .toEqual({ day: "2026-09-01", from: "course start" });
  });
  it("is the day the timer was first used when Canvas gives no exam or start", () => {
    expect(periodStart(c({}), ses, "2026-11-20", NOON)).toEqual({ day: "2026-11-20", from: "first use" });
  });
  it("is the day of the course's earliest session when nothing else is known", () => {
    expect(periodStart(c({}), ses, null, NOON)).toEqual({ day: "2026-12-01", from: "first session" });
  });
});
