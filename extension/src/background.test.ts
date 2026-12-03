import "fake-indexeddb/auto";
import { IDBFactory } from "fake-indexeddb";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { EVENTS_SCOPE } from "./calendar/events";
import { FREEBUSY_SCOPE } from "./calendar/freebusy";
import { courseKey } from "./model/v3/evidence";
import { bundledCptsV3 } from "./model/v3/loadCpts";
import { NIGHTLY_ALARM, nextNightly, nightlyDay } from "./planner/nightly";
import { planDay } from "./planner/planDay";
import { CANVAS, course, GOOGLE, World } from "./planner/replan.fixture";
import { openDb, stores, type PlanRun } from "./storage/db";

const local = (day: number, h: number) => new Date(2026, 11, day, h).getTime();

/** A fake chrome with alarms and identity; the worker registers its listener on import. */
function fakeChrome(token: string | null) {
  const created: { name: string; when: number }[] = [];
  const listeners: ((a: chrome.alarms.Alarm) => unknown)[] = [];
  const getAuthToken = vi.fn(async (o: { interactive: boolean; scopes: string[] }) => {
    void o;
    if (!token) throw new Error("OAuth2 not granted or revoked.");
    return { token };
  });
  const chrome = {
    alarms: {
      get: vi.fn(async (name: string) => created.filter((a) => a.name === name).map((a) => ({ name: a.name, scheduledTime: a.when })).pop()),
      create: vi.fn(async (name: string, info: { when: number }) => void created.push({ name, when: info.when })),
      onAlarm: { addListener: (f: (a: chrome.alarms.Alarm) => unknown) => void listeners.push(f) },
    },
    identity: { getAuthToken },
    runtime: {
      onStartup: { addListener: (f: () => void) => void startup.push(f) },
      onInstalled: { addListener: (f: () => void) => void installed.push(f) },
    },
  };
  const startup: (() => void)[] = [];
  const installed: (() => void)[] = [];
  const fire = (scheduledTime: number) => listeners[0]({ name: NIGHTLY_ALARM, scheduledTime }) as Promise<PlanRun>;
  return { chrome, created, getAuthToken, fire, startup, installed };
}

let world: World;
async function start(o: { connected: boolean; token: string | null }) {
  const fake = fakeChrome(o.token);
  vi.stubGlobal("chrome", fake.chrome);
  vi.stubGlobal("fetch", world.fetch);
  const db = await openDb();
  // Grades first (lambda 0.5). At the presets 0.5 / 1 / 2 (#286) the fixture's MATH 100 student studies at every
  // preset; the expected blocks below are measured at Grades first.
  await stores(db).settings.put({ id: "default", lambda_preset: "grades", calendar_connected: o.connected });
  vi.resetModules();
  await import("./background");
  return { ...fake, db };
}

beforeEach(() => {
  vi.useFakeTimers({ toFake: ["Date"] });
  vi.setSystemTime(new Date(2026, 11, 3, 20)); // Thursday 20:00 local
  vi.stubGlobal("indexedDB", new IDBFactory()); // a fresh "study-planner" database per test
  world = new World([course(1, "MATH_O 100 001 2026W1", "2026-12-10"), course(2, "STAT_O 230 001 2026W1", "2026-12-08")]);
});
afterEach(() => {
  vi.useRealTimers();
  vi.unstubAllGlobals();
  vi.restoreAllMocks();
});

describe("issue 205: the nightly job", () => {
  it("criterion 1: the nightly alarm plans tomorrow: reads Canvas (GET only), builds evidence, runs the v3 inference for all six actions per course, solves the DP within H and syncs the calendar", async () => {
    const w = await start({ connected: true, token: "tok" });
    // Worker start arms one alarm for 21:00 tonight.
    expect(w.created).toEqual([{ name: NIGHTLY_ALARM, when: local(3, 21) }]);

    vi.setSystemTime(local(3, 21));
    world.busy = [{ start: new Date(local(4, 8)).toISOString(), end: new Date(local(4, 10)).toISOString() }];
    const run = await w.fire(local(3, 21));

    // Re-armed for tomorrow night; the token was asked for silently with exactly the two scopes.
    expect(w.created.at(-1)).toEqual({ name: NIGHTLY_ALARM, when: local(4, 21) });
    expect(w.getAuthToken).toHaveBeenCalledWith({ interactive: false, scopes: [FREEBUSY_SCOPE, EVENTS_SCOPE] });
    // Canvas: GET only.
    const canvas = world.calls.filter((c) => c.url.startsWith(CANVAS));
    expect(canvas.length).toBeGreaterThan(0);
    expect(canvas.every((c) => c.method === "GET")).toBe(true);
    // One free/busy query for tomorrow's whole window.
    expect(world.calls.filter((c) => c.url === `${GOOGLE}/freeBusy`).map((c) => c.body)).toMatchObject([
      { timeMin: new Date(local(4, 8)).toISOString(), timeMax: new Date(local(4, 22)).toISOString() },
    ]);
    // The plan is planDay's for tomorrow on what the run loaded: six actions per course, the DP within H.
    const db = w.db;
    const want = planDay({
      cpts: bundledCptsV3(), courses: await stores(db).course_cache.getAll(), submissions: await stores(db).submission_history.getAll(),
      now: new Date(), planned: new Date(2026, 11, 4), targets: {}, lambda: "grades", budget: { hours: 6, source: "free/busy" }, studySoFar: null,
    });
    expect(run).toMatchObject({ day: "tomorrow", date: "2026-12-04", H: 6, source: "free/busy", total: want.plan!.total, eu: want.plan!.eu });
    expect(run.courses.map((c) => [c.code, c.hours, c.rows])).toEqual(want.courses.map((c) => [courseKey(c.course.course_code), c.hours, c.rows]));
    expect(run.courses.every((c) => c.rows!.length === 6)).toBe(true);
    // The expected requests: one insert per planned course, in tomorrow's free time after 10:00.
    const writes = world.calls.filter((c) => c.url.startsWith(`${GOOGLE}/calendars/`));
    expect(writes.map((c) => [c.method, c.url, (c.body as { summary: string }).summary, Date.parse((c.body as { start: { dateTime: string } }).start.dateTime)])).toEqual([
      ["POST", `${GOOGLE}/calendars/primary/events`, "STAT 230: 3 h study", local(4, 10)], // #270 tables: 3 h each
      ["POST", `${GOOGLE}/calendars/primary/events`, "MATH 100: 3 h study", local(4, 13)],
    ]);
    expect((await stores(db).own_block.getAll()).map((b) => [b.eventId, b.date])).toEqual([["bsp-1", "2026-12-04"], ["bsp-2", "2026-12-04"]]);
    expect(await stores(db).plan_run.get("last")).toEqual(run);
    for (const c of world.calls) expect(["canvas.ubc.ca", "www.googleapis.com"]).toContain(new URL(c.url).host);
  });

  it("not connected: the nightly run never asks Chrome for a token, sends nothing to Google and records why", async () => {
    const w = await start({ connected: false, token: "tok" });
    vi.setSystemTime(local(3, 21));
    const run = await w.fire(local(3, 21));
    expect(w.getAuthToken).not.toHaveBeenCalled();
    expect(world.calls.filter((c) => !c.url.startsWith(CANVAS))).toEqual([]);
    expect(run.day).toBe("tomorrow");
    expect(run.message).toBe(
      "The plan is shown here, but nothing was written to a calendar: Google Calendar is not connected. Open the popup and choose Connect Google Calendar.",
    );
  });

  it("connected but no silent token: plans without writing and records why", async () => {
    const w = await start({ connected: true, token: null });
    vi.setSystemTime(local(3, 21));
    const run = await w.fire(local(3, 21));
    expect(w.getAuthToken).toHaveBeenCalledWith(expect.objectContaining({ interactive: false }));
    expect(world.calls.filter((c) => !c.url.startsWith(CANVAS))).toEqual([]);
    expect(run.written).toBeNull();
    expect(run.message).toMatch(/nothing was written to a calendar: Chrome had no Google sign-in for the planner at the nightly run/);
  });

  it("Chrome closed at 21:00: the missed alarm fires the next morning and plans today, from now", async () => {
    const w = await start({ connected: true, token: "tok" });
    vi.setSystemTime(local(4, 9));
    const run = await w.fire(local(3, 21));
    expect(run).toMatchObject({ day: "today", date: "2026-12-04" });
    expect(world.calls.filter((c) => c.url === `${GOOGLE}/freeBusy`).map((c) => c.body)).toMatchObject([
      { timeMin: new Date(local(4, 9)).toISOString(), timeMax: new Date(local(4, 22)).toISOString() },
    ]);
    expect(w.created.at(-1)).toEqual({ name: NIGHTLY_ALARM, when: local(4, 21) });
  });

  it("a run that cannot be worked out is stored as the last run, so the popup shows what happened", async () => {
    const w = await start({ connected: true, token: "tok" });
    await stores(w.db).settings.put({ id: "default", lambda_preset: "nope" as never, calendar_connected: true });
    vi.setSystemTime(local(3, 21));
    const run = await w.fire(local(3, 21));
    expect(run.message).toMatch(/^The nightly plan could not be worked out \(.+\), so nothing was sent to Google Calendar\.$/);
    expect(await stores(w.db).plan_run.get("last")).toEqual(run);
    expect(world.calls.filter((c) => c.url.startsWith(`${GOOGLE}/calendars/`))).toEqual([]);
  });

  it("a browser restart that cleared the alarm: onStartup (and onInstalled) arms 21:00 again, without a second alarm when one exists", async () => {
    const w = await start({ connected: true, token: "tok" });
    expect(w.created).toEqual([{ name: NIGHTLY_ALARM, when: local(3, 21) }]);
    w.created.length = 0; // Chrome cleared the alarms on restart
    vi.setSystemTime(local(4, 8));
    w.startup.forEach((f) => f());
    await vi.waitFor(() => expect(w.created).toEqual([{ name: NIGHTLY_ALARM, when: local(4, 21) }]));
    w.installed.forEach((f) => f());
    await new Promise((r) => setTimeout(r, 0));
    expect(w.created).toHaveLength(1); // already armed: not created twice
    w.created.length = 0;
    w.installed.forEach((f) => f());
    await vi.waitFor(() => expect(w.created).toEqual([{ name: NIGHTLY_ALARM, when: local(4, 21) }]));
  });

  it("a database that will not open still re-arms the next night before failing", async () => {
    const w = await start({ connected: true, token: "tok" });
    vi.stubGlobal("indexedDB", { open: () => { throw new Error("disk full"); } });
    vi.spyOn(console, "error").mockImplementation(() => {});
    vi.setSystemTime(local(3, 21));
    expect(await w.fire(local(3, 21))).toBeNull();
    expect(w.created.at(-1)).toEqual({ name: NIGHTLY_ALARM, when: local(4, 21) });
    expect(world.calls).toEqual([]);
  });

  it("nextNightly is the next 21:00 local strictly after now; nightlyDay plans tomorrow on time and today after a missed night", () => {
    expect(nextNightly(new Date(local(3, 20)))).toBe(local(3, 21));
    expect(nextNightly(new Date(local(3, 21)))).toBe(local(4, 21));
    expect(nightlyDay(local(3, 21), new Date(local(3, 23)))).toBe("tomorrow");
    expect(nightlyDay(local(3, 21), new Date(local(4, 0)))).toBe("today");
  });
});
