import { endOfDay } from "./undated";
import type { CourseCache, Item } from "./load";

const edit = (course: CourseCache, itemId: string, f: (i: Item) => Item): CourseCache => ({
  ...course,
  items: course.items.map((i) => (i.item_id === itemId ? f(i) : i)),
});

/**
 * The student's date for an exam found in Canvas (assignment or calendar event). It becomes the item's due date
 * and is remembered in due_override, so a Canvas reload keeps it until clearCorrection. The date Canvas gave is
 * kept in canvas_due_at. An exam added by hand has no Canvas date: its date is simply set.
 */
export function correctDate(course: CourseCache, itemId: string, day: string): CourseCache {
  return edit(course, itemId, (i) =>
    i.added_by_you
      ? { ...i, due_at: endOfDay(day) }
      : { ...i, canvas_due_at: i.due_override ? i.canvas_due_at ?? null : i.due_at, due_override: endOfDay(day), due_at: endOfDay(day) },
  );
}

/** Drops the student's correction; the date Canvas gave (or none) applies again. */
export function clearCorrection(course: CourseCache, itemId: string): CourseCache {
  return edit(course, itemId, (i) => {
    if (!i.due_override) return i;
    // eslint-disable-next-line @typescript-eslint/no-unused-vars -- the two fields are dropped
    const { due_override, canvas_due_at, ...rest } = i;
    return { ...rest, due_at: canvas_due_at ?? null };
  });
}
