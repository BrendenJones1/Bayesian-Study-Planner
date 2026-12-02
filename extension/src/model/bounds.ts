// Parked (v2). Not on the active path since 2026-12-01; kept as history. See docs/design-v3.md, Out of scope and future work.
/**
 * Item-weight and Graded-so-far evidence, and the achievable-grade bounds (docs/design-v2.md,
 * Network and Prediction). Pure. Units: c, G, R, t and item shares are fractions in [0, 1];
 * convert to percent only for display. Network targets in infer() stay percents (50..90).
 */
import { ITEM_WEIGHT_CUT } from "./constants";
import { infer, TARGETS, type Answer } from "./infer";
import { bound, type Bound } from "./shared";

// courseStanding and bound moved to ./shared (v3 uses them); re-exported so the v2 import paths keep working.
export { bound, courseStanding, type Bound, type CourseStanding } from "./shared";

/** @param weight an item's share of the course grade, fraction in [0, 1]. */
export const itemWeightState = (weight: number): "<=15%" | ">15%" => (weight <= ITEM_WEIGHT_CUT ? "<=15%" : ">15%");

/** @param gradedShare G, the graded share of the course, fraction in [0, 1]. Below 25% uses the 25% table, 50% and over the 50% table. */
export const gradedSoFarState = (gradedShare: number): 25 | 50 => (gradedShare >= 0.5 ? 50 : 25);

export type BoundedAnswer = Omit<Answer, "e_stress_next"> & {
  /** null when every target was bounded and the network was never run. */
  e_stress_next: number | null;
  bounds: Record<number, Bound>;
};

/**
 * Bounds first: each target (a percent, as in infer) is checked with bound() before inference, and
 * infer() runs only for the unbounded ones; if all are bounded it never runs.
 * @param c mean score on graded work, fraction. @param G graded share, fraction.
 */
export function inferBounded(
  cpts: unknown,
  course: string,
  evidence: Record<string, string | number>,
  action: string,
  c: number,
  G: number,
  targets: number[] = TARGETS,
): BoundedAnswer {
  const bounds: Record<number, Bound> = {};
  const p_grade: Record<number, number> = {};
  const open: number[] = [];
  for (const t of targets) {
    const b = bound(c, G, t / 100);
    if (b) {
      bounds[t] = b;
      p_grade[t] = b.p;
    } else open.push(t);
  }
  if (open.length === 0) return { p_grade, e_stress_next: null, bounds };
  const r = infer(cpts, course, evidence, action, open);
  return { p_grade: { ...p_grade, ...r.p_grade }, e_stress_next: r.e_stress_next, bounds };
}
