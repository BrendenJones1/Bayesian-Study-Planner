// @vitest-environment jsdom
import "fake-indexeddb/auto";
import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import bundledJson from "../../../priors/tables/cpts.json";
import type { CourseCache, Item } from "../canvas/load";
import { DEFAULTS } from "../planner/availability";
import type { Cpts } from "../priors/cpts";
import { openDb, stores, type Availability, type OwnBlock } from "../storage/db";
import { App } from "../ui/App";
import { EVENTS_SCOPE } from "./events";
import { budgetHours, connectCalendar, dayBudget, freeBlocks, FREEBUSY_SCOPE, FREEBUSY_URL } from "./freebusy";

afterEach(() => {
  cleanup();
  vi.useRealTimers();
});

const H = 3_600_000;
/** Local time on Nov `day` 2026, `h` hours after midnight. */
const at = (day: number, h: number) => new Date(2026, 10, day, 0, h * 60).getTime();
const iso = (day: number, h: number) => new Date(at(day, h)).toISOString();
const range = (day: number, from: number, to: number) => ({ start: iso(day, from), end: iso(day, to) });
const ownBlock = (day: number, from: number, to: number): OwnBlock => ({
  eventId: `e-${day}-${from}`, course: "CPSC 110", date: `2026-11-${day}`, ...range(day, from, to), hoursAction: to - from,
});
/** Free blocks as [start, end] in hours after local midnight on Nov 13. */
const hoursOf = (free: readonly (readonly [number, number])[]) => free.map(([s, e]) => [(s - at(13, 0)) / H, (e - at(13, 0)) / H]);
const reply = (busy: { start: string; end: string }[]) => new Response(JSON.stringify({ calendars: { primary: { busy } } }));
const asFetch = (f: unknown) => f as typeof fetch;
const mockFetch = (busy: { start: string; end: string }[]) => vi.fn<(url: string, init: { body: string }) => Promise<Response>>(async () => reply(busy));
/** The JSON body of the first request a mocked fetch received. */
const sent = (f: { mock: { calls: [string, { body: string }][] } }) => JSON.parse(f.mock.calls[0][1].body);

const THU_3PM = new Date(2026, 10, 12, 15);
const thu3h: Availability = { id: "default", weekly_defaults: [{ day: 4, minutes: 180 }], busy_blocks: [] };
const window13 = [at(13, 8), at(13, 22)] as const;

describe("issue 194 criteria", () => {
  it("freeBlocks returns free intervals of at least 1 hour inside the study window after removing busy intervals that coincide with the planner's own blocks", () => {
    const busy = [[at(13, 10), at(13, 11)], [at(13, 12), at(13, 12.5)], [at(13, 13), at(13, 14)]] as const;
    // 10-11 is the planner's own block, so it is free again; the 12:30-13:00 gap is under 1 h and is dropped.
    expect(hoursOf(freeBlocks(busy, window13, [ownBlock(13, 10, 11)]))).toEqual([[8, 12], [14, 22]]);
    // Without the own block the same busy time stays busy.
    expect(hoursOf(freeBlocks(busy, window13))).toEqual([[8, 10], [11, 12], [14, 22]]);
    // free/busy may merge an own block with the next event (10-12 busy, own 10-11): only 11-12 stays busy.
    expect(hoursOf(freeBlocks([[at(13, 10), at(13, 12)]], window13, [ownBlock(13, 10, 11)]))).toEqual([[8, 11], [12, 22]]);
    // Busy time outside the window does not matter, and the blocks stay inside the window.
    expect(hoursOf(freeBlocks([[at(13, 6), at(13, 9)], [at(13, 21), at(13, 23)]], window13))).toEqual([[9, 21]]);
  });

  it("budgetHours is min(whole free hours, daily cap); the cap defaults to 6 and is a setting", async () => {
    // Two 1.5 h blocks floor to 1 h each, not 3 h in total.
    expect(budgetHours([[0, 1.5 * H], [3 * H, 4.5 * H]])).toBe(2);
    expect(budgetHours([[0, 13 * H]])).toBe(6);
    expect(budgetHours([[0, 13 * H]], 5)).toBe(5);
    expect(DEFAULTS.max_hours).toBe(6);
    // The setting (availability.max_hours) reaches the budget; unset means 6.
    const open = mockFetch([]);
    expect((await dayBudget("t", { ...thu3h, max_hours: 8 }, "tomorrow", THU_3PM, [], asFetch(open))).hours).toBe(8);
    expect((await dayBudget("t", thu3h, "tomorrow", THU_3PM, [], asFetch(open))).hours).toBe(6);
  });

  it("the budget for today uses only the time from now to the end of the window, with the clock fixed", async () => {
    vi.useFakeTimers({ toFake: ["Date"] });
    vi.setSystemTime(THU_3PM);
    const f = mockFetch([range(12, 16, 19)]);
    const today = await dayBudget("t", thu3h, "today", new Date(), [], asFetch(f));
    const body = sent(f);
    expect(body.timeMin).toBe(iso(12, 15)); // now, not the 08:00 window start
    expect(body.timeMax).toBe(iso(12, 22));
    // 15-16 and 19-22; issue 205: the free blocks themselves come back from the same single request.
    expect(today).toEqual({ hours: 4, source: "free/busy", free: [[at(12, 15), at(12, 16)], [at(12, 19), at(12, 22)]] });
    expect(f).toHaveBeenCalledTimes(1);
    // Tomorrow is the whole window.
    const g = mockFetch([]);
    await dayBudget("t", thu3h, "tomorrow", new Date(), [], asFetch(g));
    const tomorrow = sent(g);
    expect([tomorrow.timeMin, tomorrow.timeMax]).toEqual([iso(13, 8), iso(13, 22)]);
    // After the window closes there is nothing left today and Google is not asked.
    vi.setSystemTime(new Date(2026, 10, 12, 22, 30));
    const h = mockFetch([]);
    expect(await dayBudget("t", thu3h, "today", new Date(), [], asFetch(h))).toEqual({ hours: 0, source: "free/busy" });
    expect(h).not.toHaveBeenCalled();
  });

  it("the planner's own stored blocks do not shrink the budget", async () => {
    const busyAll = mockFetch([range(13, 8, 22)]);
    expect((await dayBudget("t", thu3h, "tomorrow", THU_3PM, [], asFetch(busyAll))).hours).toBe(0);
    expect((await dayBudget("t", thu3h, "tomorrow", THU_3PM, [ownBlock(13, 8, 13)], asFetch(busyAll))).hours).toBe(5);
  });

  it("when Google is not connected or the request fails, the budget is the manual hours for that weekday and the UI says which source was used", async () => {
    // Thursday Nov 12 has 3 h in the manual settings; Friday Nov 13 has none.
    const never = vi.fn();
    expect(await dayBudget(null, thu3h, "today", THU_3PM, [], asFetch(never))).toEqual({ hours: 3, source: "manual" });
    expect(never).not.toHaveBeenCalled();
    expect((await dayBudget(null, thu3h, "tomorrow", THU_3PM)).hours).toBe(0);
    const offline = vi.fn().mockRejectedValue(new Error("offline"));
    expect(await dayBudget("t", thu3h, "today", THU_3PM, [], asFetch(offline))).toEqual({
      hours: 3, source: "manual", note: "Could not reach Google Calendar; using your manual hours.",
    });
    const denied = vi.fn(async () => new Response("no", { status: 401 }));
    expect((await dayBudget("t", thu3h, "today", THU_3PM, [], asFetch(denied))).source).toBe("manual");

    // UI: manual before Connect, free/busy after a good answer, manual with a note after a failure.
    vi.useFakeTimers({ toFake: ["Date"] });
    vi.setSystemTime(THU_3PM);
    const exam: Item = {
      item_id: "final", name: "final", type: "exam", due_at: iso(17, 9), group_id: null, group_name: null, weight: 0.3,
      weight_is_fallback: false, study_candidate: true, points: 100, module_ids: [], class_stats: null,
    };
    const courses: CourseCache[] = [
      { canvas_course_id: 1, course_code: "ANTH 100", term: null, instructor: null, events: null, syllabus: null, announcements: null, modules: [], items: [exam] },
    ];
    const view = (calendarFetch: typeof fetch) =>
      render(
        <App save={async () => {}} initial={courses} initialCpts={bundledJson as unknown as Cpts} availability={thu3h} connect={async () => "t"} calendarFetch={calendarFetch} />,
      );
    view(asFetch(mockFetch([range(12, 16, 22)])));
    expect(screen.getByText("Hours available today: 3.0")).toBeTruthy();
    expect(screen.getByText("Source: your manual hours")).toBeTruthy();
    fireEvent.click(screen.getByText("Connect Google Calendar"));
    expect(await screen.findByText("Hours available today: 1.0")).toBeTruthy();
    expect(screen.getByText("Source: Google Calendar free/busy")).toBeTruthy();
    cleanup();
    view(asFetch(offline));
    fireEvent.click(screen.getByText("Connect Google Calendar"));
    expect(await screen.findByText("Source: your manual hours")).toBeTruthy();
    expect(screen.getByText("Hours available today: 3.0")).toBeTruthy();
    expect(screen.getByRole("note").textContent).toContain("using your manual hours");
  });

  it("the sign-in asks for calendar.freebusy and calendar.events; the free/busy request reads no event titles or details", async () => {
    const getAuthToken = vi.fn().mockResolvedValue({ token: "tok" });
    await connectCalendar({ getAuthToken });
    expect(getAuthToken).toHaveBeenCalledWith({ interactive: true, scopes: [FREEBUSY_SCOPE, EVENTS_SCOPE] });
    expect(FREEBUSY_SCOPE).toBe("https://www.googleapis.com/auth/calendar.freebusy");

    const f = mockFetch([range(13, 10, 11)]);
    await dayBudget("tok", thu3h, "tomorrow", THU_3PM, [], asFetch(f));
    expect(f).toHaveBeenCalledTimes(1); // one query per budget, nothing else
    const [url, init] = f.mock.calls[0] as unknown as [string, RequestInit];
    expect(url).toBe(FREEBUSY_URL); // not /events, so no titles or details can come back
    expect(init.method).toBe("POST");
    expect((init.headers as Record<string, string>).Authorization).toBe("Bearer tok");
    const body = JSON.parse(init.body as string);
    expect(Object.keys(body).sort()).toEqual(["items", "timeMax", "timeMin"]);
    expect(body.items).toEqual([{ id: "primary" }]); // no "fields", no event expansion
  });

  it("the study window (default 08:00 to 22:00) is a setting stored locally", async () => {
    expect([DEFAULTS.window_start, DEFAULTS.window_end]).toEqual([8 * 60, 22 * 60]);
    // With no stored window the query covers 08:00-22:00; a stored window (including an older 09:00 one) is kept.
    const f = mockFetch([]);
    await dayBudget("t", thu3h, "tomorrow", THU_3PM, [], asFetch(f));
    expect(sent(f).timeMin).toBe(iso(13, 8));
    const g = mockFetch([]);
    await dayBudget("t", { ...thu3h, window_start: 540, window_end: 1200 }, "tomorrow", THU_3PM, [], asFetch(g));
    const stored = sent(g);
    expect([stored.timeMin, stored.timeMax]).toEqual([iso(13, 9), iso(13, 20)]);

    // The Study hours form shows the default, saves a new window in the local availability store and shows it on reopen.
    const db = await openDb("window-setting");
    const view = (a: Availability) => render(<App save={async () => {}} availability={a} putAvailability={stores(db).availability.put} />);
    view({ id: "default", weekly_defaults: [], busy_blocks: [] });
    expect((screen.getByLabelText("Study window start") as HTMLInputElement).value).toBe("08:00");
    expect((screen.getByLabelText("Study window end") as HTMLInputElement).value).toBe("22:00");
    fireEvent.change(screen.getByLabelText("Study window start"), { target: { value: "07:30" } });
    fireEvent.change(screen.getByLabelText("Daily maximum"), { target: { value: "7" } });
    fireEvent.click(screen.getByText("Save hours"));
    await waitFor(async () => expect(await stores(db).availability.get("default")).toBeTruthy());
    const saved = (await stores(db).availability.get("default"))!;
    expect([saved.window_start, saved.window_end, saved.max_hours]).toEqual([450, 1320, 7]);
    cleanup();
    view(saved);
    expect((screen.getByLabelText("Study window start") as HTMLInputElement).value).toBe("07:30");
    expect((screen.getByLabelText("Daily maximum") as HTMLInputElement).value).toBe("7");
    db.close();
  });

  it("keeps the planner's own blocks as {eventId, course, date, start, end, hoursAction} in the local own_block store", async () => {
    const db = await openDb("own-blocks");
    const b = ownBlock(13, 10, 12);
    await stores(db).own_block.put(b);
    expect(await stores(db).own_block.getAll()).toEqual([b]);
    expect(Object.keys(b).sort()).toEqual(["course", "date", "end", "eventId", "hoursAction", "start"]);
    db.close();
  });
});
