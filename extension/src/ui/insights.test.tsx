// @vitest-environment jsdom
import { cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { App } from "./App";
import { GradeBars, LETTERS, TradeChart } from "./Insights";
import { inHundred } from "./display";
import { PCT_BINS } from "../model/v3/constants";
import type { TradePoint } from "../planner/insights";
import type { Availability, Settings } from "../storage/db";
import { course as fixture } from "../planner/planDay.fixture";

/** Local noon on Thursday Dec 3 2026, as in tonight.test.tsx. */
const NOON = new Date(2026, 11, 3, 12);
beforeEach(() => {
  vi.useFakeTimers({ toFake: ["Date"] });
  vi.setSystemTime(NOON);
});
afterEach(() => {
  cleanup();
  vi.useRealTimers();
});

const free: Availability = { id: "default", weekly_defaults: [0, 1, 2, 3, 4, 5, 6].map((day) => ({ day, minutes: 240 })), busy_blocks: [] };
const math = fixture(1, "MATH_O 100 001 2026W1", "2026-12-10");
const stat = fixture(2, "STAT_O 230 001 2026W1", "2026-12-08");
const phys = fixture(4, "PHYS_O 111 001 2026W1", "2026-12-12", [0.1, 0.1, 0.1, 0.1, 0.1, 0.1]); // 72% is out of reach
const fx = [math, stat, phys];
const open = (props: Partial<Parameters<typeof App>[0]> = {}) =>
  render(<App save={async () => {}} initial={fx.map((f) => f.course)} submissions={fx.flatMap((f) => f.submissions)} availability={free} {...props} />);
const insights = () => screen.getByRole("region", { name: "Insights" });
const panel = (id: string) => document.querySelector<HTMLElement>(`[data-panel="${id}"]`)!;
/** The planned row of a course's six-action table on the Today tab: [hours, chance]. */
const plannedRow = (code: string) => {
  const row = within(screen.getByRole("table", { name: `${code}: each action taken alone` })).getByText("Planned").closest("tr")!;
  return { hours: Number.parseInt(row.querySelector("th")!.textContent!), p: Number(row.querySelectorAll("td")[0].textContent) };
};

describe("the full-page view", () => {
  it("adds an Insights tab after Today and opens on it", () => {
    open({ wide: true });
    expect(screen.getAllByRole("tab").map((t) => t.textContent)).toEqual(["Today", "Insights", "Timer", "Courses", "Settings"]);
    expect(screen.getByRole("tab", { name: "Insights" }).getAttribute("aria-selected")).toBe("true");
    expect(panel("insights").dataset.active).toBe("true");
    expect(panel("today").dataset.active).toBe("false");
  });

  it("the popup has no Insights panel; its Insights button opens the full page", () => {
    const onOpenInsights = vi.fn();
    open({ onOpenInsights });
    expect(screen.getAllByRole("tab")).toHaveLength(4);
    expect(panel("insights")).toBeNull();
    fireEvent.click(screen.getByRole("button", { name: "Insights" }));
    expect(onOpenInsights).toHaveBeenCalledOnce();
  });

  it("shows no Insights button when the popup cannot open the page", () => {
    open();
    expect(screen.queryByRole("button", { name: "Insights" })).toBeNull();
  });
});

describe("Insights: grade distributions", () => {
  it("gives each queried course its count out of 100 at the planned hours, the same chance as the planned row of its table", () => {
    open({ wide: true });
    for (const [code, short] of [["MATH_O 100 001 2026W1", "MATH 100"], ["STAT_O 230 001 2026W1", "STAT 230"]]) {
      const { hours, p } = plannedRow(code);
      const block = within(insights()).getByRole("heading", { name: short }).parentElement!;
      const line = block.querySelector(".in-count")!.textContent!;
      expect(line).toMatch(new RegExp(`^(\\d+|fewer than 1|more than 99) in 100 have a final of 72% or more, with ${hours}\\u00a0h today$`));
      if (Math.abs(((p * 100) % 1) - 0.5) > 0.01) expect(line.startsWith(inHundred(p).replace("about ", ""))).toBe(true);
      expect(within(block).getByRole("img", { name: `Final grade of students like you in ${code} with ${hours} h today, by letter grade` })).toBeTruthy();
    }
  });

  it("shows the reason instead of bars for a course settled by bounds", () => {
    open({ wide: true });
    const block = within(insights()).getByRole("heading", { name: "PHYS 111" }).parentElement!;
    expect(block.querySelector("svg")).toBeNull();
    expect(block.textContent).toMatch(/Settled before any inference \(out of reach\)\. Target 72% is out of reach:/);
  });

  it("lists the numbers behind the bars: one row per queried course, eleven bins that sum to 1", () => {
    open({ wide: true });
    const table = within(insights()).getByRole("table", { name: /Share of students like you in each final-grade bin/ });
    expect(within(table).getAllByRole("columnheader").map((h) => h.textContent)).toEqual(["Course", ...LETTERS]);
    const rows = within(table).getAllByRole("row").slice(1);
    expect(rows.map((r) => r.querySelector("th")!.textContent)).toEqual([`STAT 230, ${plannedRow("STAT_O 230 001 2026W1").hours} h`, `MATH 100, ${plannedRow("MATH_O 100 001 2026W1").hours} h`]);
    for (const r of rows) {
      const cells = Array.from(r.querySelectorAll("td")).map((c) => Number(c.textContent));
      expect(cells).toHaveLength(11);
      expect(cells.reduce((a, b) => a + b, 0)).toBeCloseTo(1, 2);
    }
  });

  it("names one letter grade per final-grade bin", () => {
    expect(LETTERS).toHaveLength(PCT_BINS.length);
  });

  it("draws the bars at or above the target solid, and the rest faint", () => {
    render(<GradeBars dist={Array<number>(11).fill(1 / 11)} target={72} max={0.25} label="bars" />);
    const solid = Array.from(document.querySelectorAll("path.bar")).map((b) => b.getAttribute("data-at-target"));
    expect(solid).toEqual([...Array<string>(6).fill("false"), ...Array<string>(5).fill("true")]); // B (72-75) is the seventh bin
  });
});

describe("Insights: the other views", () => {
  it("describes the course map in words: each course, its exam, and how many covered modules have each mastery level", () => {
    open({ wide: true });
    const items = within(screen.getByRole("list", { name: "Course map in words" })).getAllByRole("listitem").map((li) => li.textContent);
    expect(items).toHaveLength(3);
    expect(items[1]).toMatch(/^MATH_O 100 001 2026W1: Final exam in 7 days\. 5 of 7 modules are on it: \d with mastery high, \d med, \d low, \d predicted\.$/);
    expect(items[2]).toMatch(/^PHYS_O 111 001 2026W1: Final exam in 9 days\. 5 of 7 modules are on it; the course is not queried today/);
  });

  it("lists each planned hour once with its gain per 100", () => {
    open({ wide: true });
    const total = plannedRow("MATH_O 100 001 2026W1").hours + plannedRow("STAT_O 230 001 2026W1").hours;
    const steps = Array.from(insights().querySelectorAll(".steps > li"));
    expect(steps).toHaveLength(total);
    for (const s of steps) expect(s.querySelector("strong")!.textContent).toMatch(/^[+−]\d+\.\d$/);
  });

  it("shows a row of 28 days per course in the study rhythm, with the days that have a session marked", () => {
    const at = new Date(NOON.getTime() - 86_400_000).toISOString();
    open({ wide: true, initialSessions: [{ session_id: "a", course_id: 1, module_id: 103, started_at: at, ended_at: at, active_minutes: 45 }] });
    const rows = Array.from(insights().querySelectorAll(".rhythm-row"));
    expect(rows).toHaveLength(3);
    for (const r of rows) expect(r.querySelectorAll(".rhythm-cells > i")).toHaveLength(28);
    const on = (r: Element) => r.querySelectorAll('.rhythm-cells > i[data-on="true"]').length;
    expect(rows.map(on)).toEqual([0, 1, 0]); // plan order: STAT, MATH, PHYS
  });

  it("one mark and one label for priorities that pick the same plan", () => {
    const pt = (hours: number): TradePoint => ({ hours, eStress: 0.4 + hours / 100, meanChance: 0.5 + hours / 50, overBudget: false });
    const curve = [0, 1, 2, 3].map(pt);
    render(<TradeChart curve={curve} preset="balanced" presets={[{ preset: "grades", point: pt(3) }, { preset: "balanced", point: pt(3) }, { preset: "wellbeing", point: pt(3) }]} />);
    expect(document.querySelectorAll("circle.mark")).toHaveLength(1);
    expect(screen.getByText("All three priorities, 3 h")).toBeTruthy();
    cleanup();
    render(<TradeChart curve={curve} preset="balanced" presets={[{ preset: "grades", point: pt(3) }, { preset: "balanced", point: pt(2) }, { preset: "wellbeing", point: pt(2) }]} />);
    expect(Array.from(document.querySelectorAll("circle.mark")).map((m) => m.getAttribute("data-on"))).toEqual(["false", "true"]);
    expect(screen.getByText("Balanced and Wellbeing first, 2 h")).toBeTruthy();
    expect(screen.getByText("Grades first, 3 h")).toBeTruthy();
  });

  it("the priority control on Insights changes the same setting as the one on Today", () => {
    const saved: Settings[] = [];
    open({ wide: true, saveSettings: async (s) => void saved.push(s) });
    fireEvent.click(within(insights()).getByRole("radio", { name: "Wellbeing first" }));
    expect(saved).toEqual([expect.objectContaining({ lambda_preset: "wellbeing" })]);
    expect((within(panel("today")).getByRole("radio", { name: "Wellbeing first" }) as HTMLInputElement).checked).toBe(true);
  });

  it("uses no causal wording", () => {
    open({ wide: true });
    expect(insights().textContent).not.toMatch(/you will|you'll/i);
    expect(insights().textContent).toMatch(/students like you/);
  });

  it("says there is nothing to plan when no course has an exam in range", () => {
    render(<App save={async () => {}} wide />);
    expect(within(panel("insights")).getByText(/^Nothing to plan today\./)).toBeTruthy();
  });
});
