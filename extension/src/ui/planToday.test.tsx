// @vitest-environment jsdom
import "fake-indexeddb/auto";
import { cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { dropToken, silentToken } from "../calendar/freebusy";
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
/** A fake Chrome identity API that hands out `token` (null: no grant) and records how it was asked. */
const fakeIdentity = (token: string | null) => ({
  getAuthToken: vi.fn(async (o: { interactive: boolean; scopes: string[] }) => {
    void o;
    if (!token) throw new Error("OAuth2 not granted or revoked.");
    return { token };
  }),
  removeCachedAuthToken: vi.fn(async (o: { token: string }) => void o),
});

async function setup(o: { connectedBefore?: boolean; identity?: ReturnType<typeof fakeIdentity>; freeBusyStatus?: number } = {}) {
  const identity = o.identity ?? fakeIdentity("tok");
  const db = await openDb(`plan-today-${n++}`);
  const world = new World([course(1, "MATH_O 100 001 2026W1", "2026-12-10"), course(2, "STAT_O 230 001 2026W1", "2026-12-08")]);
  world.freeBusyStatus = o.freeBusyStatus ?? null;
  await loadCanvasToDb(db, world.fetch);
  const availability = { id: "default" as const, weekly_defaults: [{ day: 4, minutes: 180 }], busy_blocks: [] }; // Thursday 3 h
  await stores(db).availability.put(availability);
  // replanDay reads the stored preset. Grades first (lambda 1) is the only preset at which the fixture's MATH 100
  // student gets study hours since the presets became 1 / 5 / 20 (#269), so the plan has blocks to write.
  await stores(db).settings.put({ id: "default", lambda_preset: "grades" });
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
      settings={{ id: "default", lambda_preset: "grades", calendar_connected: o.connectedBefore }}
      silentConnect={() => silentToken(identity)}
      forgetToken={(t) => dropToken(t, identity)}
      planToday={(token) => replanDay({ day: "today", now: new Date(), token, deps: { db, fetchFn: world.fetch, identity } })}
    />,
  );
  return { db, world, saveSettings, identity };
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

  it("connected in an earlier popup: on open Chrome is asked for a token without a prompt, and Plan today writes with it", async () => {
    const { world, identity } = await setup({ connectedBefore: true });
    await screen.findByText("Source: Google Calendar free/busy");
    expect(identity.getAuthToken).toHaveBeenCalledTimes(1);
    expect(identity.getAuthToken).toHaveBeenCalledWith(expect.objectContaining({ interactive: false }));
    fireEvent.click(screen.getByRole("button", { name: "Plan today" }));
    const last = await screen.findByRole("region", { name: "Last plan" });
    expect(within(last).getByRole("status").textContent).toMatch(/^Google Calendar updated: [1-9]\d* created, 0 updated, 0 removed\.$/);
    expect(world.calendarWrites().length).toBeGreaterThan(0);
    expect(identity.getAuthToken.mock.calls.every(([a]) => a.interactive === false)).toBe(true); // never a prompt without a click
  });

  it("a cached token Google rejects (401): it is removed from Chrome's cache, the popup says the sign-in expired and offers Connect again", async () => {
    const { world, identity } = await setup({ connectedBefore: true, freeBusyStatus: 401 });
    await screen.findByText("Your Google sign-in has expired. Choose Connect Google Calendar to sign in again. Using your manual hours.");
    expect(identity.removeCachedAuthToken).toHaveBeenCalledWith({ token: "tok" });
    expect(screen.getByRole("button", { name: "Connect Google Calendar" })).toBeTruthy();
    expect(screen.queryByText(/Could not reach/)).toBeNull();
    // Plan today now plans without a token: nothing more goes to Google.
    world.calls = [];
    fireEvent.click(screen.getByRole("button", { name: "Plan today" }));
    await screen.findByRole("region", { name: "Last plan" });
    expect(world.calls.filter((c) => c.url.startsWith(GOOGLE))).toEqual([]);
  });

  it("not connected: Plan today shows the plan and says nothing was written to a calendar, and why; no request goes to Google", async () => {
    const { world, identity } = await setup();
    world.calls = [];
    fireEvent.click(screen.getByRole("button", { name: "Plan today" }));
    const last = await screen.findByRole("region", { name: "Last plan" });
    expect(within(last).getByRole("status").textContent).toBe(
      "The plan is shown here, but nothing was written to a calendar: Google Calendar is not connected. Choose Connect Google Calendar first.",
    );
    expect(within(last).getByText(/^Plan: STAT 230 \d h, MATH 100 \d h\. Total [1-3] h, .* Budget H = 3 h, from your manual hours\./)).toBeTruthy();
    expect(world.calls.filter((c) => c.url.startsWith(GOOGLE))).toEqual([]);
    expect(identity.getAuthToken).not.toHaveBeenCalled(); // never connected: Chrome is not even asked
  });

  it("criterion 6: the last plan, its EU table and the time it ran are stored locally and shown in the popup", async () => {
    const db = await openDb(`plan-today-${n++}`);
    await stores(db).settings.put({ id: "default", lambda_preset: "grades" }); // the preset that plans hours for this student (#269)
    const world = new World([course(1, "MATH_O 100 001 2026W1", "2026-12-10")]);
    vi.setSystemTime(new Date(2026, 11, 3, 21));
    const run = await replanDay({ day: "tomorrow", now: new Date(), token: "tok", deps: { db, fetchFn: world.fetch } });
    vi.setSystemTime(NOON);
    // A later popup reads the stored run back.
    render(<App save={async () => {}} lastRun={await stores(db).plan_run.get("last")} />);
    const last = screen.getByRole("region", { name: "Last plan" });
    expect(within(last).getByText(`Worked out ${new Date(2026, 11, 3, 21).toLocaleString()} for tomorrow (2026-12-04).`)).toBeTruthy();
    expect(within(last).getByText(new RegExp(`^Plan: MATH 100 ${run.courses[0].hours} h\\. Total ${run.total} h, plan EU ${run.eu!.toFixed(4)}\\.`))).toBeTruthy();
    // What was written is shown once, in the run message.
    expect(within(last).getByRole("status").textContent).toBe("Google Calendar updated: 1 created, 0 updated, 0 removed.");
    expect(last.textContent!.match(/1 created, 0 updated, 0 removed/g)).toHaveLength(1);
    const table = within(last).getByRole("table", { name: "MATH 100: each action taken alone" });
    const rows = within(table).getAllByRole("row").slice(1);
    expect(rows.map((r) => within(r).getByRole("rowheader").textContent)).toEqual(["0 h", "1 h", "2 h", "3 h", "4 h", "5 h"]);
    rows.forEach((r, h) => expect(within(r).getAllByRole("cell")[2].textContent).toBe(run.courses[0].rows![h].eu.toFixed(4)));
    expect(document.body.textContent).not.toMatch(/you will/i); // rule 6
  });
});
