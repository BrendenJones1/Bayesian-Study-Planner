/**
 * Study so far per course for the planner (docs/design-v3.md, Inputs and evidence; invariant 5j). The one place that
 * turns stored sessions, overrides and Canvas dates into the evidence order of model/v3/studySoFar.ts. The popup's
 * live plan, "Plan today" and the nightly worker all call it, so they cannot disagree. Local only: reads IndexedDB.
 */
import type { CourseCache } from "../canvas/load";
import { localDay } from "../model/shared";
import { bundledCptsV3, type CptsV3File } from "../model/v3/loadCpts";
import { studySoFarEvidence, type PeriodFrom, type StudySoFarEvidence } from "../model/v3/studySoFar";
import { stores, type PlanRun, type StudyOverride, type StudySession } from "../storage/db";
import type { DayInput } from "./planDay";
import { replanDay, type ReplanDeps } from "./replan";
import { stressTapFromStorage } from "./stressTap";

export interface StudyData {
  courses: readonly CourseCache[];
  sessions: readonly StudySession[];
  overrides: readonly StudyOverride[];
  /** Local day (YYYY-MM-DD) the timer was first used (timer_meta), or null. */
  firstUse: string | null;
  now: Date;
  cuts: { low_max: number; med_max: number };
}

/**
 * Where a course's counting period starts, as a local day: its last exam dated before now; else the course start
 * (Canvas start_at); else the day the timer was first used; else the day of the course's earliest session. The last two
 * are fallbacks for courses where Canvas gives no start date; nothing is invented.
 */
export function periodStart(
  course: CourseCache,
  sessions: readonly StudySession[],
  firstUse: string | null,
  now: Date,
): { day: string; from: PeriodFrom } {
  const exams = course.items
    .filter((i) => (i.type === "exam" || i.type === "midterm") && i.due_at && Date.parse(i.due_at) < now.getTime())
    .map((i) => i.due_at!)
    .sort();
  if (exams.length) return { day: localDay(exams[exams.length - 1]), from: "last exam" };
  if (course.start_at) return { day: localDay(course.start_at), from: "course start" };
  if (firstUse) return { day: firstUse, from: "first use" };
  const earliest = sessions.map((s) => s.started_at).sort()[0];
  return { day: localDay(earliest ?? now.toISOString()), from: "first session" };
}

/** The evidence for every course, by canvas_course_id. */
export function studySoFarByCourse(d: StudyData): Record<number, StudySoFarEvidence> {
  return Object.fromEntries(
    d.courses.map((c) => {
      const mine = d.sessions.filter((s) => s.course_id === c.canvas_course_id);
      const start = periodStart(c, mine, d.firstUse, d.now);
      return [
        c.canvas_course_id,
        studySoFarEvidence({
          override: d.overrides.find((o) => o.canvas_course_id === c.canvas_course_id) ?? null,
          sessions: mine,
          periodStart: start.day,
          periodFrom: start.from,
          now: d.now,
          cuts: d.cuts,
        }),
      ];
    }),
  );
}

/** What planDay takes: the level per course, null where the network infers it. */
export const levelsOf = (ev: Record<number, StudySoFarEvidence>): NonNullable<DayInput["studySoFar"]> =>
  Object.fromEntries(Object.entries(ev).map(([id, e]) => [id, e.level]));

/** Reads sessions, overrides, first-use day and cached courses from storage. */
export async function readStudyData(db: IDBDatabase, now: Date, cpts: CptsV3File = bundledCptsV3()): Promise<StudyData> {
  const s = stores(db);
  return {
    courses: await s.course_cache.getAll(),
    sessions: await s.study_session.getAll(),
    overrides: await s.study_override.getAll(),
    firstUse: (await s.timer_meta.get("default"))?.first_use ?? null,
    now,
    cuts: cpts.cut_points.study_spacing_days_per_week,
  };
}

/**
 * The `deps.studySoFar` hook of replanDay, from real storage: read on each call, so a session saved a moment ago is
 * in the next plan. `now` is the plan's own clock.
 */
export const studySoFarFromStorage =
  (db: IDBDatabase, now: Date, cpts?: CptsV3File): (() => Promise<DayInput["studySoFar"]>) =>
  async () => levelsOf(studySoFarByCourse(await readStudyData(db, now, cpts)));

/** "Plan today" in the popup: replanDay for today, with Study so far and the stress tap read from storage at the moment of the click. */
export function planTodayFromStorage(db: IDBDatabase, token: string | null, deps: Partial<ReplanDeps> = {}): Promise<PlanRun> {
  const now = new Date();
  return replanDay({ day: "today", now, token, deps: { db, tap: stressTapFromStorage(db), ...deps, studySoFar: studySoFarFromStorage(db, now) } });
}
