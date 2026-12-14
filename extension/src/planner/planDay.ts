/**
 * One planned day, end to end (docs/design-v3.md, Decision layer and Inference): Canvas data -> bounds -> grade
 * queries for all six actions per course -> the day's stress curve -> the EU table -> the exact DP plan. Pure
 * orchestration of model/v3 and planner/dp; it computes no probability itself. The TypeScript mirror of `decide`
 * in eval/bsp_eval/demo/pipeline.py.
 *
 * - Courses planned: those with an exam (exam or midterm) dated 1 to 14 days after the planned day; the nearest
 *   such exam per course. Order: days to the exam, then course code (the DP's tie rule depends on it).
 * - Bounds first (5g): a course settled by bounds is never queried, gets the bound's P for all six actions and is
 *   fixed at 0 h in the solve.
 * - A course whose query cannot be built (a saved module choice of fewer than 3, unknown exam weight, nothing graded yet) has no
 *   numbers and is left out of the solve; its notes say why. The model is never asked to guess.
 * - Stress (5e): one curve S(h) for the day, from buildStressEvidence over every course's deadlines and the
 *   nearest dated exam of any course, planned or not (Q34), h = 0..max(5, min(H, 5 x courses not fixed)), evaluated at min(h, 5) by the model.
 * - The plan is solveDp's (5k); the EU table is euTable's: six rows per course (5i).
 * - Hours already studied today (`done`): an action is the course's total hours for the day, so a course with d h
 *   already studied has options d..5, both networks are evaluated at those totals, the stress query is at the sum of
 *   totals, and H budgets only the extra hours (the DP budget is H + the sum of d).
 */
import type { CourseCache, Item, Submission } from "../canvas/load";
import { coverage } from "../canvas/coverage";
import type { Bound } from "../model/shared";
import { checkExamModules, MIN_MODULES } from "../model/v3/examModules";
import { LAMBDA_PRESETS } from "../model/v3/constants";
import { wholeDaysBetween } from "../model/v3/daysLeft";
import { buildGradeQuery, buildStressEvidence, type Level3, type StressTap } from "../model/v3/evidence";
import { expectedStressNext, pFinalAtLeast, type GradeQuery } from "../model/v3/infer";
import type { CptsV3File } from "../model/v3/loadCpts";
import { ACTIONS, euTable, solveDp, type EuRow, type Plan } from "./dp";

export const DEFAULT_TARGET = 72;
export const HORIZON_DAYS = 14; // an exam 1 to 14 days after the planned day is planned (design-v3, Decision layer)
const MAX_HOURS = ACTIONS[ACTIONS.length - 1];

export type LambdaPreset = keyof typeof LAMBDA_PRESETS;
export type BudgetSource = "free/busy" | "manual";

export interface DayInput {
  cpts: CptsV3File;
  /** Cached Canvas courses; every course's dated items count towards the stress network's load. */
  courses: readonly CourseCache[];
  submissions: readonly Submission[];
  now: Date;
  /** The day being planned (today when the popup plans on demand). */
  planned: Date;
  /** Grade target in percent per canvas_course_id; absent means DEFAULT_TARGET. */
  targets: Readonly<Record<number, number>>;
  lambda: LambdaPreset;
  /** Free hours for the planned day and where they came from; H is the whole hours, floored. */
  budget: { hours: number; source: BudgetSource };
  /** Study so far per canvas_course_id; null or absent leaves it unobserved (inferred from graded work). The evidence order is #198. */
  studySoFar: Readonly<Record<number, Level3 | null>> | null;
  /** The student's stress tap; only one dated today is evidence on Stress now (buildStressEvidence). Absent: none. Stored by planner/stressTap.ts. */
  tap?: StressTap | null;
  /** Hours already studied today per canvas_course_id (replan.ts: the planner's own blocks that started before now); absent means 0. Capped at 5. */
  done?: Readonly<Record<number, number>>;
}

export interface CoursePlan {
  course: CourseCache;
  exam: Item;
  /** Whole local days from the planned day to the exam, 1 to 14. */
  daysToExam: number;
  target: number;
  /** Six rows, hours 0 to 5 (a bounded course's rows carry the bound's P); null when no query could be built. */
  rows: EuRow[] | null;
  /** The course's total hours for the day, the hours already studied (done) included. */
  hours: number;
  /** Hours already studied today, 0 to 5: the floor of this course's options. */
  done: number;
  /** Set when bounds settled the target before inference. */
  bound: Bound | null;
  /** The grade query the rows were computed from; null for a bounded course or one with no rows. For views that read more of the same posterior (planner/insights.ts). */
  query: GradeQuery | null;
  /** From the evidence builder, in plain words. */
  notes: string[];
}

export interface DayPlan {
  /** Planned courses, by exam date then course code. */
  courses: CoursePlan[];
  /** Courses whose only exams have no date yet. */
  unconfirmed: CourseCache[];
  /** The DP plan over the courses with rows (hours in that order); null when no course has rows. */
  plan: Plan | null;
  /** The day's stress curve, E[stress next | total hours = h] for h = 0 up to the most hours the solve could use; null when no course has rows. */
  stress: number[] | null;
  /** The whole-hour budget the plan used. */
  H: number;
  source: BudgetSource;
  lambda: number;
}

const isExam = (i: Item) => i.type === "exam" || i.type === "midterm";
const byCode = (a: string, b: string) => (a < b ? -1 : a > b ? 1 : 0); // code-point order, as Python sorts

/**
 * The courses planned on `planned`, each with its nearest exam 1 to 14 days away, in plan order (days to the exam, then
 * course code), and the courses whose only exams have no date yet.
 */
export function plannedExams(
  courses: readonly CourseCache[],
  planned: Date,
): { picked: { course: CourseCache; exam: Item; days: number }[]; unconfirmed: CourseCache[] } {
  const unconfirmed: CourseCache[] = [];
  const picked: { course: CourseCache; exam: Item; days: number }[] = [];
  for (const course of courses) {
    const exams = course.items.filter(isExam);
    const next = exams
      .flatMap((exam) => (exam.due_at ? [{ exam, days: wholeDaysBetween(planned, exam.due_at) }] : []))
      .filter((x) => x.days >= 1 && x.days <= HORIZON_DAYS)
      .sort((a, b) => a.days - b.days || Date.parse(a.exam.due_at!) - Date.parse(b.exam.due_at!))[0];
    if (next) picked.push({ course, ...next });
    else if (exams.some((i) => !i.due_at)) unconfirmed.push(course);
  }
  picked.sort((a, b) => a.days - b.days || byCode(a.course.course_code, b.course.course_code));
  return { picked, unconfirmed };
}

/** Every dated exam of every course, planned or not (Q34): the dates the stress query's Days left is taken from. */
export const datedExams = (courses: readonly CourseCache[]): string[] =>
  courses.flatMap((c) => c.items.filter(isExam).flatMap((i) => (i.due_at ? [i.due_at] : [])));

/** The plan for one day: per planned course the six EU rows and its hours, and the plan's total, EU and budget. */
export function planDay(input: DayInput): DayPlan {
  const { cpts, now, planned } = input;
  const H = Math.max(0, Math.floor(input.budget.hours));
  const lambda = LAMBDA_PRESETS[input.lambda];
  const { picked, unconfirmed } = plannedExams(input.courses, planned);

  const courses: CoursePlan[] = [];
  const solved: CoursePlan[] = []; // the courses with a row of P, in course order: the rows of p
  const p: number[][] = [];
  for (const { course, exam, days } of picked) {
    const id = course.canvas_course_id;
    const target = input.targets[id] ?? DEFAULT_TARGET;
    const built = buildGradeQuery(course, input.submissions, exam, now, cpts, {
      target,
      studySoFar: input.studySoFar?.[id] ?? null,
      planned,
    });
    const { query, bound } = built;
    let notes = built.notes;
    // Only a saved choice of fewer than 3 modules is refused now (Q33: with no saved choice the builder plans K = 3).
    // The builder's "Choose at least 3" is only true where the popup lets the student choose: an exam they added.
    if (!query && !bound && exam.covered_modules && !checkExamModules(coverage(course, exam.item_id), course.modules).ok)
      notes = [
        `Fewer than ${MIN_MODULES} modules are linked to this exam, and the planner needs at least ${MIN_MODULES}.`,
        ...(exam.added_by_you ? [`You added this exam: under Courses, choose Edit next to it and tick at least ${MIN_MODULES} covered modules.`] : []),
      ];
    const done = Math.min(MAX_HOURS, Math.max(0, Math.floor(input.done?.[id] ?? 0)));
    const cp: CoursePlan = { course, exam, daysToExam: days, target, rows: null, hours: 0, done, bound, query, notes };
    courses.push(cp);
    // Bounds first (5g): a settled course is never queried.
    const row = bound ? ACTIONS.map(() => bound.p) : query ? ACTIONS.map((h) => pFinalAtLeast(cpts, query, h, target)) : null;
    if (!row) continue;
    p.push(row);
    solved.push(cp);
  }
  if (!solved.length) return { courses, unconfirmed, plan: null, stress: null, H, source: input.budget.source, lambda };

  const fixed = solved.map((c) => c.bound !== null);
  const lo = solved.map((c) => c.done);
  const total = H + lo.reduce((a, d) => a + d, 0); // H budgets only the extra hours; the solve budgets totals
  const top = Math.max(MAX_HOURS, Math.min(total, lo.reduce((a, d, i) => a + (fixed[i] ? d : MAX_HOURS), 0)));
  // Q34: Days left is the nearest dated exam of every course, planned or not. Non-null: every solved course has an exam
  // 1 to 14 days after the planned day, and that exam is in the list.
  const sev = buildStressEvidence(input.courses, datedExams(input.courses), now, cpts, input.tap ?? null, planned)!;
  const s = Array.from({ length: top + 1 }, (_, h) => expectedStressNext(cpts, sev, h));
  const table = euTable(p, s, lambda);
  const plan = solveDp(p, s, lambda, total, fixed, lo);
  solved.forEach((c, i) => {
    c.rows = table[i];
    c.hours = plan.hours[i];
  });
  return { courses, unconfirmed, plan, stress: s, H, source: input.budget.source, lambda };
}
