// @vitest-environment jsdom
import "fake-indexeddb/auto";
import { cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { replanDay } from "../planner/replan";
import { course, GOOGLE, World } from "../planner/replan.fixture";
import { openDb, stores } from "../storage/db";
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
});

let n = 0;
async function setup() {
  const db = await openDb(`plan-today-${n++}`);
  const world = new World([course(1, "MATH_O 100 001 2026W1", "2026-12-10"), course(2, "STAT_O 230 001 2026W1", "2026-12-08")]);
  await loadCanvasToDb(db, world.fetch);
  const availability = { id: "default" as const, weekly_defaults: [{ day: 4, minutes: 180 }], busy_blocks: [] }; // Thursday 3 h
  await stores(db).availability.put(availability);
  const saveSettings = vi.fn(async () => {});
  render(
    <App
      save={async () => {}}
      initial={await stores(db).course_cache.getAll()}
      submissions={await stores(db).submission_history.getAll()}
      availability={availability}
      connect={async () => "tok"}
      calendarFetch={world.fetch}
      saveSettings={saveSettings}
      planToday={(token) => replanDay({ day: "today", now: new Date(), token, deps: { db, fetchFn: world.fetch } })}
    />,
  );
  return { db, world, saveSettings };
}

describe("issue 205: Plan today in the popup", () => {
  it("criterion 2: 'Plan today' does the same for today using today's remaining free time: connected, it writes today's blocks and the popup says what was written", async () => {
    const { db, world, saveSettings } = await setup();
    fireEvent.click(screen.getByRole("button", { name: "Connect Google Calendar" }));
    await screen.findByText("Source: Google Calendar free/busy");
    expect(saveSettings).toHaveBeenCalledWith(expect.objectContaining({ calendar_connected: true }));
    world.calls = [];
    fireEvent.click(screen.getByRole("button", { name: "Plan today" }));
    const last = await screen.findByRole("region", { name: "Last plan" });
    expect(within(last).getByRole("status").textContent).toMatch(/^Google Calendar updated: \d+ created, 0 updated, 0 removed\.$/);
    // Today's free/busy, from now to the end of the window, then only inserts.
    expect(world.calls.filter((c) => c.url === `${GOOGLE}/freeBusy`).map((c) => c.body)).toMatchObject([
      { timeMin: NOON.toISOString(), timeMax: new Date(2026, 11, 3, 22).toISOString() },
    ]);
    expect(world.calendarWrites().every((w) => w === "POST new")).toBe(true);
    expect((await stores(db).own_block.getAll()).every((b) => b.date === "2026-12-03")).toBe(true);
  });

  it("not connected: Plan today shows the plan and says nothing was written to a calendar, and why; no request goes to Google", async () => {
    const { world } = await setup();
    world.calls = [];
    fireEvent.click(screen.getByRole("button", { name: "Plan today" }));
    const last = await screen.findByRole("region", { name: "Last plan" });
    expect(within(last).getByRole("status").textContent).toBe(
      "The plan is shown here, but nothing was written to a calendar: Google Calendar is not connected. Choose Connect Google Calendar first.",
    );
    expect(within(last).getByText(/^Plan: STAT_O 230 001 2026W1 \d h, MATH_O 100 001 2026W1 \d h\. Total [1-3] h, .* Budget H = 3 h, from your manual hours\./)).toBeTruthy();
    expect(world.calls.filter((c) => c.url.startsWith(GOOGLE))).toEqual([]);
  });

  it("criterion 6: the last plan, its EU table and the time it ran are stored locally and shown in the popup", async () => {
    const db = await openDb(`plan-today-${n++}`);
    const world = new World([course(1, "MATH_O 100 001 2026W1", "2026-12-10")]);
    vi.setSystemTime(new Date(2026, 11, 3, 21));
    const run = await replanDay({ day: "tomorrow", now: new Date(), token: "tok", deps: { db, fetchFn: world.fetch } });
    vi.setSystemTime(NOON);
    // A later popup reads the stored run back.
    render(<App save={async () => {}} lastRun={await stores(db).plan_run.get("last")} />);
    const last = screen.getByRole("region", { name: "Last plan" });
    expect(within(last).getByText(`Worked out ${new Date(2026, 11, 3, 21).toLocaleString()} for tomorrow (2026-12-04).`)).toBeTruthy();
    expect(within(last).getByText(new RegExp(`^Plan: MATH_O 100 001 2026W1 ${run.courses[0].hours} h\\. Total ${run.total} h, plan EU ${run.eu!.toFixed(4)}\\.`))).toBeTruthy();
    expect(within(last).getByText(/^Written to Google Calendar: 1 created, 0 updated, 0 removed\.$/)).toBeTruthy();
    const table = within(last).getByRole("table", { name: "MATH_O 100 001 2026W1: each action taken alone" });
    const rows = within(table).getAllByRole("row").slice(1);
    expect(rows.map((r) => within(r).getByRole("rowheader").textContent)).toEqual(["0 h", "1 h", "2 h", "3 h", "4 h", "5 h"]);
    rows.forEach((r, h) => expect(within(r).getAllByRole("cell")[2].textContent).toBe(run.courses[0].rows![h].eu.toFixed(4)));
    expect(document.body.textContent).not.toMatch(/you will/i); // rule 6
  });
});
