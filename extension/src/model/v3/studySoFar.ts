/**
 * Study so far evidence for one course (docs/design-v3.md, Inputs and evidence, "Study so far evidence order";
 * CLAUDE.md invariant 5j). Pure: no storage, no clock besides `now`.
 *
 *   1. Override: a level the student set by hand. It wins until a timer session for that course starts after it was
 *      set, or until the student clears it (the caller then passes no override).
 *   2. Timer: the spacing count, the sum over local days of min(1, minutes / 30), over the days since the counting
 *      period began, divided by the weeks elapsed (at least one). At most low_max days a week is low, at most
 *      med_max is med, more is high; both ends inclusive ("at most 2" is low).
 *      Only sessions inside the period count; with sessions but none in it, the level is unobserved (Q38).
 *   3. Unobserved: level null; the network infers Study so far backward from the graded modules' mastery.
 *
 * Spacing rule: docs/design-v3.md, Inputs and evidence, Study so far evidence order. The cut points are an assumed
 * number with a sensitivity check (STUDY_SPACING_CUTS, cpts-v3.json cut_points.study_spacing_days_per_week).
 */
import { localDay } from "../shared";
import type { Level3 } from "./evidence";

const DAY = 86_400_000;
const WEEK_DAYS = 7;
/** A day with this many minutes of study counts as a whole study day; fewer count in proportion. */
const FULL_DAY_MINUTES = 30;

export interface StudySoFarCuts {
  low_max: number;
  med_max: number;
}

export type PeriodFrom = "last exam" | "course start" | "first use" | "first session";

const SINCE: Record<PeriodFrom, (d: string) => string> = {
  "last exam": (d) => `since the last exam on ${d}`,
  "course start": (d) => `since the course start on ${d}`,
  "first use": (d) => `since you first used the timer on ${d}, because this course has no earlier exam or start date`,
  "first session": (d) => `since your first session for this course on ${d}, because this course has no earlier exam or start date`,
};

export interface StudySoFarInput {
  /** The student's manual level and the ISO instant they set it, or null when none is set (cleared or never set). */
  override: { level: Level3; set_at: string } | null;
  /** This course's timer sessions: start instant (ISO) and active minutes. */
  sessions: readonly { started_at: string; active_minutes: number }[];
  /**
   * Local day (YYYY-MM-DD) the counting period starts: the course's last exam before now, else the course start, else
   * the first-use day of the timer, else the day of the course's first session (the caller picks the first one known;
   * planner/studySoFar.ts). Sessions on this day count.
   */
  periodStart: string;
  /** Which of those periodStart is; the detail text names it so the student can see when a fallback was used. */
  periodFrom: PeriodFrom;
  now: Date;
  cuts: StudySoFarCuts;
  /** Time zone for "local day"; default the browser's. */
  tz?: string;
}

export interface StudySoFarEvidence {
  /** null: unobserved. */
  level: Level3 | null;
  source: "override" | "timer" | "inferred";
  /** Plain words for the popup, saying where the level came from. */
  detail: string;
}

/**
 * One day's share of the spacing count, per local day in [periodStart, today]: min(1, minutes that day / 30), the
 * minutes of all sessions starting on the day added up before the cap. Days with no session are absent.
 */
export function spacingByDay(sessions: StudySoFarInput["sessions"], periodStart: string, now: Date, tz?: string): Map<string, number> {
  const today = localDay(now.toISOString(), tz);
  const minutesByDay = new Map<string, number>();
  for (const s of sessions) {
    const d = localDay(s.started_at, tz);
    if (d >= periodStart && d <= today) minutesByDay.set(d, (minutesByDay.get(d) ?? 0) + s.active_minutes);
  }
  return new Map([...minutesByDay].map(([d, m]) => [d, Math.min(1, m / FULL_DAY_MINUTES)]));
}

/**
 * The spacing count: the sum over local days in [periodStart, today] of min(1, minutes that day / 30), where the
 * minutes of all sessions starting on a day add up before the cap. `perWeek` divides it by weeks elapsed: the days
 * counted (periodStart and today both included, the same days the count covers) over 7, but at least one week.
 */
export function spacingPerWeek(
  sessions: StudySoFarInput["sessions"],
  periodStart: string,
  now: Date,
  tz?: string,
): { count: number; weeks: number; perWeek: number } {
  const today = localDay(now.toISOString(), tz);
  let count = 0;
  for (const c of spacingByDay(sessions, periodStart, now, tz).values()) count += c;
  const weeks = Math.max(1, ((Date.parse(today) - Date.parse(periodStart)) / DAY + 1) / WEEK_DAYS);
  return { count, weeks, perWeek: count / weeks };
}

const round1 = (x: number) => String(Math.round(x * 10) / 10);

export function studySoFarEvidence(input: StudySoFarInput): StudySoFarEvidence {
  const { override, sessions, periodStart, periodFrom, now, cuts, tz } = input;
  const setAt = override ? Date.parse(override.set_at) : NaN;
  if (override && !sessions.some((s) => Date.parse(s.started_at) > setAt))
    return {
      level: override.level,
      source: "override",
      detail: `Set by you on ${localDay(override.set_at, tz)}. It stays until your next timer session for this course, or until you clear it.`,
    };
  // Q38: only sessions inside the counting period count. All of them before it (e.g. all before the last exam) is
  // unobserved, not low: the period has no evidence either way, so the network infers the level from graded work.
  const today = localDay(now.toISOString(), tz);
  const inPeriod = sessions.some((s) => {
    const d = localDay(s.started_at, tz);
    return d >= periodStart && d <= today;
  });
  if (inPeriod) {
    const { count, weeks, perWeek } = spacingPerWeek(sessions, periodStart, now, tz);
    const level: Level3 = perWeek <= cuts.low_max ? "low" : perWeek <= cuts.med_max ? "med" : "high";
    return {
      level,
      source: "timer",
      detail:
        `From the timer: ${round1(count)} study days ${SINCE[periodFrom](periodStart)}, over ${round1(weeks)} weeks, is ${round1(perWeek)} a week. ` +
        `Up to ${cuts.low_max} a week is low, up to ${cuts.med_max} is med, more is high.`,
    };
  }
  return {
    level: null,
    source: "inferred",
    detail: sessions.length
      ? `Not set, and none of your timer sessions for this course fall ${SINCE[periodFrom](periodStart)}, so the network infers it from graded modules.`
      : "Not set and no timer sessions for this course, so the network infers it from graded modules.",
  };
}
