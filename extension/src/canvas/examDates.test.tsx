import "fake-indexeddb/auto";
import { readFileSync, readdirSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { renderToStaticMarkup } from "react-dom/server";
import { AddExam } from "../ui/AddExam";
import { createCanvasClient } from "./client";
import { loadCanvas, type CourseCache, type Item } from "./load";
import { clearCorrection, correctDate } from "./examDates";
import { submitExam } from "./submitExam";
import { openDb, stores } from "../storage/db";
import { isExamTitle } from "./examEvents";

const BASE = "https://canvas.ubc.ca/api/v1";
const EVENTS = "/calendar_events?context_codes[]=course_1&all_events=true&per_page=100";

const fixtures = (events: unknown[], examDue: string | null = "2026-10-10T17:00:00Z"): Record<string, unknown> => ({
  [EVENTS]: events,
  "/courses?enrollment_state=active&include[]=term&include[]=teachers&include[]=syllabus_body&per_page=100": [{ id: 1, course_code: "STAT 230" }],
  "/courses/1/modules?include[]=items&per_page=100": [1, 2, 3, 4].map((n) => ({ id: n, name: `Module ${n}`, items: [] })),
  "/courses/1/assignment_groups?per_page=100": [
    { id: 5, name: "Assignments", group_weight: 20 },
    { id: 6, name: "Midterms", group_weight: 30 },
    { id: 7, name: "Final exam", group_weight: 50 },
  ],
  "/courses/1/assignments?include[]=submission&include[]=score_statistics&per_page=100": [
    { id: 100, name: "HW1", due_at: "2026-09-10T12:00:00Z", assignment_group_id: 5, points_possible: 10 },
    { id: 101, name: "Midterm 1", due_at: examDue, assignment_group_id: 6, points_possible: 100 },
    { id: 102, name: "Midterm 2", due_at: null, assignment_group_id: 6, points_possible: 100 },
  ],
});

/** Runs the loader against fixtures; returns every request made and the stored course. `prior` is the course already stored. */
async function load(fx: Record<string, unknown>, prior?: CourseCache) {
  const calls: { url: string; method?: string }[] = [];
  const fetchFn = (async (url: string, init?: RequestInit) => {
    calls.push({ url, method: init?.method });
    return new Response(JSON.stringify(fx[url.replace(BASE, "")] ?? []));
  }) as unknown as typeof fetch;
  const saved: CourseCache[] = [];
  await loadCanvas(createCanvasClient({ fetchFn }), {
    putCourse: async (c) => void saved.push(c),
    getCourse: async () => prior,
    putSubmission: async () => {},
  });
  return { calls, course: saved[0] };
}

const item = (o: Partial<Item>): Item => ({
  item_id: "assignment:1", name: "Midterm", type: "exam", due_at: null, group_id: null, group_name: null, weight: null, weight_is_fallback: false,
  study_candidate: true, points: 50, module_ids: [], class_stats: null, ...o,
});
const course = (items: Item[]): CourseCache => ({
  canvas_course_id: 1, course_code: "STAT 230", term: null, instructor: null, events: null, syllabus: null, announcements: null,
  modules: [1, 2, 3, 4, 5].map((n) => ({ id: n, name: `Module ${n}` })), items,
});

describe("Exam dates from Canvas", () => {
  it("exam candidates are read from Canvas assignments and from Canvas calendar events with GET requests only", async () => {
    const events = [
      { id: 1, title: "Midterm 2", start_at: "2026-11-05T18:00:00Z" }, // dates the undated assignment
      { id: 2, title: "Final Exam", start_at: "2026-12-12T18:00:00Z" }, // no assignment: a new candidate
      { id: 3, title: "Midterm 1", start_at: "2026-10-20T18:00:00Z" }, // assignment already dated: Canvas date wins
      { id: 4, title: "Midterm review session", start_at: "2026-11-03T18:00:00Z" }, // not an exam
      { id: 5, title: "Guest lecture", start_at: "2026-11-04T18:00:00Z" },
    ];
    const { calls, course: c } = await load(fixtures(events));
    expect(calls.some((x) => x.url.includes("/calendar_events?context_codes[]=course_1"))).toBe(true);
    expect(calls.length).toBeGreaterThan(0);
    expect(calls.every((x) => x.method === "GET" && x.url.startsWith(BASE + "/"))).toBe(true);
    const by = (name: string) => c.items.find((i) => i.name === name)!;
    expect(by("Midterm 1")).toMatchObject({ due_at: "2026-10-10T17:00:00Z" });
    expect(by("Midterm 2")).toMatchObject({ due_at: "2026-11-05T18:00:00Z", from_event: true, study_candidate: true });
    expect(by("Final Exam")).toMatchObject({ item_id: "event:2", type: "exam", due_at: "2026-12-12T18:00:00Z", group_id: null, group_name: null, study_candidate: true, weight: null, from_event: true });
    expect(c.items.map((i) => i.name)).not.toContain("Midterm review session");
    expect(c.items.map((i) => i.name)).not.toContain("Guest lecture");
    // the group weight still sums: Midterms 30 across Midterm 1 and 2
    expect(by("Midterm 1").weight! + by("Midterm 2").weight!).toBeCloseTo(30);
  });

  it("an event worded differently from its dated exam assignment changes no weight and lists the exam once", async () => {
    const A = "/courses/1/assignments?include[]=submission&include[]=score_statistics&per_page=100";
    const groups = [{ id: 6, name: "Midterm", group_weight: 30 }, { id: 7, name: "Final exam", group_weight: 50 }];
    const assignments = [
      { id: 101, name: "Midterm 1", due_at: "2026-10-10T12:00:00Z", assignment_group_id: 6, points_possible: 100 },
      { id: 102, name: "Final Exam", due_at: "2026-12-10T12:00:00Z", assignment_group_id: 7, points_possible: 100 },
    ];
    const withGroups = (events: unknown[]) => ({ ...fixtures(events), [A]: assignments, "/courses/1/assignment_groups?per_page=100": groups });
    const weights = (c: CourseCache) => c.items.filter((i) => i.item_id.startsWith("assignment:")).map((i) => [i.name, i.weight]);
    const plain = (await load(withGroups([]))).course;
    expect(weights(plain)).toEqual([["Midterm 1", 30], ["Final Exam", 50]]);
    const events = [
      { id: 1, title: "Midterm 1 (in class)", start_at: "2026-10-10T12:15:00Z" },
      { id: 2, title: "Final Examination", start_at: "2026-12-10T12:15:00Z" },
    ];
    const c = (await load(withGroups(events))).course;
    expect(weights(c)).toEqual([["Midterm 1", 30], ["Final Exam", 50]]);
    expect(c.items.filter((i) => i.study_candidate).map((i) => i.name)).toEqual(["Midterm 1", "Final Exam"]);
    expect(c.items.some((i) => i.from_event)).toBe(false);
  });

  it("an event-only exam on a day with no assignment is listed once with weight null and moves no other weight", async () => {
    const fx = { ...fixtures([{ id: 7, title: "Final Examination", start_at: "2026-12-12T18:00:00Z" }, { id: 8, title: "Final Examination", start_at: "2026-12-12T18:00:00Z" }]) };
    const plain = (await load({ ...fx, [EVENTS]: [] })).course;
    const c = (await load(fx)).course;
    expect(c.items.filter((i) => i.from_event)).toEqual([expect.objectContaining({ item_id: "event:7", weight: null, group_id: null, study_candidate: true })]);
    const w = (x: CourseCache) => x.items.filter((i) => !i.from_event).map((i) => [i.item_id, i.weight]);
    expect(w(c)).toEqual(w(plain));
  });

  it("the student can correct the date of an exam found in Canvas; the correction wins until they clear it", async () => {
    const fx = fixtures([{ id: 2, title: "Final Exam", start_at: "2026-12-12T18:00:00Z" }]);
    const first = (await load(fx)).course;
    const fixed = correctDate(correctDate(first, "assignment:101", "2026-10-15"), "event:2", "2026-12-14");
    const m1 = fixed.items.find((i) => i.item_id === "assignment:101")!;
    expect(new Date(m1.due_at!).toLocaleDateString("en-CA")).toBe("2026-10-15");
    expect(m1).toMatchObject({ canvas_due_at: "2026-10-10T17:00:00Z" });
    // correcting twice keeps the first Canvas date
    expect(correctDate(fixed, "assignment:101", "2026-10-16").items.find((i) => i.item_id === "assignment:101")!.canvas_due_at).toBe("2026-10-10T17:00:00Z");

    // Canvas reload, with a new Canvas date: the correction still wins; Canvas's new date is remembered
    const reloaded = (await load(fixtures([{ id: 2, title: "Final Exam", start_at: "2026-12-13T18:00:00Z" }], "2026-10-11T17:00:00Z"), fixed)).course;
    const r1 = reloaded.items.find((i) => i.item_id === "assignment:101")!;
    expect(r1.due_at).toBe(m1.due_at);
    expect(r1).toMatchObject({ due_override: m1.due_at, canvas_due_at: "2026-10-11T17:00:00Z" });
    expect(new Date(reloaded.items.find((i) => i.item_id === "event:2")!.due_at!).toLocaleDateString("en-CA")).toBe("2026-12-14");

    // cleared: Canvas's date applies again, now and after the next reload
    const cleared = clearCorrection(reloaded, "assignment:101");
    expect(cleared.items.find((i) => i.item_id === "assignment:101")).toMatchObject({ due_at: "2026-10-11T17:00:00Z" });
    expect(cleared.items.find((i) => i.item_id === "assignment:101")!.due_override).toBeUndefined();
    const again = (await load(fixtures([], "2026-10-12T17:00:00Z"), cleared)).course;
    expect(again.items.find((i) => i.item_id === "assignment:101")!.due_at).toBe("2026-10-12T17:00:00Z");
    // an exam Canvas never dated returns to undated
    const undated = clearCorrection(correctDate(first, "assignment:102", "2026-11-01"), "assignment:102");
    expect(undated.items.find((i) => i.item_id === "assignment:102")!.due_at).toBeNull();
  });

  it("the popup offers Correct date for exams found in Canvas and Clear correction once corrected", () => {
    const c = course([item({})]);
    const html = renderToStaticMarkup(<AddExam course={c} onChange={() => {}} />);
    expect(html).toContain("Correct date");
    expect(html).not.toContain("Clear correction");
    const html2 = renderToStaticMarkup(<AddExam course={correctDate(c, "assignment:1", "2026-11-01")} onChange={() => {}} />);
    expect(html2).toContain("Clear correction");
    expect(html2).toContain("date corrected by you");
  });
});

describe("Adding an exam by hand", () => {
  it("the student can add an exam with a course, a date and the modules it covers (3 to 8), stored locally", async () => {
    const r = submitExam(course([]), { title: "Final Exam", day: "2026-12-12", modules: [1, 2, 3, 4] }, null, "x");
    expect(r.message).toBeUndefined();
    const added = r.course!.items.at(-1)!;
    expect(added).toMatchObject({ item_id: "user:x", added_by_you: true, covered_modules: [1, 2, 3, 4] });
    expect(new Date(added.due_at!).toLocaleDateString("en-CA")).toBe("2026-12-12");
    // stored in the browser's own IndexedDB and read back
    const s = stores(await openDb("exam-entry-test"));
    await s.course_cache.put(r.course!);
    expect((await s.course_cache.get(1))!.items.at(-1)).toMatchObject({ item_id: "user:x", covered_modules: [1, 2, 3, 4] });
  });

  it("an exam with fewer than 3 modules is rejected with a message and nothing is added", () => {
    const c = course([]);
    const r = submitExam(c, { title: "Final Exam", day: "2026-12-12", modules: [1, 2] });
    expect(r.course).toBeNull();
    expect(r.message).toMatch(/at least 3 modules/);
    expect(c.items).toHaveLength(0);
    // the default modules (everything released since the previous exam) are checked the same way
    const two = { ...c, modules: c.modules.slice(0, 2) };
    expect(submitExam(two, { title: "Final Exam", day: "2026-12-12" }).course).toBeNull();
    expect(submitExam(c, { title: "Final Exam", day: "2026-12-12" }).course).not.toBeNull(); // 5 modules released
  });

  it("an exam with more than 8 modules is capped at the 8 most recently released, with a message", () => {
    const many = { ...course([]), modules: Array.from({ length: 10 }, (_, i) => ({ id: i + 1, name: `M${i + 1}` })) };
    const r = submitExam(many, { title: "Final Exam", day: "2026-12-12", modules: many.modules.map((m) => m.id) });
    expect(r.course!.items.at(-1)!.covered_modules).toEqual([3, 4, 5, 6, 7, 8, 9, 10]);
    expect(r.message).toMatch(/8 most recently released/);
    // quizzes and projects are not checked
    expect(submitExam(many, { title: "Quiz 1", day: "2026-11-01", kind: "quiz", modules: [1] }).course).not.toBeNull();
  });
});

describe("Canvas stays read-only", () => {
  it("no POST, PUT, PATCH or DELETE to Canvas is added", () => {
    // the same pattern CI greps for
    const bad = /method:\s*['"](POST|PUT|PATCH|DELETE)['"]/;
    const dir = new URL("./", import.meta.url);
    for (const f of readdirSync(dir).filter((n) => /\.tsx?$/.test(n) && !n.includes(".test."))) {
      expect(bad.test(readFileSync(new URL(f, dir), "utf8")), f).toBe(false);
    }
  });
});

describe("Exam titles in calendar events", () => {
  const accepted = ["Midterm 1", "Final Exam", "MATH 100 Final Examination", "Test 1", "Final Exam Session A"];
  const rejected = [
    "Midterm review session", "Quiz 3", "Exam viewing", "Final project presentation", "Finalize group",
    "Examples class", "Exam 1 Solutions Posted", "Exam Accommodations",
  ];
  it.each(accepted)("accepts %s", (t) => expect(isExamTitle(t)).toBe(true));
  it.each(rejected)("rejects %s", (t) => expect(isExamTitle(t)).toBe(false));
});
