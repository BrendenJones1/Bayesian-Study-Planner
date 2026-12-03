// @vitest-environment jsdom
import { act, cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { App } from "./App";
import { DayStrip, EuTable } from "./Tonight";
import { Timer } from "./Timer";
import { inHundred } from "./display";
import type { Availability } from "../storage/db";
import type { EuRow } from "../planner/dp";
import { course as fixture } from "../planner/planDay.fixture";

/** Local noon on Thursday Dec 3 2026, as in tonight.test.tsx: inside the study window, a week before the fixture exams. */
const NOON = new Date(2026, 11, 3, 12);
beforeEach(() => {
  vi.useFakeTimers({ toFake: ["Date"] });
  vi.setSystemTime(NOON);
});
afterEach(() => {
  cleanup();
  vi.useRealTimers();
});

const hoursPerDay = (h: number): Availability => ({ id: "default", weekly_defaults: [0, 1, 2, 3, 4, 5, 6].map((day) => ({ day, minutes: h * 60 })), busy_blocks: [] });
const math = fixture(1, "MATH_O 100 001 2026W1", "2026-12-10");
const stat = fixture(2, "STAT_O 230 001 2026W1", "2026-12-08");
const open = (availability: Availability | undefined = hoursPerDay(4), fx = [math, stat]) =>
  render(<App save={async () => {}} initial={fx.map((f) => f.course)} submissions={fx.flatMap((f) => f.submissions)} availability={availability} />);
const tab = (name: string) => screen.getByRole("tab", { name });
const activePanels = () => Array.from(document.querySelectorAll<HTMLElement>('[role="tabpanel"][data-active="true"]')).map((p) => p.dataset.panel);

describe("the popup's sections", () => {
  it("has four tabs, opens on Today, and shows one panel at a time", () => {
    open();
    expect(screen.getAllByRole("tab").map((t) => t.textContent)).toEqual(["Today", "Timer", "Courses", "Settings"]);
    expect(tab("Today").getAttribute("aria-selected")).toBe("true");
    expect(activePanels()).toEqual(["today"]);
    fireEvent.click(tab("Settings"));
    expect(tab("Settings").getAttribute("aria-selected")).toBe("true");
    expect(tab("Today").getAttribute("aria-selected")).toBe("false");
    expect(activePanels()).toEqual(["settings"]);
  });

  it("each tab names the panel it controls, and each panel names its tab", () => {
    open();
    for (const t of screen.getAllByRole("tab")) {
      const panel = document.getElementById(t.getAttribute("aria-controls")!)!;
      expect(panel.getAttribute("role")).toBe("tabpanel");
      expect(panel.getAttribute("aria-labelledby")).toBe(t.id);
    }
  });

  it("moves between tabs with the left and right arrow keys, wrapping at the ends", () => {
    open();
    const list = screen.getByRole("tablist");
    fireEvent.keyDown(list, { key: "ArrowRight" });
    expect(activePanels()).toEqual(["timer"]);
    expect(document.activeElement).toBe(tab("Timer"));
    fireEvent.keyDown(list, { key: "ArrowLeft" });
    fireEvent.keyDown(list, { key: "ArrowLeft" });
    expect(activePanels()).toEqual(["settings"]);
    // Only the selected tab is in the tab order.
    expect(screen.getAllByRole("tab").map((t) => t.tabIndex)).toEqual([-1, -1, -1, 0]);
  });

  it("keeps every section mounted, so a form half filled in survives a switch", () => {
    open();
    fireEvent.click(tab("Settings"));
    fireEvent.change(screen.getByLabelText("Friday"), { target: { value: "2.5" } });
    fireEvent.click(tab("Today"));
    fireEvent.click(tab("Settings"));
    expect((screen.getByLabelText("Friday") as HTMLInputElement).value).toBe("2.5");
  });

  it("the link to set study hours opens Settings, where the form is", () => {
    open({ id: "default", weekly_defaults: [], busy_blocks: [] });
    expect(activePanels()).toEqual(["today"]);
    fireEvent.click(screen.getByRole("link", { name: "Set your study hours" }));
    expect(activePanels()).toEqual(["settings"]);
    expect(screen.getByRole("heading", { name: "Study hours" }).closest("[data-panel]")!.getAttribute("data-panel")).toBe("settings");
  });

  it("marks the Timer tab while a session is running, and clears the mark when it stops", async () => {
    open();
    expect(tab("Timer").textContent).toBe("Timer");
    fireEvent.change(screen.getByRole("combobox", { name: "Course" }), { target: { value: "1" } });
    fireEvent.change(screen.getByRole("combobox", { name: "Module" }), { target: { value: "103" } });
    fireEvent.click(screen.getByRole("button", { name: "Start studying" }));
    expect(screen.getByRole("tab", { name: "Timer, running" })).toBeTruthy();
    await act(async () => fireEvent.click(screen.getByRole("button", { name: "Stop" })));
    expect(tab("Timer").textContent).toBe("Timer");
  });

  it("says what to do when there is nothing to plan and when no course has loaded", () => {
    render(<App save={async () => {}} />);
    expect(screen.getByText(/^Nothing to plan today\./)).toBeTruthy();
    expect(screen.getByText(/^No courses loaded yet\./)).toBeTruthy();
    expect(screen.queryByRole("heading", { name: "Tonight" })).toBeNull();
  });
});

describe("the theme setting", () => {
  afterEach(() => delete document.documentElement.dataset.theme);
  const theme = (name: string) => screen.getByRole("radio", { name }) as HTMLInputElement;

  it("follows the device by default: System is chosen and nothing is forced", () => {
    open();
    expect(theme("System").checked).toBe(true);
    expect(document.documentElement.dataset.theme).toBeUndefined();
  });

  it("Light and Dark force the theme at once and are saved; System hands it back to the device", () => {
    const saved: unknown[] = [];
    render(<App save={async () => {}} saveSettings={async (s) => void saved.push(s.theme)} />);
    fireEvent.click(theme("Light"));
    expect(document.documentElement.dataset.theme).toBe("light");
    fireEvent.click(theme("Dark"));
    expect(document.documentElement.dataset.theme).toBe("dark");
    fireEvent.click(theme("System"));
    expect(document.documentElement.dataset.theme).toBeUndefined();
    expect(saved).toEqual(["light", "dark", "system"]);
  });

  it("applies a saved theme when the popup opens", () => {
    render(<App save={async () => {}} settings={{ id: "default", lambda_preset: "balanced", theme: "light" }} />);
    expect(document.documentElement.dataset.theme).toBe("light");
    expect(theme("Light").checked).toBe(true);
  });
});

describe("the day strip", () => {
  const cells = () => Array.from(document.querySelectorAll(".strip > i")).map((c) => c.getAttribute("data-kind"));
  const legend = () => within(screen.getByRole("list", { name: "Hours by course" })).getAllByRole("listitem").map((li) => li.textContent);

  it("draws one block per budget hour: planned hours by course, then the hours left free", () => {
    render(<DayStrip H={5} courses={[{ id: 1, code: "MATH_O 100 001 2026W1", hours: 2, done: 0, slot: 1 }, { id: 2, code: "STAT_O 230 001 2026W1", hours: 1, done: 0, slot: 2 }]} />);
    expect(cells()).toEqual(["new", "new", "new", "free", "free"]);
    expect(legend()).toEqual(["MATH 100 2 h", "STAT 230 1 h", "Left free 2 h"]);
  });

  it("hatches hours already studied and counts them outside the free budget", () => {
    // 3 h studied in MATH and H = 1 more: the day holds 4 blocks, 3 done and 1 new.
    render(<DayStrip H={1} courses={[{ id: 1, code: "MATH 100", hours: 4, done: 3, slot: 1 }]} />);
    expect(cells()).toEqual(["done", "done", "done", "new"]);
    expect(legend()).toEqual(["MATH 100 4 h"]);
  });

  it("lists a course planned at 0 h in the legend, so every planned course is named", () => {
    render(<DayStrip H={2} courses={[{ id: 1, code: "MATH 100", hours: 2, done: 0, slot: 1 }, { id: 2, code: "PHYS 111", hours: 0, done: 0, slot: 2 }]} />);
    expect(cells()).toEqual(["new", "new"]);
    expect(legend()).toEqual(["MATH 100 2 h", "PHYS 111 0 h"]);
  });

  it("gives every course its own colour, the same in the strip and in its block", () => {
    open();
    const strip = Array.from(document.querySelectorAll<HTMLElement>(".strip > i:not([data-kind='free'])")).map((c) => c.style.getPropertyValue("--course"));
    const block = (code: string) => screen.getByRole("heading", { name: code }).parentElement!.style.getPropertyValue("--course");
    expect(block("MATH_O 100 001 2026W1")).toBe("var(--series-1)");
    expect(block("STAT_O 230 001 2026W1")).toBe("var(--series-2)");
    expect(new Set(strip)).toEqual(new Set(["var(--series-1)", "var(--series-2)"]));
  });

  it("the popup's strip matches the plan: blocks equal the planned total plus the hours left free", () => {
    open(hoursPerDay(4));
    const total = Number(/Total (\d+) h/.exec(screen.getByLabelText("Plan").textContent!)![1]);
    expect(cells().filter((k) => k === "new")).toHaveLength(total);
    expect(cells()).toHaveLength(4);
    expect(screen.getByText(`${total} h`, { selector: ".hero-figure strong" })).toBeTruthy();
  });
});

describe("a course block", () => {
  it("words the chance at the planned hours as a count out of 100 students like you, from the same row as the table", () => {
    open();
    for (const code of ["MATH_O 100 001 2026W1", "STAT_O 230 001 2026W1"]) {
      const block = screen.getByRole("heading", { name: code }).parentElement!;
      const planned = within(block).getByText("Planned").closest("tr")!;
      const hours = Number.parseInt(planned.querySelector("th")!.textContent!);
      const p = Number(planned.querySelectorAll("td")[0].textContent);
      const line = within(block).getByText(/^With \d h today:/).textContent!;
      // The table shows four decimals, so the count is checked from the same rounded value unless that sits on a .5 edge.
      expect(line).toMatch(new RegExp(`^With ${hours} h today: (about \\d+|fewer than 1|more than 99) in 100 students like you have a final of 72% or more\\.$`));
      if (Math.abs((p * 100) % 1 - 0.5) > 0.01) expect(line).toContain(`${inHundred(p)} in 100`);
      expect(within(block).getByText(`${hours} h`, { selector: ".course-hours strong" })).toBeTruthy();
    }
    expect(document.body.textContent).not.toMatch(/you will/i);
  });
});

describe("the six-action table", () => {
  const rows: EuRow[] = [0, 1, 2, 3, 4, 5].map((hours) => ({ hours, p: 0.4 + hours / 20, eStress: 0.3 + hours / 50, stressTerm: 0.3 + hours / 50, eu: 0.1 + hours / 100 }));
  const marks = () => Array.from(document.querySelectorAll("tbody tr")).map((r) => r.getAttribute("data-mark"));

  it("tags the planned row, rows already studied and rows over the budget, and keeps all six", () => {
    render(<EuTable c={{ code: "MATH 100", target: 72, hours: 2, done: 1, rows }} H={2} />);
    expect(marks()).toEqual(["done", null, "planned", null, "over", "over"]);
  });

  it("gives each chance cell its bar length as the chance itself, on a 0 to 1 scale", () => {
    render(<EuTable c={{ code: "MATH 100", target: 72, hours: 2, rows }} H={5} />);
    const bars = Array.from(document.querySelectorAll<HTMLElement>("td.chance")).map((c) => Number(c.style.getPropertyValue("--p")));
    expect(bars).toEqual(rows.map((r) => r.p));
  });
});

describe("the timer", () => {
  it("shows the active time and what is being studied while a session runs", () => {
    let now = 0;
    const saved: number[] = [];
    render(<Timer courses={[math.course]} save={async (s) => void saved.push(s.active_minutes)} idleApi={undefined} now={() => now} />);
    fireEvent.change(screen.getByRole("combobox", { name: "Course" }), { target: { value: "1" } });
    fireEvent.change(screen.getByRole("combobox", { name: "Module" }), { target: { value: "104" } });
    now = 1_000;
    fireEvent.click(screen.getByRole("button", { name: "Start studying" }));
    expect(document.querySelector(".timer-clock")!.textContent).toBe("0:00");
    expect(screen.getByText("MATH_O 100 001 2026W1, Week 4")).toBeTruthy();
    // The clock reads the session, not a counter of its own: a minute and five seconds later a fresh render shows it.
    now = 1_000 + 65_000;
    fireEvent.click(screen.getByRole("button", { name: "Stop" }));
    expect(saved).toEqual([65 / 60]);
  });
});
