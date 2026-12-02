import { describe, expect, it } from "vitest";
import { STUDY_SPACING_CUTS } from "./constants";
import { bundledCptsV3 } from "./loadCpts";
import { spacingPerWeek, studySoFarEvidence, type StudySoFarInput } from "./studySoFar";

/** Local time on Dec `day` 2026 at `h` hours (fractions allowed), as an ISO instant. */
const at = (day: number, h = 12) => new Date(2026, 11, day, Math.floor(h), (h % 1) * 60).toISOString();
/** Pinned clock: local noon on Thursday Dec 3 2026. */
const NOW = new Date(2026, 11, 3, 12);
const cuts = STUDY_SPACING_CUTS;
const ses = (day: number, minutes: number, h = 12) => ({ started_at: at(day, h), active_minutes: minutes });
const input = (o: Partial<StudySoFarInput>): StudySoFarInput => ({
  override: null, sessions: [], periodStart: "2026-11-06", periodFrom: "last exam", now: NOW, cuts, ...o,
});
/** n sessions of `minutes` on n different local days, the first on Nov 6 (Nov 6 to Dec 3 is 28 days counted, exactly 4 weeks). */
const days = (n: number, minutes = 30) => Array.from({ length: n }, (_, i) => ({ started_at: new Date(2026, 10, 6 + i, 12).toISOString(), active_minutes: minutes }));

describe("issue 198: Study so far evidence order", () => {
  it("the cut points in the code are the ones in cpts-v3.json (low <= 2, med <= 4 study days a week)", () => {
    expect(bundledCptsV3().cut_points.study_spacing_days_per_week).toEqual(STUDY_SPACING_CUTS);
    expect(cuts).toEqual({ low_max: 2, med_max: 4 });
  });

  it("studySoFarEvidence returns the manual override when one is set and no timer session for that course started after it", () => {
    const override = { level: "high" as const, set_at: at(2) };
    // No sessions at all.
    expect(studySoFarEvidence(input({ override }))).toMatchObject({ level: "high", source: "override" });
    // Sessions that all started before it was set (even one that ended after it) do not end it.
    expect(studySoFarEvidence(input({ override, sessions: days(2) }))).toMatchObject({ level: "high", source: "override" });
    expect(studySoFarEvidence(input({ override, sessions: [ses(2, 60, 11)] }))).toMatchObject({ level: "high", source: "override" });
  });

  it("a timer session for that course after the override ends the override", () => {
    const override = { level: "high" as const, set_at: at(2) };
    const e = studySoFarEvidence(input({ override, sessions: [ses(2, 20, 13)] }));
    expect(e.source).toBe("timer");
    expect(e.level).toBe("low"); // one day in four weeks
  });

  it("clearing the override ends it too", () => {
    // Cleared means the caller no longer has the override: the timer, or nothing, speaks.
    expect(studySoFarEvidence(input({ override: null, sessions: days(10) })).source).toBe("timer");
    expect(studySoFarEvidence(input({ override: null })).source).toBe("inferred");
  });

  it("with no active override and at least one timer session the level is the spacing count per week: at most 2 is low, at most 4 is med, more is high", () => {
    // Nov 6 to Dec 3, both days included, is 28 days counted = 4 weeks. 8 days / 4 weeks = 2 per week: "at most 2" is low.
    expect(studySoFarEvidence(input({ sessions: days(8) })).level).toBe("low");
    expect(studySoFarEvidence(input({ sessions: days(9) })).level).toBe("med"); // 2.25
    expect(studySoFarEvidence(input({ sessions: days(16) })).level).toBe("med"); // 4: "at most 4" is med
    expect(studySoFarEvidence(input({ sessions: days(17) })).level).toBe("high"); // 4.25
    expect(studySoFarEvidence(input({ sessions: days(17) })).source).toBe("timer");
  });

  it("the spacing count adds sessions on the same local day before the min(1, minutes / 30) cap, and a 20 minute day counts 2/3", () => {
    // Dec 2: 10 + 25 = 35 minutes in two sessions is one whole day (capped), not 1/3 + 5/6.
    expect(spacingPerWeek([ses(2, 10, 9), ses(2, 25, 15)], "2026-11-26", NOW).count).toBe(1);
    // Dec 2: 10 + 10 = 20 minutes is 2/3 of a day.
    expect(spacingPerWeek([ses(2, 10, 9), ses(2, 10, 15)], "2026-11-26", NOW).count).toBeCloseTo(2 / 3, 10);
    // A single 20 minute day, and a 90 minute day (capped at 1), together: 2/3 + 1.
    expect(spacingPerWeek([ses(1, 20), ses(2, 90)], "2026-11-26", NOW).count).toBeCloseTo(5 / 3, 10);
  });

  it("weeks elapsed is the days counted (period start and today both included) over 7 and is at least one", () => {
    // Nov 27 to Dec 3 is 7 days counted = 1 week; Nov 6 to Dec 3 is 28 = 4 weeks; Nov 20 to Dec 3 is 14 = 2 weeks;
    // Nov 26 to Dec 3 is 8 = 8/7; Dec 1 to Dec 3 is 3 days, still 1 week (the floor); Dec 3 alone is 1 day, 1 week.
    expect(spacingPerWeek([], "2026-11-27", NOW).weeks).toBe(1);
    expect(spacingPerWeek([], "2026-11-06", NOW).weeks).toBe(4);
    expect(spacingPerWeek([], "2026-11-20", NOW).weeks).toBe(2);
    expect(spacingPerWeek([], "2026-11-26", NOW).weeks).toBeCloseTo(8 / 7, 10);
    expect(spacingPerWeek([], "2026-12-01", NOW).weeks).toBe(1);
    expect(spacingPerWeek([], "2026-12-03", NOW).weeks).toBe(1);
    // By hand: Nov 26 to Dec 3 both included is 8 days counted. 8 whole study days (Nov 26 to Dec 3, 30 min each) is a
    // count of 8, weeks 8/7, so 8 / (8/7) = 7 a week: high (more than 4). Without the inclusive count it would be 8/(7/7) = 8.
    const eight = Array.from({ length: 8 }, (_, i) => ({ started_at: new Date(2026, 10, 26 + i, 12).toISOString(), active_minutes: 30 }));
    expect(spacingPerWeek(eight, "2026-11-26", NOW).count).toBe(8);
    expect(spacingPerWeek(eight, "2026-11-26", NOW).perWeek).toBeCloseTo(7, 10);
    expect(spacingPerWeek(eight, "2026-11-26", NOW).weeks).toBeCloseTo(8 / 7, 10);
    expect(studySoFarEvidence(input({ sessions: eight, periodStart: "2026-11-26" })).level).toBe("high");
    // Three whole days in the 3 days counted: 3 per week with one week (it would be 7 per week without the floor): med.
    const three = [ses(1, 30), ses(2, 30), ses(3, 30)];
    expect(spacingPerWeek(three, "2026-12-01", NOW)).toMatchObject({ count: 3, weeks: 1, perWeek: 3 });
    expect(studySoFarEvidence(input({ sessions: three, periodStart: "2026-12-01" })).level).toBe("med");
  });

  it("only sessions from the period start to now are counted, and a period that started on the day counts that day", () => {
    const s = [ses(1, 30), ses(2, 30)];
    expect(spacingPerWeek(s, "2026-12-02", NOW).count).toBe(1); // Dec 1 is before the period
    expect(spacingPerWeek(s, "2026-12-01", NOW).count).toBe(2);
    expect(spacingPerWeek([{ started_at: at(4), active_minutes: 30 }], "2026-12-01", NOW).count).toBe(0); // after now
  });

  it("with neither an override nor a timer session Study so far is unobserved and the function says the network infers it from graded modules", () => {
    const e = studySoFarEvidence(input({}));
    expect(e.level).toBeNull();
    expect(e.source).toBe("inferred");
    expect(e.detail).toContain("the network infers it from graded modules");
  });

  it("Q38: timer sessions that all predate the counting period leave Study so far unobserved (source inferred), not low", () => {
    const before = [ses(1, 60), ses(2, 60)]; // Dec 1 and 2, before a period that began Dec 3 (the last exam)
    const e = studySoFarEvidence(input({ sessions: before, periodStart: "2026-12-03", periodFrom: "last exam" }));
    expect(e).toMatchObject({ level: null, source: "inferred" });
    expect(e.detail).toContain("since the last exam on 2026-12-03");
    // One session inside the period is the timer again, and a session after now is not in the period.
    expect(studySoFarEvidence(input({ sessions: [...before, ses(3, 60, 9)], periodStart: "2026-12-03" })).source).toBe("timer");
    expect(studySoFarEvidence(input({ sessions: [{ started_at: at(4), active_minutes: 60 }], periodStart: "2026-12-03" })).source).toBe("inferred");
    // An override still wins over sessions that predate the period.
    expect(studySoFarEvidence(input({ override: { level: "high", set_at: at(3) }, sessions: before, periodStart: "2026-12-03" })).source).toBe("override");
  });

  it("the detail names the start of the counting period, and says so when it is a fallback", () => {
    const d = (periodFrom: StudySoFarInput["periodFrom"]) => studySoFarEvidence(input({ sessions: days(3), periodFrom })).detail;
    expect(d("last exam")).toContain("since the last exam on 2026-11-06");
    expect(d("course start")).toContain("since the course start on 2026-11-06");
    expect(d("first use")).toContain("since you first used the timer on 2026-11-06, because this course has no earlier exam or start date");
    expect(d("first session")).toContain("since your first session for this course on 2026-11-06, because this course has no earlier exam or start date");
  });

  it("copy never says 'you will' (rule 6)", () => {
    for (const e of [
      studySoFarEvidence(input({ override: { level: "low", set_at: at(2) } })),
      studySoFarEvidence(input({ sessions: days(3) })),
      studySoFarEvidence(input({})),
    ])
      expect(e.detail).not.toMatch(/you will/i);
  });
});
