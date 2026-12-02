/**
 * Sensitivity check only (docs/design-v3.md, Stress network: "recount with exams as 2 deadlines"). The planner never
 * imports this file: Load now and Base load tomorrow count every deadline once (load.ts), as the StudentLife tables
 * were learned. load.test.ts walks the import graph to keep it that way.
 */
import type { CourseCache } from "../../canvas/load";
import { inWindow, loadDeadlines } from "./load";

/** The same deadlines and window as loadCount, with each exam counted as 2 deadlines. */
export const loadCountExamsAsTwo = (courses: readonly CourseCache[], start: string, W: number, tz?: string): number =>
  inWindow(loadDeadlines(courses, tz), start, W).reduce((n, d) => n + (d.exam ? 2 : 1), 0);
