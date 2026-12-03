import { describe, expect, it } from "vitest";
import { coverage } from "../canvas/coverage";
import { LAMBDA_PRESETS, PCT_EDGES } from "../model/v3/constants";
import { bundledCptsV3 } from "../model/v3/loadCpts";
import { spacingByDay, spacingPerWeek } from "../model/v3/studySoFar";
import { solveDp } from "./dp";
import { dayInsights } from "./insights";
import { planDay, type DayInput, type LambdaPreset } from "./planDay";
import { course as fixture, NOW } from "./planDay.fixture";

const cpts = bundledCptsV3();
const math = fixture(1, "MATH_O 100 001 2026W1", "2026-12-10");
const stat = fixture(2, "STAT_O 230 001 2026W1", "2026-12-08");
const cosc = fixture(3, "COSC_O 121 001 2026W1", "2026-12-08");
const phys = fixture(4, "PHYS_O 111 001 2026W1", "2026-12-12", [0.1, 0.1, 0.1, 0.1, 0.1, 0.1]); // 72% is out of reach
const all = [math, stat, cosc, phys];
const input = (hours: number, lambda: LambdaPreset = "balanced", done?: Record<number, number>): DayInput => ({
  cpts, courses: all.map((f) => f.course), submissions: all.flatMap((f) => f.submissions), now: new Date(NOW), planned: new Date(NOW),
  targets: {}, lambda, budget: { hours, source: "manual" }, studySoFar: null, done,
});
const run = (hours: number, lambda: LambdaPreset = "balanced", done?: Record<number, number>) => {
  const day = planDay(input(hours, lambda, done));
  return { day, ins: dayInsights(cpts, day, lambda) };
};
const sum = (xs: readonly number[]) => xs.reduce((a, b) => a + b, 0);

describe("planDay hands on what the Insights view reads", () => {
  it("keeps each queried course's grade query and the day's stress curve", () => {
    const { day } = run(4);
    for (const c of day.courses) expect(c.query === null).toBe(c.bound !== null);
    expect(day.stress!.length).toBeGreaterThanOrEqual(6);
    for (const c of day.courses.filter((x) => x.rows && !x.bound)) expect(c.rows!.map((r) => r.eStress)).toEqual(day.stress!.slice(0, 6));
  });
});

describe("dayInsights: the grade distribution at the planned hours", () => {
  it("is a distribution over the 11 final-grade bins whose tail from the target is the table's chance", () => {
    const { ins } = run(4);
    for (const c of ins.courses.filter((x) => x.dist)) {
      expect(c.dist).toHaveLength(11);
      expect(sum(c.dist!)).toBeCloseTo(1, 9);
      const from = PCT_EDGES.indexOf(c.plan.target as (typeof PCT_EDGES)[number]);
      expect(sum(c.dist!.slice(from))).toBeCloseTo(c.plan.rows![c.plan.hours].p, 12);
      expect(c.atTarget).toBe(c.plan.rows![c.plan.hours].p);
    }
    expect(ins.courses.filter((x) => x.dist)).toHaveLength(3);
  });

  it("gives a course settled by bounds no distribution, only the bound's chance (5g)", () => {
    const settled = run(4).ins.courses.find((c) => c.plan.bound)!;
    expect(settled.plan.course.course_code).toBe("PHYS_O 111 001 2026W1");
    expect(settled.dist).toBeNull();
    expect(settled.atTarget).toBe(0);
  });
});

describe("dayInsights: the chance and stress curve", () => {
  it("each point is the exact DP's plan with lambda 0 for one budget, placed at its stress and mean chance", () => {
    const { day, ins } = run(3);
    const solved = day.courses.filter((c) => c.rows);
    const p = solved.map((c) => c.rows!.map((r) => r.p)), fixed = solved.map((c) => c.bound !== null), s = day.stress!;
    const want = new Map<number, { eStress: number; meanChance: number }>();
    for (let b = 0; b < s.length; b++) {
      const plan = solveDp(p, s, 0, b, fixed);
      if (!want.has(plan.total)) want.set(plan.total, { eStress: s[plan.total], meanChance: sum(plan.hours.map((h, i) => p[i][h])) / solved.length });
    }
    expect(ins.curve.map((q) => q.hours)).toEqual([...want.keys()]);
    for (const q of ins.curve) {
      expect(q.eStress).toBe(want.get(q.hours)!.eStress);
      expect(q.meanChance).toBeCloseTo(want.get(q.hours)!.meanChance, 12);
      expect(q.overBudget).toBe(q.hours > 3);
    }
    expect(ins.curve.some((q) => q.overBudget)).toBe(true);
  });

  it("marks each priority at the plan planDay picks for it, and the one in use at today's plan", () => {
    const { day, ins } = run(6, "balanced");
    expect(ins.presets.map((x) => x.preset)).toEqual(Object.keys(LAMBDA_PRESETS));
    for (const { preset, point } of ins.presets) {
      const other = planDay(input(6, preset));
      expect(point.hours).toBe(other.plan!.total);
      expect(point.eStress).toBe(other.stress![other.plan!.total]);
    }
    expect(ins.presets.find((x) => x.preset === "balanced")!.point.hours).toBe(day.plan!.total);
    expect(ins.meanChance).toBeCloseTo(sum(day.courses.filter((c) => c.rows).map((c) => c.rows![c.hours].p)) / 4, 12);
  });
});

describe("dayInsights: what each planned hour adds", () => {
  it("lists every new planned hour once, a course's hours in order, and the gains add up to the course's rise in chance", () => {
    const { day, ins } = run(6, "grades");
    const planned = day.courses.filter((c) => c.rows && !c.bound);
    expect(ins.steps).toHaveLength(sum(planned.map((c) => c.hours)));
    for (const c of planned) {
      const mine = ins.steps.filter((s) => s.courseId === c.course.canvas_course_id);
      expect(mine.map((s) => s.hour)).toEqual(Array.from({ length: c.hours }, (_, k) => k + 1));
      expect(sum(mine.map((s) => s.gain))).toBeCloseTo(c.rows![c.hours].p - c.rows![0].p, 12);
    }
    expect(ins.steps.some((s) => s.code.startsWith("PHYS"))).toBe(false);
  });

  it("leaves out hours already studied today", () => {
    const { day, ins } = run(2, "grades", { 1: 2 });
    const m = day.courses.find((c) => c.course.canvas_course_id === 1)!;
    expect(m.done).toBe(2);
    expect(ins.steps.filter((s) => s.courseId === 1).map((s) => s.hour)).toEqual(Array.from({ length: m.hours - 2 }, (_, k) => k + 3));
  });

  it("says what one more hour would add and cost when the budget has room, and nothing when it is used up", () => {
    // One course, H = 6, Wellbeing first: the plan stops short of the budget (the presets disagree on this fixture).
    const day = planDay({ ...input(6, "wellbeing"), courses: [math.course], submissions: math.submissions });
    const roomy = { day, ins: dayInsights(cpts, day, "wellbeing") };
    const T = roomy.day.plan!.total;
    expect(T).toBeLessThan(5);
    const c = roomy.day.courses[0];
    expect(roomy.ins.next).toEqual({
      code: "MATH_O 100 001 2026W1",
      gain: c.rows![c.hours + 1].p - c.rows![c.hours].p,
      stressCost: LAMBDA_PRESETS.wellbeing * (roomy.day.stress![T + 1] - roomy.day.stress![T]),
    });
    const tight = run(1, "grades");
    expect(tight.day.plan!.total).toBe(1);
    expect(tight.ins.next).toBeNull();
  });
});

describe("dayInsights: the modules of the course map", () => {
  it("marks the modules the planned exam covers and gives each the mastery level the query carries, in the query's order", () => {
    const { ins } = run(4);
    const c = ins.courses.find((x) => x.plan.course.canvas_course_id === 1)!;
    const covered = coverage(c.plan.course, c.plan.exam.item_id);
    expect(c.modules.filter((m) => m.covered).map((m) => m.id)).toEqual(covered);
    covered.forEach((id, i) => expect(c.modules.find((m) => m.id === id)!.mastery ?? null).toBe(c.plan.query!.evidence[`mastery_${i + 1}`] ?? null));
    expect(c.modules.filter((m) => !m.covered).every((m) => m.mastery === null)).toBe(true);
    expect(c.modules.some((m) => m.mastery !== null)).toBe(true);
  });
});

describe("dayInsights with nothing to plan", () => {
  it("returns empty views instead of failing", () => {
    const day = planDay({ ...input(4), courses: [] });
    expect(dayInsights(cpts, day, "balanced")).toEqual({ courses: [], curve: [], presets: [], meanChance: null, steps: [], next: null });
  });
});

describe("spacingByDay", () => {
  const s = (day: string, minutes: number) => ({ started_at: `${day}T20:00:00Z`, active_minutes: minutes });
  const now = new Date("2026-12-03T20:00:00Z");
  it("gives each day min(1, minutes / 30), adding a day's sessions before the cap, within the period only", () => {
    const by = spacingByDay([s("2026-12-01", 10), s("2026-12-01", 5), s("2026-12-02", 90), s("2026-11-01", 60)], "2026-11-20", now, "UTC");
    expect([...by]).toEqual([["2026-12-01", 0.5], ["2026-12-02", 1]]);
  });
  it("adds up to the spacing count spacingPerWeek reports", () => {
    const sessions = [s("2026-11-25", 45), s("2026-11-28", 12), s("2026-12-02", 30), s("2026-12-02", 30)];
    expect(sum([...spacingByDay(sessions, "2026-11-20", now, "UTC").values()])).toBe(spacingPerWeek(sessions, "2026-11-20", now, "UTC").count);
  });
});
