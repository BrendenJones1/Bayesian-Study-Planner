import type { CourseCache, Submission } from "../canvas/load";
import { bundledCptsV3, type CptsV3File } from "../model/v3/loadCpts";
import type { StudySoFarEvidence } from "../model/v3/studySoFar";
import { availableHours } from "../planner/availability";
import { planDay, type DayPlan, type LambdaPreset } from "../planner/planDay";
import { doneToday } from "../planner/replan";
import { latestTap } from "../planner/stressTap";
import { levelsOf } from "../planner/studySoFar";
import type { Availability, OwnBlock, StressTapRecord } from "../storage/db";

let tables: CptsV3File | undefined;
/** The bundled v3 tables, validated once (bundledCptsV3) on first use. */
export const cptsV3 = () => (tables ??= bundledCptsV3());

/** What the popup knows right now; the Today view and the Insights view plan from the same values. */
export interface LiveDayInput {
  courses: CourseCache[];
  submissions: Submission[];
  availability: Availability;
  preset: LambdaPreset;
  targets: Record<number, number>;
  now: Date;
  /** H already worked out from Google free/busy, or from the manual hours when Google failed; unset means manual. */
  calendarHours?: number;
  hoursSource?: "free/busy" | "manual";
  /** The planner's own stored blocks; those of today that started before now are hours already studied (planner/replan.ts doneToday). */
  ownBlocks?: OwnBlock[];
  /** Study so far per canvas_course_id (planner/studySoFar.ts); omitted, every course's level is left for the model to infer. */
  studyEvidence?: Record<number, StudySoFarEvidence>;
  /** Stored stress taps; the latest goes to the plan as evidence, and planDay uses it only if dated today. */
  taps?: StressTapRecord[];
}

/** Today's plan from the popup's live state, and the free hours it used. Every number comes from planDay; this only gathers its inputs. */
export function liveDay(a: LiveDayInput): { day: DayPlan; hours: number } {
  const hours = a.calendarHours ?? availableHours(a.availability, a.now);
  const day = planDay({
    cpts: cptsV3(),
    courses: a.courses,
    submissions: a.submissions,
    now: a.now,
    planned: a.now,
    targets: a.targets,
    lambda: a.preset,
    budget: { hours, source: a.hoursSource ?? "manual" },
    studySoFar: a.studyEvidence ? levelsOf(a.studyEvidence) : null, // the evidence order (override, timer, inferred) is planner/studySoFar.ts
    tap: latestTap(a.taps ?? []),
    done: doneToday(a.ownBlocks ?? [], a.courses, a.now, a.now),
  });
  return { day, hours };
}
