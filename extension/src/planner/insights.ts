/**
 * Read-only views of one planned day for the Insights page. Everything here is read from the DayPlan that planDay
 * already produced (its queries, rows, stress curve and plan) or asked of the same networks and the same exact DP
 * with the same inputs. Nothing here chooses a plan, and no probability is estimated here (rule 4, 5k, 5l).
 *
 * - Grade distribution: queryFinal at the planned hours, the full posterior over the 11 final-grade bins that
 *   pFinalAtLeast sums the tail of. A bounded course has none (5g).
 * - Trade-off curve: for each total-hours budget b, the plan solveDp picks with lambda = 0 (the plan with the highest
 *   summed chance within b hours), placed at (E[stress next | its total hours], mean chance over the courses). The
 *   three presets are solveDp at today's budget with each preset's lambda; the current one is the day's own plan.
 * - Steps: each planned hour's gain in its course's chance, p[k] - p[k - 1], read from the course's rows. The order
 *   (largest gain first, a course's hours in order) is for display only: the plan is the DP's, not a greedy fill.
 */
import { coverage } from "../canvas/coverage";
import { LAMBDA_PRESETS } from "../model/v3/constants";
import { checkExamModules } from "../model/v3/examModules";
import { queryFinal } from "../model/v3/infer";
import type { CptsV3File } from "../model/v3/loadCpts";
import { solveDp } from "./dp";
import type { CoursePlan, DayPlan, LambdaPreset } from "./planDay";

export type Mastery = "low" | "med" | "high";

export interface ModuleInsight {
  id: number;
  name: string;
  /** On the planned exam, in the model's module order. */
  covered: boolean;
  /** The mastery level given to the network as evidence; null when the network predicts it (or the module is not on the exam). */
  mastery: Mastery | null;
}

export interface CourseInsight {
  plan: CoursePlan;
  /** P(final % bin) at the planned hours, in PCT_BINS order; null for a bounded course or one with no rows. */
  dist: number[] | null;
  /** P(final >= target) at the planned hours (the bound's P for a bounded course); null with no rows. */
  atTarget: number | null;
  modules: ModuleInsight[];
}

export interface TradePoint {
  /** The plan's total hours for the day. */
  hours: number;
  eStress: number;
  /** The mean over the planned courses of P(final >= target) at the plan's hours. */
  meanChance: number;
  /** More hours than today's budget allows. */
  overBudget: boolean;
}

export interface HourStep {
  courseId: number;
  code: string;
  /** This is the course's k-th hour of the day. */
  hour: number;
  /** p[hour] - p[hour - 1]. */
  gain: number;
}

export interface DayInsights {
  courses: CourseInsight[];
  /** Empty when no course has rows. */
  curve: TradePoint[];
  presets: { preset: LambdaPreset; point: TradePoint }[];
  /** The mean chance of the day's own plan; null when there is no plan. */
  meanChance: number | null;
  steps: HourStep[];
  /** The largest gain one more hour could add and what it adds to lambda * E[stress next]; null when the budget is used up or no course can take another hour. */
  next: { code: string; gain: number; stressCost: number } | null;
}

function modulesOf(c: CoursePlan): ModuleInsight[] {
  // The same two calls buildGradeQuery makes, so index i here is mastery_{i + 1} in the query's evidence.
  const check = checkExamModules(coverage(c.course, c.exam.item_id), c.course.modules);
  const order = check.ok ? check.modules : [];
  return c.course.modules.map((m) => {
    const i = order.indexOf(m.id);
    const level = i >= 0 ? c.query?.evidence[`mastery_${i + 1}`] : undefined;
    return { id: m.id, name: m.name, covered: i >= 0, mastery: (level as Mastery | undefined) ?? null };
  });
}

export function dayInsights(cpts: CptsV3File, day: DayPlan, preset: LambdaPreset): DayInsights {
  const courses: CourseInsight[] = day.courses.map((c) => ({
    plan: c,
    dist: c.query && c.rows ? queryFinal(cpts, c.query, c.hours) : null,
    atTarget: c.rows ? c.rows[c.hours].p : null,
    modules: modulesOf(c),
  }));
  const solved = day.courses.filter((c) => c.rows);
  const s = day.stress;
  if (!day.plan || !s || !solved.length) return { courses, curve: [], presets: [], meanChance: null, steps: [], next: null };

  const p = solved.map((c) => c.rows!.map((r) => r.p));
  const fixed = solved.map((c) => c.bound !== null);
  const lo = solved.map((c) => c.done);
  const floor = lo.reduce((a, d) => a + d, 0);
  const total = day.H + floor;
  const point = (hours: readonly number[]): TradePoint => {
    const sum = hours.reduce((a, h) => a + h, 0);
    return { hours: sum, eStress: s[sum], meanChance: hours.reduce((a, h, i) => a + p[i][h], 0) / hours.length, overBudget: sum > total };
  };

  const curve: TradePoint[] = [];
  for (let b = floor; b < s.length; b++) {
    const pt = point(solveDp(p, s, 0, b, fixed, lo).hours);
    if (!curve.some((q) => q.hours === pt.hours)) curve.push(pt);
  }
  const presets = (Object.keys(LAMBDA_PRESETS) as LambdaPreset[]).map((k) => ({
    preset: k,
    point: point(k === preset ? day.plan!.hours : solveDp(p, s, LAMBDA_PRESETS[k], total, fixed, lo).hours),
  }));

  // Each course's planned hours as a queue; the largest head is taken until none are left.
  const queues = solved.map((c, i) =>
    fixed[i] ? [] : Array.from({ length: c.hours - c.done }, (_, k) => ({ courseId: c.course.canvas_course_id, code: c.course.course_code, hour: c.done + k + 1, gain: p[i][c.done + k + 1] - p[i][c.done + k] })),
  );
  const steps: HourStep[] = [];
  for (;;) {
    const best = queues.filter((q) => q.length).sort((a, b) => b[0].gain - a[0].gain)[0];
    if (!best) break;
    steps.push(best.shift()!);
  }

  const T = day.plan.total;
  let next: DayInsights["next"] = null;
  if (T < total && T + 1 < s.length) {
    solved.forEach((c, i) => {
      if (fixed[i] || c.hours >= p[i].length - 1) return;
      const gain = p[i][c.hours + 1] - p[i][c.hours];
      if (!next || gain > next.gain) next = { code: c.course.course_code, gain, stressCost: day.lambda * (s[T + 1] - s[T]) };
    });
  }
  return { courses, curve, presets, meanChance: point(day.plan.hours).meanChance, steps, next };
}
