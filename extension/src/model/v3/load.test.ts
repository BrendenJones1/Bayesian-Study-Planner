// Issue #200: Load now and Base load tomorrow count deadlines, exams from every source included, each exam once.
import { existsSync, readdirSync, readFileSync } from "node:fs";
import path from "node:path";
import ts from "typescript";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { addExam, mergeAddedExams } from "../../canvas/addExam";
import { correctDate } from "../../canvas/examDates";
import { applyExamEvents } from "../../canvas/examEvents";
import type { CourseCache, Item } from "../../canvas/load";
import { buildStressEvidence } from "./evidence";
import { loadCount, loadDeadlines } from "./load";
import { bundledCptsV3, validateCptsV3 } from "./loadCpts";
import { loadCountExamsAsTwo } from "./loadSensitivity";

const cpts = bundledCptsV3();
const W = cpts.cut_points.load_deadlines_window_days;
/** The shipped cpts-v3.json with W replaced: the only way a W reaches the evidence builder. */
const fileWithW = (w: number) => {
  const raw = JSON.parse(readFileSync(new URL("../../../../priors/tables/cpts-v3.json", import.meta.url), "utf8"));
  raw.cut_points.load_deadlines_window_days = w;
  return validateCptsV3(raw);
};

/** An instant at a local wall-clock time in December 2026, in whatever zone the test runs in. Call inside a test. */
const local = (day: number, h: number, m = 0) => new Date(2026, 11, day, h, m).toISOString();
const item = (id: string, o: Partial<Item> = {}): Item => ({
  item_id: id, name: id, type: "assignment", due_at: null, group_id: null, group_name: null, weight: null, weight_is_fallback: false,
  study_candidate: false, points: 10, module_ids: [], class_stats: null, ...o,
});
const course = (items: Item[], id = 1): CourseCache => ({
  canvas_course_id: id, course_code: `MATH_O 10${id} 001 2026W1`, term: null, instructor: null, events: null, syllabus: null,
  announcements: null, modules: [], items,
});
/** A dated Canvas exam assignment, as canvas/load.ts stores one. */
const canvasExam = (id: string, name: string, due_at: string | null, o: Partial<Item> = {}) =>
  item(`assignment:${id}`, { name, type: "exam", due_at, points: 100, study_candidate: true, ...o });

const TZ0 = process.env.TZ;
beforeEach(() => {
  vi.useFakeTimers({ toFake: ["Date"] });
  vi.setSystemTime(new Date(2026, 11, 3, 12));
});
afterEach(() => {
  vi.useRealTimers();
  if (TZ0 === undefined) delete process.env.TZ;
  else process.env.TZ = TZ0;
});

/** Evidence for a plan made at the pinned clock; the far exam only makes the day plannable (days left). */
const stress = (courses: CourseCache[], file = cpts) => buildStressEvidence(courses, [local(20, 12)], new Date(), file, null);

describe.each(["UTC", "America/Vancouver"])("issue 200 load windows in local days (TZ=%s)", (tz) => {
  beforeEach(() => {
    process.env.TZ = tz;
  });

  it("runs in the zone it names", () => {
    expect(Intl.DateTimeFormat().resolvedOptions().timeZone).toBe(tz);
  });

  it("Load now counts Canvas deadlines dated in [today, today + W - 1], unweighted, with cut points 0 / 1 / 2+", () => {
    expect(W).toBe(3); // the window the dates below are laid out for; the W test below changes it
    const c = course([
      item("assignment:0", { due_at: local(2, 9), points: 10 }), // yesterday morning
      item("assignment:1", { due_at: local(2, 23, 55), points: 5 }), // yesterday, five minutes before midnight
      item("assignment:2", { due_at: local(3, 0, 0), points: 100 }), // today, at midnight: worth 100, counts 1
      item("assignment:3", { due_at: local(5, 23, 59), points: 1 }), // today + W - 1, last minute
      item("assignment:4", { due_at: local(6, 0, 0), points: 10 }), // today + W: outside
      item("assignment:5", { due_at: local(4, 12), points: 0 }), // worth no points and not an exam: not a deadline
      item("assignment:6", { due_at: null, points: 10 }), // undated
    ]);
    vi.setSystemTime(new Date(2026, 11, 3, 0, 5)); // five past local midnight: today is Dec 3
    const today = "2026-12-03";
    expect(loadCount([c], today, W)).toBe(2);
    expect(stress([c])).toMatchObject({ load_now: "high" });
    expect(stress([c], fileWithW(1))).toMatchObject({ load_now: "med" }); // today only: assignment 2
    vi.setSystemTime(new Date(2026, 11, 2, 23, 55)); // five to midnight the night before: today is Dec 2
    expect(loadCount([c], "2026-12-02", W)).toBe(3); // assignments 0, 1 and 2
    expect(stress([c], fileWithW(1))).toMatchObject({ load_now: "high" }); // Dec 2 only: assignments 0 and 1

    // Cut points 0 / 1 / 2+ from the file: 0 is low, 1 is med, 2 or more is high.
    vi.setSystemTime(new Date(2026, 11, 3, 12));
    const n = (k: number) => course(Array.from({ length: k }, (_, i) => item(`assignment:${i}`, { due_at: local(3, 18) })));
    expect([0, 1, 2, 3].map((k) => stress([n(k)])!.load_now)).toEqual(["low", "med", "high", "high"]);
  });

  it("Base load tomorrow counts the same window shifted one day, [tomorrow, tomorrow + W - 1], with the same W", () => {
    const c = course([
      item("assignment:1", { due_at: local(3, 23, 59) }), // today: Load now only
      item("assignment:2", { due_at: local(4, 0, 0) }), // tomorrow, at midnight
      item("assignment:3", { due_at: local(6, 23, 59) }), // tomorrow + W - 1
      item("assignment:4", { due_at: local(7, 0, 0) }), // tomorrow + W: outside
    ]);
    vi.setSystemTime(new Date(2026, 11, 3, 0, 5));
    expect(loadCount([c], "2026-12-04", W)).toBe(2);
    expect(stress([c])).toMatchObject({ load_now: "high", base_load_tomorrow: "high" });
    // The same W for both windows: at W = 1 Load now holds Dec 3 only and Base load tomorrow Dec 4 only.
    expect(stress([c], fileWithW(1))).toMatchObject({ load_now: "med", base_load_tomorrow: "med" });
    // Across local midnight: at 23:55 on Dec 3 tomorrow is Dec 4; ten minutes later it is Dec 5.
    vi.setSystemTime(new Date(2026, 11, 3, 23, 55));
    expect(stress([c], fileWithW(1))).toMatchObject({ load_now: "med", base_load_tomorrow: "med" });
    vi.setSystemTime(new Date(2026, 11, 4, 0, 5));
    expect(stress([c], fileWithW(1))).toMatchObject({ load_now: "med", base_load_tomorrow: "low" });
  });
});

describe("issue 200: exams count as deadlines whatever their source", () => {
  it("Exams count as deadlines: an exam from a Canvas assignment, even one worth no points", () => {
    for (const points of [0, null, 100]) {
      const c = course([canvasExam("9", "Final exam", local(4, 9), { points })]);
      expect(loadCount([c], "2026-12-03", W)).toBe(1);
      expect(stress([c])).toMatchObject({ load_now: "med", base_load_tomorrow: "med" });
    }
  });

  it("Exams count as deadlines: an exam found only as a Canvas calendar event", () => {
    const items = applyExamEvents([], [{ id: 7, title: "Midterm 2", start_at: local(4, 18) }]);
    expect(items).toMatchObject([{ item_id: "event:7", from_event: true, points: null }]);
    expect(loadCount([course(items)], "2026-12-03", W)).toBe(1);
    expect(stress([course(items)])).toMatchObject({ load_now: "med" });
  });

  it("Exams count as deadlines: an exam the student entered by hand", () => {
    const c = addExam(course([]), { title: "Final exam", day: "2026-12-04" }, "x");
    expect(c.items).toMatchObject([{ item_id: "user:x", added_by_you: true, points: null, type: "exam" }]);
    expect(loadCount([c], "2026-12-03", W)).toBe(1);
    expect(stress([c])).toMatchObject({ load_now: "med" });
  });
});

describe("issue 200: one exam, one deadline", () => {
  const days = (cs: CourseCache[]) => loadDeadlines(cs).map((d) => d.day);

  it("An exam and an assignment for the same item are counted once", () => {
    // A calendar event with the assignment's title dates it (the loader's rule): one item.
    const dated = applyExamEvents([canvasExam("9", "Final exam", null)], [{ id: 7, title: "Final exam", start_at: local(4, 9) }]);
    expect(dated).toHaveLength(1);
    expect(loadCount([course(dated)], "2026-12-03", W)).toBe(1);

    // An event-only exam on the assignment's day, under another title: once.
    const sameDay = course([
      canvasExam("9", "Final exam", local(4, 9)),
      item("event:7", { name: "MATH 100 Final Examination", type: "exam", due_at: local(4, 12), points: null, from_event: true }),
    ]);
    expect(loadCount([sameDay], "2026-12-03", W)).toBe(1);

    // An exam the student adds with the assignment's title, before the next Canvas load merges it: once, on the
    // Canvas date, the date the loader keeps (mergeAddedExams).
    const added = addExam(course([canvasExam("9", "Final exam", local(5, 9))]), { title: "Final Exam", day: "2026-12-04" }, "x");
    expect(added.items).toHaveLength(2);
    expect(days([added])).toEqual(["2026-12-05"]);
    expect(days([{ ...added, items: mergeAddedExams([added.items[0]], added.items) }])).toEqual(["2026-12-05"]);

    // A Canvas exam whose date the student corrected counts once, on the corrected date, even with an event-only
    // candidate still listed on the date Canvas gave.
    const corrected = correctDate(
      course([
        canvasExam("9", "Final exam", local(10, 9)),
        item("event:7", { name: "Final Examination", type: "exam", due_at: local(10, 12), points: null, from_event: true }),
      ]),
      "assignment:9",
      "2026-12-04",
    );
    expect(days([corrected])).toEqual(["2026-12-04"]);
    expect(stress([corrected])).toMatchObject({ load_now: "med" });

    // Not over-merged: two Canvas exams on one day, the same title in two courses, and an event with another title
    // on another day are separate deadlines.
    expect(loadCount([course([canvasExam("1", "Lab exam", local(4, 9)), canvasExam("2", "Written exam", local(4, 14))])], "2026-12-03", W)).toBe(2);
    expect(loadCount([course([canvasExam("1", "Final exam", local(4, 9))], 1), course([canvasExam("1", "Final exam", local(4, 9))], 2)], "2026-12-03", W)).toBe(2);
    const otherDay = course([
      canvasExam("9", "Final exam", local(4, 9)),
      item("event:7", { name: "Midterm 2", type: "midterm", due_at: local(5, 12), points: null, from_event: true }),
    ]);
    expect(loadCount([otherDay], "2026-12-03", W)).toBe(2);
  });
});

describe("issue 200: W comes from cpts-v3.json", () => {
  it("W is read from cpts-v3.json (cut_points.load_deadlines_window_days), never hard-coded; a test changes it", () => {
    // One exam from each source: today, today + 1 and today + 3.
    const c = addExam(
      course([
        canvasExam("9", "Final exam", local(3, 18)),
        ...applyExamEvents([], [{ id: 7, title: "Midterm 2", start_at: local(4, 18) }]),
      ]),
      { title: "Lab exam", day: "2026-12-06" },
      "x",
    );
    expect([1, 2, 3, 4].map((w) => loadCount([c], "2026-12-03", w))).toEqual([1, 2, 2, 3]);
    expect(stress([c], fileWithW(1))).toMatchObject({ load_now: "med", base_load_tomorrow: "med" });
    expect(stress([c], fileWithW(4))).toMatchObject({ load_now: "high", base_load_tomorrow: "high" });
    expect(stress([c], fileWithW(1))).not.toEqual(stress([c], fileWithW(4)));
    // No window length in the code: the v2 default is not imported, and the builder takes W from the file.
    for (const f of ["load.ts", "loadSensitivity.ts", "evidence.ts"]) {
      expect(readFileSync(new URL(f, import.meta.url), "utf8")).not.toMatch(/LOAD_WINDOW_DAYS/);
    }
    expect(readFileSync(new URL("evidence.ts", import.meta.url), "utf8")).toMatch(/load_deadlines_window_days: W/);
  });
});

// --- The import graph, from the extension's entry points and from every planner module (as src/parked.test.ts) ---
const ROOT = process.cwd(); // vitest runs from extension/
const read = (p: string) => readFileSync(path.join(ROOT, p), "utf8");
function resolve(from: string, spec: string): string | null {
  if (!spec.startsWith(".")) return null;
  const base = path.normalize(path.join(path.dirname(from), spec));
  const hit = [base, `${base}.ts`, `${base}.tsx`, `${base}/index.ts`].find((c) => existsSync(path.join(ROOT, c)) && /\.(tsx?|json)$/.test(c));
  if (!hit) throw new Error(`${from}: cannot resolve ${spec}`);
  return hit;
}
function reachable(roots: string[]): Set<string> {
  const seen = new Set<string>();
  const todo = [...roots];
  while (todo.length) {
    const f = todo.pop()!;
    if (seen.has(f) || f.endsWith(".json")) continue;
    seen.add(f);
    for (const s of ts.preProcessFile(read(f), true, true).importedFiles) {
      const t = resolve(f, s.fileName);
      if (t) todo.push(t);
    }
  }
  return seen;
}

describe("issue 200: the sensitivity recount", () => {
  it("A helper recounts with exams as 2 deadlines for the sensitivity check and is not used by the planner", () => {
    const c = course([
      item("assignment:1", { due_at: local(3, 18) }),
      canvasExam("9", "Final exam", local(4, 9)),
      item("event:7", { name: "Final Examination", type: "exam", due_at: local(4, 12), points: null, from_event: true }), // the same exam
    ]);
    expect(loadCount([c], "2026-12-03", W)).toBe(2);
    expect(loadCountExamsAsTwo([c], "2026-12-03", W)).toBe(3); // 1 assignment + 1 exam counted twice
    expect(loadCountExamsAsTwo([c], "2026-12-05", W)).toBe(0);

    const popup = /<script[^>]*src="\/?([^"]+)"/.exec(read("popup.html"))![1];
    const background = /background:\s*"([^"]+)"/.exec(read("vite.config.ts"))![1];
    const planner = readdirSync(path.join(ROOT, "src/planner"))
      .filter((f) => /\.tsx?$/.test(f) && !/\.test\.tsx?$/.test(f))
      .map((f) => `src/planner/${f}`);
    const seen = reachable([popup, background, ...planner]);
    expect(seen).toContain("src/planner/planDay.ts"); // the walk is real: it reaches the planner and the load count
    expect(seen).toContain("src/model/v3/load.ts");
    expect(seen).not.toContain("src/model/v3/loadSensitivity.ts");
  });
});
