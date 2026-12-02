import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import type { ClassStats, CourseCache, Item, Submission } from "../../canvas/load";
import { DIFFICULTY_CUT } from "../evidence";
import { HOURS, MODULE_DIFFICULTY_POINTS } from "./constants";
import { buildGradeQuery, buildStressEvidence, courseKey, courseScoreCdf, type GradeSettings, moduleScore, pctBin } from "./evidence";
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
const PY_P = [0.3305852627954794, 0.3587989659173977, 0.37756185907296125, 0.3906958842818557, 0.3939369507067036, 0.3939369507067036];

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

describe("mastery evidence for module i is the third of the module score ranked against the whole course; ungraded modules are left unobserved", () => {
  // Course pool (non-exam, dated before now, statistics visible): assignments 1, 2, 4, 6 and 8; not the midterm (3),
  // not the hidden 5, not the future 7.
  it("modules 103 and 105 are graded with visible statistics: 0.9 is at 0.825 of the course mixture (high), 0.5 at 0.2275 (low)", () => {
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

  it("the cut between thirds is 1/3 and 2/3 of the course mixture, and several items in a module are averaged by weight", () => {
    const level = (score: number) => {
      const subs = submissions.map((s) => (s.item_id === "assignment:6" ? { ...s, score } : s));
      return build({}, course, subs).query!.evidence.mastery_3;
    };
    // mixture of the five pool CDFs: 0.5 -> 0.2275, 0.6 -> (0.25 + 0.25 + 0.375 + 0.5 + 0.375) / 5 = 0.35, 0.85 -> 0.746
    expect(level(0.5)).toBe("low");
    expect(level(0.6)).toBe("med");
    expect(level(0.85)).toBe("high");
    // Module 105 also holds the 0.9, same weight as the 0.5: module score 0.7 -> 0.4833 of the course mixture -> med
    const both = { ...course, items: course.items.map((i) => (i.item_id === "assignment:4" ? { ...i, module_ids: [105] } : i)) };
    expect(build({}, both).query!.evidence.mastery_3).toBe("med");
  });
});

// --- Issue #270: a hand-computed course. Three 10-point items, one per module, each with its own Canvas statistics. ---
const HAND_EXAM = item("assignment:30", { name: "Final", type: "exam", group_id: 3, group_name: "Final exam", weight: 45, points: 100, due_at: at("2026-12-10") });
const handItems = (hidden: string[] = []): Item[] => [
  item("assignment:20", { due_at: at("2026-10-01"), module_ids: [201], class_stats: stats(0, 4, 6, 8, 10, 6) }),
  item("assignment:21", { due_at: at("2026-10-15"), module_ids: [202], class_stats: stats(2, 5, 6, 7, 8, 6) }),
  item("assignment:22", { due_at: at("2026-11-01"), module_ids: [203], class_stats: stats(4, 6, 7, 9, 10, 7) }),
  HAND_EXAM,
].map((i) => (hidden.includes(i.item_id) ? { ...i, class_stats: null } : i));
const handCourse = (hidden: string[] = []): CourseCache => ({
  ...course, modules: [201, 202, 203].map((id) => ({ id, name: `Unit ${id - 200}`, unlock_at: null })), items: handItems(hidden),
});
const handSubs = [sub("assignment:20", 0.5, "2026-10-01"), sub("assignment:21", 0.7, "2026-10-15"), sub("assignment:22", 0.9, "2026-11-01")];
const handBuild = (hidden: string[] = []) =>
  build({ coverageOverride: { item_id: HAND_EXAM.item_id, module_ids: [201, 202, 203], confirmed: true }, coverageWeights: undefined }, handCourse(hidden), handSubs, HAND_EXAM);

describe("issue #270: the extension's mastery evidence ranks the module score against the whole course's score distribution", () => {
  it("the course distribution is the equal-weight mixture of the items' piecewise-linear CDFs through (min, q1, median, q3, max)", () => {
    const cdf = courseScoreCdf(handItems())!; // the exam has no statistics, so it is skipped
    // at 0.7: item 20 0.5 + (7 - 6) / (8 - 6) * 0.25 = 0.625; item 21 at its q3 0.75; item 22 at its median 0.5
    expect(cdf(0.7)).toBeCloseTo((0.625 + 0.75 + 0.5) / 3, 12);
    // at 0.5: 0.25 + (5 - 4) / (6 - 4) * 0.25 = 0.375; at its q1 0.25; (5 - 4) / (6 - 4) * 0.25 = 0.125
    expect(cdf(0.5)).toBeCloseTo((0.375 + 0.25 + 0.125) / 3, 12);
    // at 0.9: 0.75 + (9 - 8) / (10 - 8) * 0.25 = 0.875; above its max 1; at its q3 0.75
    expect(cdf(0.9)).toBeCloseTo((0.875 + 1 + 0.75) / 3, 12);
    expect(courseScoreCdf(handItems(["assignment:20", "assignment:21", "assignment:22"]))).toBeNull();
  });

  it("a hand-computed course: three graded items with given statistics give the expected third per module", () => {
    const r = handBuild();
    // 0.5 -> 0.25 (low; within its own item it would be 0.375, med); 0.7 -> 0.625 (med; within its item 0.75, high);
    // 0.9 -> 0.875 (high)
    expect(r.query!.evidence).toMatchObject({ mastery_1: "low", mastery_2: "med", mastery_3: "high" });
  });

  it("hidden statistics give unobserved: an item without statistics leaves its module unobserved and out of the course distribution", () => {
    const one = handBuild(["assignment:22"]);
    expect(one.query!.evidence).not.toHaveProperty("mastery_3");
    expect(one.notes).toContain("Class statistics are hidden for 1 graded module on this exam, so mastery there is predicted.");
    // without item 22 the course is items 20 and 21: 0.7 -> (0.625 + 0.75) / 2 = 0.6875, high
    expect(one.query!.evidence).toMatchObject({ mastery_1: "low", mastery_2: "high" });
  });

  it("hidden statistics give unobserved: a course with every item's statistics hidden observes no mastery", () => {
    const all = handBuild(["assignment:20", "assignment:21", "assignment:22"]);
    for (const i of [1, 2, 3]) expect(all.query!.evidence).not.toHaveProperty(`mastery_${i}`);
    expect(all.notes).toContain("Class statistics are hidden for 3 graded modules on this exam, so mastery there is predicted.");
  });

  it("raw scores never leave the course (5c): the query carries levels only, never a score or a percentile", () => {
    const q = handBuild().query!;
    for (const [k, v] of Object.entries(q.evidence)) expect(typeof v, k).toBe("string");
    expect(JSON.stringify(q)).not.toMatch(/0\.(5|7|9)\b|0\.625|0\.875/);
  });

  // An item whose statistics would move module 202 (0.7) from med to high if it joined the course pool:
  // (0, 1, 2, 3, 10) of 10 points puts 0.7 at 0.75 + 4 / 7 * 0.25 = 0.893, and (0.625 + 0.75 + 0.5 + 0.893) / 4 = 0.692.
  const outlier = (type: Item["type"]) =>
    item(`assignment:2${type === "exam" ? 5 : 6}`, { type, name: type, due_at: at("2026-10-20"), class_stats: stats(0, 1, 2, 3, 10, 3) });
  const withItem = (extra: Item) =>
    buildGradeQuery({ ...handCourse(), items: [...handItems(), extra] }, handSubs, HAND_EXAM, NOW, cpts, {
      ...settings, coverageOverride: { item_id: HAND_EXAM.item_id, module_ids: [201, 202, 203], confirmed: true }, coverageWeights: undefined,
    });

  it("an earlier exam or a midterm is not in the course pool: its statistics leave every level unchanged", () => {
    expect(withItem(outlier("exam")).query!.evidence.mastery_2).toBe("med");
    expect(withItem(outlier("midterm")).query!.evidence.mastery_2).toBe("med");
    // the same item as an assignment does join the pool, and moves 0.7 to 0.692 of the mixture: high
    expect(withItem(outlier("assignment")).query!.evidence.mastery_2).toBe("high");
  });

  it("the module score weights its items by their share of the course grade, unknown weights left out, all unknown equal", () => {
    const g = (score: number, weight: number | null) => ({ item: item("x", { weight }), score });
    expect(moduleScore([g(0.9, 3), g(0.5, 1)])).toBeCloseTo(0.8, 12); // (3 * 0.9 + 1 * 0.5) / 4, not the plain 0.7
    expect(moduleScore([g(0.9, 3), g(0.5, null)])).toBeCloseTo(0.9, 12);
    expect(moduleScore([g(0.9, null), g(0.5, null)])).toBeCloseTo(0.7, 12);
    expect(moduleScore([])).toBeNull();
  });

  it("buildGradeQuery ranks the weighted module score: weights 3 and 1 give a different third from an equal mean", () => {
    // Module 202 also holds item 24 (score 0.2, weight 1, statistics as item 21); item 21 gets weight 3.
    const items = handItems().map((i) => (i.item_id === "assignment:21" ? { ...i, weight: 3 } : i));
    items.push(item("assignment:24", { due_at: at("2026-10-16"), module_ids: [202], weight: 1, class_stats: stats(2, 5, 6, 7, 8, 6) }));
    const r = buildGradeQuery({ ...handCourse(), items }, [...handSubs, sub("assignment:24", 0.2, "2026-10-16")], HAND_EXAM, NOW, cpts, {
      ...settings, coverageOverride: { item_id: HAND_EXAM.item_id, module_ids: [201, 202, 203], confirmed: true }, coverageWeights: undefined,
    });
    // weighted 0.575 -> (0.46875 + 0.4375 + 0.21875 + 0.4375) / 4 = 0.391, med; an equal mean 0.45 would give 0.198, low
    expect(r.query!.evidence.mastery_2).toBe("med");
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
    // module 102: the 0.7 on assignment 2 (the midterm is not in the course pool) is at 0.4833 of the course mixture
    expect(r.query!.evidence.mastery_2).toBe("med");
    expect(r.query!.evidence.mastery_3).toBe("high"); // module 103: 0.9 is at 0.825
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

describe("Q33: fewer than 3 modules linked to an exam plan K = 3 equal-weight modules, none observed", () => {
  const NOT_FOUND = /not found in Canvas/;
  const withModules = (n: number): CourseCache => ({ ...course, modules: course.modules.slice(0, n) });

  it("Q33: a course with 0 Canvas modules and one with 2 both get a query with K = 3, equal weights and no module evidence, and a note says the modules were not found", () => {
    for (const n of [0, 2]) {
      const r = build({ coverageWeights: { 103: 2 } }, withModules(n));
      expect(r.query).not.toBeNull();
      expect(r.query).toMatchObject({ K: 3, w: 0.45, coverage: null, course: "MATH 100" });
      expect(Object.keys(r.query!.evidence).filter((k) => /^(mastery|module_difficulty)_/.test(k))).toEqual([]);
      expect(r.query!.evidence).toMatchObject({ days_left: "d3_7", coursework_pct: "72-75", study_so_far: "med" });
      expect(r.notes.join(" ")).toMatch(NOT_FOUND);
      expect(r.notes.join(" ")).not.toMatch(/Coverage weights/);
      HOURS.forEach((h) => expect(pFinalAtLeast(cpts, r.query!, h, 76)).toBeGreaterThan(0));
    }
  });

  it("Q33: a saved module choice still wins: the student's 4 modules give K = 4 with their evidence and no not-found note, and a saved choice of 2 is still refused", () => {
    const saved = (ids: number[]): CourseCache => ({ ...course, items: course.items.map((i) => (i === FINAL ? { ...i, covered_modules: ids } : i)) });
    const c4 = saved([103, 104, 105, 106]);
    const r = build({}, c4, submissions, c4.items.at(-1)!);
    expect(r.query!.K).toBe(4);
    expect(r.query!.evidence).toMatchObject({ mastery_1: "high", mastery_3: "low" });
    expect(r.notes.join(" ")).not.toMatch(NOT_FOUND);
    const c2 = saved([103, 104]);
    expect(build({}, c2, submissions, c2.items.at(-1)!)).toMatchObject({ query: null, notes: ["An exam needs at least 3 modules; 2 chosen. Choose at least 3."] });
    // The coverage override (storage) is a saved choice too.
    const o = build({ coverageOverride: { item_id: FINAL.item_id, module_ids: [103, 104], confirmed: true } }, withModules(0));
    expect(o.query).toBeNull();
  });
});

describe("Q30: an undated graded item is dated at its grading time", () => {
  const GRADED = "2026-11-02T15:00:00Z"; // assignment 4 is due Nov 1; graded the next day
  /** Assignment 4 without a due date (item and submission), graded at `gradedAt`. */
  const undated = (gradedAt: string | null | undefined): { c: CourseCache; subs: Submission[] } => ({
    c: { ...course, items: course.items.map((i) => (i.item_id === "assignment:4" ? { ...i, due_at: null } : i)) },
    subs: submissions.map((s) => (s.item_id === "assignment:4" ? { ...s, due_at: null, graded_at: gradedAt } : s)),
  });

  it("Q30: coursework %, mastery and difficulty use it as if it were dated at its grading time (same evidence as dated Nov 1)", () => {
    const { c, subs } = undated(GRADED);
    expect(build({}, c, subs).query).toEqual(build().query);
    expect(build({}, c, subs).query!.evidence.mastery_1).toBe("high"); // module 103 is graded only by assignment 4
  });

  it("Q30: the course pool counts it too: with it the pool has one more item, so another module's rank is read against it", () => {
    const { c, subs } = undated(GRADED);
    const pooled = (ids: string[]) => courseScoreCdf(course.items.filter((i) => ids.includes(i.item_id)))!;
    expect(pooled(["assignment:1", "assignment:2", "assignment:4", "assignment:6", "assignment:8"])(0.5)).not.toBe(
      pooled(["assignment:1", "assignment:2", "assignment:6", "assignment:8"])(0.5),
    );
    // The built query equals the one with the item dated, which ranks against the five-item pool.
    expect(build({}, c, subs).query!.evidence).toEqual(build().query!.evidence);
    // Without a grading time the pool loses it and the item is out of the evidence.
    const gone = undated(null);
    expect(build({}, gone.c, gone.subs).query!.evidence).not.toEqual(build().query!.evidence);
  });

  it("Q30: with no grading time either the item stays unused: no mastery for its module and a different query", () => {
    for (const none of [null, undefined]) {
      const { c, subs } = undated(none);
      const r = build({}, c, subs);
      expect(r.query!.evidence).not.toHaveProperty("mastery_1");
      expect(r.query!.evidence).not.toHaveProperty("module_difficulty_1");
      expect(r.query).not.toEqual(build().query);
    }
  });

  // The grading times around now (NOW is 2026-12-03T20:00:00Z): these must not count, and the second before must.
  const NOT_YET = [NOW, "2026-12-03T20:00:01Z", at("2026-12-04")];
  const JUST_BEFORE = "2026-12-03T19:59:59Z";

  it("Q30: no leakage (5b): a grading time at now, just after now or the day after does not reach coursework %, mastery or difficulty; just before now does", () => {
    const without4 = build({}, course, submissions.filter((s) => s.item_id !== "assignment:4")).query!.evidence;
    const dated = build().query!.evidence;
    expect(without4.coursework_pct).not.toBe(dated.coursework_pct); // so the coursework bin can tell the two apart
    for (const g of NOT_YET) {
      const { c, subs } = undated(g);
      const ev = build({}, c, subs).query!.evidence;
      expect(ev, g).toEqual(without4); // the whole evidence, coursework % included, is as if the item were not graded
      expect(ev.coursework_pct).toBe(without4.coursework_pct);
      expect(ev).not.toHaveProperty("mastery_1");
    }
    const { c, subs } = undated(JUST_BEFORE);
    expect(build({}, c, subs).query!.evidence).toEqual(dated);
  });

  it("Q30: no leakage (5b), the course pool alone: an undated item with statistics graded at or after now is not in the pool that mastery is ranked against, one graded just before now is", () => {
    // Assignment 8 (module 107), undated, with statistics that put every score at the bottom of the pool's mixture.
    const low = stats(0, 0.1, 0.2, 0.3, 0.4, 0.2);
    const pool = (g: string) => ({
      c: { ...course, items: course.items.map((i) => (i.item_id === "assignment:8" ? { ...i, due_at: null, class_stats: low } : i)) },
      subs: [...submissions, { ...sub("assignment:8", 0.5, "2026-12-01"), due_at: null, graded_at: g }],
    });
    for (const g of NOT_YET) {
      const { c, subs } = pool(g);
      const ev = build({}, c, subs).query!.evidence;
      expect(ev.mastery_3, g).toBe("low"); // ranked against assignments 1, 2, 4 and 6 only: 0.5 is at 0.222 of the mixture
      expect(ev).not.toHaveProperty("mastery_5"); // and the item's own score is not evidence for module 107
    }
    const { c, subs } = pool(JUST_BEFORE);
    const ev = build({}, c, subs).query!.evidence;
    expect(ev.mastery_3).toBe("med"); // with it in the pool 0.5 is at 0.3775 of the mixture
    expect(ev).toHaveProperty("mastery_5");
  });

  it("Q30: no leakage (5b): a grade submitted after now does not count even when its grading time is before now", () => {
    const { c, subs } = undated(GRADED);
    const late = subs.map((s) => (s.item_id === "assignment:4" ? { ...s, submitted_at: at("2026-12-05") } : s));
    expect(build({}, c, late).query!.evidence).not.toHaveProperty("mastery_1");
    // The grading time never overrides a due date: a dated item is dated by its due date.
    const future = submissions.map((s) => (s.item_id === "assignment:4" ? { ...s, graded_at: at("2026-12-20") } : s));
    expect(build({}, course, future).query!.evidence.mastery_1).toBe("high");
  });

  /** Every graded item undated and scored 5%, each graded at `gradedAt`: out of reach at the 76% target once they count. */
  const poor = (gradedAt: string | null) => {
    const ids = ["assignment:1", "assignment:2", "assignment:3", "assignment:4", "assignment:5", "assignment:6"];
    return {
      c: { ...course, items: course.items.map((i) => (ids.includes(i.item_id) ? { ...i, due_at: null } : i)) },
      subs: ids.map((id) => ({ ...sub(id, 0.05, "2026-09-20"), due_at: null, graded_at: gradedAt })),
    };
  };

  it("Q30: bounds use it: undated, poorly graded coursework puts the target out of reach once its grading time is known, and gives no bound or current grade without one", () => {
    const known = poor(GRADED);
    expect(build({}, known.c, known.subs).bound).toMatchObject({ p: 0, reason: "out of reach" });
    const unknown = poor(null);
    const r = build({}, unknown.c, unknown.subs);
    expect(r.bound).toBeNull();
    expect(r.query).toBeNull();
    expect(r.notes.join(" ")).toMatch(/No graded coursework/);
  });

  it("Q30: no leakage (5b) in bounds: grading times at or after now settle nothing, and one just before now does", () => {
    for (const g of NOT_YET) {
      const { c, subs } = poor(g);
      const r = build({}, c, subs);
      expect(r.bound, g).toBeNull();
      expect(r.query).toBeNull();
    }
    const { c, subs } = poor(JUST_BEFORE);
    expect(build({}, c, subs).bound).toMatchObject({ p: 0, reason: "out of reach" });
  });
});
