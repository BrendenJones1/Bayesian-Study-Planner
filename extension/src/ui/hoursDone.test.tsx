// @vitest-environment jsdom
import "fake-indexeddb/auto";
import { cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { replanDay } from "../planner/replan";
import { course, World } from "../planner/replan.fixture";
import { openDb, stores, type OwnBlock, type PlanRun } from "../storage/db";
import { App } from "./App";
import { LastRun } from "./LastRun";
import { EuTable } from "./Tonight";
import { loadCanvasToDb } from "./open";

/**
 * Issue 271 fix round 1: the popup's live plan (Tonight), Plan today and the EU tables all read hours already studied
 * today the same way. The clock is pinned (Date only), so the tests hold in any time zone.
 */
const NOON = new Date(2026, 11, 3, 12);
beforeEach(() => {
  vi.useFakeTimers({ toFake: ["Date"] });
  vi.setSystemTime(NOON);
});
afterEach(() => {
  cleanup();
  vi.useRealTimers();
});

const local = (h: number) => new Date(2026, 11, 3, h).toISOString();
/** MATH 100's block from this morning: 3 h, started before noon. */
const MORNING: OwnBlock = { eventId: "bsp-morning", course: "MATH 100", date: "2026-12-03", start: local(9), end: local(12), hoursAction: 3 };

let n = 0;
async function setup(o: { blocks?: OwnBlock[]; busy?: { start: string; end: string }[]; maxHours?: number } = {}) {
  const db = await openDb(`hours-done-ui-${n++}`);
  const world = new World([course(1, "MATH_O 100 001 2026W1", "2026-12-10"), course(2, "STAT_O 230 001 2026W1", "2026-12-08")]);
  world.busy = o.busy ?? [];
  await loadCanvasToDb(db, world.fetch);
  for (const b of o.blocks ?? [MORNING]) {
    world.events.set(b.eventId, {});
    await stores(db).own_block.put(b);
  }
  await stores(db).settings.put({ id: "default", lambda_preset: "wellbeing" });
  const availability = { id: "default" as const, weekly_defaults: [{ day: 4, minutes: 180 }], busy_blocks: [], ...(o.maxHours && { max_hours: o.maxHours }) };
  await stores(db).availability.put(availability);
  render(
    <App
      save={async () => {}}
      initial={await stores(db).course_cache.getAll()}
      submissions={await stores(db).submission_history.getAll()}
      availability={availability}
      ownBlocks={await stores(db).own_block.getAll()}
      connect={async () => "tok"}
      calendarFetch={world.fetch}
      saveSettings={async () => {}}
      settings={{ id: "default", lambda_preset: "wellbeing" }}
      planToday={(token) => replanDay({ day: "today", now: new Date(), token, deps: { db, fetchFn: world.fetch } })}
    />,
  );
  return { db, world };
}

/** [course label, total hours] pairs from "Plan for today: A 3 h, B 0 h." / "Plan: A 3 h, B 0 h." */
const totals = (text: string) =>
  [...text.matchAll(/([A-Z]{4})(?:_O)? (\d{3})(?: 001 2026W1)? (\d) h/g)].map((m) => [`${m[1]} ${m[2]}`, Number(m[3])] as const);

describe("issue 271 fix round 1: Tonight and Plan today give the same totals", () => {
  for (const [name, when] of [["during the study window", NOON], ["after the study window has closed", new Date(2026, 11, 3, 22, 30)]] as const) {
    it(`${name}: the live Tonight plan and Last plan after Plan today show the same hours per course for the same stored state`, async () => {
      vi.setSystemTime(when);
      await setup();
      fireEvent.click(screen.getByRole("button", { name: "Connect Google Calendar" }));
      const line = await screen.findByText(/^Plan for today: /);
      const live = totals(line.textContent!.replace(/^Plan for today: /, ""));
      expect(live.length).toBe(2);
      const math = live.find(([code]) => String(code).startsWith("MATH"))!;
      expect(math[1]).toBeGreaterThanOrEqual(3); // the 3 h block from this morning counts

      fireEvent.click(screen.getByRole("button", { name: "Plan today" }));
      const last = await screen.findByRole("region", { name: "Last plan" });
      const plan = await within(last).findByText(/^Plan: /);
      const after = totals(plan.textContent!.replace(/^Plan: /, ""));
      expect([...after].sort()).toEqual([...live].sort());
      // The same budget too: Tonight no longer treats the started block as free time.
      const h = (t: string) => /Budget H = (\d+) h/.exec(t)![1];
      expect(h(line.textContent!)).toBe(h(plan.textContent!));
    });
  }
});

describe("issue 271 fix round 2: the live budget subtracts only the planner's blocks that have not started", () => {
  it("with a block in progress and a block not started, both busy in free/busy, the live H equals Last plan's H, and the started block is in no request", async () => {
    const at = (h: number) => new Date(2026, 11, 3, h).toISOString();
    const running: OwnBlock = { eventId: "bsp-running", course: "MATH 100", date: "2026-12-03", start: at(11), end: at(14), hoursAction: 3 };
    const later: OwnBlock = { eventId: "bsp-later", course: "STAT 230", date: "2026-12-03", start: at(16), end: at(18), hoursAction: 2 };
    // Now is 12:00 and the window runs to 22:00. Both blocks are busy: free is 14-16 and 18-22 (6 h), and the later block's
    // own slot is freed for the re-plan (8 h). Treating the block in progress as free as well would make it 10 h.
    const { world } = await setup({ blocks: [running, later], busy: [{ start: at(11), end: at(14) }, { start: at(16), end: at(18) }], maxHours: 12 });
    fireEvent.click(screen.getByRole("button", { name: "Connect Google Calendar" }));
    const line = await screen.findByText(/^Plan for today: /);
    expect((await screen.findByText(/^Hours available today: /)).textContent).toBe("Hours available today: 8.0");
    const h = (t: string) => Number(/Budget H = (\d+) h/.exec(t)![1]);
    expect(h(line.textContent!)).toBe(8);

    fireEvent.click(screen.getByRole("button", { name: "Plan today" }));
    const last = await screen.findByRole("region", { name: "Last plan" });
    const plan = await within(last).findByText(/^Plan: /);
    expect(h(plan.textContent!)).toBe(8); // the same H, so the same plan
    expect(totals(plan.textContent!.replace(/^Plan: /, ""))).toEqual(totals(line.textContent!.replace(/^Plan for today: /, "")));
    // The block in progress is never patched, deleted or sent; only the planner's own not-started block may be.
    expect(world.calls.some((c) => c.url.includes("bsp-running"))).toBe(false);
    expect(world.events.has("bsp-running")).toBe(true);
  });
});

const rows = () => [0, 1, 2, 3, 4, 5].map((h) => ({ hours: h, p: 0.5, eStress: 0.3, stressTerm: 0.1, eu: 0.4 }));
const notes = () => within(screen.getByRole("table")).getAllByRole("row").slice(1).map((r) => r.querySelectorAll("td")[3].textContent);

describe("issue 271 fix round 1: the EU table marks totals, not extra hours", () => {
  it("with H = 2 and 3 h done, rows 3 to 5 are affordable, rows 0 to 2 are marked as already past, and nothing reads over budget", () => {
    render(<EuTable c={{ code: "MATH 100", target: 72, hours: 4, done: 3, rows: rows() }} H={2} />);
    expect(notes()).toEqual([
      "Not available today: already studied 3 h",
      "Not available today: already studied 3 h",
      "Not available today: already studied 3 h",
      "",
      "Planned",
      "",
    ]);
    expect(screen.queryByText(/Over today's budget/)).toBeNull();
  });

  it("rows above done + H are over budget, and a course with nothing done is marked exactly as before (above H)", () => {
    const { unmount } = render(<EuTable c={{ code: "MATH 100", target: 72, hours: 4, done: 3, rows: rows() }} H={1} />);
    expect(notes()[5]).toBe("Over today's budget (H = 1 h)");
    expect(notes()[4]).toBe("Planned");
    unmount();
    render(<EuTable c={{ code: "MATH 100", target: 72, hours: 1, rows: rows() }} H={2} />);
    expect(notes()).toEqual(["", "Planned", "", "Over today's budget (H = 2 h)", "Over today's budget (H = 2 h)", "Over today's budget (H = 2 h)"]);
  });
});

const run = (done?: number): PlanRun => ({
  id: "last", ran_at: NOON.toISOString(), day: "today", date: "2026-12-03", H: 2, source: "free/busy", lambda: 1, eu: 0.5, total: 4,
  courses: [{ code: "MATH 100", exam_date: "2026-12-10T20:00:00Z", days_to_exam: 7, target: 72, hours: 4, ...(done === undefined ? {} : { done }), rows: rows(), bound: null, notes: [] }],
  written: null, message: "ok", errors: [],
});

describe("issue 271 fix round 1: Last plan", () => {
  it("shows Total with the hours already studied and the new hours, and marks the table rows by done + H", () => {
    render(<LastRun run={run(3)} />);
    expect(screen.getByText(/Total 4 h \(3 h already studied, 1 h new\), plan EU/)).toBeTruthy();
    expect(screen.getByText(/Budget H = 2 h, from Google Calendar free\/busy\./)).toBeTruthy();
    expect(screen.getAllByText("Not available today: already studied 3 h")).toHaveLength(3);
    expect(screen.queryByText(/Over today's budget/)).toBeNull();
  });

  it("a run stored before this change (no done) renders as before", () => {
    render(<LastRun run={run()} />);
    expect(screen.getByText(/Total 4 h, plan EU/)).toBeTruthy();
    expect(screen.queryByText(/already studied/)).toBeNull();
  });
});
