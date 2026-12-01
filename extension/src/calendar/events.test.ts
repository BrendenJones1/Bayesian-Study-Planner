import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { describe, expect, it, vi } from "vitest";
import type { OwnBlock } from "../storage/db";
import {
  applySync, DEFAULT_TZ, EVENTS_HOST, EVENTS_SCOPE, InsufficientFreeTime, planToEvents, syncRequests,
  type CalendarEvent, type OwnBlockStore, type SyncRequest,
} from "./events";
import { freeBlocks } from "./freebusy";

const H = 3_600_000;
const DAY = "2026-12-02";
const TZ = "Asia/Kolkata"; // +05:30 all year, so the expected strings do not depend on the machine's tz database
const at = (hour: number, minute = 0) =>
  Date.parse(`${DAY}T${String(hour).padStart(2, "0")}:${String(minute).padStart(2, "0")}:00+05:30`);
const iso = (hour: number, minute = 0) => `${DAY}T${String(hour).padStart(2, "0")}:${String(minute).padStart(2, "0")}:00+05:30`;
const WHOLE_DAY: [number, number][] = [[at(8), at(22)]];
const EVENTS = "https://www.googleapis.com/calendar/v3/calendars/primary/events";

const hours = (e: CalendarEvent) => (Date.parse(e.end.dateTime) - Date.parse(e.start.dateTime)) / H;
const stored = (eventId: string, course: string, start: number, end: number, hoursAction: number, date = DAY): OwnBlock => ({
  eventId, course, date, start: iso(start), end: iso(end), hoursAction,
});

/** A Map-backed own_block store. */
function fakeStore(initial: OwnBlock[] = []) {
  const m = new Map(initial.map((b) => [b.eventId, b]));
  const store: OwnBlockStore = {
    put: async (r) => void m.set(r.eventId, r),
    get: async (k) => m.get(k as string),
    delete: async (k) => m.delete(k as string),
  };
  return { store, all: () => [...m.values()] };
}
const json = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status });
const asFetch = (f: unknown) => f as unknown as typeof fetch;

/** Applies the requests as Google would (new ids n1, n2, ...) and returns the new stored state. */
let n = 0;
async function applied(requests: SyncRequest[], initial: OwnBlock[] = []) {
  const s = fakeStore(initial);
  const f = vi.fn(async (_url: string, init: RequestInit) => (init.method === "DELETE" ? new Response(null, { status: 204 }) : json({ id: `n${++n}` })));
  await applySync("tok", requests, s.store, asFetch(f));
  return s.all();
}

describe("issue 195: planToEvents", () => {
  it.each([0, 1, 2, 3, 4, 5])("writes h whole hours of blocks for each of the six actions (h = %i)", (h) => {
    const events = planToEvents({ "MATH 100": h }, WHOLE_DAY, DAY, TZ);
    expect(events.reduce((n, e) => n + hours(e), 0)).toBe(h);
    expect(events.every((e) => hours(e) >= 1 && Number.isInteger(hours(e)))).toBe(true);
    expect(events).toHaveLength(h ? 1 : 0);
  });

  it("splits across free blocks of at least 1 hour when no single block fits, and not otherwise", () => {
    const free: [number, number][] = [[at(8), at(10)], [at(12), at(13, 30)], [at(15), at(17)]]; // 2 h, 1 h, 2 h whole
    const split = planToEvents({ "MATH 100": 5 }, free, DAY, TZ);
    expect(split.map((e) => [e.start.dateTime, hours(e)])).toEqual([[iso(8), 2], [iso(12), 1], [iso(15), 2]]);
    expect(split.every((e) => e.transparency === "opaque" && e.summary.endsWith("(mandatory)"))).toBe(true);
    const whole = planToEvents({ "MATH 100": 2 }, [[at(8), at(9)], [at(12), at(14)]], DAY, TZ);
    expect(whole.map((e) => [e.start.dateTime, hours(e)])).toEqual([[iso(12), 2]]);
  });

  it("throws when the plan exceeds the free whole hours or an action is outside A", () => {
    expect(() => planToEvents({ "MATH 100": 3, "CPSC 110": 1 }, [[at(8), at(11, 59)]], DAY, TZ)).toThrow(InsufficientFreeTime);
    expect(() => planToEvents({ "MATH 100": 6 }, WHOLE_DAY, DAY, TZ)).toThrow(/0 to 5/);
    expect(() => planToEvents({ "MATH 100": 1.5 }, WHOLE_DAY, DAY, TZ)).toThrow(/0 to 5/);
  });

  it("titles are '<COURSE>: <h> h study', '<COURSE>: 1 h review' for 1 hour and '(mandatory)' on every piece of a 5-hour action", () => {
    const one = [1, 2, 3, 4, 5].flatMap((h) => planToEvents({ "MATH 100": h }, WHOLE_DAY, DAY, TZ));
    expect(one.map((e) => e.summary)).toEqual([
      "MATH 100: 1 h review", "MATH 100: 2 h study", "MATH 100: 3 h study", "MATH 100: 4 h study", "MATH 100: 5 h study (mandatory)",
    ]);
    const split = planToEvents({ "MATH 100": 5 }, [[at(8), at(10)], [at(12), at(15)]], DAY, TZ);
    expect(split.map((e) => e.summary)).toEqual(["MATH 100: 2 h study (mandatory)", "MATH 100: 3 h study (mandatory)"]);
  });

  it("no title contains a grade, a probability or stress", () => {
    const free: [number, number][] = [[at(8), at(10)], [at(12), at(15)]];
    const events = [1, 2, 3, 4, 5].flatMap((h) => planToEvents({ "MATH 100": h }, free, DAY, TZ));
    for (const e of events) {
      expect(e.summary).toMatch(/^MATH 100: [1-5] h (review|study)( \(mandatory\))?$/);
      expect(e.summary).not.toMatch(/%|\d\.\d|\bp\s*=|probab|grade|stress/i);
    }
  });

  it("5-hour actions are opaque, including every split piece, and 1 to 4 hour actions are transparent", () => {
    const events = planToEvents({ "A 1": 5, "B 2": 1, "C 3": 2, "D 4": 3, "E 5": 4 }, [[at(6), at(11)], [at(12), at(23)]], DAY, TZ);
    for (const e of events) expect(e.transparency).toBe(e.summary.startsWith("A 1") ? "opaque" : "transparent");
  });

  it("a multi-course plan with different hours per course produces non-overlapping events inside free time", () => {
    const free = freeBlocks([[at(10), at(11)], [at(13), at(14, 30)]], [at(8), at(22)]);
    const events = planToEvents({ "MATH 100": 3, "CPSC 110": 0, "PHYS 117": 2 }, free, DAY, TZ);
    const spans = events.map((e) => [Date.parse(e.start.dateTime), Date.parse(e.end.dateTime)]).sort((a, b) => a[0] - b[0]);
    spans.slice(1).forEach(([s], i) => expect(spans[i][1]).toBeLessThanOrEqual(s));
    for (const [s, e] of spans) expect(free.some(([fs, fe]) => fs <= s && e <= fe)).toBe(true);
    expect(events.map((e) => [e.summary, hours(e)]).sort()).toEqual([["MATH 100: 3 h study", 3], ["PHYS 117: 2 h study", 2]]);
  });

  it.each([["December", "2026-12-02T17:00:00Z"], ["July", "2026-07-02T16:00:00Z"]])(
    "America/Vancouver in %s: each event is the same instant as the free block it was placed in, whatever the tz database says",
    (_month, startUtc) => {
      const lo = Date.parse(startUtc);
      const date = new Date(lo - 8 * H).toISOString().slice(0, 10); // the same calendar day in Vancouver under either rule set
      const free: [number, number][] = [[lo, lo + 3 * H], [lo + 5 * H, lo + 9 * H]];
      const events = planToEvents({ "MATH 100": 5 }, free, date, "America/Vancouver");
      expect(events.map((e) => [Date.parse(e.start.dateTime), Date.parse(e.end.dateTime)])).toEqual([[lo, lo + 3 * H], [lo + 5 * H, lo + 7 * H]]);
    },
  );

  it("uses America/Vancouver by default and reports the wall-clock offset of the day (daylight saving)", () => {
    expect(planToEvents({ "MATH 100": 1 }, WHOLE_DAY, DAY)[0].start.timeZone).toBe(DEFAULT_TZ);
    // New York springs forward on 2026-03-08: 08:00 that day is UTC-4, and a free block that starts the evening before is clipped to local midnight.
    const lo = Date.parse("2026-03-08T08:00:00-04:00");
    const [e] = planToEvents({ "MATH 100": 1 }, [[lo - 20 * H, lo + 4 * H]], "2026-03-08", "America/New_York");
    expect([e.start.dateTime, e.end.dateTime]).toEqual(["2026-03-08T00:00:00-05:00", "2026-03-08T01:00:00-05:00"]);
    const [f] = planToEvents({ "MATH 100": 2 }, [[lo, lo + 4 * H]], "2026-03-08", "America/New_York");
    expect([f.start.dateTime, f.end.dateTime]).toEqual(["2026-03-08T08:00:00-04:00", "2026-03-08T10:00:00-04:00"]);
  });
});

describe("issue 195: syncRequests", () => {
  const STORED = [stored("keep", "MATH 100", 8, 10, 2), stored("grow", "CPSC 110", 10, 11, 1), stored("gone", "PHYS 117", 14, 16, 2),
    stored("other-day", "PHYS 117", 8, 10, 2, "2026-12-03")];

  it("inserts new blocks, patches changed ones, deletes removed ones, and addresses only stored ids", () => {
    const reqs = syncRequests({ "MATH 100": 2, "CPSC 110": 3, "PHYS 117": 0, "BIOL 112": 1 }, WHOLE_DAY, DAY, STORED, TZ);
    expect(reqs.map((r) => [r.method, r.url])).toEqual([["PATCH", `${EVENTS}/grow`], ["POST", EVENTS], ["DELETE", `${EVENTS}/gone`]]);
    const [patch, post, del] = reqs;
    expect(patch.body?.summary).toBe("CPSC 110: 3 h study");
    expect(patch.body?.end.dateTime).toBe(iso(13));
    expect(post.body?.summary).toBe("BIOL 112: 1 h review");
    expect(post.record.eventId).toBeNull();
    expect(del.body).toBeNull();
    const ids = new Set(STORED.map((r) => r.eventId));
    for (const r of reqs) {
      if (r.method === "POST") expect(r.url).toBe(EVENTS);
      else expect(ids.has(r.url.slice(EVENTS.length + 1))).toBe(true);
    }
    // Only the student's primary calendar is ever addressed (there is no calendar id parameter).
    expect(syncRequests({ "A 1": 1 }, WHOLE_DAY, DAY, [], TZ)[0].url).toBe(EVENTS);
    expect(EVENTS_HOST).toBe(`${EVENTS}*`);
  });

  it("a course at 0 hours has its stored planner blocks for that day deleted and nothing written", () => {
    const s = [stored("m0", "MATH 100", 8, 9, 2), stored("m1", "MATH 100", 12, 13, 2), stored("c0", "CPSC 110", 9, 10, 1)];
    const reqs = syncRequests({ "MATH 100": 0, "CPSC 110": 1 }, [[at(9), at(10)]], DAY, s, TZ);
    expect(reqs.map((r) => [r.method, r.url])).toEqual([["DELETE", `${EVENTS}/m0`], ["DELETE", `${EVENTS}/m1`]]);
    expect(planToEvents({ "MATH 100": 0 }, WHOLE_DAY, DAY, TZ)).toEqual([]);
  });

  it("a rest day deletes all of the planner's stored blocks for that day and writes nothing, not even a marker", () => {
    const s = [stored("a", "MATH 100", 8, 13, 5), stored("b", "CPSC 110", 14, 15, 1), stored("tomorrow", "MATH 100", 8, 9, 1, "2026-12-03")];
    const reqs = syncRequests({ "MATH 100": 0, "CPSC 110": 0 }, WHOLE_DAY, DAY, s, TZ);
    expect(reqs.map((r) => [r.method, r.url, r.body])).toEqual([["DELETE", `${EVENTS}/a`, null], ["DELETE", `${EVENTS}/b`, null]]);
    expect(syncRequests({ "MATH 100": 0 }, [], DAY, [], TZ)).toEqual([]);
    expect(planToEvents({ "MATH 100": 0, "CPSC 110": 0 }, WHOLE_DAY, DAY, TZ)).toEqual([]);
  });

  it("re-planning with an unchanged plan produces no requests", async () => {
    const free: [number, number][] = [[at(8), at(10)], [at(12), at(15)]];
    const plan = { "MATH 100": 4, "CPSC 110": 0, "PHYS 117": 1 };
    const first = syncRequests(plan, free, DAY, [], TZ);
    expect(new Set(first.map((r) => r.method))).toEqual(new Set(["POST"]));
    const state = await applied(first);
    expect(syncRequests(plan, free, DAY, state, TZ)).toEqual([]);
    const changed = { "MATH 100": 2, "CPSC 110": 3, "PHYS 117": 0 };
    const second = syncRequests(changed, free, DAY, state, TZ);
    expect(second.length).toBeGreaterThan(0);
    expect(syncRequests(changed, free, DAY, await applied(second, state), TZ)).toEqual([]);
  });

  it("an unmatched new block reuses a spare stored block of the same course before a POST", () => {
    const reqs = syncRequests({ "MATH 100": 1 }, [[at(12), at(14)]], DAY, [stored("old", "MATH 100", 8, 9, 1)], TZ);
    expect(reqs.map((r) => [r.method, r.url])).toEqual([["PATCH", `${EVENTS}/old`]]);
    expect(reqs[0].record).toMatchObject({ eventId: "old", start: iso(12), end: iso(13) });
  });
});

describe("issue 195: applySync", () => {
  it("POST stores the returned id, PATCH updates the record, DELETE removes it; requests go to www.googleapis.com with a bearer token", async () => {
    const s = fakeStore([stored("grow", "CPSC 110", 10, 11, 1), stored("gone", "PHYS 117", 14, 16, 2)]);
    const f = vi.fn(async (_u: string, init: RequestInit) => (init.method === "DELETE" ? new Response(null, { status: 204 }) : json({ id: "new1" })));
    const reqs = syncRequests({ "CPSC 110": 3, "BIOL 112": 1 }, WHOLE_DAY, DAY, s.all(), TZ);
    await applySync("tok", reqs, s.store, asFetch(f));
    expect(s.all().map((r) => [r.eventId, r.course, r.end]).sort()).toEqual([["grow", "CPSC 110", iso(11)], ["new1", "BIOL 112", iso(12)]]);
    for (const [url, init] of f.mock.calls) {
      expect(url.startsWith("https://www.googleapis.com/calendar/v3/calendars/")).toBe(true);
      expect((init.headers as Record<string, string>).Authorization).toBe("Bearer tok");
    }
    expect(EVENTS_SCOPE).toBe("https://www.googleapis.com/auth/calendar.events");
  });

  it.each([404, 410])("a %i on PATCH or DELETE of a stored id drops it from the store without failing", async (status) => {
    const s = fakeStore([stored("a", "MATH 100", 8, 9, 1), stored("b", "CPSC 110", 10, 11, 1)]);
    const reqs = syncRequests({ "MATH 100": 2 }, WHOLE_DAY, DAY, s.all(), TZ); // PATCH a, DELETE b
    expect(reqs.map((r) => r.method)).toEqual(["PATCH", "DELETE"]);
    await applySync("tok", reqs, s.store, asFetch(vi.fn(async () => new Response(null, { status }))));
    expect(s.all()).toEqual([]);
  });

  it("any other failure throws, and an id the planner did not store is never addressed", async () => {
    const s = fakeStore([stored("a", "MATH 100", 8, 9, 1)]);
    const reqs = syncRequests({ "MATH 100": 2 }, WHOLE_DAY, DAY, s.all(), TZ);
    await expect(applySync("tok", reqs, s.store, asFetch(vi.fn(async () => new Response(null, { status: 500 }))))).rejects.toThrow("500");
    const f = vi.fn();
    const stray: SyncRequest = { method: "DELETE", url: `${EVENTS}/stranger`, body: null, record: { ...stored("stranger", "X 1", 8, 9, 1) } };
    await expect(applySync("tok", [stray], s.store, asFetch(f))).rejects.toThrow(/did not store/);
    expect(f).not.toHaveBeenCalled();
  });

  it("never sends the token to a URL it did not build: another event id, a foreign host, or a POST that is not the events collection", async () => {
    const s = fakeStore([stored("mine", "MATH 100", 8, 9, 1)]);
    const own = stored("mine", "MATH 100", 8, 9, 1);
    const bad: [string, SyncRequest][] = [
      ["other event id", { method: "DELETE", url: `${EVENTS}/someoneelses`, body: null, record: own }],
      ["foreign host", { method: "DELETE", url: "https://evil.example/x", body: null, record: own }],
      ["PATCH to a foreign host", { method: "PATCH", url: "https://evil.example/x", body: planToEvents({ "MATH 100": 1 }, WHOLE_DAY, DAY, TZ)[0], record: own }],
      ["POST not to the events collection", { method: "POST", url: `${EVENTS}/mine`, body: planToEvents({ "MATH 100": 1 }, WHOLE_DAY, DAY, TZ)[0], record: { ...own, eventId: null } }],
      ["POST to a foreign host", { method: "POST", url: "https://evil.example/events", body: null, record: { ...own, eventId: null } }],
    ];
    for (const [name, req] of bad) {
      const f = vi.fn();
      await expect(applySync("tok", [req], s.store, asFetch(f)), name).rejects.toThrow(/did not build/);
      expect(f, name).not.toHaveBeenCalled();
    }
    // A bad request later in the list stops the whole batch before the first one is sent.
    const f = vi.fn();
    const good = syncRequests({ "MATH 100": 1, "CPSC 110": 1 }, WHOLE_DAY, DAY, s.all(), TZ);
    await expect(applySync("tok", [...good, bad[1][1]], s.store, asFetch(f))).rejects.toThrow(/did not build/);
    expect(f).not.toHaveBeenCalled();
  });
});

describe("issue 195: privacy guardrails", () => {
  const walk = (d: string): string[] =>
    readdirSync(d, { withFileTypes: true }).flatMap((e) => (e.isDirectory() ? walk(join(d, e.name)) : [join(d, e.name)]));
  const sources = walk(join("src", "calendar")).filter((p) => /\.tsx?$/.test(p) && !/\.test\.tsx?$/.test(p));

  it("no events.list, events.get or calendarList request exists in extension/src/calendar/", () => {
    expect(sources.length).toBeGreaterThan(1);
    for (const p of sources) {
      const text = readFileSync(p, "utf8");
      expect(text, p).not.toMatch(/calendarList|events\.(list|get)\b/);
      expect(text, p).not.toMatch(/method:\s*["']GET["']/);
      expect(text, p).not.toMatch(/\/events\?/); // a query string on the events collection is a list request
    }
  });

  it("every request the builders produce is a POST to the events collection or a PATCH/DELETE of one event", () => {
    const reqs = syncRequests({ A: 2, B: 1 }, WHOLE_DAY, DAY, [stored("x", "C", 8, 9, 1), stored("y", "A", 8, 9, 1)], TZ);
    for (const r of reqs) {
      expect(["POST", "PATCH", "DELETE"]).toContain(r.method);
      expect(r.url).toMatch(/^https:\/\/www\.googleapis\.com\/calendar\/v3\/calendars\/primary\/events(\/[^/?]+)?$/);
    }
  });
});

describe("issue 195: Python parity (eval/tests/test_demo_calendar.py)", () => {
  // Expected values were generated by bsp_eval.demo.calendar for the same inputs, in Asia/Kolkata so they do not
  // depend on a tz database. If either implementation changes, regenerate from Python and update both.
  const brief = (es: CalendarEvent[]) => es.map((e) => [e.summary, e.start.dateTime, e.end.dateTime, e.transparency]);

  // test_plan_to_events_splits_across_free_blocks_of_at_least_1_hour_when_no_single_block_fits
  it("split 5 h action matches Python", () => {
    const free: [number, number][] = [[at(8), at(10)], [at(12), at(13, 30)], [at(15), at(17)]];
    expect(brief(planToEvents({ "MATH 100": 5 }, free, DAY, TZ))).toEqual([
      ["MATH 100: 2 h study (mandatory)", iso(8), iso(10), "opaque"],
      ["MATH 100: 1 h study (mandatory)", iso(12), iso(13), "opaque"],
      ["MATH 100: 2 h study (mandatory)", iso(15), iso(17), "opaque"],
    ]);
  });

  // test_multi_course_day_with_different_hours_produces_non_overlapping_events_inside_free_time
  it("multi-course day matches Python", () => {
    const free = freeBlocks([[at(10), at(11)], [at(13), at(14, 30)]], [at(8), at(22)]);
    expect(free).toEqual([[at(8), at(10)], [at(11), at(13)], [at(14, 30), at(22)]]);
    expect(brief(planToEvents({ "MATH 100": 3, "CPSC 110": 0, "PHYS 117": 2 }, free, DAY, TZ))).toEqual([
      ["PHYS 117: 2 h study", iso(8), iso(10), "transparent"],
      ["MATH 100: 3 h study", iso(14, 30), iso(17, 30), "transparent"],
    ]);
  });

  // test_sync_requests_inserts_new_patches_changed_deletes_removed_addressing_only_stored_ids
  it("re-plan requests match Python", () => {
    const s = [stored("keep", "MATH 100", 8, 10, 2), stored("grow", "CPSC 110", 10, 11, 1), stored("gone", "PHYS 117", 14, 16, 2)];
    const reqs = syncRequests({ "MATH 100": 2, "CPSC 110": 3, "PHYS 117": 0, "BIOL 112": 1 }, WHOLE_DAY, DAY, s, TZ);
    expect(reqs.map((r) => [r.method, r.url, r.body && brief([r.body])[0], r.record.eventId, r.record.start, r.record.end])).toEqual([
      ["PATCH", `${EVENTS}/grow`, ["CPSC 110: 3 h study", iso(10), iso(13), "transparent"], "grow", iso(10), iso(13)],
      ["POST", EVENTS, ["BIOL 112: 1 h review", iso(13), iso(14), "transparent"], null, iso(13), iso(14)],
      ["DELETE", `${EVENTS}/gone`, null, "gone", iso(14), iso(16)],
    ]);
  });
});
