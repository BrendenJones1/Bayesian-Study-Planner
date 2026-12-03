import type { CSSProperties } from "react";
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
import { courseSlots, courseStyle, inHundred, shortCode } from "./display";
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
  const mark = (h: number) => (h === c.hours ? "planned" : h < done ? "done" : h > done + H ? "over" : undefined);
  return (
    <table className="eu">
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
          <tr key={r.hours} data-mark={mark(r.hours)}>
            <th scope="row">{r.hours} h</th>
            {/* The bar behind the number is the same chance on a 0 to 1 scale (styles.css reads --p). */}
            <td className="chance" style={{ "--p": r.p } as CSSProperties}>{n4(r.p)}</td>
            <td>{n4(r.eStress)}</td>
            <td>{n4(r.eu)}</td>
            {/* The full wording is kept for a screen reader; styles.css shows a short label ("Over budget") in its place for the two long ones. */}
            <td className="mark">{r.hours === c.hours ? <strong>Planned</strong> : <span>{r.hours < done ? `Not available ${day}: already studied ${done} h` : r.hours > done + H ? `Over ${day}'s budget (H = ${H} h)` : ""}</span>}</td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}

/**
 * The day strip: one block per whole hour of the day's budget, filled course by course in plan order. Hours already
 * studied are hatched, hours the plan leaves free are outlined. It draws the plan and nothing else: every number in
 * it is in the plan sentence and the legend beside it, so the strip itself is hidden from assistive technology.
 */
export function DayStrip({ courses, H }: { courses: { id: number; code: string; hours: number; done: number; slot: number | undefined }[]; H: number }) {
  const cells = courses.flatMap((c) =>
    Array.from({ length: c.hours }, (_, i) => ({ key: `${c.id}:${i}`, kind: i < c.done ? "done" : "new", slot: c.slot })),
  );
  const studied = courses.reduce((a, c) => a + c.done, 0);
  const free = Math.max(0, H + studied - cells.length);
  return (
    <>
      <div className="strip" aria-hidden="true">
        {cells.map((c) => <i key={c.key} data-kind={c.kind} style={courseStyle(c.slot)} />)}
        {Array.from({ length: free }, (_, i) => <i key={`free:${i}`} data-kind="free" />)}
      </div>
      <ul className="legend" aria-label="Hours by course">
        {courses.map((c) => (
          <li key={c.id}>
            <span className="swatch" style={courseStyle(c.slot)} />
            {shortCode(c.code)} <strong>{c.hours} h</strong>
          </li>
        ))}
        {free > 0 && (
          <li>
            <span className="swatch" data-kind="free" />
            Left free <strong>{free} h</strong>
          </li>
        )}
      </ul>
    </>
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
  slots = courseSlots(courses),
}: {
  /** The colour slot of each course by canvas_course_id (ui/display.ts courseSlots); by default worked out from `courses`. */
  slots?: Record<number, number>;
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
  if (!day.courses.length && !day.unconfirmed.length)
    return (
      <section>
        <p className="empty">
          Nothing to plan today. The planner covers courses with an exam 1 to 14 days away; you can add or confirm exam
          dates under Courses.
        </p>
      </section>
    );
  const source = SOURCE[day.source];
  const solved = day.courses.filter((c) => c.rows);
  const studied = solved.reduce((a, c) => a + c.done, 0); // hours already studied today, part of every total
  const hoursSet = calendarHours !== undefined || availability.weekly_defaults.length > 0;
  return (
    <section>
      <h2>Tonight</h2>
      {day.plan && (
        <>
          <div className="hero">
            <p className="hero-figure"><strong>{day.plan.total} h</strong> of study planned</p>
            <p className="hero-free">{day.H} h free{studied > 0 && `, ${studied} h already studied`}</p>
          </div>
          <DayStrip
            H={day.H}
            courses={solved.map((c) => ({ id: c.course.canvas_course_id, code: c.course.course_code, hours: c.hours, done: c.done, slot: slots[c.course.canvas_course_id] }))}
          />
        </>
      )}
      {day.plan && (
        <div className="plan-actions">
          {onPlanToday && (
            <button className="primary wide" onClick={onPlanToday} disabled={planning}>
              {planning ? "Planning today…" : "Plan today"}
            </button>
          )}
          <p className="hint">This is today&apos;s plan. It is worked out again each time you open this popup.</p>
        </div>
      )}
      <div className="settings-block">
        <fieldset className="field">
          <legend>Priority</legend>
          <div className="seg">
            {(Object.keys(LAMBDA_PRESETS) as LambdaPreset[]).map((p) => (
              <label key={p}>
                <input type="radio" name="preset" value={p} checked={preset === p} onChange={() => onPreset(p)} />
                {PRESETS[p]}
              </label>
            ))}
          </div>
        </fieldset>
        {onStressTap && (() => {
          const today = localDay(now.toISOString());
          return <StressToday day={today} today={taps.find((t) => t.day === today)} onTap={onStressTap} />;
        })()}
        {hoursSet ? (
          <div className="budget">
            <p>Hours available today: {hours.toFixed(1)}</p>
            <p className="hint">{windowClosed ? "Today's study window is closed, so no study time is left today." : `Source: ${source}`}</p>
          </div>
        ) : (
          <p className="callout">
            Hours not set yet, so today&apos;s budget is 0 h and every course is planned at 0 h. That is not rest advice; it
            is because no study hours are set. <a href="#study-hours">Set your study hours</a>
          </p>
        )}
      </div>
      <details className="howto">
        <summary>How this plan is worked out</summary>
      <p aria-label="Plan" className="hint">
        {day.plan && (
          <>
            Plan for today: {solved.map((c) => `${c.course.course_code} ${c.hours} h`).join(", ")}. Total {day.plan.total} h{studied > 0 && ` (${studied} h already studied, ${day.plan.total - studied} h new)`}, plan EU{" "}
            {n4(day.plan.eu)} (the sum of each course&apos;s chance minus λ × E[stress next] for the day&apos;s total hours, so
            it is not a probability and can exceed 1).{" "}
          </>
        )}
        Budget H = {day.H} h, {windowClosed ? "because the study window is closed" : `from ${source}`}.
      </p>
        <p className="hint">
          Each table shows six actions, 0 to 5 hours of study today. The chance is the share of students like you, in the
          model&apos;s tables, whose final grade reached the target. E[stress next] is expected stress tomorrow (0 low, 0.5
          medium, 1 high). EU = chance − {day.lambda} × E[stress next], with λ = {day.lambda} ({PRESETS[preset]}).
        </p>
        <p className="hint">
          Each row is that action on its own. The plan shares today&apos;s H hours across your courses and counts stress on
          the day&apos;s total hours, so the planned row is not always the row with the highest EU. Rows above H are over
          today&apos;s budget and cannot be planned today.
        </p>
      </details>
      {day.courses.map((c) => (
        <div key={c.course.canvas_course_id} className="course" style={courseStyle(slots[c.course.canvas_course_id])}>
          <h3>{c.course.course_code}</h3>
          <p className="exam">Exam: {localDay(c.exam.due_at!)} ({c.daysToExam} {c.daysToExam === 1 ? "day" : "days"} away)</p>
          <p className="course-hours"><strong>{c.hours} h</strong> today</p>
          {c.rows && !c.bound && (
            <p className="hint frequency">
              With {c.hours} h today: {inHundred(c.rows[c.hours].p)} in 100 students like you have a final of {c.target}% or more.
            </p>
          )}
          <label className="field">
            <span className="field-name">Target</span>
            <span className="field-control">
              <select
                aria-label={`Target for ${c.course.course_code}`}
                value={c.target}
                onChange={(e) => onTarget(c.course.canvas_course_id, Number(e.target.value))}
              >
                {TARGETS.map((t) => <option key={t} value={t}>{t}%</option>)}
              </select>
            </span>
          </label>
          {studyEvidence?.[c.course.canvas_course_id] && onStudyLevel && (
            <StudySoFar
              code={c.course.course_code}
              evidence={studyEvidence[c.course.canvas_course_id]}
              onSet={(l) => onStudyLevel(c.course.canvas_course_id, l)}
            />
          )}
          {c.bound ? (
            <p className="settled">Settled before any inference ({c.bound.reason}), so 0 h is planned and no table is shown.</p>
          ) : c.rows ? (
            <EuTable c={{ code: c.course.course_code, target: c.target, hours: c.hours, done: c.done, rows: c.rows }} H={day.H} />
          ) : (
            <p className="settled">Not planned, so no table is shown:</p>
          )}
          {/* Notes are a fixed, ordered list per render; the position is a unique key even if two notes read the same. */}
          {c.notes.map((n, i) => <p key={i} className="hint">{n}</p>)}
        </div>
      ))}
      {day.unconfirmed.map((c) => (
        <div key={c.canvas_course_id} className="course" style={courseStyle(slots[c.canvas_course_id])}>
          <h3>{c.course_code}</h3>
          <p className="exam">Exam date not confirmed. <a href="#undated">Confirm the exam date</a></p>
        </div>
      ))}
    </section>
  );
}
