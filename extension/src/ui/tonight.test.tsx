// @vitest-environment jsdom
import "fake-indexeddb/auto";
import bundledJson from "../../../priors/tables/cpts.json";
import { cleanup, fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { App } from "./App";
import { loadOnOpen } from "./open";
import { CPTS_URL, type Cpts } from "../priors/cpts";
import { openDb, stores, type Availability } from "../storage/db";
import type { CourseCache, Item, Submission } from "../canvas/load";
import { LAMBDA_PRESETS } from "../model/v3/constants";
import { buildGradeQuery, buildStressEvidence } from "../model/v3/evidence";
import { expectedStressNext, pFinalAtLeast } from "../model/v3/infer";
import { bundledCptsV3 } from "../model/v3/loadCpts";
import { ACTIONS, solveDp } from "../planner/dp";
import { course as fixture, PY_P_MATH100_T72 } from "../planner/planDay.fixture";

const bundled = bundledJson as unknown as Cpts;
const cptsV3 = bundledCptsV3();
/** Local noon on Thursday Dec 3 2026: inside the 08:00 to 22:00 study window, and the fixture's dates (20:00Z) fall on the same local days in UTC and North America. */
const NOON = new Date(2026, 11, 3, 12);
beforeEach(() => {
  vi.useFakeTimers({ toFake: ["Date"] });
  vi.setSystemTime(NOON);
});
afterEach(() => {
  cleanup();
  vi.useRealTimers();
});

const DAY = 86_400_000;
/** An item due `due` days after the pinned clock (null: undated). */
const item = (id: string, type: Item["type"], due: number | null): Item => ({
  item_id: id, name: id, type, due_at: due === null ? null : new Date(NOON.getTime() + due * DAY).toISOString(), group_id: null, group_name: null,
  weight: 0.3, weight_is_fallback: false, study_candidate: true, points: 100, module_ids: [], class_stats: null,
});
const course = (id: number, code: string, items: Item[]): CourseCache => ({
  canvas_course_id: id, course_code: code, term: null, instructor: null, events: null, syllabus: null, announcements: null, modules: [], items,
});
const free: Availability = { id: "default", weekly_defaults: [0, 1, 2, 3, 4, 5, 6].map((day) => ({ day, minutes: 600 })), busy_blocks: [] };
const hoursPerDay = (h: number): Availability => ({ ...free, weekly_defaults: free.weekly_defaults.map((d) => ({ ...d, minutes: h * 60 })) });

// Realistic Canvas courses (planner/planDay.fixture.ts): seven modules, a midterm, a 45% final covering five modules.
const math = fixture(1, "MATH_O 100 001 2026W1", "2026-12-10"); // exam in 7 days
const stat = fixture(2, "STAT_O 230 001 2026W1", "2026-12-08"); // 5 days
const cosc = fixture(3, "COSC_O 121 001 2026W1", "2026-12-08"); // 5 days; before STAT by course code
const phys = fixture(4, "PHYS_O 111 001 2026W1", "2026-12-12", [0.1, 0.1, 0.1, 0.1, 0.1, 0.1]); // 72% out of reach
type Fx = { course: CourseCache; submissions: Submission[] };

let n = 0;
/** A fresh db seeded with courses and submissions; a fake Canvas that lists no courses (so the seeded ones stay) and a fake fetch for the v2 tables. */
async function setup(courses: CourseCache[], cptsFetch: typeof fetch, opts: { availability?: Availability; preset?: "grades" | "wellbeing"; submissions?: Submission[] } = {}) {
  const db = await openDb(`tonight-${n++}`);
  for (const c of courses) await stores(db).course_cache.put(c);
  for (const s of opts.submissions ?? []) await stores(db).submission_history.put(s);
  const canvasFetch = vi.fn(async () => new Response("[]", { status: 200 })) as unknown as typeof fetch;
  const saved: unknown[] = [];
  render(
    <App
      save={async () => {}}
      availability={opts.availability ?? free}
      settings={{ id: "default", lambda_preset: opts.preset ?? "balanced" }}
      saveSettings={async (s) => void saved.push(s)}
      load={(p) => loadOnOpen(db, { canvasFetch, fetchFn: cptsFetch, bundled }, p)}
    />,
  );
  return { db, canvasFetch, saved };
}
const setupFx = (fx: Fx[], opts: { availability?: Availability; preset?: "grades" | "wellbeing" } = {}) =>
  setup(fx.map((f) => f.course), down, { ...opts, submissions: fx.flatMap((f) => f.submissions) });
const down = vi.fn(async () => { throw new Error("offline"); }) as unknown as typeof fetch;
const exam5 = [course(1, "ANTH 100", [item("final", "exam", 5)])];
const table = (code: string) => screen.getByRole("table", { name: `${code}: each action taken alone` });
/** The six body rows of a course's table as [hours, P, E[stress next], EU, plan] text. */
const rowsOf = (code: string) =>
  within(table(code)).getAllByRole("row").slice(1).map((r) => Array.from(r.querySelectorAll("th, td")).map((c) => c.textContent));
const planned = (code: string) => rowsOf(code).filter((r) => r[4] === "Planned").map((r) => Number.parseInt(r[0]!));
const tonight = () => screen.getByRole("heading", { name: "Tonight" }).closest("section")!;
const EU_SUM = "(the sum of each course's chance minus λ × E[stress next] for the day's total hours, so it is not a probability and can exceed 1)";
const WHY =
  "Each row is that action on its own. The plan shares today's H hours across your courses and counts stress on the day's total hours, " +
  "so the planned row is not always the row with the highest EU. Rows above H are over today's budget and cannot be planned today.";
const planLine = () =>screen.getByText(/^(Plan for today: .*)?Budget H = /);

/** The expected numbers straight from the pure functions (no planDay, no React): bounds, queries, stress curve, solveDp. */
function expected(fx: Fx[], H: number, lam: number) {
  const subs = fx.flatMap((f) => f.submissions);
  const ev = fx.map((f) => buildGradeQuery(f.course, subs, f.course.items[8], NOON, cptsV3, { target: 72, studySoFar: null, planned: NOON }));
  const p = ev.map((e) => (e.bound ? ACTIONS.map(() => e.bound!.p) : ACTIONS.map((h) => pFinalAtLeast(cptsV3, e.query!, h, 72))));
  const fixed = ev.map((e) => e.bound !== null);
  const top = Math.max(5, Math.min(H, 5 * fixed.filter((f) => !f).length));
  const sev = buildStressEvidence(fx.map((f) => f.course), fx.map((f) => f.course.items[8].due_at!), NOON, cptsV3, null, NOON)!;
  const s = Array.from({ length: top + 1 }, (_, h) => expectedStressNext(cptsV3, sev, h));
  return { p, s, plan: solveDp(p, s, lam, H, fixed) };
}

describe("issue 206 criteria: the v3 EU table and today's plan", () => {
  it("For each course the popup lists the six actions 0 to 5 h with P(final >= target), E[stress next] and EU, and marks the planned hours", async () => {
    const fx = [cosc, stat, math]; // the planner's order: exam date, then course code
    await setupFx(fx, { preset: "grades" });
    await screen.findByText(/^Plan for today/);
    const want = expected(fx, 6, LAMBDA_PRESETS.grades);
    fx.forEach((f, i) => {
      const code = f.course.course_code;
      const header = within(table(code)).getAllByRole("columnheader").map((h) => h.textContent);
      expect(header).toEqual(["Study today", "Students like you with a final of 72% or more", "E[stress next]", "EU", "Plan"]);
      expect(rowsOf(code)).toEqual(
        ACTIONS.map((h) => [
          `${h} h`,
          want.p[i][h].toFixed(4),
          want.s[h].toFixed(4),
          (want.p[i][h] - LAMBDA_PRESETS.grades * want.s[h]).toFixed(4),
          h === want.plan.hours[i] ? "Planned" : "",
        ]),
      );
      // The planned hours are marked in text, exactly once, and equal solveDp's plan for the same inputs.
      expect(planned(code)).toEqual([want.plan.hours[i]]);
    });
    // The MATH 100 student's six chances are the Python pipeline's (pgmpy) numbers, as displayed (1e-9 in planDay.test.ts).
    expect(rowsOf(math.course.course_code).map((r) => r[1])).toEqual(PY_P_MATH100_T72.map((p) => p.toFixed(4)));
  });

  it("The plan line shows hours per course and the budget H with its source", async () => {
    const fx = [cosc, stat, math];
    await setupFx(fx, { preset: "grades" });
    await screen.findByText(/^Plan for today/);
    const want = expected(fx, 6, LAMBDA_PRESETS.grades);
    expect(planLine().textContent).toBe(
      `Plan for today: COSC_O 121 001 2026W1 ${want.plan.hours[0]} h, STAT_O 230 001 2026W1 ${want.plan.hours[1]} h, ` +
        `MATH_O 100 001 2026W1 ${want.plan.hours[2]} h. Total ${want.plan.total} h, plan EU ${want.plan.eu.toFixed(4)} ${EU_SUM}. ` +
        "Budget H = 6 h, from your manual hours.",
    );
    expect(screen.getByText("This is today's plan. It is worked out again each time you open this popup.")).toBeTruthy();
    cleanup();

    // Manual hours are floored to whole hours: 2.5 h free gives H = 2, and the plan stays within it.
    await setupFx(fx, { availability: hoursPerDay(2.5) });
    await screen.findByText(/^Plan for today/);
    expect(planLine().textContent).toMatch(/Total [0-2] h, plan EU [\d.-]+ \(.*\)\. Budget H = 2 h, from your manual hours\.$/);
    cleanup();

    // After Connect, H comes from Google Calendar free/busy: 12:00-13:00 and 20:00-22:00 are free today, so H = 3.
    const busy = [{ start: new Date(2026, 11, 3, 13).toISOString(), end: new Date(2026, 11, 3, 20).toISOString() }];
    const calendarFetch = vi.fn(async () => new Response(JSON.stringify({ calendars: { primary: { busy } } }))) as unknown as typeof fetch;
    render(
      <App save={async () => {}} initial={fx.map((f) => f.course)} submissions={fx.flatMap((f) => f.submissions)} availability={free} connect={async () => "t"} calendarFetch={calendarFetch} />,
    );
    expect(planLine().textContent).toMatch(/Budget H = 6 h, from your manual hours\.$/);
    fireEvent.click(screen.getByText("Connect Google Calendar"));
    await waitFor(() => expect(planLine().textContent).toMatch(/Budget H = 3 h, from Google Calendar free\/busy\.$/));
    const want3 = expected(fx, 3, LAMBDA_PRESETS.balanced);
    expect(planLine().textContent).toContain(`Total ${want3.plan.total} h, plan EU ${want3.plan.eu.toFixed(4)} ${EU_SUM}.`);
  });

  it("says why the planned row is not always the row with the highest EU, marks rows over today's budget, and says the plan EU is not a probability", async () => {
    // Three courses, H = 6, Grades first: the plan shares the hours, so at least one course is planned below its best row.
    const fx = [cosc, stat, math];
    await setupFx(fx, { preset: "grades" });
    await screen.findByText(/^Plan for today/);
    const notBest = fx.filter((f) => {
      const rows = rowsOf(f.course.course_code);
      const best = Math.max(...rows.map((r) => Number(r[3])));
      return Number(rows.find((r) => r[4] === "Planned")![3]) < best;
    });
    expect(notBest.length).toBeGreaterThan(0);
    expect(screen.getByText(WHY)).toBeTruthy();
    expect(planLine().textContent).toContain(EU_SUM);
    // With H = 6 no row is over the budget.
    for (const f of fx) expect(rowsOf(f.course.course_code).filter((r) => /Over today's budget/.test(r[4]!))).toEqual([]);
    cleanup();

    // One course, H = 3: the 4 h and 5 h rows are shown and marked as over today's budget; 0 to 3 h are not.
    await setupFx([math], { availability: hoursPerDay(3), preset: "grades" });
    await screen.findByText(/^Plan for today/);
    const marks = rowsOf(math.course.course_code).map((r) => [r[0], r[4]]);
    expect(marks.filter(([, m]) => m === "Over today's budget (H = 3 h)").map(([h]) => h)).toEqual(["4 h", "5 h"]);
    expect(marks.slice(0, 4).every(([, m]) => m === "" || m === "Planned")).toBe(true);
    expect(screen.getByText(WHY)).toBeTruthy();
    expect(document.body.textContent).not.toMatch(/you will/i);
  });

  it("Courses resolved by bounds show the reason instead of a table", async () => {
    await setupFx([math, phys]);
    await screen.findByText(/^Plan for today/);
    expect(screen.queryByRole("table", { name: /PHYS_O 111/ })).toBeNull();
    const card = screen.getByRole("heading", { name: "PHYS_O 111 001 2026W1" }).parentElement!;
    expect(within(card).getByText("Settled before any inference (out of reach), so 0 h is planned and no table is shown.")).toBeTruthy();
    expect(within(card).getByText(/^Target 72% is out of reach: \d+% on the \d+% graded so far, with full marks on the rest, gives at most \d+%\.$/)).toBeTruthy();
    // The other course keeps its six-row table, and the plan gives the bounded course 0 h.
    expect(rowsOf(math.course.course_code)).toHaveLength(6);
    expect(planLine().textContent).toContain("PHYS_O 111 001 2026W1 0 h");
  });

  it("uses the student's saved module choice: an exam added by hand with 3 modules is planned on exactly those modules", async () => {
    const base = fixture(1, "MATH_O 100 001 2026W1", "2026-12-10");
    const noFinal = { ...base.course, items: base.course.items.slice(0, 8) }; // Canvas has no final yet
    const saved: CourseCache[] = [];
    render(<App save={async (c) => void saved.push(c)} initial={[noFinal]} submissions={base.submissions} availability={free} />);
    expect(screen.queryByRole("heading", { name: "Tonight" })).toBeNull();
    fireEvent.change(screen.getByLabelText("Exam title"), { target: { value: "Final exam" } });
    fireEvent.change(screen.getByLabelText("Exam date"), { target: { value: "2026-12-10" } });
    // The form proposes the five modules since the midterm (Weeks 3 to 7); the student keeps Weeks 3 to 5.
    for (const week of ["Week 6", "Week 7"]) fireEvent.click(screen.getByLabelText(week));
    fireEvent.click(screen.getByRole("button", { name: "Add exam" }));
    await screen.findByText(/^Plan for today/);
    const stored = saved.at(-1)!;
    const exam = stored.items.at(-1)!;
    expect([exam.added_by_you, exam.covered_modules]).toEqual([true, [103, 104, 105]]);
    const q = buildGradeQuery(stored, base.submissions, exam, NOON, cptsV3, { target: 72, studySoFar: null, planned: NOON }).query!;
    expect(q.K).toBe(3); // the saved choice, not the five modules coverage.ts would give
    expect(rowsOf("MATH_O 100 001 2026W1").map((r) => r[1])).toEqual(ACTIONS.map((h) => pFinalAtLeast(cptsV3, q, h, 72).toFixed(4)));
  });

  it("with no study hours set, one line says the budget is 0 h because no hours are set, and links to the hours form", async () => {
    await setupFx([math], { availability: { id: "default", weekly_defaults: [], busy_blocks: [] } });
    await screen.findByText(/^Plan for today/);
    const line = screen.getByText(/^Hours not set yet/);
    expect(line.textContent).toBe(
      "Hours not set yet, so today's budget is 0 h and every course is planned at 0 h. That is not rest advice; it is because no study hours are set. Set your study hours",
    );
    expect(within(line).getByRole("link", { name: "Set your study hours" }).getAttribute("href")).toBe("#study-hours");
    expect(planned(math.course.course_code)).toEqual([0]);
    expect(planLine().textContent).toMatch(/Budget H = 0 h, from your manual hours\.$/);
  });

  it("Copy says 'students like you' and never 'you will' (rule 6); a test scans the rendered text", async () => {
    // Every kind of card: tables, a bounded course, a course without enough data, an undated exam.
    await setupFx([cosc, math, phys, { course: course(9, "ANTH 100", [item("final", "exam", 4)]), submissions: [] }, { course: course(10, "HIST 104", [item("f", "exam", null)]), submissions: [] }]);
    await screen.findByText(/^Plan for today/);
    const text = document.body.textContent ?? "";
    expect(text).toMatch(/students like you/i);
    expect(text).not.toMatch(/you will/i);
    expect(text).not.toMatch(/you'll/i);
  });

  it("No view shows fewer than six actions (invariant 5i)", async () => {
    await setupFx([cosc, stat, math, phys], { preset: "wellbeing", availability: hoursPerDay(1) });
    await screen.findByText(/^Plan for today/);
    const check = () => {
      const tables = within(tonight()).getAllByRole("table");
      expect(tables).toHaveLength(3); // PHYS is settled by bounds: a reason, not a shorter table
      for (const t of tables)
        expect(within(t).getAllByRole("rowheader").map((h) => h.textContent)).toEqual(["0 h", "1 h", "2 h", "3 h", "4 h", "5 h"]);
      const text = tonight().textContent ?? "";
      expect(text).toMatch(/six actions, 0 to 5 hours/);
      expect(text).not.toMatch(/three actions/i);
      expect(text).not.toMatch(/\b(Intense|Light|Rest)\b/); // no v2 action labels
    };
    check();
    // Still six after a preset and a target change.
    fireEvent.change(screen.getByLabelText("Preset"), { target: { value: "grades" } });
    check();
    fireEvent.change(screen.getByLabelText("Target for MATH_O 100 001 2026W1"), { target: { value: "80" } });
    check();
  });
});

describe("popup: tonight's plan", () => {
  it("opening the popup calls loadCanvas then loadCpts, shows progress and errors, and shows cached data while loading", async () => {
    const order: string[] = [];
    const cptsFetch = vi.fn(async () => { order.push("cpts"); throw new Error("offline"); }) as unknown as typeof fetch;
    const db = await openDb(`tonight-${n++}`);
    await stores(db).course_cache.put(exam5[0]);
    const canvasFetch = vi.fn(async () => { order.push("canvas"); return new Response("[]"); }) as unknown as typeof fetch;
    render(
      <App
        save={async () => {}}
        initial={exam5}
        initialCpts={bundled}
        availability={free}
        load={(p) => loadOnOpen(db, { canvasFetch, fetchFn: cptsFetch, bundled }, p)}
      />,
    );
    expect(screen.getByRole("status").textContent).toMatch(/Loading/); // progress
    expect(screen.getByRole("heading", { name: "ANTH 100" })).toBeTruthy(); // cached, while loading
    // The bundled tables stand in, so this is a neutral note, not an error.
    await waitFor(() => expect(screen.getByRole("note").textContent).toMatch(/Using built-in tables; will update when online/));
    expect(screen.queryByRole("alert")).toBeNull();
    expect(order).toEqual(["canvas", "cpts"]);
    expect(screen.queryByRole("status")).toBeNull();
  });

  it("a Canvas error is shown and the tables still load", async () => {
    const db = await openDb(`tonight-${n++}`);
    const canvasFetch = vi.fn(async () => new Response("no", { status: 403 })) as unknown as typeof fetch;
    const r = await loadOnOpen(db, { canvasFetch, fetchFn: down, bundled });
    expect(r.errors[0]).toMatch(/Canvas auth error 403/);
    expect(r.cpts).toBe(bundled);
  });

  it("a course that cannot be loaded is named in the popup errors and the other courses still load", async () => {
    const db = await openDb(`tonight-${n++}`);
    const canvasFetch = vi.fn(async (url: string) => {
      if (url.includes("/courses?")) return new Response(JSON.stringify([{ id: 1, course_code: "BAD 100" }, { id: 2, course_code: "OK 200" }]));
      if (url.includes("/courses/1/assignments")) return new Response("{}", { status: 404 });
      return new Response("[]");
    }) as unknown as typeof fetch;
    const r = await loadOnOpen(db, { canvasFetch, fetchFn: down, bundled });
    expect(r.errors).toEqual(["BAD 100: not loaded (Canvas request failed: 404)"]);
    expect(r.courses.map((c) => c.course_code)).toEqual(["OK 200"]);
  });

  it("first install with the fetch failing still shows the plan: the v3 tables are bundled", async () => {
    await setupFx([math], { availability: free });
    await screen.findByText(/^Plan for today/);
    expect(screen.getByRole("note").textContent).toMatch(/Using built-in tables/);
    expect(rowsOf(math.course.course_code)).toHaveLength(6);
  });

  it("the published file wins when it loads and is not older", async () => {
    const newer = { ...bundled, model_version: "2.9.0" };
    const db = await openDb(`tonight-${n++}`);
    const r = await loadOnOpen(db, { canvasFetch: vi.fn(async () => new Response("[]")) as unknown as typeof fetch, fetchFn: vi.fn(async (u: unknown) => (u === CPTS_URL ? new Response(JSON.stringify(newer)) : new Response("", { status: 404 }))) as unknown as typeof fetch, bundled });
    expect(r.cpts?.model_version).toBe("2.9.0");
  });

  it("a published file at an older version loses to the newer bundled one", async () => {
    const old = { ...bundled, model_version: "2.0.0" };
    const db = await openDb(`tonight-${n++}`);
    const r = await loadOnOpen(db, { canvasFetch: vi.fn(async () => new Response("[]")) as unknown as typeof fetch, fetchFn: vi.fn(async (u: unknown) => (u === CPTS_URL ? new Response(JSON.stringify(old)) : new Response("", { status: 404 }))) as unknown as typeof fetch, bundled });
    expect(r.cpts?.model_version).toBe(bundled.model_version);
    expect(bundled.model_version).not.toBe("2.0.0");
  });

  it("a course the model cannot be asked about (fewer than 3 modules on the exam) shows the reason and no numbers", async () => {
    await setup(exam5, down);
    await screen.findByText("Not planned, so no table is shown:");
    expect(screen.getByText("Fewer than 3 modules are linked to this exam, and the planner needs at least 3.")).toBeTruthy();
    expect(screen.queryByText(/Choose at least/)).toBeNull(); // a Canvas exam: the popup offers no way to choose
    expect(screen.queryByRole("table")).toBeNull();
    expect(screen.queryByText(/^Plan for today/)).toBeNull();
    expect(planLine().textContent).toBe("Budget H = 6 h, from your manual hours.");
  });

  it("a course with no exam shows no card", async () => {
    await setup([course(1, "ANTH 100", [item("hw", "assignment", 3)])], down);
    await waitFor(() => expect(screen.queryByRole("status")).toBeNull());
    expect(screen.queryByText(/Plan for today/)).toBeNull();
    expect(screen.queryByText("Tonight")).toBeNull();
  });

  it("an exam more than 14 days away gets no card", async () => {
    await setup([course(1, "ANTH 100", [item("final", "exam", 20)])], down);
    await waitFor(() => expect(screen.queryByRole("status")).toBeNull());
    expect(screen.queryByText("Tonight")).toBeNull();
  });

  it("a card shows the exam date, a target picker limited to TARGETS defaulting to 72, and a bound reason when there is one", async () => {
    await setupFx([math, phys]);
    const picker = (await screen.findByLabelText("Target for MATH_O 100 001 2026W1")) as HTMLSelectElement;
    expect(picker.value).toBe("72");
    expect(Array.from(picker.options).map((o) => o.value)).toEqual(["50", "55", "60", "64", "68", "72", "76", "80", "85", "90"]);
    expect(screen.getByText("Exam: 2026-12-10 (7 days away)")).toBeTruthy();
    // No bound for MATH 100, so no reason on its card; PHYS 111 is out of reach and its card gives the reason.
    const card = (code: string) => screen.getByRole("heading", { name: code }).parentElement!;
    expect(within(card("MATH_O 100 001 2026W1")).queryByText(/Settled before any inference/)).toBeNull();
    expect(within(card("PHYS_O 111 001 2026W1")).getByText("Settled before any inference (out of reach), so 0 h is planned and no table is shown.")).toBeTruthy();
    expect(within(card("PHYS_O 111 001 2026W1")).getByText(/^Target 72% is out of reach: /)).toBeTruthy();
  });

  it("a target change re-queries and is stored per course", async () => {
    const { saved } = await setupFx([math]);
    const picker = await screen.findByLabelText("Target for MATH_O 100 001 2026W1");
    const before = rowsOf(math.course.course_code);
    fireEvent.change(picker, { target: { value: "80" } });
    expect(rowsOf(math.course.course_code)).not.toEqual(before);
    expect(screen.getByRole("columnheader", { name: "Students like you with a final of 80% or more" })).toBeTruthy();
    expect(saved).toEqual([expect.objectContaining({ targets: { 1: 80 } })]);
  });

  it("a preset change changes the plan immediately", async () => {
    await setupFx([math], { preset: "grades" });
    await screen.findByText(/^Plan for today/);
    const code = math.course.course_code;
    const grades = expected([math], 6, LAMBDA_PRESETS.grades).plan.hours;
    const wellbeing = expected([math], 6, LAMBDA_PRESETS.wellbeing).plan.hours;
    expect(grades).not.toEqual(wellbeing); // the fixture is chosen so the presets disagree
    expect(planned(code)).toEqual(grades);
    fireEvent.change(screen.getByLabelText("Preset"), { target: { value: "wellbeing" } });
    expect(planned(code)).toEqual(wellbeing);
  });

  it("shows today's available hours, and the plan stays within them", async () => {
    await setupFx([cosc, stat, math], { availability: hoursPerDay(2), preset: "grades" });
    await screen.findByText(/^Plan for today/);
    expect(screen.getByText("Hours available today: 2.0")).toBeTruthy();
    const total = [cosc, stat, math].reduce((a, f) => a + planned(f.course.course_code)[0], 0);
    expect(total).toBeLessThanOrEqual(2);
    expect(planLine().textContent).toContain(`Total ${total} h`);
  });

  it("an unconfirmed exam shows no number and links to the date-confirmation view", async () => {
    await setup([course(1, "ANTH 100", [item("final", "exam", null)])], down);
    const link = await screen.findByRole("link", { name: /Confirm the exam date/ });
    expect(link.getAttribute("href")).toBe("#undated");
    expect(document.getElementById("undated")).toBeTruthy();
    expect(screen.queryByRole("table")).toBeNull();
  });

  it("evidence notes are shown plainly: hidden class statistics, and a course not in the UBC Grades file", async () => {
    const zzz = fixture(5, "ZZZZ 999", "2026-12-09");
    await setupFx([math, zzz]);
    await screen.findByText(/^Plan for today/);
    expect(screen.getAllByText("Class statistics are hidden for 1 graded module on this exam, so mastery there is predicted.")).toHaveLength(2);
    expect(screen.getByText("ZZZZ 999 is not in the UBC Grades file: course difficulty is predicted and the pooled grade table is used.")).toBeTruthy();
    expect(rowsOf("ZZZZ 999")).toHaveLength(6);
  });
});
