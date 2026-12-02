/**
 * The deadlines behind Load now (#14) and Base load tomorrow (#15) (docs/design-v3.md, Stress network; Inputs and
 * evidence: load windows). Pure; no network tables. W and the cut points are the caller's, read from cpts-v3.json.
 *
 * A deadline is a dated item, in any course, that is worth points or is an exam (type exam or midterm), whatever
 * the source: a Canvas assignment, a Canvas calendar event (`event:<id>`, points null) or an exam the student added
 * (`user:<id>`, points null). Deadlines are counted unweighted, as the StudentLife tables were learned: an exam
 * counts 1 here. The exams-as-2 recount for the sensitivity check is in loadSensitivity.ts, outside the planner.
 *
 * One exam, counted once: the count replays the loader's two merge steps on the cached items, with the loader's
 * rules and in the loader's order (canvas/load.ts), because an exam the student adds, or a date they correct, is only
 * merged at the next Canvas load. Canvas items (assignments and quizzes) are never merged with each other.
 * 1. Calendar events, in stored order (applyExamEvents): an event whose title equals a kept item's (normTitle,
 *    punctuation dropped; any item type) dates that item if it has no date and adds nothing. Otherwise an event on
 *    the same local day as a kept exam or midterm adds nothing. Days are compared on the date Canvas gave, before a
 *    student's correction (canvas_due_at when due_override is set), as applyExamEvents runs before the corrections.
 * 2. Manual exams, in stored order (mergeAddedExams): one merges into a Canvas item or calendar event whose title
 *    equals its own (normAddedTitle, punctuation kept; any item type), or, when both are exams or midterms, that
 *    falls on the same local day, comparing due_at (the corrected date). The kept item takes the manual date only if
 *    it has none. A manual exam never merges with another manual exam.
 * Everything left is counted on its date in use, so a corrected exam counts on the corrected date.
 */
import { normAddedTitle } from "../../canvas/addExam";
import { normTitle } from "../../canvas/examEvents";
import type { CourseCache, Item } from "../../canvas/load";
import { localDay } from "../shared";

const DAY = 86_400_000;

export interface Deadline {
  /** Local calendar day, YYYY-MM-DD. */
  day: string;
  exam: boolean;
}

const isExam = (i: Item) => i.type === "exam" || i.type === "midterm";
const isEvent = (i: Item) => i.item_id.startsWith("event:");
/** The date the loader matched events against: Canvas's own date, before the student's correction. */
const canvasDate = (i: Item) => (i.due_override ? (i.canvas_due_at ?? null) : i.due_at);

/** The course's items as the next Canvas load would leave them: events and manual exams merged as the loader does. */
function merged(items: readonly Item[], tz?: string): Item[] {
  const sameDay = (a: string | null, b: string | null) => !!a && !!b && localDay(a, tz) === localDay(b, tz);
  const kept = items.filter((i) => !isEvent(i) && !i.added_by_you).map((i) => ({ ...i }));
  for (const e of items.filter(isEvent)) {
    const same = kept.find((k) => normTitle(k.name) === normTitle(e.name));
    if (same) same.due_at ??= e.due_at;
    else if (!kept.some((k) => isExam(k) && sameDay(canvasDate(k), canvasDate(e)))) kept.push({ ...e });
  }
  const left: Item[] = [];
  for (const u of items.filter((i) => i.added_by_you)) {
    const k = kept.find(
      (c) => normAddedTitle(c.name) === normAddedTitle(u.name) || (isExam(c) && isExam(u) && sameDay(c.due_at, u.due_at)),
    );
    if (k) k.due_at ??= u.due_at;
    else left.push(u);
  }
  return [...kept, ...left];
}

/** Every deadline in `courses`, an exam once however many sources list it. `tz` defaults to the browser's. */
export function loadDeadlines(courses: readonly CourseCache[], tz?: string): Deadline[] {
  return courses.flatMap((c) =>
    merged(c.items, tz).flatMap((i) =>
      i.due_at && (isExam(i) || (i.points ?? 0) > 0) ? [{ day: localDay(i.due_at, tz), exam: isExam(i) }] : [],
    ),
  );
}

/** The deadlines on the W local days starting at `start` (YYYY-MM-DD): [start, start + W - 1], inclusive. */
export function inWindow(deadlines: readonly Deadline[], start: string, W: number): Deadline[] {
  const last = new Date(Date.parse(start) + (W - 1) * DAY).toISOString().slice(0, 10);
  return deadlines.filter((d) => d.day >= start && d.day <= last);
}

/** Deadlines, unweighted, in [start, start + W - 1]: Load now with start = today, Base load tomorrow with tomorrow. */
export const loadCount = (courses: readonly CourseCache[], start: string, W: number, tz?: string): number =>
  inWindow(loadDeadlines(courses, tz), start, W).length;
