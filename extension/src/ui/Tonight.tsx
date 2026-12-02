import type { CourseCache, Submission } from "../canvas/load";
import { localDay } from "../model/shared";
import { LAMBDA_PRESETS, PCT_EDGES } from "../model/v3/constants";
import { bundledCptsV3, type CptsV3File } from "../model/v3/loadCpts";
import { availableHours } from "../planner/availability";
import type { EuRow } from "../planner/dp";
import type { Level3 } from "../model/v3/evidence";
import type { StudySoFarEvidence } from "../model/v3/studySoFar";
import { planDay, type LambdaPreset } from "../planner/planDay";
import { doneToday } from "../planner/replan";
import { latestTap } from "../planner/stressTap";
import { levelsOf } from "../planner/studySoFar";
import type { Availability, OwnBlock, StressTapRecord } from "../storage/db";
import { StressToday } from "./StressToday";
import { StudySoFar } from "./StudySoFar";

const PRESETS: Record<LambdaPreset, string> = { grades: "Grades first", balanced: "Balanced", wellbeing: "Wellbeing first" };
const SOURCE = { "free/busy": "Google Calendar free/busy", manual: "your manual hours" } as const;
const n4 = (x: number) => x.toFixed(4);
/** The grade targets the picker offers (percent): the interior edges of the v3 grade bins, 50 to 90. */
const TARGETS: readonly number[] = PCT_EDGES.slice(1, -1);

let tables: CptsV3File | undefined;
/** The bundled v3 tables, validated once (bundledCptsV3) on first use. */
const cptsV3 = () => (tables ??= bundledCptsV3());

/**
 * The six actions of one course: P(final >= target), E[stress next] and EU, the planned hours marked in text. Rows
 * above today's budget H stay visible (all six actions are always shown, 5i) but say they are over the budget.
 */
export function EuTable({ c, H, day = "today" }: { c: { code: string; target: number; hours: number; done?: number; rows: EuRow[] }; H: number; day?: "today" | "tomorrow" }) {
  const code = c.code;
  const done = c.done ?? 0; // rows are totals: the first `done` hours are already studied, and H budgets the hours beyond them
  return (
    <table>
      <caption>{code}: each action taken alone</caption>
      <thead>
        <tr>
          <th scope="col">Study {day}</th>
          <th scope="col">Students like you with a final of {c.target}% or more</th>
          <th scope="col">E[stress next]</th>
          <th scope="col">EU</th>
          <th scope="col">Plan</th>
        </tr>
      </thead>
      <tbody>
        {c.rows.map((r) => (
          <tr key={r.hours}>
            <th scope="row">{r.hours} h</th>
            <td>{n4(r.p)}</td>
            <td>{n4(r.eStress)}</td>
            <td>{n4(r.eu)}</td>
            <td>{r.hours === c.hours ? <strong>Planned</strong> : r.hours < done ? `Not available ${day}: already studied ${done} h` : r.hours > done + H ? `Over ${day}'s budget (H = ${H} h)` : ""}</td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}

/**
 * Today's plan (docs/design-v3.md, Decision layer): for every course with an exam 1 to 14 days away, the EU of all
 * six actions, 0 to 5 h, and the exact DP plan within the hours budget H. Every number comes from planDay.
 */
export function Tonight({
  courses,
  submissions,
  availability,
  preset,
  targets,
  onTarget,
  onPreset,
  now = new Date(),
  calendarHours,
  hoursSource = "manual",
  windowClosed = false,
  ownBlocks = [],
  onPlanToday,
  planning = false,
  studyEvidence,
  onStudyLevel,
  taps = [],
  onStressTap,
}: {
  /** Stored stress taps (stress_tap store). The latest goes to the plan as evidence; planDay uses it only if dated today. */
  taps?: StressTapRecord[];
  /** The student tapped low, med or high for today's stress. Omit to hide the control. */
  onStressTap?: (level: Level3) => void;
  /** Study so far per canvas_course_id (planner/studySoFar.ts); omitted, every course's level is left for the model to infer. */
  studyEvidence?: Record<number, StudySoFarEvidence>;
  /** The student set a level by hand for a course, or null to clear it. */
  onStudyLevel?: (courseId: number, level: Level3 | null) => void;
  /** Plans today again and writes it to Google Calendar when connected (planner/replan.ts). Omit to hide the button. */
  onPlanToday?: () => void;
  planning?: boolean;
  /** H already worked out from Google free/busy, or from the manual hours when Google failed; unset means manual. */
  calendarHours?: number;
  hoursSource?: "free/busy" | "manual";
  /** Today's study window has closed, so Google was not asked and H is 0 (dayBudget's `closed`). The popup says so instead of naming a source. */
  windowClosed?: boolean;
  /** The planner's own stored blocks; those of today that started before now are hours already studied (planner/replan.ts doneToday), as in Plan today. */
  ownBlocks?: OwnBlock[];
  courses: CourseCache[];
  submissions: Submission[];
  availability: Availability;
  preset: LambdaPreset;
  targets: Record<number, number>;
  onTarget: (courseId: number, target: number) => void;
  onPreset: (p: LambdaPreset) => void;
  now?: Date;
}) {
  const hours = calendarHours ?? availableHours(availability, now);
  let day: ReturnType<typeof planDay>;
  try {
    day = planDay({
      cpts: cptsV3(),
      courses,
      submissions,
      now,
      planned: now,
      targets,
      lambda: preset,
      budget: { hours, source: hoursSource },
      studySoFar: studyEvidence ? levelsOf(studyEvidence) : null, // the evidence order (override, timer, inferred) is planner/studySoFar.ts
      tap: latestTap(taps),
      done: doneToday(ownBlocks, courses, now, now),
    });
  } catch (e) {
    // A bad table or input must not blank the rest of the popup (timer, grades, courses).
    return <section><h2>Tonight</h2><p role="alert">Could not work out today&apos;s plan: {e instanceof Error ? e.message : String(e)}</p></section>;
  }
  if (!day.courses.length && !day.unconfirmed.length) return null;
  const source = SOURCE[day.source];
  const solved = day.courses.filter((c) => c.rows);
  const studied = solved.reduce((a, c) => a + c.done, 0); // hours already studied today, part of every total
  return (
    <section>
      <h2>Tonight</h2>
      <label>
        Priority{" "}
        <select aria-label="Preset" value={preset} onChange={(e) => onPreset(e.target.value as LambdaPreset)}>
          {(Object.keys(LAMBDA_PRESETS) as LambdaPreset[]).map((p) => (
            <option key={p} value={p}>{PRESETS[p]}</option>
          ))}
        </select>
      </label>
      {onStressTap && (() => {
        const today = localDay(now.toISOString());
        return <StressToday day={today} today={taps.find((t) => t.day === today)} onTap={onStressTap} />;
      })()}
      {calendarHours !== undefined || availability.weekly_defaults.length ? (
        <>
          <p>Hours available today: {hours.toFixed(1)}</p>
          <p>{windowClosed ? "Today's study window is closed, so no study time is left today." : `Source: ${source}`}</p>
        </>
      ) : (
        <p>
          Hours not set yet, so today&apos;s budget is 0 h and every course is planned at 0 h. That is not rest advice; it
          is because no study hours are set. <a href="#study-hours">Set your study hours</a>
        </p>
      )}
      <p aria-label="Plan">
        {day.plan && (
          <>
            Plan for today: {solved.map((c) => `${c.course.course_code} ${c.hours} h`).join(", ")}. Total {day.plan.total} h{studied > 0 && ` (${studied} h already studied, ${day.plan.total - studied} h new)`}, plan EU{" "}
            {n4(day.plan.eu)} (the sum of each course&apos;s chance minus λ × E[stress next] for the day&apos;s total hours, so
            it is not a probability and can exceed 1).{" "}
          </>
        )}
        Budget H = {day.H} h, {windowClosed ? "because the study window is closed" : `from ${source}`}.
      </p>
      {day.plan && <p>This is today&apos;s plan. It is worked out again each time you open this popup.</p>}
      {day.plan && onPlanToday && (
        <button onClick={onPlanToday} disabled={planning}>
          {planning ? "Planning today…" : "Plan today"}
        </button>
      )}
      <p>
        Each table shows six actions, 0 to 5 hours of study today. The chance is the share of students like you, in the
        model&apos;s tables, whose final grade reached the target. E[stress next] is expected stress tomorrow (0 low, 0.5
        medium, 1 high). EU = chance − {day.lambda} × E[stress next], with λ = {day.lambda} ({PRESETS[preset]}).
      </p>
      <p>
        Each row is that action on its own. The plan shares today&apos;s H hours across your courses and counts stress on
        the day&apos;s total hours, so the planned row is not always the row with the highest EU. Rows above H are over
        today&apos;s budget and cannot be planned today.
      </p>
      {day.courses.map((c) => (
        <div key={c.course.canvas_course_id}>
          <h3>{c.course.course_code}</h3>
          <p>Exam: {localDay(c.exam.due_at!)} ({c.daysToExam} {c.daysToExam === 1 ? "day" : "days"} away)</p>
          <label>
            Target{" "}
            <select
              aria-label={`Target for ${c.course.course_code}`}
              value={c.target}
              onChange={(e) => onTarget(c.course.canvas_course_id, Number(e.target.value))}
            >
              {TARGETS.map((t) => <option key={t} value={t}>{t}</option>)}
            </select>
          </label>
          {studyEvidence?.[c.course.canvas_course_id] && onStudyLevel && (
            <StudySoFar
              code={c.course.course_code}
              evidence={studyEvidence[c.course.canvas_course_id]}
              onSet={(l) => onStudyLevel(c.course.canvas_course_id, l)}
            />
          )}
          {c.bound ? (
            <p>Settled before any inference ({c.bound.reason}), so 0 h is planned and no table is shown.</p>
          ) : c.rows ? (
            <EuTable c={{ code: c.course.course_code, target: c.target, hours: c.hours, done: c.done, rows: c.rows }} H={day.H} />
          ) : (
            <p>Not planned, so no table is shown:</p>
          )}
          {/* Notes are a fixed, ordered list per render; the position is a unique key even if two notes read the same. */}
          {c.notes.map((n, i) => <p key={i}>{n}</p>)}
        </div>
      ))}
      {day.unconfirmed.map((c) => (
        <div key={c.canvas_course_id}>
          <h3>{c.course_code}</h3>
          <p>Exam date not confirmed. <a href="#undated">Confirm the exam date</a></p>
        </div>
      ))}
    </section>
  );
}
