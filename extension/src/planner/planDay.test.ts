import { describe, expect, it } from "vitest";
import type { CourseCache, Submission } from "../canvas/load";
import { LAMBDA_PRESETS } from "../model/v3/constants";
import { buildGradeQuery, buildStressEvidence } from "../model/v3/evidence";
import { expectedStressNext, pFinalAtLeast } from "../model/v3/infer";
import { bundledCptsV3 } from "../model/v3/loadCpts";
import { ACTIONS, solveDp } from "./dp";
import { at, course, NOW, PY_P_MATH100_T72 } from "./planDay.fixture";
import { datedExams, planDay, type DayInput } from "./planDay";

const cpts = bundledCptsV3();
const FEW_MODULES = "Fewer than 3 modules are linked to this exam, and the planner needs at least 3.";
const NOT_FOUND =
  `The modules Final exam covers were not found in Canvas (fewer than 3 are linked to it), so the plan uses 3 modules of equal weight and predicts each one's mastery and difficulty.`;
const now = new Date(NOW);
const math = course(1, "MATH_O 100 001 2026W1", "2026-12-10"); // 7 days
const stat = course(2, "STAT_O 230 001 2026W1", "2026-12-08"); // 5 days
const cosc = course(3, "COSC_O 121 001 2026W1", "2026-12-08"); // 5 days, same day as STAT: code order
const phys = course(4, "PHYS_O 111 001 2026W1", "2026-12-12", [0.1, 0.1, 0.1, 0.1, 0.1, 0.1]); // 9 days, out of reach at 72
const today = course(5, "CHEM_O 111 001 2026W1", "2026-12-03"); // on the planned day: not planned
const far = course(6, "BIOL_O 116 001 2026W1", "2026-12-20"); // 17 days: not planned
const all = [math, stat, cosc, phys, today, far];
const input = (o: Partial<DayInput> = {}, cs = all): DayInput => ({
  cpts, courses: cs.map((c) => c.course), submissions: cs.flatMap((c) => c.submissions), now, planned: now, targets: {},
  lambda: "balanced", budget: { hours: 6, source: "manual" }, studySoFar: null, ...o,
});

/** The expected plan straight from the pure functions, without planDay: bounds, queries, stress curve, solveDp. */
function expected(courses: { course: CourseCache; submissions: Submission[] }[], H: number, lam: number, others: CourseCache[]) {
  const subs = courses.flatMap((c) => c.submissions);
  const ev = courses.map((c) => buildGradeQuery(c.course, subs, c.course.items[8], now, cpts, { target: 72, studySoFar: null, planned: now }));
  const p = ev.map((e) => (e.bound ? ACTIONS.map(() => e.bound!.p) : ACTIONS.map((h) => pFinalAtLeast(cpts, e.query!, h, 72))));
  const fixed = ev.map((e) => e.bound !== null);
  const top = Math.max(5, Math.min(H, 5 * fixed.filter((f) => !f).length));
  const sev = buildStressEvidence(others, courses.map((c) => c.course.items[8].due_at!), now, cpts, null, now)!;
  const s = Array.from({ length: top + 1 }, (_, h) => expectedStressNext(cpts, sev, h));
  return { p, s, plan: solveDp(p, s, lam, H, fixed) };
}

describe("planDay (issue 206)", () => {
  it("For each course the popup lists the six actions 0 to 5 h with P(final >= target), E[stress next] and EU, and marks the planned hours", () => {
    const day = planDay(input());
    const order = [cosc, stat, math, phys];
    const want = expected(order, 6, LAMBDA_PRESETS.balanced, all.map((c) => c.course));
    expect(day.courses.map((c) => c.course.course_code)).toEqual(order.map((c) => c.course.course_code));
    day.courses.forEach((c, i) => {
      expect(c.rows!.map((r) => r.hours)).toEqual([0, 1, 2, 3, 4, 5]);
      c.rows!.forEach((r, h) => {
        expect(r.p).toBe(want.p[i][h]);
        expect(r.eStress).toBe(want.s[h]);
        expect(r.eu).toBeCloseTo(want.p[i][h] - LAMBDA_PRESETS.balanced * want.s[h], 12);
      });
    });
    // The planned hours are solveDp's plan for the same inputs, and the plan's EU is its EU.
    expect(day.courses.map((c) => c.hours)).toEqual(want.plan.hours);
    expect(day.plan).toEqual(want.plan);
  });

  it("the six P(final >= 72%) of the MATH 100 student match the Python pipeline (pgmpy) within 1e-9", () => {
    const day = planDay(input({}, [math]));
    const ps = day.courses[0].rows!.map((r) => r.p);
    ps.forEach((p, h) => expect(Math.abs(p - PY_P_MATH100_T72[h])).toBeLessThanOrEqual(1e-9));
  });

  it("The plan line shows hours per course and the budget H with its source: H is the whole hours of the budget and the plan stays within it", () => {
    for (const [hours, H] of [[0, 0], [2.5, 2], [6, 6], [11, 11]] as const) {
      const day = planDay(input({ budget: { hours, source: "free/busy" } }));
      expect(day.H).toBe(H);
      expect(day.source).toBe("free/busy");
      expect(day.plan!.total).toBeLessThanOrEqual(H);
      expect(day.plan!.total).toBe(day.courses.reduce((a, c) => a + c.hours, 0));
    }
    expect(planDay(input({ budget: { hours: 3, source: "manual" } })).source).toBe("manual");
  });

  it("Courses resolved by bounds show the reason instead of a table: the bound is returned, the course is fixed at 0 h and its P is the bound's for all six actions", () => {
    const day = planDay(input({ lambda: "grades", budget: { hours: 11, source: "manual" } }));
    const p = day.courses.find((c) => c.course.course_code.startsWith("PHYS"))!;
    expect(p.bound?.reason).toBe("out of reach");
    expect(p.notes[0]).toMatch(/^Target 72% is out of reach/);
    expect(p.hours).toBe(0);
    expect(p.rows!.map((r) => r.p)).toEqual([0, 0, 0, 0, 0, 0]);
    // A target that is already locked in is settled the same way, with P = 1.
    const locked = planDay(input({ targets: { 4: 0 } }, [phys])).courses[0];
    expect([locked.bound?.reason, locked.hours, locked.rows!.every((r) => r.p === 1)]).toEqual(["already locked in", 0, true]);
  });

  it("No view shows fewer than six actions (invariant 5i): every course with numbers has exactly six rows, whatever H, lambda and target", () => {
    for (const lambda of ["grades", "balanced", "wellbeing"] as const)
      for (const hours of [0, 1, 6]) {
        const day = planDay(input({ lambda, budget: { hours, source: "manual" }, targets: { 1: 90, 2: 50 } }));
        for (const c of day.courses) expect(c.rows).toHaveLength(6);
      }
  });

  it("plans only exams 1 to 14 days after the planned day, orders them by exam date then course code, and lists undated exams apart", () => {
    const undated = course(7, "ECON_O 101 001 2026W1", "2026-12-09");
    undated.course.items[8] = { ...undated.course.items[8], due_at: null };
    const day = planDay(input({}, [...all, undated]));
    expect(day.courses.map((c) => [c.course.course_code.slice(0, 8), c.daysToExam])).toEqual([
      ["COSC_O 1", 5], ["STAT_O 2", 5], ["MATH_O 1", 7], ["PHYS_O 1", 9],
    ]);
    expect(day.unconfirmed.map((c) => c.canvas_course_id)).toEqual([7]);
    // Planning tomorrow moves the window: the CHEM exam (today) stays out, and every count drops by one.
    const tomorrow = planDay(input({ planned: new Date(at("2026-12-04")) }));
    expect(tomorrow.courses.map((c) => c.daysToExam)).toEqual([4, 4, 6, 8]);
  });

  it("Q33: a course with 0 Canvas modules and one with 2 both get a plan (K = 3, six rows each), and the popup text says the modules were not found in Canvas", () => {
    const none = course(8, "ANTH_O 100 001 2026W1", "2026-12-06");
    none.course.modules = [];
    const two = course(9, "ANTH_O 200 001 2026W1", "2026-12-07");
    two.course.modules = two.course.modules.slice(0, 2);
    const day = planDay(input({}, [none, two]));
    expect(day.courses.map((c) => c.rows?.length)).toEqual([6, 6]);
    expect(day.plan).not.toBeNull();
    for (const c of day.courses) expect(c.notes).toEqual([NOT_FOUND]);
    // The same K = 3 query, straight from the builder.
    const q = buildGradeQuery(none.course, none.submissions, none.course.items[8], now, cpts, { target: 72, studySoFar: null, planned: now }).query!;
    expect(q.K).toBe(3);
    expect(day.courses[0].rows!.map((r) => r.p)).toEqual(ACTIONS.map((h) => pFinalAtLeast(cpts, q, h, 72)));
  });

  it("Q33: a saved module choice wins, and a saved choice of fewer than 3 is refused with how to fix it (only for an exam the student added)", () => {
    const saved = course(8, "ANTH_O 100 001 2026W1", "2026-12-06");
    saved.course.modules = [];
    saved.course.items[8] = { ...saved.course.items[8], added_by_you: true, covered_modules: [103, 104, 105, 106] };
    const day = planDay(input({}, [saved]));
    expect(day.courses[0].rows).toHaveLength(6);
    expect(day.courses[0].notes.join(" ")).not.toMatch(/not found in Canvas/); // 4 saved modules: K = 4
    const few = course(9, "ANTH_O 200 001 2026W1", "2026-12-06");
    few.course.items[8] = { ...few.course.items[8], added_by_you: true, covered_modules: [103, 104] };
    expect(planDay(input({}, [few])).courses[0].notes).toEqual([
      FEW_MODULES,
      "You added this exam: under Courses, choose Edit next to it and tick at least 3 covered modules.",
    ]);
    expect(planDay(input({}, [few])).courses[0].notes.join(" ")).not.toMatch(/you will/i);
  });

  it("a course the model cannot be asked about has no rows, no hours and the evidence builder's reason; the rest are still planned", () => {
    const bare = course(8, "ANTH_O 100 001 2026W1", "2026-12-06");
    bare.course.items[8] = { ...bare.course.items[8], weight: null }; // the exam's share of the grade is unknown
    const day = planDay(input({}, [math, bare]));
    const b = day.courses.find((c) => c.course.canvas_course_id === 8)!;
    expect([b.rows, b.hours, b.bound]).toEqual([null, 0, null]);
    expect(b.notes).toEqual(["The share of the course grade for Final exam is unknown; enter it by hand."]);
    expect(day.plan!.hours).toHaveLength(1);
    expect(day.courses.find((c) => c.course.canvas_course_id === 1)!.rows).toHaveLength(6);
    // Nothing to ask about at all: no plan, but the budget is still reported.
    expect(planDay(input({}, [bare]))).toMatchObject({ plan: null, H: 6, source: "manual" });
  });

  it("Q34: Days left for the stress query is the nearest dated exam across all courses, including a course that cannot be planned", () => {
    const blocked = course(8, "ANTH_O 100 001 2026W1", "2026-12-04"); // tomorrow, but its exam weight is unknown: not planned
    blocked.course.items[8] = { ...blocked.course.items[8], weight: null };
    const farAway = course(9, "HIST_O 100 001 2026W1", "2026-12-30"); // beyond the 14 day horizon: not planned
    const day = planDay(input({}, [math, blocked, farAway]));
    expect(day.courses.map((c) => c.course.canvas_course_id)).toEqual([8, 1]);
    expect(day.courses[0].rows).toBeNull();
    const dates = [math, blocked, farAway].map((c) => c.course.items[8].due_at!);
    const others = [math, blocked, farAway].map((c) => c.course);
    const le2 = buildStressEvidence(others, dates, now, cpts, null, now)!;
    const d37 = buildStressEvidence(others, [dates[0]], now, cpts, null, now)!;
    expect([le2.days_left, d37.days_left]).toEqual(["le2", "d3_7"]);
    const want = (ev: Record<string, string>) => ACTIONS.map((h) => expectedStressNext(cpts, ev, h));
    expect(want(le2)).not.toEqual(want(d37)); // the test can tell the two apart
    expect(day.courses[1].rows!.map((r) => r.eStress)).toEqual(want(le2));
    expect(datedExams(others)).toEqual(expect.arrayContaining(dates)); // and the earlier midterms, which daysLeft drops
    // Without the unplannable course the nearest exam is MATH's, 7 days away.
    const two = [math.course, farAway.course];
    const alone = buildStressEvidence(two, [dates[0], dates[2]], now, cpts, null, now)!;
    expect(alone.days_left).toBe("d3_7");
    expect(planDay(input({}, [math, farAway])).courses[0].rows!.map((r) => r.eStress)).toEqual(want(alone));
  });

  it("passes evidence notes through, such as hidden class statistics", () => {
    const day = planDay(input({}, [math]));
    expect(day.courses[0].notes).toContain("Class statistics are hidden for 1 graded module on this exam, so mastery there is predicted.");
  });
});
