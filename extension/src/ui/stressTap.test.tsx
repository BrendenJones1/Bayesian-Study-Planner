// @vitest-environment jsdom
import "fake-indexeddb/auto";
import { cleanup, fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { localDay } from "../model/shared";
import { buildStressEvidence } from "../model/v3/evidence";
import { bundledCptsV3 } from "../model/v3/loadCpts";
import { queryStress } from "../model/v3/infer";
import { readTable } from "../model/v3/infer";
import { NIGHTLY_ALARM, onNightlyAlarm } from "../planner/nightly";
import { planDay } from "../planner/planDay";
import { course as fixtureCourse, NOW } from "../planner/planDay.fixture";
import { replanDay } from "../planner/replan";
import { course, World } from "../planner/replan.fixture";
import { latestTap, saveStressTap, stressTapFromStorage } from "../planner/stressTap";
import { planTodayFromStorage } from "../planner/studySoFar";
import { openDb, stores, type PlanRun } from "../storage/db";
import { App } from "./App";
import { loadCanvasToDb } from "./open";

/** Local noon on Thursday Dec 3 2026 (the fixture's dates fall on the same local days in UTC and North America). */
const NOON = new Date(2026, 11, 3, 12);
const ZONES = [undefined, "UTC", "America/Vancouver"] as const;
const TZ0 = process.env.TZ;
beforeEach(() => {
  vi.useFakeTimers({ toFake: ["Date"] });
  vi.setSystemTime(NOON);
});
afterEach(() => {
  cleanup();
  vi.useRealTimers();
  vi.unstubAllGlobals();
  if (TZ0 === undefined) delete process.env.TZ;
  else process.env.TZ = TZ0;
});

let n = 0;
/** A fresh database holding the fake Canvas's one course (MATH 100, id 1, final exam Dec 10) and 4 free hours on Thursdays. */
async function setup(minutes = 240) {
  const db = await openDb(`stress-tap-${n++}`);
  const world = new World([course(1, "MATH_O 100 001 2026W1", "2026-12-10")]);
  await loadCanvasToDb(db, world.fetch);
  await stores(db).availability.put({ id: "default", weekly_defaults: [{ day: 4, minutes }], busy_blocks: [] });
  // Grades first (lambda 1): the preset at which this student gets study hours since the presets became 1 / 5 / 20 (#269).
  await stores(db).settings.put({ id: "default", lambda_preset: "grades" });
  return { db, world };
}
const row = (run: PlanRun, key: "p" | "eStress") => run.courses[0].rows!.map((r) => r[key]);
const CODE = "MATH_O 100 001 2026W1";

describe("issue 199: the popup offers low / med / high and stores the tap with its date", () => {
  async function popup() {
    const { db } = await setup();
    const props = {
      save: async () => {},
      initial: await stores(db).course_cache.getAll(),
      submissions: await stores(db).submission_history.getAll(),
      availability: (await stores(db).availability.get("default"))!,
      stressTaps: await stores(db).stress_tap.getAll(),
      putStressTap: stores(db).stress_tap.put,
    };
    render(<App {...props} />);
    return db;
  }
  const control = () => screen.getByRole("group", { name: "Stress today" });
  const eu = () => screen.getByRole("table", { name: `${CODE}: each action taken alone` }).textContent;

  it("offers low, med and high as labelled buttons and stores the tapped level with its local date", async () => {
    const db = await popup();
    expect(control().textContent).toContain("No tap on 2026-12-03, so stress today is inferred from your upcoming deadlines.");
    for (const l of ["low", "med", "high"]) {
      const b = within(control()).getByRole("button", { name: `Set stress today to ${l}` });
      expect(b.getAttribute("aria-pressed")).toBe("false");
    }
    const inferred = eu();
    fireEvent.click(within(control()).getByRole("button", { name: "Set stress today to high" }));
    await waitFor(() => expect(control().textContent).toContain("Level in use: high, tapped on 2026-12-03."));
    expect(within(control()).getByRole("button", { name: "Set stress today to high" }).getAttribute("aria-pressed")).toBe("true");
    expect(within(control()).getByRole("button", { name: "Set stress today to low" }).getAttribute("aria-pressed")).toBe("false");
    expect(await stores(db).stress_tap.getAll()).toEqual([{ day: "2026-12-03", level: "high", at: NOON.toISOString() }]);
    expect(eu()).not.toBe(inferred); // the live plan uses it

    // A second tap the same day replaces the first.
    fireEvent.click(within(control()).getByRole("button", { name: "Set stress today to low" }));
    await waitFor(() => expect(control().textContent).toContain("Level in use: low, tapped on 2026-12-03."));
    expect(await stores(db).stress_tap.getAll()).toHaveLength(1);
    expect((await stores(db).stress_tap.get("2026-12-03"))!.level).toBe("low");
  });

  it("the control's own text says 'students like you' and never 'you will' (rule 6), with and without a tap", async () => {
    await popup();
    const rule6 = () => {
      expect(control().textContent).toMatch(/students like you/i);
      expect(control().textContent).not.toMatch(/you will/i);
    };
    rule6();
    fireEvent.click(within(control()).getByRole("button", { name: "Set stress today to med" }));
    await waitFor(() => expect(control().textContent).toContain("Level in use: med"));
    rule6();
  });
});

describe.each(ZONES)("issue 199: today is the student's local day (TZ=%s)", (tz) => {
  beforeEach(() => {
    if (tz) process.env.TZ = tz;
  });
  it("runs in the zone it names", () => {
    if (tz) expect(Intl.DateTimeFormat().resolvedOptions().timeZone).toBe(tz);
  });
  const cpts = bundledCptsV3();
  const { course: c } = fixtureCourse(1, "MATH_O 100 001 2026W1", "2026-12-10");
  const ev = (now: Date, tapAt: Date) => buildStressEvidence([c], [c.items[8].due_at!], now, cpts, { level: "high", at: tapAt.toISOString() });

  it("a tap dated today is passed as evidence Stress now (node 16); a tap from an earlier day is not, across local midnight", () => {
    const local = (day: number, h: number, m = 0) => new Date(2026, 11, day, h, m);
    // The clock is pinned to each plan's own `now`; the tap's day is the local day, not the UTC day.
    for (const [now, tapAt, counts] of [
      [local(3, 0, 10), local(3, 0, 5), true], // five past midnight, plan ten past: the same local day
      [local(3, 0, 10), local(2, 23, 50), false], // twenty minutes before: yesterday
      [local(3, 23, 55), local(3, 0, 5), true], // the whole local day counts
      [local(3, 23, 55), local(3, 23, 50), true],
      [local(4, 0, 5), local(3, 23, 50), false], // the next local day: yesterday's tap is gone
      [local(3, 12), local(3, 12, 30), false], // not yet made when the plan was made
    ] as const) {
      vi.setSystemTime(now);
      expect(localDay(tapAt.toISOString())).toBe(`2026-12-0${tapAt.getDate()}`);
      const e = ev(new Date(), tapAt);
      if (counts) expect(e).toHaveProperty("stress_now", "high");
      else expect(e).not.toHaveProperty("stress_now");
    }
  });

  it("a stored tap reaches the plan only on its own local day, read from real storage", async () => {
    const { db } = await setup();
    vi.setSystemTime(new Date(2026, 11, 3, 23, 50));
    await saveStressTap(db, "high", new Date());
    const hook = stressTapFromStorage(db);
    const tapAt = (await hook())!.at;
    expect(buildStressEvidence([c], [c.items[8].due_at!], new Date(), cpts, await hook())).toHaveProperty("stress_now", "high");
    vi.setSystemTime(new Date(2026, 11, 4, 0, 10)); // twenty minutes later, the next local day
    expect(buildStressEvidence([c], [c.items[8].due_at!], new Date(), cpts, await hook())).not.toHaveProperty("stress_now");
    expect((await hook())!.at).toBe(tapAt); // still stored, with its date; just not today's
  });
});

describe("issue 199: without a tap Stress now is unobserved and inferred from Load now", () => {
  const cpts = bundledCptsV3();
  const base = { days_left: "d3_7", base_load_tomorrow: "low" };

  it("no tap leaves stress_now out of the evidence, and the answer is the average over Stress now given Load now", () => {
    const { course: c } = fixtureCourse(1, "MATH_O 100 001 2026W1", "2026-12-10");
    expect(buildStressEvidence([c], [c.items[8].due_at!], new Date(NOW), cpts, null)).not.toHaveProperty("stress_now");
    expect(buildStressEvidence([c], [c.items[8].due_at!], new Date(NOW), cpts, latestTap([]))).not.toHaveProperty("stress_now");

    for (const load of ["low", "med", "high"]) {
      const none = queryStress(cpts, { ...base, load_now: load }, 2);
      // P(Stress now | Load now) from the shipped table; each tapped level fixes Stress now.
      const w = readTable("stress_now", cpts.tables.stress_now, [["load_now", ["low", "med", "high"]]], ["low", "med", "high"]);
      const i = ["low", "med", "high"].indexOf(load);
      const mix = [0, 0, 0];
      ["low", "med", "high"].forEach((s, k) => queryStress(cpts, { ...base, load_now: load, stress_now: s }, 2).forEach((p, j) => (mix[j] += w[i * 3 + k] * p)));
      mix.forEach((m, j) => expect(none[j]).toBeCloseTo(m, 12));
    }
  });

  it("Load now changes the untapped answer, and a tap makes Load now irrelevant to Stress now", () => {
    const at = (load: string, tap?: string) => queryStress(cpts, { ...base, load_now: load, ...(tap ? { stress_now: tap } : {}) }, 2);
    expect(at("low")).not.toEqual(at("high"));
    at("low", "med").forEach((p, j) => expect(p).toBeCloseTo(at("high", "med")[j], 12));
  });
});

describe("issue 199: the tap and the chance of reaching the target (invariant 5e)", () => {
  const { course: c, submissions } = fixtureCourse(1, "MATH_O 100 001 2026W1", "2026-12-10");
  const now = new Date(NOW);
  const day = (tap: "low" | "med" | "high" | null, H = 4) =>
    planDay({
      cpts: bundledCptsV3(), courses: [c], submissions, now, planned: now, targets: {}, lambda: "grades",
      budget: { hours: H, source: "manual" }, studySoFar: null, tap: tap && { level: tap, at: NOW },
    });

  it("the tap never changes P(final >= t) for any action in A = {0..5}", () => {
    const none = day(null).courses[0].rows!;
    expect(none.map((r) => r.hours)).toEqual([0, 1, 2, 3, 4, 5]);
    for (const level of ["low", "med", "high"] as const) {
      const rows = day(level).courses[0].rows!;
      expect(rows.map((r) => r.p)).toEqual(none.map((r) => r.p)); // exactly equal, for all six actions
      expect(rows.map((r) => r.eStress)).not.toEqual(none.map((r) => r.eStress)); // while the stress curve moved
    }
  });

  /**
   * Measured, not tuned: this is the repo's MATH 100 fixture (final in 7 days, grades as in planDay.fixture.ts), the
   * default target (72) and Grades first (lambda 1, the only preset at which this student studies at all since the
   * presets became 1 / 5 / 20, #269), with 4 free hours. On the committed course_relative tables (#270): no tap 2 h,
   * tap low 2 h, tap med 2 h, tap high 3 h.
   * The scenario was found by scanning, so the PR also reports how rare it is.
   */
  it("the tap can change the chosen hours: with 4 free hours, no tap plans 2 h and a high tap plans 3 h", () => {
    expect(day(null).courses[0].hours).toBe(2);
    expect(day("low").courses[0].hours).toBe(2);
    expect(day("med").courses[0].hours).toBe(2);
    expect(day("high").courses[0].hours).toBe(3);
  });
});

describe("issue 199: the stored tap is supplied through deps.tap in the popup and the nightly worker", () => {
  const stored = async (db: IDBDatabase, level: "low" | "med" | "high" = "high") => saveStressTap(db, level, new Date());

  it("replanDay called with deps.tap from real storage: a tap dated today changes the evidence the next plan uses, and never P", async () => {
    const { db, world } = await setup();
    const deps = { db, fetchFn: world.fetch, tap: stressTapFromStorage(db) };
    const before = await replanDay({ day: "today", now: new Date(), token: null, deps });
    await stored(db);
    const after = await replanDay({ day: "today", now: new Date(), token: null, deps });
    expect(row(after, "eStress")).not.toEqual(row(before, "eStress"));
    expect(row(after, "p")).toEqual(row(before, "p"));
  });

  it("a tap from an earlier day, in real storage, leaves the next plan's evidence as it was", async () => {
    const { db, world } = await setup();
    const deps = { db, fetchFn: world.fetch, tap: stressTapFromStorage(db) };
    const before = await replanDay({ day: "today", now: new Date(), token: null, deps });
    await saveStressTap(db, "high", new Date(2026, 11, 2, 23, 50));
    const after = await replanDay({ day: "today", now: new Date(), token: null, deps });
    expect(row(after, "eStress")).toEqual(row(before, "eStress"));
  });

  it("the popup's Plan today supplies the tap through deps.tap: a stored tap is in the plan it stores, and a high tap moves the hours from 2 to 3", async () => {
    const { db, world } = await setup();
    const none = await planTodayFromStorage(db, null, { fetchFn: world.fetch });
    await stored(db);
    const high = await planTodayFromStorage(db, null, { fetchFn: world.fetch });
    expect(row(high, "eStress")).not.toEqual(row(none, "eStress"));
    expect(row(high, "p")).toEqual(row(none, "p"));
    expect(none.H).toBe(4);
    expect([none.courses[0].hours, high.courses[0].hours]).toEqual([2, 3]);
    expect((await stores(db).plan_run.get("last"))!.courses[0].hours).toBe(3);
  });

  it("the nightly worker supplies the tap through deps.tap: a tap stored before the run is in the stored plan", async () => {
    const { db, world } = await setup();
    vi.stubGlobal("fetch", world.fetch);
    const alarms = { get: vi.fn(async () => undefined), create: vi.fn(async () => undefined) };
    const alarm = { name: NIGHTLY_ALARM, scheduledTime: new Date(2026, 11, 3, 21).getTime() };
    const night = new Date(2026, 11, 3, 21);
    const run1 = (await onNightlyAlarm(alarm, { alarms, now: night, openDb: async () => db }))!;
    await stored(db);
    const run2 = (await onNightlyAlarm(alarm, { alarms, now: night, openDb: async () => db }))!;
    expect(run2.day).toBe("tomorrow");
    expect(row(run2, "eStress")).not.toEqual(row(run1, "eStress"));
    expect(row(run2, "p")).toEqual(row(run1, "p"));
  });
});

describe("issue 199: the tap is never sent anywhere", () => {
  it("tapping in the popup, storing the tap and re-planning make no network call that carries it", async () => {
    const { db, world } = await setup();
    const spy = vi.fn(async () => new Response("{}"));
    vi.stubGlobal("fetch", spy);
    render(
      <App
        save={async () => {}}
        initial={await stores(db).course_cache.getAll()}
        submissions={await stores(db).submission_history.getAll()}
        availability={(await stores(db).availability.get("default"))!}
        putStressTap={stores(db).stress_tap.put}
      />,
    );
    fireEvent.click(screen.getByRole("button", { name: "Set stress today to high" }));
    await waitFor(() => expect(screen.getByRole("group", { name: "Stress today" }).textContent).toContain("Level in use: high"));
    await saveStressTap(db, "med", new Date());
    await stressTapFromStorage(db)();
    expect(await stores(db).stress_tap.getAll()).toHaveLength(1);
    expect(spy).not.toHaveBeenCalled(); // tap and store: no network at all

    // The re-plan reads Canvas (GET) through the injected fetch, exactly as it does without a tap, and nothing else.
    const calls = (tap: boolean) => {
      world.calls.length = 0;
      return replanDay({ day: "today", now: new Date(), token: null, deps: { db, fetchFn: world.fetch, ...(tap ? { tap: stressTapFromStorage(db) } : {}) } }).then(() =>
        world.calls.map((c) => `${c.method} ${c.url}`),
      );
    };
    const without = await calls(false);
    const withTap = await calls(true);
    expect(withTap).toEqual(without);
    expect(withTap.length).toBeGreaterThan(0);
    for (const c of world.calls) {
      expect(c.method).toBe("GET");
      expect(new URL(c.url).host).toBe("canvas.ubc.ca");
      expect(c.body).toBeUndefined();
      expect(c.url).not.toMatch(/stress|tap/i);
    }
    expect(spy).not.toHaveBeenCalled(); // nothing bypassed the injected fetch
  });
});
