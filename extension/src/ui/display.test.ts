import { describe, expect, it } from "vitest";
import type { CourseCache } from "../canvas/load";
import { clock, courseSlots, inHundred, SERIES, shortCode } from "./display";

const course = (id: number): CourseCache => ({
  canvas_course_id: id, course_code: `C ${id}`, term: null, instructor: null, events: null, syllabus: null, announcements: null, modules: [], items: [],
});

describe("shortCode", () => {
  it("keeps the subject and number of a Canvas course code", () => {
    expect(shortCode("MATH_O 100 001 2026W1")).toBe("MATH 100");
    expect(shortCode("COSC_O 121 001 2026W1")).toBe("COSC 121");
    expect(shortCode("STAT 230")).toBe("STAT 230");
    expect(shortCode("CPSC_V 110A 101")).toBe("CPSC 110A");
  });
  it("returns a code it cannot read unchanged", () => {
    expect(shortCode("Orientation")).toBe("Orientation");
    expect(shortCode("2026 Co-op")).toBe("2026 Co-op");
  });
});

describe("courseSlots", () => {
  it("gives each course its own slot by course id, whatever order the courses arrive in", () => {
    expect(courseSlots([course(30), course(10), course(20)])).toEqual({ 10: 1, 20: 2, 30: 3 });
    expect(courseSlots([course(20), course(30), course(10)])).toEqual({ 10: 1, 20: 2, 30: 3 });
  });
  it("never reuses a colour: courses past the last slot get the neutral slot 0", () => {
    const slots = courseSlots(Array.from({ length: SERIES + 2 }, (_, i) => course(i + 1)));
    expect(slots[SERIES]).toBe(SERIES);
    expect(slots[SERIES + 1]).toBe(0);
    expect(slots[SERIES + 2]).toBe(0);
  });
});

describe("inHundred", () => {
  it("rounds a chance to a count out of 100", () => {
    expect(inHundred(0.478)).toBe("about 48");
    expect(inHundred(0.5242)).toBe("about 52");
    expect(inHundred(0)).toBe("about 0");
    expect(inHundred(1)).toBe("about 100");
  });
  it("never rounds a chance that is not 0 or 1 to 0 or 100", () => {
    expect(inHundred(0.004)).toBe("fewer than 1");
    expect(inHundred(0.996)).toBe("more than 99");
  });
});

describe("clock", () => {
  it("shows minutes and seconds, and hours from one hour", () => {
    expect(clock(0)).toBe("0:00");
    expect(clock(65_000)).toBe("1:05");
    expect(clock(3_725_000)).toBe("1:02:05");
    expect(clock(-5)).toBe("0:00");
  });
});
