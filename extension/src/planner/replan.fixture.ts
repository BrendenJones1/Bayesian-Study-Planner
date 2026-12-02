/**
 * Test doubles for the re-plan: a fake Canvas API (the MATH 100 student of planDay.fixture.ts, served as Canvas JSON so
 * the real loader builds the course) and a fake Google Calendar that holds events by id, including one the planner did
 * not write. One fetch serves both and records every request.
 */
import { FREEBUSY_URL } from "../calendar/freebusy";
import { SCORES } from "./planDay.fixture";

export const CANVAS = "https://canvas.ubc.ca/api/v1";
/** The Calendar API base, taken from calendar/ (outside tests, only calendar/ names Google's host). */
export const GOOGLE = FREEBUSY_URL.slice(0, -"/freeBusy".length);
const EVENTS = `${GOOGLE}/calendars/primary/events`;
const at = (day: string) => `${day}T20:00:00Z`;

/** The nine items of planDay.fixture.ts: [due day, module, class statistics (min, lower_q, median, upper_q, max, mean)]. */
const ITEMS: [string, number, number[] | null][] = [
  ["2026-09-20", 101, [2, 6, 8, 9, 10, 8]],
  ["2026-10-01", 102, [1, 6, 7.5, 9, 10, 7.5]],
  ["2026-10-20", 102, [10, 30, 37, 42, 50, 36]], // midterm
  ["2026-11-01", 103, [2, 5, 7, 8, 10, 6.5]],
  ["2026-11-10", 104, null],
  ["2026-11-20", 105, [3, 5, 6, 8, 10, 5.5]],
  ["2026-12-15", 106, [9, 9.5, 10, 10, 10, 9.9]],
  ["2026-12-01", 107, [2, 5, 7, 8, 10, 6.5]],
];

export interface FakeCourse {
  id: number;
  code: string;
  /** Local day of the final exam (20:00Z, the same day in UTC and North America). */
  examDay: string;
  /** Score as a fraction for assignments 1 to 8; null or missing is ungraded. */
  scores: (number | null)[];
}

export const course = (id: number, code: string, examDay: string, scores: (number | null)[] = [...SCORES]): FakeCourse => ({ id, code, examDay, scores });

function canvasJson(c: FakeCourse) {
  const aid = (n: number) => c.id * 100 + n;
  const stat = (s: number[] | null) => s && { min: s[0], lower_q: s[1], median: s[2], upper_q: s[3], max: s[4], mean: s[5] };
  const assignments = [
    ...ITEMS.map(([day, , st], i) => {
      const n = i + 1;
      const points = n === 3 ? 50 : 10;
      const score = c.scores[i];
      return {
        id: aid(n), name: n === 3 ? "Midterm" : `Assignment ${n}`, assignment_group_id: n === 3 ? 2 : 1, due_at: at(day),
        points_possible: points, score_statistics: stat(st),
        submission: score == null ? { workflow_state: "unsubmitted", score: null } : { workflow_state: "graded", score: score * points, submitted_at: null },
      };
    }),
    { id: aid(9), name: "Final exam", assignment_group_id: 3, due_at: at(c.examDay), points_possible: 100, score_statistics: null, submission: null },
  ];
  const modules = [101, 102, 103, 104, 105, 106, 107].map((m) => ({
    id: m, name: `Week ${m - 100}`, unlock_at: null,
    items: ITEMS.flatMap(([, mod], i) => (mod === m ? [{ type: "Assignment", content_id: aid(i + 1) }] : [])),
  }));
  const groups = [
    { id: 1, name: "Assignments", group_weight: 30 },
    { id: 2, name: "Midterm", group_weight: 25 },
    { id: 3, name: "Final exam", group_weight: 45 },
  ];
  return { assignments, modules, groups };
}

export interface Call {
  method: string;
  url: string;
  body: unknown;
}

/** A student's Canvas and Google Calendar. `events` is the calendar; `calls` every request, in order. */
export class World {
  calls: Call[] = [];
  events = new Map<string, unknown>([["foreign-1", { summary: "Dentist" }]]);
  /** Busy intervals free/busy returns, as ISO instants. */
  busy: { start: string; end: string }[] = [];
  /** Set to fail the n-th calendar write (1-based) with this status. */
  failWrite: { n: number; status: number } | null = null;
  /** Set to make free/busy answer with this error status. */
  freeBusyStatus: number | null = null;
  private writeCount = 0;
  private next = 1;

  constructor(public courses: FakeCourse[]) {}

  fetch = (async (input: RequestInfo | URL, init?: RequestInit) => {
    const url = String(input);
    const method = init?.method ?? "GET";
    const body = typeof init?.body === "string" ? JSON.parse(init.body) : undefined;
    this.calls.push({ method, url, body });
    const json = (x: unknown, status = 200) => new Response(JSON.stringify(x), { status });
    if (url.startsWith(CANVAS + "/")) {
      if (method !== "GET") throw new Error(`fake Canvas: ${method} is not allowed`);
      const path = url.slice(CANVAS.length);
      if (path.startsWith("/courses?"))
        return json(this.courses.map((c) => ({ id: c.id, course_code: c.code, term: { name: "2026W1" }, teachers: [], syllabus_body: null })));
      if (/^\/(calendar_events|announcements)\?/.test(path)) return json([]);
      const m = /^\/courses\/(\d+)\/(modules|assignment_groups|assignments|quizzes)\?/.exec(path);
      const c = m && this.courses.find((x) => x.id === Number(m[1]));
      if (!m || !c) return json({ message: "not found" }, 404);
      const j = canvasJson(c);
      return json(m[2] === "modules" ? j.modules : m[2] === "assignment_groups" ? j.groups : m[2] === "assignments" ? j.assignments : []);
    }
    if (url === `${GOOGLE}/freeBusy` && method === "POST")
      return this.freeBusyStatus ? json({ error: "fail" }, this.freeBusyStatus) : json({ calendars: { primary: { busy: this.busy } } });
    const tail = url === EVENTS ? "" : url.startsWith(`${EVENTS}/`) ? url.slice(EVENTS.length + 1) : null;
    if (tail !== null && !/[/?]/.test(tail) && method !== "GET") {
      if (this.failWrite && ++this.writeCount === this.failWrite.n) return json({ error: "fail" }, this.failWrite.status);
      const id = tail && decodeURIComponent(tail);
      if (method === "POST" && !id) {
        const newId = `bsp-${this.next++}`;
        this.events.set(newId, body);
        return json({ id: newId, ...body });
      }
      if (!id || !this.events.has(id)) return json({ error: "gone" }, 404);
      if (method === "PATCH") {
        this.events.set(id, body);
        return json({ id, ...body });
      }
      if (method === "DELETE") {
        this.events.delete(id);
        return new Response(null, { status: 204 });
      }
    }
    throw new Error(`fake: unexpected ${method} ${url}`);
  }) as typeof fetch;

  /** Google Calendar requests other than free/busy, as "METHOD id-or-new". */
  calendarWrites(): string[] {
    return this.calls
      .filter((c) => c.url.startsWith(`${GOOGLE}/calendars/`))
      .map((c) => `${c.method} ${c.url.split("/events")[1].replace(/^\//, "") || "new"}`);
  }
}
