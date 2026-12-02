import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import type { ClassStats, CourseCache, Item, Submission } from "../../canvas/load";
import { DIFFICULTY_CUT } from "../evidence";
import { HOURS, MODULE_DIFFICULTY_POINTS } from "./constants";
import { buildGradeQuery, buildStressEvidence, courseKey, type GradeSettings, pctBin } from "./evidence";
import { pFinalAtLeast, queryFinal } from "./infer";
import { courseStanding } from "../shared";
import { validateCptsV3 } from "./loadCpts";

const root = new URL("../../../../", import.meta.url);
const cpts = validateCptsV3(JSON.parse(readFileSync(new URL("priors/tables/cpts-v3.json", root), "utf8")));

// --- A realistic Canvas course, shaped as canvas/load.ts stores it (times at 20:00Z: the same local day in UTC and North America) ---
const at = (day: string) => `${day}T20:00:00Z`;
const stats = (min: number, lower_q: number, median: number, upper_q: number, max: number, mean: number): ClassStats => ({ min, lower_q, median, upper_q, max, mean });
const A = 30 / 7; // the 30% Assignments group split over its seven 10-point items, as splitGroup does
const item = (id: string, o: Partial<Item>): Item => ({
  item_id: id, name: id, type: "assignment", due_at: null, group_id: 1, group_name: "Assignments", weight: A, weight_is_fallback: false,
  study_candidate: false, points: 10, module_ids: [], class_stats: null, ...o,
});
const sub = (item_id: string, score: number | null, due: string, submitted_at: string | null = null): Submission => ({
  item_id, submitted_at, due_at: at(due), score, bonus: false, lead_days: null, late: false, missing: false, seconds_late: 0,
});
const FINAL = item("assignment:9", {
  name: "Final exam", type: "exam", group_id: 3, group_name: "Final exam", weight: 45, points: 100, study_candidate: true, due_at: at("2026-12-10"),
});
const course: CourseCache = {
  canvas_course_id: 1, course_code: "MATH_O 100 001 2026W1", term: "2026W1", instructor: null, events: null, syllabus: null, announcements: null,
  modules: [101, 102, 103, 104, 105, 106, 107].map((id) => ({ id, name: `Week ${id - 100}`, unlock_at: null })),
  group_weights: { 1: 30, 2: 25, 3: 45 },
  items: [
    item("assignment:1", { due_at: at("2026-09-20"), module_ids: [101], class_stats: stats(2, 6, 8, 9, 10, 8) }),
    item("assignment:2", { due_at: at("2026-10-01"), module_ids: [102], class_stats: stats(1, 6, 7.5, 9, 10, 7.5) }),
    item("assignment:3", {
      name: "Midterm", type: "midterm", group_id: 2, group_name: "Midterm", weight: 25, points: 50, due_at: at("2026-10-20"), module_ids: [102],
      class_stats: stats(10, 30, 37, 42, 50, 36), study_candidate: true,
    }),
    item("assignment:4", { due_at: at("2026-11-01"), module_ids: [103], class_stats: stats(2, 5, 7, 8, 10, 6.5) }), // 0.9 -> 87.5th percentile
    item("assignment:5", { due_at: at("2026-11-10"), module_ids: [104], class_stats: null }), // statistics hidden
    item("assignment:6", { due_at: at("2026-11-20"), module_ids: [105], class_stats: stats(3, 5, 6, 8, 10, 5.5) }), // 0.5 -> 25th percentile
    item("assignment:7", { due_at: at("2026-12-15"), module_ids: [106], class_stats: stats(9, 9.5, 10, 10, 10, 9.9) }), // dated after now
    item("assignment:8", { due_at: at("2026-12-01"), module_ids: [107], class_stats: stats(2, 5, 7, 8, 10, 6.5) }), // not graded
    FINAL,
  ],
};
const submissions: Submission[] = [
  sub("assignment:1", 0.8, "2026-09-20"),
  sub("assignment:2", 0.7, "2026-10-01"),
  sub("assignment:3", 0.74, "2026-10-20"),
  sub("assignment:4", 0.9, "2026-11-01"),
  sub("assignment:5", 0.6, "2026-11-10"),
  sub("assignment:6", 0.5, "2026-11-20"),
  sub("assignment:7", 1.0, "2026-12-15"), // a future-dated grade: must be ignored
];
const NOW = at("2026-12-03");
const settings: GradeSettings = { target: 76, studySoFar: "med", coverageWeights: { 103: 2 } };
const build = (o: Partial<GradeSettings> = {}, c: CourseCache = course, subs: Submission[] = submissions, exam: Item = FINAL, now = NOW) =>
  buildGradeQuery(c, subs, exam, now, cpts, { ...settings, ...o });

/**
 * The same student as a Python persona: produced once by a throwaway script that built
 * bsp_eval.personas.Course("MATH 100", exam_in_days=7, K=5, w=0.45, target=0.76,
 * coursework_score=(s*(0.8+0.7+0.9+0.6+0.5) + 0.25*0.74)/G with s = 0.3*10/70 and G = 5*s + 0.25,
 * graded_weight=G, mastery=("high", None, "low", None, None), difficulty=("med", None, "hard", None, None),
 * study_so_far="med", coverage=(2, 1, 1, 1, 1)), passed it through bsp_eval.demo.pipeline.grade_evidence and
 * bsp_eval.decision.apply_bounds (None), and ran p_final_at_least(build_grade_network(cpts, 5, 0.45, [2, 1, 1, 1, 1],
 * "MATH 100"), evidence, h, 76) in pgmpy for h = 0..5 on the committed priors/tables/cpts-v3.json.
 */
const PY_EVIDENCE = {
  days_left: "d3_7", coursework_pct: "72-75", course_difficulty: "hard", study_so_far: "med",
  mastery_1: "high", mastery_3: "low", module_difficulty_1: "med", module_difficulty_3: "hard",
};
const PY_P = [0.3405821378925856, 0.35212286568215095, 0.3712787661536622, 0.38468789648372015, 0.3879968502437396, 0.3879968502437396];

describe("end to end: a Canvas course -> buildGradeQuery -> queryFinal agrees with the same student through pgmpy", () => {
  it("the evidence, K, w, coverage and course equal the Python persona's", () => {
    const r = build();
    expect(r.bound).toBeNull();
    expect(r.query).toEqual({ K: 5, w: 0.45, coverage: [2, 1, 1, 1, 1], course: "MATH 100", evidence: PY_EVIDENCE });
  });

  it("queryFinal gives a valid 11-bin distribution for each of the six hours values", () => {
    const q = build().query!;
    for (const h of HOURS) {
      const dist = queryFinal(cpts, q, h);
      expect(dist).toHaveLength(11);
      for (const p of dist) expect(p).toBeGreaterThanOrEqual(0);
      expect(dist.reduce((a, b) => a + b, 0)).toBeCloseTo(1, 12);
    }
  });

  it("P(final >= 76) for hours 0 to 5 matches pgmpy within 1e-9", () => {
    const q = build().query!;
    HOURS.forEach((h) => expect(Math.abs(pFinalAtLeast(cpts, q, h, 76) - PY_P[h])).toBeLessThan(1e-9));
  });
});

describe("mastery evidence for module i is the third of the student's class percentile on that module's graded items; ungraded modules are left unobserved", () => {
  it("modules 103 and 105 are graded with visible statistics: 87.5th percentile is high, 25th is low", () => {
    const ev = build().query!.evidence;
    expect(ev.mastery_1).toBe("high");
    expect(ev.mastery_3).toBe("low");
  });

  it("an ungraded module (107) and a graded module whose statistics are hidden (104) are unobserved, with a note for the hidden one", () => {
    const r = build();
    expect(r.query!.evidence).not.toHaveProperty("mastery_5");
    expect(r.query!.evidence).not.toHaveProperty("mastery_2");
    expect(r.notes).toContain("Class statistics are hidden for 1 graded module on this exam, so mastery there is predicted.");
  });

  it("the cut between thirds is the class percentile 1/3 and 2/3, and several items in a module are averaged by weight", () => {
    const level = (score: number) => {
      const subs = submissions.map((s) => (s.item_id === "assignment:6" ? { ...s, score } : s));
      return build({}, course, subs).query!.evidence.mastery_3;
    };
    // stats (3, 5, 6, 8, 10) of 10 points: 0.5 is the 25th percentile, 0.6 the 50th, 0.8 the 75th
    expect(level(0.5)).toBe("low");
    expect(level(0.6)).toBe("med");
    expect(level(0.8)).toBe("high");
    // Module 105 also holds the 0.9 (87.5th percentile), same weight as the 0.5 (25th): mean 56.25th -> med
    const both = { ...course, items: course.items.map((i) => (i.item_id === "assignment:4" ? { ...i, module_ids: [105] } : i)) };
    expect(build({}, both).query!.evidence.mastery_3).toBe("med");
  });
});

describe("module difficulty is observed only when a graded item has visible class statistics", () => {
  it("class mean vs course mean of the same item type: 65 vs 68.75 is med, 55 vs 68.75 is hard; hidden or ungraded is unobserved", () => {
    const ev = build().query!.evidence;
    expect(ev.module_difficulty_1).toBe("med");
    expect(ev.module_difficulty_3).toBe("hard");
    for (const i of [2, 4, 5]) expect(ev).not.toHaveProperty(`module_difficulty_${i}`);
  });

  it("the v2 cut reused by conceptDifficulty is MODULE_DIFFICULTY_POINTS", () => {
    expect(DIFFICULTY_CUT).toBe(MODULE_DIFFICULTY_POINTS);
    expect(cpts.cut_points.module_difficulty_points).toBe(MODULE_DIFFICULTY_POINTS);
  });
});

describe("course difficulty and the course's linking table are chosen by course code, with the pooled default when the course is not in the file", () => {
  it("MATH_O 100 reads MATH 100's course difficulty and its own linking table", () => {
    const q = build().query!;
    expect(q.evidence.course_difficulty).toBe(cpts.courses["MATH 100"].course_difficulty);
    expect(q.course).toBe("MATH 100");
    expect(queryFinal(cpts, q, 3)).not.toEqual(queryFinal(cpts, { ...q, course: null }, 3));
  });

  it("a course not in the file leaves course difficulty unobserved, uses the pooled linking table and says so", () => {
    const r = build({}, { ...course, course_code: "ZZZZ 999 001 2026W1" });
    expect(r.query!.evidence).not.toHaveProperty("course_difficulty");
    expect(queryFinal(cpts, r.query!, 3)).toEqual(queryFinal(cpts, { ...r.query!, course: null }, 3));
    expect(r.notes).toContain("ZZZZ 999 001 2026W1 is not in the UBC Grades file: course difficulty is predicted and the pooled grade table is used.");
  });

  it("a course in the courses block without its own linking table gets its difficulty and the pooled table", () => {
    const code = Object.keys(cpts.courses).find((k) => !Object.hasOwn(cpts.tables.exam_pct.by_course!, k))!;
    const q = build({}, { ...course, course_code: code }).query!;
    expect(q.evidence.course_difficulty).toBe(cpts.courses[code].course_difficulty);
    expect(queryFinal(cpts, q, 3)).toEqual(queryFinal(cpts, { ...q, course: null }, 3));
  });

  it("course codes: plain and Okanagan sections are looked up, Vancouver sections and odd codes are not", () => {
    expect(courseKey("MATH 100")).toBe("MATH 100");
    expect(courseKey("COSC_O 111 001 2026W1")).toBe("COSC 111");
    expect(courseKey("MATH_V 100 101 2026W1")).toBeNull();
    expect(courseKey("constructor")).toBeNull();
    expect(build({}, { ...course, course_code: "MATH_V 100 101 2026W1" }).query!.evidence).not.toHaveProperty("course_difficulty");
  });
});

describe("coursework % is the 11-bin evidence from the Canvas current grade excluding the exam; the exam weight w comes from the assignment group weights or manual entry", () => {
  it("the current grade 72.2% on graded work is the 72-75 bin", () => {
    expect(build().query!.evidence.coursework_pct).toBe("72-75");
  });

  it("a score already entered on the exam item itself is left out of coursework", () => {
    const withExam = [...submissions, { ...sub(FINAL.item_id, 0.1, "2026-11-30"), submitted_at: at("2026-11-30") }];
    expect(build({}, course, withExam)).toEqual(build());
  });

  it("bins match pct_bin in pipeline.py at the edges", () => {
    expect([0, 0.4999, 0.5, 0.62, 0.6399, 0.64, 0.8999, 0.9, 1, 1.2].map(pctBin)).toEqual([
      "<50", "<50", "50-54", "60-63", "60-63", "64-67", "85-89", "90-100", "90-100", "90-100",
    ]);
  });

  // issue #250: one table of edge cases, shared with test_demo_pipeline.py (pct_bin), so the two languages cannot drift
  const edgeCases: { name: string; score: number; bin: string }[] = JSON.parse(readFileSync(new URL("shared/fixtures/pct-bin-edges.json", root), "utf8")).cases;
  it.each(edgeCases)("issue 250: pctBin matches the shared edge table: $name", ({ score, bin }) => {
    expect(pctBin(score)).toBe(bin);
  });

  it("issue 250: three items at 72% give the 72-75 bin though their weighted mean is 71.99999999999997", () => {
    const three = [1, 2, 3].map((n) => item(`assignment:t${n}`, { weight: 20, group_id: null, due_at: at("2026-11-01"), module_ids: [] }));
    const c = { ...course, items: [...three, FINAL] };
    const subs = three.map((i) => sub(i.item_id, 0.72, "2026-11-01"));
    expect(courseStanding(c.items, subs).c * 100).toBeLessThan(72); // the float error this guards against
    expect(build({}, c, subs).query!.evidence.coursework_pct).toBe("72-75");
  });

  it("w is the exam's assignment-group weight (45%), and a manual entry wins", () => {
    expect(build().query!.w).toBe(0.45);
    expect(build({ manualWeight: 30 }).query!.w).toBe(0.3);
  });

  it("an exam found only as a Canvas calendar event has no weight: no query until one is entered by hand", () => {
    const event: Item = { ...FINAL, item_id: "event:7", group_id: null, group_name: null, weight: null, points: null, from_event: true };
    const c = { ...course, items: course.items.map((i) => (i === FINAL ? event : i)) };
    const r = build({}, c, submissions, event);
    expect(r.query).toBeNull();
    expect(r.notes).toEqual(["The share of the course grade for Final exam is unknown; enter it by hand."]);
    expect(build({ manualWeight: 40 }, c, submissions, event).query!.w).toBe(0.4);
  });

  it("with nothing graded before now there is no current grade: no query, with the reason", () => {
    const r = build({}, course, []);
    expect(r.query).toBeNull();
    expect(r.notes).toEqual(["No graded coursework dated before today, so there is no current grade to plan from."]);
  });
});

describe("targets already locked in or unreachable get P = 1 or 0 with the reason before inference runs (invariant 5g)", () => {
  it("a target of 90% is out of reach: P = 0, the reason, and no query", () => {
    const r = build({ target: 90 });
    expect(r.query).toBeNull();
    expect(r.bound).toMatchObject({ p: 0, reason: "out of reach", target: 0.9 });
    expect(r.notes).toEqual(["Target 90% is out of reach: 72.2% on the 46.4% graded so far, with full marks on the rest, gives at most 87.1%."]);
  });

  it("issue 250: a best case of 89.6% is shown as 89.6%, not rounded up to 90% beside 'Target 90% is out of reach'", () => {
    const graded = item("assignment:half", { weight: 50, group_id: null, due_at: at("2026-11-01"), module_ids: [] });
    const c = { ...course, items: [graded, FINAL] };
    const r = build({ target: 90 }, c, [sub("assignment:half", 0.792, "2026-11-01")]);
    expect(r.notes).toEqual(["Target 90% is out of reach: 79.2% on the 50.0% graded so far, with full marks on the rest, gives at most 89.6%."]);
    expect(r.notes.join(" ")).not.toMatch(/you will/i);
  });

  it("a target already locked in: P = 1, the reason, and no query, even before the exam's modules or weight are checked", () => {
    const big = item("assignment:big", { weight: 60, group_id: null, due_at: at("2026-11-01"), module_ids: [] });
    const c = { ...course, modules: [], items: [big, { ...FINAL, weight: null }] };
    const r = build({ target: 50 }, c, [sub("assignment:big", 0.9, "2026-11-01")]);
    expect(r.query).toBeNull();
    expect(r.bound).toMatchObject({ p: 1, reason: "already locked in", target: 0.5 });
    expect(r.notes).toEqual(["Target 50% is already locked in: 90.0% on the 60.0% of the course graded so far keeps the final at or above it."]);
  });

  it("a target between the bounds gets a query and no bound", () => {
    expect(build({ target: 76 }).bound).toBeNull();
  });
});

describe("only data dated before now is used as evidence; a test with a future-dated grade shows it is ignored", () => {
  it("the grade on module 106's item, dated Dec 15, changes nothing on Dec 3", () => {
    const without = submissions.filter((s) => s.item_id !== "assignment:7");
    expect(build()).toEqual(build({}, course, without));
    expect(build().query!.evidence).not.toHaveProperty("mastery_4");
  });

  it("the same grade counts once its date has passed: module 106 becomes high and easy, and the course mean moves", () => {
    const later = { ...course, items: course.items.map((i) => (i === FINAL ? { ...i, due_at: at("2026-12-20") } : i)) };
    const ev = build({}, later, submissions, later.items.at(-1)!, at("2026-12-16")).query!.evidence;
    expect(ev.mastery_4).toBe("high");
    expect(ev.module_difficulty_4).toBe("easy");
    expect(ev.module_difficulty_1).toBe("hard"); // 65 vs (80 + 75 + 65 + 55 + 99) / 5 = 74.8
  });

  it("a grade submitted after now is ignored even on an item due before now", () => {
    const late = submissions.map((s) => (s.item_id === "assignment:4" ? { ...s, submitted_at: at("2026-12-05") } : s));
    expect(build({}, course, late).query!.evidence).not.toHaveProperty("mastery_1");
  });
});

describe("K and the covered modules go through checkExamModules, also for exams found in Canvas", () => {
  it("a Canvas exam covering 2 modules is refused with the message", () => {
    const c = { ...course, items: course.items.map((i) => (i === FINAL ? { ...i, covered_modules: [106, 107] } : i)) };
    const r = build({}, c, submissions, c.items.at(-1)!);
    expect(r.query).toBeNull();
    expect(r.notes).toEqual(["An exam needs at least 3 modules; 2 chosen. Choose at least 3."]);
  });

  it("a Canvas exam covering 10 modules is capped at the 8 most recent, with the message", () => {
    const modules = Array.from({ length: 10 }, (_, i) => ({ id: 201 + i, name: `M${i}`, unlock_at: null }));
    const exam = { ...FINAL, module_ids: [] };
    const c = { ...course, modules, items: [...course.items.filter((i) => i.type !== "midterm" && i !== FINAL), exam] };
    const r = build({}, c, submissions, exam);
    expect(r.query!.K).toBe(8);
    expect(r.notes).toContain("Only 8 modules count per exam; kept the 8 most recently released and left out 2.");
  });

  it("the student's override decides the modules", () => {
    const r = build({ coverageOverride: { item_id: FINAL.item_id, module_ids: [101, 102, 103], confirmed: true }, coverageWeights: undefined });
    expect(r.query!.K).toBe(3);
    expect(r.query!.evidence.mastery_1).toBe("med"); // module 101: 0.8 on stats (2, 6, 8, 9, 10) is the 50th percentile
  });
});

describe("coverage weights are whole numbers or null", () => {
  it("omitted weights give null (equal), whole numbers pass, a fraction or all zeros fall back to null with a note", () => {
    expect(build({ coverageWeights: undefined }).query!.coverage).toBeNull();
    expect(build({ coverageWeights: { 104: 3 } }).query!.coverage).toEqual([1, 3, 1, 1, 1]);
    const frac = build({ coverageWeights: { 104: 1.5 } });
    expect(frac.query!.coverage).toBeNull();
    expect(frac.notes).toContain("Coverage weights must be whole numbers, not all 0; the modules are weighted equally.");
    expect(build({ coverageWeights: { 103: 0, 104: 0, 105: 0, 106: 0, 107: 0 } }).query!.coverage).toBeNull();
  });
});

describe("days left, study so far and the exam date", () => {
  it("days left counts from the planned day; an exam on or before it, or with no date, is not planned", () => {
    expect(build().query!.evidence.days_left).toBe("d3_7");
    expect(build({ planned: at("2026-12-08") }).query!.evidence.days_left).toBe("le2");
    expect(build({ planned: at("2026-12-10") }).notes).toEqual(["Final exam is on or before the planned day, so it is not planned."]);
    const undated = { ...FINAL, due_at: null };
    expect(build({}, { ...course, items: course.items.map((i) => (i === FINAL ? undated : i)) }, submissions, undated).notes).toEqual([
      "Final exam has no date yet; add one to plan for it.",
    ]);
  });

  it("study so far is the caller's level, or unobserved when null", () => {
    expect(build({ studySoFar: "high" }).query!.evidence.study_so_far).toBe("high");
    expect(build({ studySoFar: null }).query!.evidence).not.toHaveProperty("study_so_far");
  });

  it("no note says 'you will' (rule 6)", () => {
    for (const target of [50, 76, 90]) for (const n of build({ target }).notes) expect(n).not.toMatch(/you will/i);
  });
});

describe("stress evidence: load windows from deadlineCount with W and the cut points from cpts-v3.json, and a tap only when dated today", () => {
  const other: CourseCache = {
    ...course, canvas_course_id: 2, course_code: "CHEM 121",
    items: [
      item("b:1", { due_at: at("2026-12-03"), points: 5 }),
      item("b:2", { due_at: at("2026-12-06"), points: 5 }),
      item("b:3", { due_at: at("2026-12-04"), points: 0 }), // worth no points: not a deadline
    ],
  };
  const withW = (W: number) => ({ cut_points: { ...cpts.cut_points, load_deadlines_window_days: W } });

  it("W = 3: one deadline in [Dec 3, Dec 5] and one in [Dec 4, Dec 6] are both med; the nearest exam sets days left", () => {
    expect(buildStressEvidence([course, other], [FINAL.due_at!, at("2026-12-05")], NOW, cpts, null)).toEqual({
      days_left: "le2", load_now: "med", base_load_tomorrow: "med",
    });
  });

  it("W is read from the file: W = 1 and W = 5 change the counts", () => {
    expect(buildStressEvidence([course, other], [FINAL.due_at!], NOW, withW(1), null)).toMatchObject({ load_now: "med", base_load_tomorrow: "low" });
    expect(buildStressEvidence([course, other], [FINAL.due_at!], NOW, withW(5), null)).toMatchObject({ load_now: "high", base_load_tomorrow: "med" });
  });

  it("the cut points are read from the file", () => {
    const cuts = { cut_points: { ...cpts.cut_points, load: { low_max: 1, med_max: 2 } } };
    expect(buildStressEvidence([course, other], [FINAL.due_at!], NOW, cuts, null)).toMatchObject({ load_now: "low", base_load_tomorrow: "low" });
  });

  it("a tap dated today is evidence; one from yesterday or later than now is not", () => {
    const ev = (tapAt: string) => buildStressEvidence([course], [FINAL.due_at!], NOW, cpts, { level: "high", at: tapAt });
    expect(ev("2026-12-03T18:00:00Z")).toHaveProperty("stress_now", "high");
    expect(ev("2026-12-02T20:00:00Z")).not.toHaveProperty("stress_now");
    expect(ev("2026-12-03T21:00:00Z")).not.toHaveProperty("stress_now");
  });

  it("with no exam after the planned day there is nothing to plan: null", () => {
    expect(buildStressEvidence([course], [at("2026-12-03"), at("2026-11-01")], NOW, cpts, null)).toBeNull();
  });
});
