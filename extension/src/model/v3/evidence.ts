/**
 * Canvas data -> evidence for the v3 networks (docs/design-v3.md, Inputs and evidence; Inference: evidence sets and
 * bounds first). Pure; mirrors grade_evidence and stress_evidence in eval/bsp_eval/demo/pipeline.py. Reuses the v2
 * helpers unchanged: coverage, courseStanding and bound, interpolatePercentile (in courseScoreCdf) and level,
 * conceptDifficulty, loadState, localDay. The load windows count deadlines with load.ts (issue #200).
 *
 * No leakage (5b): a grade is used only when its item is dated strictly before `now` (and, when Canvas gives a
 * submission time, submitted before `now`); an undated item counts at its grading time, and with none it is never evidence. A target already locked in or out of
 * reach is settled before any query (5g). Study so far comes from the caller; its evidence order is #198 (5j).
 */
import { coverage } from "../../canvas/coverage";
import type { CourseCache, Item, Submission } from "../../canvas/load";
import type { CoverageOverride } from "../../storage/db";
import { bound, courseStanding, loadState, localDay, snap, type Bound } from "../shared";
import { conceptDifficulty, interpolatePercentile, level, type Graded } from "../evidence";
import { LEVELS3, PCT_BINS, PCT_EDGES } from "./constants";
import { daysLeft, wholeDaysBetween } from "./daysLeft";
import { checkExamModules, MIN_MODULES } from "./examModules";
import { loadCount } from "./load";
import type { GradeQuery } from "./infer";
import type { CptsV3File } from "./loadCpts";

export type Level3 = (typeof LEVELS3)[number];
type Cpts = Pick<CptsV3File, "courses" | "cut_points">;

const DAY = 86_400_000;
const pct = (x: number) => `${(x * 100).toFixed(1)}%`; // one decimal, as bound reasons read in eval/bsp_eval/decision.py

/**
 * The UBC Grades key for a Canvas course code: "MATH_O 100 001 2026W1" or "MATH 100" -> "MATH 100". The UBC Grades
 * file holds UBC Okanagan courses only, so a Vancouver code ("MATH_V 100 ...") is not looked up: null.
 */
export function courseKey(code: string): string | null {
  const m = /^([A-Z]{3,4})(_[A-Z])?\s+(\d{3})\b/.exec(code.trim());
  return m && (!m[2] || m[2] === "_O") ? `${m[1]} ${m[3]}` : null;
}

/**
 * The UBC percent bin holding a score given as a fraction (0.62 -> "60-63"); pct_bin in pipeline.py. Bins are
 * half-open, [lo, hi), the last closed at 100. The percent is snapped (9 decimals, see `snap`) before it meets an
 * edge, so a grade on an edge lands in the bin above it whatever the float sum: 71.99999999999997 is 72.
 */
export function pctBin(score: number): (typeof PCT_BINS)[number] {
  const p = snap(Math.min(score, 1) * 100);
  return PCT_BINS[PCT_EDGES.slice(1).findIndex((hi) => p < hi || hi === PCT_EDGES[PCT_EDGES.length - 1])];
}

/** True when Canvas gave the item's full five-number summary and its points, so a score can be placed in its CDF. */
const hasStats = (i: Item) => interpolatePercentile(0, i.class_stats, i.points) !== null;

/**
 * The course-wide score distribution that mastery is ranked against (design-v3, #6; issue #270): an equal-weight
 * mixture, over `items`, of each item's piecewise-linear CDF through its Canvas five-number summary (min 0, lower
 * quartile .25, median .5, upper quartile .75, max 1; interpolatePercentile), with stats and score both as a fraction
 * of the item's points (a percent score). Items without the full summary are skipped. Null when none is left: the
 * course's statistics are hidden. The OULAD tables rank a score among all the presentation's non-exam scores
 * (`mastery_course`); Canvas gives only each item's five numbers, so the mixture approximates that pool.
 */
export function courseScoreCdf(items: readonly Item[]): ((score: number) => number) | null {
  const ranked = items.filter(hasStats);
  if (!ranked.length) return null;
  return (score) => ranked.reduce((a, i) => a + interpolatePercentile(score, i.class_stats, i.points)!, 0) / ranked.length;
}

/**
 * The student's score on a module, a fraction: the mean of the item scores weighted by each item's share of the course
 * grade, as meanPercentile weights them (items with an unknown weight are left out; all unknown: equal weights). Null
 * when nothing is usable.
 */
export function moduleScore(gs: readonly Graded[]): number | null {
  const anyKnown = gs.some((g) => g.item.weight != null && g.item.weight > 0);
  const used = gs.map((g) => ({ s: g.score, w: anyKnown ? (g.item.weight ?? 0) : 1 })).filter((x) => x.w > 0);
  const total = used.reduce((a, x) => a + x.w, 0);
  return total > 0 ? used.reduce((a, x) => a + x.w * x.s, 0) / total : null;
}

/**
 * When a graded item counts as dated: its due date, else the submission's own due date, else (Q30, issue #218) the
 * time Canvas graded it (`graded_at`). Null when it has none of these: the item is then never evidence.
 */
const datedAt = (item: Item | undefined, s: Submission | undefined): string | null => item?.due_at ?? s?.due_at ?? s?.graded_at ?? null;

/** The student's submissions with a score whose item is dated strictly before `now` (5b); the exam itself is left out. */
function gradedBefore(course: CourseCache, submissions: readonly Submission[], examId: string, now: number): { subs: Submission[]; graded: Graded[] } {
  const items = new Map(course.items.map((i) => [i.item_id, i]));
  const subs: Submission[] = [];
  const graded: Graded[] = [];
  for (const s of submissions) {
    const item = items.get(s.item_id);
    const dated = datedAt(item, s);
    if (!item || item.item_id === examId || s.score == null || !dated || !(Date.parse(dated) < now)) continue;
    if (s.submitted_at && !(Date.parse(s.submitted_at) < now)) continue;
    subs.push(s);
    graded.push({ item, score: s.score });
  }
  return { subs, graded };
}

export interface GradeSettings {
  /** Grade target t in percent (a UBC letter boundary, 50 to 90). */
  target: number;
  /** Study so far chosen by the caller (override, timer or null; the order is #198). null leaves it unobserved. */
  studySoFar: Level3 | null;
  /** The day being planned; Days left counts from it. Default: the day of `now`. */
  planned?: Date | string;
  /** The exam's share of the course grade in percent, typed by the student; wins over Canvas. */
  manualWeight?: number | null;
  /** The student's module choice for this exam (storage coverage_override); wins over coverage.ts. */
  coverageOverride?: CoverageOverride;
  /** Whole-number coverage weight per module id (a module without one counts 1). Omitted: equal weights. */
  coverageWeights?: Readonly<Record<number, number>>;
}

export interface GradeEvidence {
  /** null when bounds settled the target or the query cannot be built; `notes` says why. */
  query: GradeQuery | null;
  /** Set when the target is already locked in (P = 1) or out of reach (P = 0): no query is run (5g). */
  bound: Bound | null;
  /** Reasons and caveats for the student, in plain words. */
  notes: string[];
}

/**
 * The grade query for one course's exam (design-v3, Inference: evidence sets), or the bound that settles it first.
 * - Bounds first: c and G from courseStanding on graded work dated before `now`, excluding the exam.
 * - Days left from the planned day to the exam date (daysLeft); an exam on or before the planned day is not planned.
 * - Modules: coverage.ts or the student's choice, then checkExamModules (at least 3, at most 8) for every exam,
 *   whether found in Canvas or added by hand. K is the number kept. A saved choice (exam.covered_modules or
 *   coverageOverride) wins; one with fewer than 3 is refused. With no saved choice and fewer than 3 modules found
 *   (Q33), K = 3 equal-weight modules, none with mastery or difficulty evidence, and a note says they were not found.
 * - Undated graded items (Q30): an item with no due date counts at its submission's `graded_at`, for coursework %,
 *   bounds, mastery and the course pool; with no grading time either it stays unused. Only dates before `now` count.
 * - Mastery M_i (issue #270, the course_relative tables): the student's module score (moduleScore over module i's
 *   graded items in the course pool) ranked against the whole course's score distribution (courseScoreCdf over the
 *   pool: every non-exam item dated before `now` with visible statistics), cut into thirds (level: below 1/3 low,
 *   below 2/3 med, else high). Unobserved when the module has no graded item, or when none of its graded items has
 *   visible class statistics (then a note says so), or when the course pool is empty.
 * - Difficulty D_i: conceptDifficulty (class mean vs course mean within item type, +-MODULE_DIFFICULTY_POINTS)
 *   only when one of module i's graded items has a visible class mean; otherwise unobserved.
 * - Course difficulty from cpts.courses by course code; GradeQuery.course picks the linking table, and the
 *   inference falls back to the pooled one when the course has none.
 * - Coursework %: the bin of c, the current grade on graded work excluding the exam. Nothing graded yet: no query.
 * - w: the manual weight, else the exam item's Canvas weight (assignment-group split); unknown: no query.
 */
export function buildGradeQuery(
  course: CourseCache,
  submissions: readonly Submission[],
  exam: Item,
  now: Date | string,
  cpts: Cpts,
  settings: GradeSettings,
): GradeEvidence {
  const notes: string[] = [];
  const none = (note: string): GradeEvidence => ({ query: null, bound: null, notes: [...notes, note] });
  const { subs, graded } = gradedBefore(course, submissions, exam.item_id, new Date(now).getTime());
  const { c, G } = courseStanding(course.items, subs);

  const b = bound(c, G, settings.target / 100);
  if (b) {
    const why =
      b.p === 1
        ? `Target ${settings.target}% is already locked in: ${pct(c)} on the ${pct(G)} of the course graded so far keeps the final at or above it.`
        : `Target ${settings.target}% is out of reach: ${pct(c)} on the ${pct(G)} graded so far, with full marks on the rest, gives at most ${pct(c * G + b.R)}.`;
    return { query: null, bound: b, notes: [why] };
  }

  if (!exam.due_at) return none(`${exam.name} has no date yet; add one to plan for it.`);
  const days = daysLeft(settings.planned ?? now, exam.due_at);
  if (!days) return none(`${exam.name} is on or before the planned day, so it is not planned.`);

  // Modules (K). A saved choice (the student's own, or the coverage override) wins and is checked as before. Without
  // one, fewer than 3 linked modules (Q33): K = 3 equal-weight modules, none observed (below).
  const found = coverage(course, exam.item_id, settings.coverageOverride);
  const saved = exam.covered_modules != null || settings.coverageOverride?.item_id === exam.item_id;
  const check = checkExamModules(found, course.modules);
  if (!check.ok && saved) return none(check.message);
  if (!check.ok)
    notes.push(
      `The modules ${exam.name} covers were not found in Canvas (fewer than ${MIN_MODULES} are linked to it), so the plan uses ${MIN_MODULES} modules of equal weight and predicts each one's mastery and difficulty.`,
    );
  else if (check.message) notes.push(check.message);
  const modules = check.ok ? check.modules : [];

  const weight = settings.manualWeight ?? exam.weight;
  if (weight == null || !(weight > 0) || weight > 100) return none(`The share of the course grade for ${exam.name} is unknown; enter it by hand.`);
  if (G === 0) return none("No graded coursework dated before today, so there is no current grade to plan from.");

  const evidence: Record<string, string> = { days_left: days, coursework_pct: pctBin(c) };
  const key = courseKey(course.course_code);
  if (key && Object.hasOwn(cpts.courses, key)) evidence.course_difficulty = cpts.courses[key].course_difficulty;
  else notes.push(`${course.course_code} is not in the UBC Grades file: course difficulty is predicted and the pooled grade table is used.`);
  if (settings.studySoFar) evidence.study_so_far = settings.studySoFar;

  // The course pool mastery is ranked against: non-exam items (not an exam or midterm, as coverage.ts reads exams)
  // dated strictly before `now` (5b) with visible statistics. Only statistics are read; no score leaves the course.
  const nowMs = new Date(now).getTime();
  const mine = new Map(submissions.map((s) => [s.item_id, s]));
  const pool = course.items.filter((i) => {
    const dated = datedAt(i, mine.get(i.item_id)); // the one dating rule of gradedBefore: an undated item counts at its grading time (Q30)
    return i.item_id !== exam.item_id && i.type !== "exam" && i.type !== "midterm" && hasStats(i) && dated != null && Date.parse(dated) < nowMs;
  });
  const inPool = new Set(pool.map((i) => i.item_id));
  const cdf = courseScoreCdf(pool);
  let hidden = 0;
  modules.forEach((m, i) => {
    const inModule = graded.filter((g) => g.item.module_ids.includes(m));
    const score = cdf && moduleScore(inModule.filter((g) => inPool.has(g.item.item_id)));
    if (cdf && score != null) evidence[`mastery_${i + 1}`] = level(cdf(score)).toLowerCase();
    else if (inModule.length && !inModule.some((g) => hasStats(g.item))) hidden++;
    if (inModule.some((g) => g.item.class_stats?.mean != null && (g.item.points ?? 0) > 0))
      evidence[`module_difficulty_${i + 1}`] = conceptDifficulty(inModule, graded).toLowerCase();
  });
  if (hidden) notes.push(`Class statistics are hidden for ${hidden} graded ${hidden === 1 ? "module" : "modules"} on this exam, so mastery there is predicted.`);

  let cov: number[] | null = null;
  if (settings.coverageWeights && check.ok) {
    const u = modules.map((m) => settings.coverageWeights![m] ?? 1);
    if (u.every((x) => Number.isInteger(x) && x >= 0) && u.some((x) => x > 0)) cov = u;
    else notes.push("Coverage weights must be whole numbers, not all 0; the modules are weighted equally.");
  }

  return { query: { K: check.ok ? modules.length : MIN_MODULES, w: weight / 100, coverage: cov, course: key, evidence }, bound: null, notes };
}

/** A stress level the student tapped, with when. */
export interface StressTap {
  level: Level3;
  at: string;
}

/**
 * Evidence for the day's stress network (design-v3, Stress network; Inputs and evidence: load windows).
 * - days_left: the nearest of `examDates` after the planned day, counted from the planned day (default: the day of
 *   `now`). The caller passes every dated exam of every course, plannable or not (Q34; planner/planDay.ts).
 * - load_now: deadlines in every course in [today, today + W - 1], today being the local day of `now` (loadCount:
 *   dated items worth points, and exams from any source, each exam once); base_load_tomorrow: [tomorrow,
 *   tomorrow + W - 1]. W and the cut points from cpts.
 * - stress_now: only a tap dated today and not after `now`.
 * Returns null when no exam is after the planned day (nothing to plan).
 */
export function buildStressEvidence(
  courses: readonly CourseCache[],
  examDates: readonly (Date | string)[],
  now: Date | string,
  cpts: Pick<CptsV3File, "cut_points">,
  tap: StressTap | null,
  planned: Date | string = now,
): Record<string, string> | null {
  const ahead = examDates.filter((d) => daysLeft(planned, d) !== null);
  if (!ahead.length) return null;
  const nearest = ahead.reduce((a, d) => (wholeDaysBetween(planned, d) < wholeDaysBetween(planned, a) ? d : a));
  const { load_deadlines_window_days: W, load: cuts } = cpts.cut_points;
  const t = new Date(now);
  const today = localDay(t.toISOString());
  const tomorrow = new Date(Date.parse(today) + DAY).toISOString().slice(0, 10);
  const ev: Record<string, string> = {
    days_left: daysLeft(planned, nearest)!,
    load_now: loadState(loadCount(courses, today, W), cuts).toLowerCase(),
    base_load_tomorrow: loadState(loadCount(courses, tomorrow, W), cuts).toLowerCase(),
  };
  if (tap && localDay(tap.at) === today && Date.parse(tap.at) <= t.getTime()) ev.stress_now = tap.level;
  return ev;
}
