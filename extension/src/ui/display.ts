import type { CSSProperties } from "react";
import type { CourseCache } from "../canvas/load";

/** How many course colours the stylesheet defines (--series-1 to --series-8, styles.css). */
export const SERIES = 8;

/**
 * A Canvas course code cut down to subject and number for tight spaces: "MATH_O 100 001 2026W1" becomes "MATH 100".
 * A code that does not start with letters and a number is returned as it is.
 */
export function shortCode(code: string): string {
  const m = /^([A-Za-z]+)(?:_[A-Za-z]+)?\s+(\d+[A-Za-z]?)\b/.exec(code.trim());
  return m ? `${m[1]} ${m[2]}` : code;
}

/**
 * One colour slot per course, 1 to SERIES, in canvas_course_id order, so a course keeps its colour whatever else is on
 * screen. A course past the last slot gets 0, the neutral colour: hues are never reused for a second course.
 */
export function courseSlots(courses: readonly CourseCache[]): Record<number, number> {
  const ids = [...new Set(courses.map((c) => c.canvas_course_id))].sort((a, b) => a - b);
  return Object.fromEntries(ids.map((id, i) => [id, i < SERIES ? i + 1 : 0]));
}

/** The inline style that hands a course's colour to the stylesheet as --course. */
export const courseStyle = (slot: number | undefined): CSSProperties =>
  ({ "--course": slot ? `var(--series-${slot})` : "var(--series-other)" }) as CSSProperties;

/**
 * A probability as a count out of 100 for a sentence ("about 52 in 100"). A chance that is not 0 or 1 is never
 * rounded to "0" or "100": it reads "fewer than 1" or "more than 99".
 */
export function inHundred(p: number): string {
  const n = Math.round(p * 100);
  if (n === 0 && p > 0) return "fewer than 1";
  if (n === 100 && p < 1) return "more than 99";
  return `about ${n}`;
}

export type Theme = "system" | "light" | "dark";
/** Puts the chosen theme on <html> for the stylesheet; "system" (or none) removes it so the device setting decides. */
export function applyTheme(theme: Theme | undefined, root: HTMLElement = document.documentElement): void {
  if (theme === "light" || theme === "dark") root.dataset.theme = theme;
  else delete root.dataset.theme;
}

/** Elapsed milliseconds as m:ss, or h:mm:ss from one hour. */
export function clock(ms: number): string {
  const s = Math.max(0, Math.floor(ms / 1000));
  const two = (x: number) => String(x).padStart(2, "0");
  const h = Math.floor(s / 3600);
  return h ? `${h}:${two(Math.floor((s % 3600) / 60))}:${two(s % 60)}` : `${Math.floor(s / 60)}:${two(s % 60)}`;
}
