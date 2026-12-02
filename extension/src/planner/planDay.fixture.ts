/**
 * Test data for planDay and the Tonight view: a realistic UBC Okanagan Canvas course, shaped as canvas/load.ts stores
 * it. The same student as the MATH 100 course in model/v3/evidence.test.ts (times at 20:00Z, so the same local day in
 * UTC and North America); `scores` replaces its graded scores so a course can be pushed out of reach.
 */
import type { ClassStats, CourseCache, Item, Submission } from "../canvas/load";

export const at = (day: string) => `${day}T20:00:00Z`;
export const NOW = at("2026-12-03");
const stats = (min: number, lower_q: number, median: number, upper_q: number, max: number, mean: number): ClassStats => ({ min, lower_q, median, upper_q, max, mean });
const A = 30 / 7; // the 30% Assignments group split over its seven 10-point items

/** The graded scores of MATH 100 in evidence.test.ts: assignments 1, 2, the midterm, 4, 5, 6. */
export const SCORES = [0.8, 0.7, 0.74, 0.9, 0.6, 0.5] as const;

/**
 * One course: seven modules, a midterm on module 102 and a final (45%) on `examDay`, so the final covers modules
 * 103 to 107 (K = 5). Item ids carry the course id so several courses can share one submissions list.
 */
export function course(id: number, code: string, examDay: string, scores: readonly number[] = SCORES): { course: CourseCache; submissions: Submission[] } {
  const iid = (n: number) => `c${id}:assignment:${n}`;
  const item = (n: number, o: Partial<Item>): Item => ({
    item_id: iid(n), name: `Assignment ${n}`, type: "assignment", due_at: null, group_id: 1, group_name: "Assignments", weight: A,
    weight_is_fallback: false, study_candidate: false, points: 10, module_ids: [], class_stats: null, ...o,
  });
  const items = [
    item(1, { due_at: at("2026-09-20"), module_ids: [101], class_stats: stats(2, 6, 8, 9, 10, 8) }),
    item(2, { due_at: at("2026-10-01"), module_ids: [102], class_stats: stats(1, 6, 7.5, 9, 10, 7.5) }),
    item(3, {
      name: "Midterm", type: "midterm", group_id: 2, group_name: "Midterm", weight: 25, points: 50, due_at: at("2026-10-20"), module_ids: [102],
      class_stats: stats(10, 30, 37, 42, 50, 36), study_candidate: true,
    }),
    item(4, { due_at: at("2026-11-01"), module_ids: [103], class_stats: stats(2, 5, 7, 8, 10, 6.5) }),
    item(5, { due_at: at("2026-11-10"), module_ids: [104], class_stats: null }), // statistics hidden
    item(6, { due_at: at("2026-11-20"), module_ids: [105], class_stats: stats(3, 5, 6, 8, 10, 5.5) }),
    item(7, { due_at: at("2026-12-15"), module_ids: [106], class_stats: stats(9, 9.5, 10, 10, 10, 9.9) }),
    item(8, { due_at: at("2026-12-01"), module_ids: [107], class_stats: stats(2, 5, 7, 8, 10, 6.5) }),
    item(9, { name: "Final exam", type: "exam", group_id: 3, group_name: "Final exam", weight: 45, points: 100, study_candidate: true, due_at: at(examDay) }),
  ];
  const sub = (n: number, score: number): Submission => ({
    item_id: iid(n), submitted_at: null, due_at: items[n - 1].due_at, score, bonus: false, lead_days: null, late: false, missing: false, seconds_late: 0,
  });
  return {
    course: {
      canvas_course_id: id, course_code: code, term: "2026W1", instructor: null, events: null, syllabus: null, announcements: null,
      modules: [101, 102, 103, 104, 105, 106, 107].map((m) => ({ id: m, name: `Week ${m - 100}`, unlock_at: null })),
      group_weights: { 1: 30, 2: 25, 3: 45 },
      items,
    },
    submissions: [1, 2, 3, 4, 5, 6].map((n, i) => sub(n, scores[i])),
  };
}

/**
 * P(final >= 72%) for hours 0 to 5 for course(…, "MATH_O 100 …", "2026-12-10") planned on NOW with Study so far
 * unobserved. Produced once by a throwaway script that built bsp_eval.personas.Course("MATH 100", exam_in_days=7,
 * K=5, w=0.45, target=0.72, coursework_score=(s*(0.8+0.7+0.9+0.6+0.5) + 0.25*0.74)/G with s = 0.3*10/70 and
 * G = 5*s + 0.25, graded_weight=G, mastery=("high", None, "low", None, None), difficulty=("med", None, "hard", None,
 * None), study_so_far=None, coverage=None), checked bsp_eval.decision.apply_bounds gave None, built the evidence with
 * bsp_eval.demo.pipeline.grade_evidence ({days_left: d3_7, coursework_pct: 72-75, course_difficulty: hard,
 * mastery_1: high, mastery_3: low, module_difficulty_1: med, module_difficulty_3: hard}) and ran
 * p_final_at_least(build_grade_network(cpts, 5, 0.45, None, "MATH 100"), evidence, h, 72) in pgmpy for each h on the
 * committed priors/tables/cpts-v3.json.
 */
export const PY_P_MATH100_T72 = [0.5071852142238629, 0.5225314108242685, 0.5299256437247835, 0.5369903087881267, 0.5401065828490991, 0.5413712930430385];
