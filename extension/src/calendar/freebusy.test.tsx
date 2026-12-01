// @vitest-environment jsdom
import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import bundledJson from "../../../priors/tables/cpts.json";
import type { CourseCache, Item } from "../canvas/load";
import type { Cpts } from "../priors/cpts";
import { App } from "../ui/App";
import { busyIntervals, FREEBUSY_SCOPE } from "./freebusy";

afterEach(() => {
  cleanup();
  vi.useRealTimers();
});
/** Local Thursday 15:00, inside the default 08:00 to 22:00 study window whatever the real time or time zone. */
const THU_3PM = new Date(2026, 10, 12, 15);
const H = 3_600_000;
const ok = (busy: { start: string; end: string }[]) => new Response(JSON.stringify({ calendars: { primary: { busy } } }));

describe("issue 61 criteria", () => {
  it("a Connect Google Calendar button starts sign-in; no Google request is made before it is clicked", async () => {
    // The budget for today starts at "now", so the clock is pinned inside the study window.
    vi.useFakeTimers({ toFake: ["Date"] });
    vi.setSystemTime(THU_3PM);
    const connect = vi.fn().mockResolvedValue("tok");
    const calendarFetch = vi.fn().mockResolvedValue(ok([]));
    render(<App connect={connect} calendarFetch={calendarFetch} save={async () => {}} />);
    expect(connect).not.toHaveBeenCalled();
    expect(calendarFetch).not.toHaveBeenCalled();
    fireEvent.click(screen.getByText("Connect Google Calendar"));
    await waitFor(() => expect(calendarFetch).toHaveBeenCalledTimes(1));
    expect(connect).toHaveBeenCalledTimes(1);
  });

  it("after the study window closes, signing in makes no Google request and the popup shows the budget and its source", async () => {
    vi.useFakeTimers({ toFake: ["Date"] });
    vi.setSystemTime(new Date(2026, 10, 12, 22, 30));
    const connect = vi.fn().mockResolvedValue("tok");
    const calendarFetch = vi.fn().mockResolvedValue(ok([]));
    const exam: Item = {
      item_id: "final", name: "final", type: "exam", due_at: new Date(2026, 10, 17, 9).toISOString(), group_id: null, group_name: null,
      weight: 0.3, weight_is_fallback: false, study_candidate: true, points: 100, module_ids: [], class_stats: null,
    };
    const courses: CourseCache[] = [
      { canvas_course_id: 1, course_code: "ANTH 100", term: null, instructor: null, events: null, syllabus: null, announcements: null, modules: [], items: [exam] },
    ];
    render(<App connect={connect} calendarFetch={calendarFetch} save={async () => {}} initial={courses} initialCpts={bundledJson as unknown as Cpts} />);
    fireEvent.click(screen.getByText("Connect Google Calendar"));
    expect(await screen.findByText("Hours available today: 0.0")).toBeTruthy();
    expect(screen.getByText("Source: Google Calendar free/busy")).toBeTruthy();
    expect(connect).toHaveBeenCalledTimes(1);
    expect(calendarFetch).not.toHaveBeenCalled();
  });

  it("sign-in scope is calendar.freebusy", () => {
    expect(FREEBUSY_SCOPE).toBe("https://www.googleapis.com/auth/calendar.freebusy");
  });

  it("the free/busy query returns busy intervals only; no titles or details are requested", async () => {
    const f = vi.fn().mockResolvedValue(ok([{ start: "2026-11-12T17:00:00Z", end: "2026-11-12T18:00:00Z" }]));
    const r = await busyIntervals("tok", 0, H, f as unknown as typeof fetch);
    expect(r).toEqual([[Date.parse("2026-11-12T17:00:00Z"), Date.parse("2026-11-12T18:00:00Z")]]);
    const body = JSON.parse(f.mock.calls[0][1].body);
    expect(Object.keys(body).sort()).toEqual(["items", "timeMax", "timeMin"]);
    expect(f.mock.calls[0][0]).toBe("https://www.googleapis.com/calendar/v3/freeBusy");
  });

  it("every Google call lives in extension/src/calendar/", () => {
    const walk = (d: string): string[] =>
      readdirSync(d, { withFileTypes: true }).flatMap((e) => (e.isDirectory() ? walk(join(d, e.name)) : [join(d, e.name)]));
    const offenders = walk("src").filter(
      (p) => /\.tsx?$/.test(p) && !/\.test\.tsx?$/.test(p) && !p.startsWith(join("src", "calendar")) &&
        /googleapis|chrome\.identity/.test(readFileSync(p, "utf8")),
    );
    expect(offenders).toEqual([]);
  });
});
