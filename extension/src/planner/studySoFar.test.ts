import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import type { CourseCache, Item } from "../canvas/load";
import { STUDY_SPACING_CUTS } from "../model/v3/constants";
import { studySoFarByCourse } from "./studySoFar";

// Pinned clock: local noon on Thursday Dec 3 2026.
const NOW = new Date(2026, 11, 3, 12);
beforeEach(() => {
  vi.useFakeTimers({ toFake: ["Date"] });
  vi.setSystemTime(NOW);
});
afterEach(() => vi.useRealTimers());

const local = (m: number, d: number) => new Date(2026, m - 1, d, 12).toISOString();
const midterm = { item_id: "m", name: "Midterm", type: "midterm", due_at: local(11, 20) } as Item;
const course = { canvas_course_id: 1, course_code: "MATH_O 100", start_at: local(9, 1), items: [midterm] } as unknown as CourseCache;

describe("planner/studySoFar: the evidence per course", () => {
  it("Q38: a course whose timer sessions all predate its counting period (its last exam) reads inferred, not low", () => {
    const sessions = [{ course_id: 1, started_at: local(11, 5), active_minutes: 60 }, { course_id: 1, started_at: local(11, 12), active_minutes: 60 }];
    const run = (s: typeof sessions) =>
      studySoFarByCourse({ courses: [course], sessions: s as never, overrides: [], firstUse: null, now: NOW, cuts: STUDY_SPACING_CUTS })[1];
    expect(run(sessions)).toMatchObject({ level: null, source: "inferred" });
    // One session after the midterm puts the course back on the timer, where a single study day is low.
    expect(run([...sessions, { course_id: 1, started_at: local(11, 25), active_minutes: 60 }])).toMatchObject({ level: "low", source: "timer" });
  });
});
