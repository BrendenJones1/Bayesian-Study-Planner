import { describe, expect, it } from "vitest";
import { daysLeft, wholeDaysBetween } from "./daysLeft";

// Local dates throughout: the count is in whole local days, whatever the machine's time zone.
const planned = new Date(2026, 9, 1, 20, 0); // Oct 1, 8 pm
const exam = (days: number) => new Date(2026, 9, 1 + days, 9, 0);

describe("Days left", () => {
  it("days left is le2 / d3_7 / gt7 with boundaries at 2, 3, 7 and 8 days", () => {
    expect(daysLeft(planned, exam(1))).toBe("le2");
    expect(daysLeft(planned, exam(2))).toBe("le2");
    expect(daysLeft(planned, exam(3))).toBe("d3_7");
    expect(daysLeft(planned, exam(7))).toBe("d3_7");
    expect(daysLeft(planned, exam(8))).toBe("gt7");
    expect(daysLeft(planned, exam(30))).toBe("gt7");
  });

  it("an exam on the planned day or earlier is not planned", () => {
    expect(daysLeft(planned, new Date(2026, 9, 1, 23, 59))).toBeNull();
    expect(daysLeft(planned, new Date(2026, 9, 1, 0, 0))).toBeNull();
    expect(daysLeft(planned, exam(-1))).toBeNull();
  });

  it("an unparseable date returns null, never a state", () => {
    expect(daysLeft("garbage", exam(3))).toBeNull();
    expect(daysLeft(planned, "garbage")).toBeNull();
    expect(daysLeft(planned, new Date(NaN))).toBeNull();
  });

  it("counts local calendar days, not 24-hour spans, and accepts ISO strings", () => {
    expect(wholeDaysBetween(new Date(2026, 9, 1, 23, 0), new Date(2026, 9, 2, 0, 30))).toBe(1);
    expect(wholeDaysBetween(new Date(2026, 9, 1, 0, 30), new Date(2026, 9, 2, 23, 0))).toBe(1);
    expect(daysLeft(planned.toISOString(), exam(3).toISOString())).toBe("d3_7");
    // across the spring clock change in North America (Mar 8 2026): still whole calendar days
    expect(wholeDaysBetween(new Date(2026, 2, 7, 12), new Date(2026, 2, 10, 12))).toBe(3);
  });
});
