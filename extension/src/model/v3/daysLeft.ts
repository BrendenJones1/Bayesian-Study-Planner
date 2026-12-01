/** Days left before an exam: the evidence state of the v3 network (docs/design-v3.md, Inputs and evidence). */
export type DaysLeft = "le2" | "d3_7" | "gt7";

const DAY = 86_400_000;
/** Midnight of the local calendar day, as a UTC timestamp, so DST changes never shift the count. */
const localDay = (d: Date) => Date.UTC(d.getFullYear(), d.getMonth(), d.getDate());

/** Whole local calendar days from `planned` to `exam`; negative when the exam is earlier. */
export function wholeDaysBetween(planned: Date | string, exam: Date | string): number {
  return Math.round((localDay(new Date(exam)) - localDay(new Date(planned))) / DAY);
}

/**
 * Days left counted in whole local days from the planned day to the exam date:
 * 1-2 is le2, 3-7 is d3_7, 8 or more is gt7. An exam on the planned day or earlier
 * returns null: that course is not planned.
 */
export function daysLeft(planned: Date | string, exam: Date | string): DaysLeft | null {
  const n = wholeDaysBetween(planned, exam);
  if (Number.isNaN(n)) return null; // an unparseable date is never planned
  return n <= 0 ? null : n <= 2 ? "le2" : n <= 7 ? "d3_7" : "gt7";
}
