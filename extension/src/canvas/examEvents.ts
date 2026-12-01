import type { Item } from "./load";

// Whole words only: "Finalize" and "Examples" are not exams.
const EXAM = /\b(midterm|exam|examination|final|test)\b/i;
// shortcut: title words only, no model. These words mark a title that is about an exam, not the exam itself.
// A title that slips through is only an extra candidate; the student can add or correct an exam by hand.
const NOT_AN_EXAM =
  /\b(review|prep|preparation|office|help|tutorial|practice|study|quiz|schedule|conflict|view|viewing|solutions?|accommodations?|project|presentation|posted)\b/i;
export const isExamTitle = (t: string) => EXAM.test(t) && !NOT_AN_EXAM.test(t);

const norm = (t: string) => t.toLowerCase().replace(/[^\p{L}\p{N}\s]/gu, "").replace(/\s+/g, " ").trim();
const day = (iso: string) => new Date(iso).toDateString();
const isExam = (i: Item) => i.type === "exam" || i.type === "midterm";

/**
 * Exam candidates from Canvas calendar events (already fetched with GET; no network here). Call it AFTER the
 * group weights are split: an event never takes weight from a real assignment.
 * - An event whose title equals an item's name dates that item when Canvas gave it no date.
 * - An event on the same local day as an already dated exam or midterm item in the course is that exam
 *   (as mergeAddedExams does for hand-added exams); it adds nothing.
 * - Any other exam-like event becomes an event-only candidate: item_id `event:<id>`, `from_event: true`,
 *   `study_candidate: true`, `weight: null`, `group_id: null`, so splitGroup never sees it.
 * A Canvas assignment date always wins over an event. Returns new objects; the input items are untouched.
 *
 * Issue #200 (deadlines): an event-only candidate that is the same exam as an assignment the matching rules
 * above could not link (different title, different day) is still listed. #200 must count an exam and its
 * assignment once, and can recognize these items by `from_event: true` / an `event:` item_id.
 */
export function applyExamEvents(items: Item[], events: { id?: number; title?: string; start_at?: string | null }[]): Item[] {
  const out = items.map((i) => ({ ...i }));
  for (const e of events) {
    const title = e.title ?? "";
    if (!e.start_at || !isExamTitle(title)) continue;
    const same = out.find((i) => norm(i.name) === norm(title));
    if (same) {
      if (!same.due_at) Object.assign(same, { due_at: e.start_at, from_event: true });
      continue;
    }
    if (out.some((i) => isExam(i) && i.due_at && day(i.due_at) === day(e.start_at!))) continue;
    out.push({
      item_id: `event:${e.id ?? norm(title)}`,
      name: title,
      type: /\bmidterm\b/i.test(title) ? "midterm" : "exam",
      due_at: e.start_at,
      group_id: null,
      group_name: null,
      weight: null,
      weight_is_fallback: false,
      study_candidate: true,
      points: null,
      module_ids: [],
      class_stats: null,
      from_event: true,
    });
  }
  return out;
}
