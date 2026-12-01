import type { Item } from "./load";

const EXAM = /midterm|exam|final/i;
// shortcut: title words only. Review sessions, practice papers and the like are not exams; a title that slips through is just a candidate the student can ignore.
const NOT_AN_EXAM = /review|prep|office|help|session|tutorial|practice|study|quiz|schedule|conflict/i;
const norm = (t: string) => t.toLowerCase().replace(/[^\p{L}\p{N}\s]/gu, "").replace(/\s+/g, " ").trim();

/**
 * Exam candidates from Canvas calendar events (already fetched with GET; no network here). An event whose title
 * matches an item's name (same normalized text) dates that item when Canvas gave it no date; any other exam-like
 * event becomes an item `event:<id>` in the matching exam/midterm assignment group. A Canvas due date always wins
 * over an event. Returns new objects; the input items are untouched.
 */
export function applyExamEvents(
  items: Item[],
  events: { id?: number; title?: string; start_at?: string | null }[],
  groups: { id: number; name: string }[],
): Item[] {
  const out = items.map((i) => ({ ...i }));
  for (const e of events) {
    const title = e.title ?? "";
    if (!e.start_at || !EXAM.test(title) || NOT_AN_EXAM.test(title)) continue;
    const same = out.find((i) => norm(i.name) === norm(title));
    if (same) {
      if (!same.due_at) Object.assign(same, { due_at: e.start_at, from_event: true });
      continue;
    }
    const midterm = /midterm/i.test(title);
    const g =
      groups.find((g) => EXAM.test(g.name) && /midterm/i.test(g.name) === midterm) ?? groups.find((g) => EXAM.test(g.name));
    out.push({
      item_id: `event:${e.id ?? norm(title)}`,
      name: title,
      type: midterm ? "midterm" : "exam",
      due_at: e.start_at,
      group_id: g?.id ?? null,
      group_name: g?.name ?? null,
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
