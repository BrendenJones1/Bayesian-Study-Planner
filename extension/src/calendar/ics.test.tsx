// @vitest-environment jsdom
import "fake-indexeddb/auto";
import { cleanup, fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { replanDay } from "../planner/replan";
import { course, World } from "../planner/replan.fixture";
import { openDb, stores, type Availability, type PlanRun } from "../storage/db";
import { App } from "../ui/App";
import { loadCanvasToDb } from "../ui/open";
import { silentToken, studyWindow } from "./freebusy";
import { eventsToIcs, fold, planRunToIcs } from "./ics";
import type { CalendarEvent } from "./events";
import { InsufficientFreeTime, title } from "./events";

/** Local noon on Thursday Dec 3 2026. Pinned in every test: the popup and the plan depend on the date. */
const NOON = new Date(2026, 11, 3, 12);
const TZ = Intl.DateTimeFormat().resolvedOptions().timeZone;
const hour = (h: number, day = 3) => new Date(2026, 11, day, h);
/** Before the study window opens (08:00), so a plan for today starts at the window start. */
const MORNING = hour(6);
const utc = (d: Date) => d.toISOString().replace(/[-:]|\.\d{3}/g, "");

beforeEach(() => {
  vi.useFakeTimers({ toFake: ["Date"] });
  vi.setSystemTime(NOON);
});
afterEach(() => {
  cleanup();
  vi.useRealTimers();
  vi.unstubAllGlobals();
  vi.restoreAllMocks();
});

const availability: Availability = { id: "default", weekly_defaults: [{ day: 4, minutes: 180 }], busy_blocks: [] };

/** Distinctive numbers that must never reach the file. */
const SECRETS = { p: 0.61735, eStress: 0.42424, eu: 0.31415, target: 87 };
const row = (hours: number) => ({ hours, p: SECRETS.p, eStress: SECRETS.eStress, stressTerm: 0.2, eu: SECRETS.eu });
const runOf = (hoursByCourse: Record<string, number>, over: Partial<PlanRun> = {}): PlanRun => ({
  id: "last",
  ran_at: NOON.toISOString(),
  day: "today",
  date: "2026-12-03",
  H: 6,
  source: "manual",
  lambda: 0.5,
  eu: SECRETS.eu,
  total: Object.values(hoursByCourse).reduce((a, b) => a + b, 0),
  courses: Object.entries(hoursByCourse).map(([code, hours]) => ({
    code,
    exam_date: "2026-12-10T17:00:00Z",
    days_to_exam: 7,
    target: SECRETS.target,
    hours,
    rows: [0, 1, 2, 3, 4, 5].map(row),
    bound: null,
    notes: [`Students like you with a final of ${SECRETS.target}% or more: ${SECRETS.p}`],
  })),
  written: null,
  message: "The plan is shown here.",
  errors: [],
  ...over,
});

/** The content lines of an .ics text, unfolded. */
const unfold = (text: string) => text.replace(/\r\n /g, "").split("\r\n").filter(Boolean);
/** The VEVENTs of an .ics text as property maps. */
const vevents = (text: string) =>
  text.replace(/\r\n /g, "").split("BEGIN:VEVENT\r\n").slice(1).map((b) =>
    Object.fromEntries(b.split("END:VEVENT")[0].split("\r\n").filter(Boolean).map((l) => [l.slice(0, l.indexOf(":")), l.slice(l.indexOf(":") + 1)])),
  );

describe("issue 196 criteria", () => {
  it("criterion 1: a VCALENDAR with one VEVENT per study block, each with UID, DTSTART, DTEND, SUMMARY and TRANSP, placed from the start of the study window", () => {
    const text = planRunToIcs(runOf({ "MATH 100": 5, "STAT 230": 1 }), availability, TZ, MORNING);
    const lines = unfold(text);
    expect(lines.slice(0, 4)).toEqual(["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Bayesian Study Planner//v3//EN", "CALSCALE:GREGORIAN"]);
    expect(lines.at(-1)).toBe("END:VCALENDAR");
    const events = vevents(text);
    expect(events).toHaveLength(2);
    // The window opens at 08:00 local: the 5 h block, then the 1 h review. TRANSP follows the Google path.
    expect(events[0]).toEqual({
      UID: "2026-12-03-MATH%20100-1@bayesian-study-planner",
      DTSTAMP: utc(MORNING),
      DTSTART: utc(hour(8)),
      DTEND: utc(hour(13)),
      SUMMARY: "MATH 100: 5 h study (mandatory)",
      TRANSP: "OPAQUE",
    });
    expect(events[1]).toEqual({
      UID: "2026-12-03-STAT%20230-1@bayesian-study-planner",
      DTSTAMP: utc(MORNING),
      DTSTART: utc(hour(13)),
      DTEND: utc(hour(14)),
      SUMMARY: "STAT 230: 1 h review",
      TRANSP: "TRANSPARENT",
    });
    // Titles come from the Google path's own title function.
    expect(events[0].SUMMARY).toBe(title("MATH 100", 5, 5));
    expect(events[1].SUMMARY).toBe(title("STAT 230", 1, 1));
    // 2, 3 and 4 h blocks are free (transparent), like the Google blocks.
    const mid = vevents(planRunToIcs(runOf({ "MATH 100": 3 }), availability, TZ, MORNING));
    expect(mid.map((e) => [e.SUMMARY, e.TRANSP])).toEqual([["MATH 100: 3 h study", "TRANSPARENT"]]);
  });

  it("criterion 1: RFC 5545 basics: CRLF line endings, folding at 75 octets, escaped text, UTC times, and the same UID for the same block", () => {
    const nasty = "Math, 100; part\\two\nline é";
    const long = `${nasty} ${"é".repeat(60)}`;
    const ev: CalendarEvent = {
      summary: `${long}: 1 h review`,
      start: { dateTime: "2026-12-03T08:00:00-08:00", timeZone: "America/Vancouver" },
      end: { dateTime: "2026-12-03T09:00:00-08:00", timeZone: "America/Vancouver" },
      transparency: "transparent",
    };
    const text = eventsToIcs([ev], "2026-12-03", NOON, [long]);
    expect(text.endsWith("\r\n")).toBe(true);
    expect(text.replace(/\r\n/g, "")).not.toMatch(/[\r\n]/); // every line break is CRLF
    const physical = text.split("\r\n").slice(0, -1);
    for (const l of physical) expect(new TextEncoder().encode(l).length).toBeLessThanOrEqual(75);
    expect(physical.some((l) => l.startsWith(" "))).toBe(true); // the long SUMMARY folded
    // Unfolded, the text value is escaped: backslash, semicolon, comma and newline.
    const summary = unfold(text).find((l) => l.startsWith("SUMMARY:"))!;
    expect(summary).toBe(`SUMMARY:${long.replace(/\\/g, "\\\\").replace(/;/g, "\\;").replace(/,/g, "\\,").replace(/\n/g, "\\n")}: 1 h review`);
    // Times are UTC with a Z: 08:00 at -08:00 is 16:00Z.
    expect(unfold(text)).toContain("DTSTART:20261203T160000Z");
    expect(unfold(text)).toContain("DTEND:20261203T170000Z");
    // Folding never splits a multi-byte character, and unfolding returns the line.
    const line = `SUMMARY:${"é".repeat(100)}`;
    expect(fold(line).replace(/\r\n /g, "")).toBe(line);
    // The same block keeps its UID when exported again, and the stamp does not change it.
    const again = eventsToIcs([ev], "2026-12-03", new Date(NOON.getTime() + 86_400_000), [long]);
    expect(vevents(again)[0].UID).toBe(vevents(text)[0].UID);
  });

  it("criterion 1: a block that is split across free time, or two blocks of one course, get distinct UIDs", () => {
    const text = eventsToIcs(
      [0, 2].map((h) => ({
        summary: "MATH 100: 2 h study",
        start: { dateTime: hour(8 + h).toISOString(), timeZone: TZ },
        end: { dateTime: hour(10 + h).toISOString(), timeZone: TZ },
        transparency: "transparent" as const,
      })),
      "2026-12-03",
      NOON,
      ["MATH 100"],
    );
    const uids = vevents(text).map((e) => e.UID);
    expect(new Set(uids).size).toBe(2);
  });

  it("criterion 2: a rest day (0 h for every course) exports a valid VCALENDAR with no VEVENT", () => {
    const text = planRunToIcs(runOf({ "MATH 100": 0, "STAT 230": 0 }), availability, TZ, MORNING);
    expect(unfold(text)).toEqual(["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Bayesian Study Planner//v3//EN", "CALSCALE:GREGORIAN", "END:VCALENDAR"]);
    expect(text).not.toContain("VEVENT");
    expect(text.endsWith("\r\n")).toBe(true);
    // A run with no course at all is the same.
    expect(unfold(planRunToIcs(runOf({}), availability, TZ, MORNING))).toHaveLength(5);
  });

  it("criterion 3: the file carries no grade, probability or stress anywhere, and has no DESCRIPTION", () => {
    const run = runOf({ "MATH 100": 4, "STAT 230": 2 }, { message: `Plan EU ${SECRETS.eu}, stress ${SECRETS.eStress}` });
    const text = planRunToIcs(run, availability, TZ, MORNING);
    expect(vevents(text)).toHaveLength(2);
    for (const secret of [...Object.values(SECRETS).map(String), "61735", "42424", "31415", "87", "stress", "grade", "probab", "EU", "Students like you"]) {
      expect(text.toLowerCase()).not.toContain(secret.toLowerCase());
    }
    expect(text).not.toContain("DESCRIPTION");
    expect(vevents(text).every((e) => /^(MATH|STAT) \d{3}: \d h (study|review)( \(mandatory\))?$/.test(e.SUMMARY))).toBe(true);
  });
});

// --- the popup ---------------------------------------------------------------------------------------------------

let n = 0;
async function setup(o: { connected?: boolean } = {}) {
  const db = await openDb(`ics-${n++}`);
  const world = new World([course(1, "MATH_O 100 001 2026W1", "2026-12-10"), course(2, "STAT_O 230 001 2026W1", "2026-12-08")]);
  await loadCanvasToDb(db, world.fetch);
  await stores(db).availability.put(availability);
  // replanDay reads the stored preset. Grades first (lambda 1) is the only preset at which the fixture's MATH 100
  // student gets study hours since the presets became 1 / 5 / 20 (#269), so the plan has blocks to download.
  await stores(db).settings.put({ id: "default", lambda_preset: "grades" });
  const identity = {
    getAuthToken: vi.fn(async () => ({ token: "tok" })),
    removeCachedAuthToken: vi.fn(async () => {}),
  };
  const fetchSpy = vi.fn(async () => new Response("{}"));
  vi.stubGlobal("fetch", fetchSpy);
  render(
    <App
      save={async () => {}}
      initial={await stores(db).course_cache.getAll()}
      submissions={await stores(db).submission_history.getAll()}
      availability={availability}
      connect={async () => "tok"}
      calendarFetch={world.fetch}
      settings={{ id: "default", lambda_preset: "grades", calendar_connected: o.connected }}
      silentConnect={() => silentToken(identity)}
      planToday={(token) => replanDay({ day: "today", now: new Date(), token, deps: { db, fetchFn: world.fetch } })}
    />,
  );
  return { db, world, fetchSpy, identity };
}

/** Stubs the download: the blobs handed to createObjectURL and the anchors clicked. */
function stubDownload() {
  const blobs: Blob[] = [];
  const clicked: string[] = [];
  URL.createObjectURL = vi.fn((b: Blob | MediaSource) => {
    blobs.push(b as Blob);
    return `blob:fake-${blobs.length}`;
  });
  URL.revokeObjectURL = vi.fn();
  vi.spyOn(HTMLAnchorElement.prototype, "click").mockImplementation(function (this: HTMLAnchorElement) {
    clicked.push(this.download);
  });
  const text = (b: Blob) =>
    new Promise<string>((res) => {
      const r = new FileReader();
      r.onload = () => res(String(r.result));
      r.readAsText(b);
    });
  return { blobs, clicked, text };
}

describe("issue 196 popup", () => {
  it("criterion 1: 'Download .ics' is offered when Google is not connected and gives one VEVENT per block, titled like the Google blocks", async () => {
    const { db, world } = await setup();
    expect(screen.queryByRole("button", { name: "Download .ics" })).toBeNull(); // no plan yet
    fireEvent.click(screen.getByRole("button", { name: "Plan today" }));
    await screen.findByRole("region", { name: "Last plan" });
    const dl = stubDownload();
    fireEvent.click(screen.getByRole("button", { name: "Download .ics" }));
    expect(dl.clicked).toEqual(["study-plan-2026-12-03.ics"]);
    const text = await dl.text(dl.blobs[0]);
    const run = (await stores(db).plan_run.get("last"))!;
    const planned = run.courses.filter((c) => c.hours > 0);
    expect(planned.length).toBeGreaterThan(0);
    // The same blocks the Google path would write with no free/busy, for today: from the export time (noon), in plan order.
    const events = vevents(text);
    expect(events.map((e) => e.SUMMARY.split(":")[0]).sort()).toEqual(planned.map((c) => c.code).sort());
    expect(events[0].DTSTART).toBe(utc(NOON));
    for (const e of events) expect(e.SUMMARY).toMatch(/^(MATH 100|STAT 230): \d h (study|review)( \(mandatory\))?$/);
    expect(world.calendarWrites()).toEqual([]);
  });

  it("criterion 1: it is not offered once Google Calendar is connected", async () => {
    await setup({ connected: true });
    await screen.findByText("Source: Google Calendar free/busy");
    fireEvent.click(screen.getByRole("button", { name: "Plan today" }));
    await screen.findByRole("region", { name: "Last plan" });
    expect(screen.queryByRole("button", { name: "Download .ics" })).toBeNull();
    expect(screen.queryByRole("region", { name: "Calendar file" })).toBeNull();
  });

  it("criterion 4: the popup says the file is a one-time import, not a live sync, and uses no causal wording", async () => {
    await setup();
    fireEvent.click(screen.getByRole("button", { name: "Plan today" }));
    const region = await screen.findByRole("region", { name: "Calendar file" });
    expect(within(region).getByText(/This is a one-time import, not a live sync/)).toBeTruthy();
    expect(region.textContent).not.toMatch(/you will/i); // rule 6
    expect(region.textContent).not.toMatch(/grade|probab|stress/i);
  });

  it("criterion 5: no network request is made, and Chrome identity is not asked, to produce and download the file", async () => {
    const { world, fetchSpy, identity } = await setup();
    fireEvent.click(screen.getByRole("button", { name: "Plan today" }));
    await screen.findByRole("region", { name: "Calendar file" });
    world.calls = [];
    fetchSpy.mockClear();
    const dl = stubDownload();
    fireEvent.click(screen.getByRole("button", { name: "Download .ics" }));
    await waitFor(() => expect(dl.blobs).toHaveLength(1));
    expect(fetchSpy).not.toHaveBeenCalled();
    expect(world.calls).toEqual([]);
    expect(identity.getAuthToken).not.toHaveBeenCalled();
    expect(dl.blobs[0].type).toBe("text/calendar");
    // Pure function too: with fetch stubbed, building the text makes no call.
    planRunToIcs(runOf({ "MATH 100": 2 }), availability, TZ, MORNING);
    expect(fetchSpy).not.toHaveBeenCalled();
  });

  it("fix round 1: an export made in the afternoon for today places no block before the export time, like the Google path", () => {
    const at3pm = hour(15);
    const events = vevents(planRunToIcs(runOf({ "MATH 100": 3 }), availability, TZ, at3pm));
    expect(events.map((e) => [e.DTSTART, e.DTEND])).toEqual([[utc(hour(15)), utc(hour(18))]]);
    // Not on the hour: the first block starts at the export time, never before it.
    const at320 = new Date(2026, 11, 3, 15, 20);
    const later = vevents(planRunToIcs(runOf({ "MATH 100": 2, "STAT 230": 1 }), availability, TZ, at320));
    expect(later[0].DTSTART).toBe(utc(at320));
    for (const e of later) expect(e.DTSTART >= utc(at320)).toBe(true);
    // The same rule as the free/busy query (dayBudget): today's window starts at max(window start, now).
    expect(studyWindow(availability, hour(0), at3pm)[0]).toBe(at3pm.getTime());
    expect(studyWindow(availability, hour(0), null)[0]).toBe(hour(8).getTime());
    // A plan for tomorrow still starts at the study window start, whatever the time of export.
    const tomorrow = vevents(planRunToIcs(runOf({ "MATH 100": 3 }, { day: "tomorrow", date: "2026-12-04" }), availability, TZ, at3pm));
    expect(tomorrow[0].DTSTART).toBe(utc(hour(8, 4)));
  });

  it("issue 271: hours already studied today (done) are not placed again in today's file, only the extra hours", () => {
    const at3pm = hour(15);
    const run = runOf({ "MATH 100": 5, "STAT 230": 1 });
    run.courses[0].done = 3; // 3 of MATH's 5 h are behind the student
    const events = vevents(planRunToIcs(run, availability, TZ, at3pm));
    expect(events.map((e) => [e.SUMMARY, e.DTSTART, e.DTEND])).toEqual([
      ["MATH 100: 2 h study", utc(hour(15)), utc(hour(17))],
      ["STAT 230: 1 h review", utc(hour(17)), utc(hour(18))],
    ]);
  });

  it("fix round 1: a late export with fewer hours left in today's window than the plan holds raises InsufficientFreeTime, and the popup shows the message and no file", () => {
    const at9pm = new Date(2026, 11, 3, 21, 30); // 30 minutes left in the 08:00 to 22:00 window: 0 whole hours
    expect(() => planRunToIcs(runOf({ "MATH 100": 3 }), availability, TZ, at9pm)).toThrow(InsufficientFreeTime);
    vi.setSystemTime(at9pm);
    render(<App save={async () => {}} availability={availability} lastRun={runOf({ "MATH 100": 3 })} />);
    const dl = stubDownload();
    fireEvent.click(screen.getByRole("button", { name: "Download .ics" }));
    expect(screen.getByRole("alert").textContent).toMatch(/^Could not make the \.ics file: plan needs 3 h but free time holds only 0 whole hours/);
    expect(dl.blobs).toEqual([]);
    expect(dl.clicked).toEqual([]);
  });

  it("fix round 1: two course keys that differ only in punctuation, or one that contains ': ', get different UIDs, stable across exports", () => {
    const keys = ["MATH 100", "MATH-100", "CPSC 110: Intro"];
    const run = runOf({ "MATH 100": 1, "MATH-100": 1, "CPSC 110: Intro": 1 });
    const events = vevents(planRunToIcs(run, availability, TZ, MORNING));
    expect(events).toHaveLength(3);
    expect(new Set(events.map((e) => e.UID)).size).toBe(3);
    expect(events.map((e) => e.UID).sort()).toEqual(keys.map((k) => `2026-12-03-${encodeURIComponent(k)}-1@bayesian-study-planner`).sort());
    // The course is the whole key, not the part before the first ": ".
    expect(events.find((e) => e.SUMMARY.startsWith("CPSC 110: Intro"))!.SUMMARY).toBe("CPSC 110: Intro: 1 h review");
    // Exported again later the same morning: same UIDs.
    expect(vevents(planRunToIcs(run, availability, TZ, hour(7))).map((e) => e.UID)).toEqual(events.map((e) => e.UID));
  });

  it("fix round 1: a run whose day has already passed offers no download and says the plan is out of date", () => {
    vi.setSystemTime(hour(9, 5)); // Dec 5; the run is for Dec 3
    expect(() => planRunToIcs(runOf({ "MATH 100": 3 }), availability, TZ, new Date())).toThrow(/out of date/);
    render(<App save={async () => {}} availability={availability} lastRun={runOf({ "MATH 100": 3 })} />);
    const region = screen.getByRole("region", { name: "Calendar file" });
    expect(within(region).queryByRole("button", { name: "Download .ics" })).toBeNull();
    expect(within(region).getByText(/This plan is for 2026-12-03, which has passed/)).toBeTruthy();
  });

  it("a plan that needs more hours than the study window holds says so instead of writing a file", () => {
    const tight: Availability = { ...availability, window_start: 480, window_end: 540 };
    expect(() => planRunToIcs(runOf({ "MATH 100": 3 }), tight, TZ, MORNING)).toThrow(/free time holds only 1 whole hours/);
  });
});
