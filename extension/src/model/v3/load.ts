/**
 * The deadlines behind Load now (#14) and Base load tomorrow (#15) (docs/design-v3.md, Stress network; Inputs and
 * evidence: load windows). Pure; no network tables. W and the cut points are the caller's, read from cpts-v3.json.
 *
 * A deadline is a dated item, in any course, that is worth points or is an exam (type exam or midterm), whatever
 * the source: a Canvas assignment, a Canvas calendar event (`event:<id>`, points null) or an exam the student added
 * (`user:<id>`, points null). Deadlines are counted unweighted, as the StudentLife tables were learned: an exam
 * counts 1 here. The exams-as-2 recount for the sensitivity check is in loadSensitivity.ts, outside the planner.
 *
 * One exam, counted once: within a course, an exam from a calendar event or from manual entry is the same exam as
 * another exam when their titles match (normTitle) or they fall on the same local day, either on the date in use or
 * on the date Canvas gave before the student corrected it. That is the rule the loader merges by (applyExamEvents,
 * mergeAddedExams); it is applied again here because an exam the student adds is merged only at the next Canvas
 * load. Two Canvas assignments are never merged. The exam counts on the date of the first of its items in this
 * order: a date the student corrected (due_override), a Canvas assignment, a calendar event, a manual entry; the
 * loader keeps the same date on its next merge.
 */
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
/** From a calendar event or added by hand: the sources the loader merges into a Canvas assignment. */
const isCandidate = (i: Item) => isEvent(i) || !!i.added_by_you;
const rank = (i: Item) => (i.due_override ? 0 : i.added_by_you ? 3 : isEvent(i) ? 2 : 1);

/** Every deadline in `courses`, an exam once however many sources list it. `tz` defaults to the browser's. */
export function loadDeadlines(courses: readonly CourseCache[], tz?: string): Deadline[] {
  const out: Deadline[] = [];
  for (const course of courses) {
    const days = (i: Item) => [i.due_at, i.canvas_due_at].flatMap((d) => (d ? [localDay(d, tz)] : []));
    const same = (a: Item, b: Item) =>
      (isCandidate(a) || isCandidate(b)) && (normTitle(a.name) === normTitle(b.name) || days(a).some((d) => days(b).includes(d)));
    const exams: Item[][] = [];
    for (const i of course.items) {
      if (!i.due_at) continue;
      if (!isExam(i)) {
        if ((i.points ?? 0) > 0) out.push({ day: localDay(i.due_at, tz), exam: false });
        continue;
      }
      const group = exams.find((g) => g.some((m) => same(m, i)));
      if (group) group.push(i);
      else exams.push([i]);
    }
    for (const g of exams) out.push({ day: localDay(g.reduce((a, b) => (rank(b) < rank(a) ? b : a)).due_at!, tz), exam: true });
  }
  return out;
}

/** The deadlines on the W local days starting at `start` (YYYY-MM-DD): [start, start + W - 1], inclusive. */
export function inWindow(deadlines: readonly Deadline[], start: string, W: number): Deadline[] {
  const last = new Date(Date.parse(start) + (W - 1) * DAY).toISOString().slice(0, 10);
  return deadlines.filter((d) => d.day >= start && d.day <= last);
}

/** Deadlines, unweighted, in [start, start + W - 1]: Load now with start = today, Base load tomorrow with tomorrow. */
export const loadCount = (courses: readonly CourseCache[], start: string, W: number, tz?: string): number =>
  inWindow(loadDeadlines(courses, tz), start, W).length;
