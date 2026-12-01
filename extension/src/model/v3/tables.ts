/**
 * v3 tables that are not learned, regenerated from ./constants: hand-built #7 Preparation and #17 Load tomorrow,
 * and the deterministic rules behind #8 Exam difficulty, #9 Overall mastery and #12 Final %. A port of
 * priors/bsp_priors/hand_built_v3.py that repeats its floating-point operations; see that file for the research
 * basis of each rule. Nothing here is counted from data (rule 4): the learned and linking tables are read as-is
 * from cpts-v3.json by ./infer.
 *
 * Tables are nested arrays with the parents' axes in order and the child state last, the layout of cpts-v3.json.
 */

import { CRAM, DAYS_LEFT, HOURS, PCT_BINS, PCT_EDGES, PREP_BASE, PREP_DIMINISH, PREP_GAIN, PREP_SPACING, THETA } from "./constants";

const N_LEVELS = 3;

/**
 * #7 P(Preparation | Study so far, Study hours, Days left): [3][6][3][3].
 * z = PREP_BASE·s + PREP_GAIN·m(days)·(1 − ρ^h)/(1 − ρ^5), clamped to [0, 2], its mass split linearly between the
 * two levels next to z (z = 2 is level 1 with fraction 1), so the expected level is z.
 */
export function preparationTable(): number[][][][] {
  const full = 1 - PREP_DIMINISH ** HOURS[HOURS.length - 1];
  return [0, 1, 2].map((s) =>
    HOURS.map((h) =>
      DAYS_LEFT.map((days) => {
        let z = PREP_BASE * s + (PREP_GAIN * PREP_SPACING[days] * (1 - PREP_DIMINISH ** h)) / full;
        z = Math.min(Math.max(z, 0), N_LEVELS - 1);
        const lo = Math.min(Math.trunc(z), N_LEVELS - 2);
        const frac = z - lo;
        const row = [0, 0, 0];
        row[lo] = 1 - frac;
        row[lo + 1] = frac;
        return row;
      }),
    ),
  );
}

/**
 * #17 P(Load tomorrow | Base load tomorrow, Study hours, Days left): [3][6][3][3]. The base load moves up one level
 * with chance p = min(1, THETA·hours·CRAM(days)); high stays high.
 */
export function loadTomorrowTable(): number[][][][] {
  const p = (h: number, days: (typeof DAYS_LEFT)[number]) => Math.min(1, THETA * h * CRAM[days]);
  return [
    HOURS.map((h) => DAYS_LEFT.map((d) => [1 - p(h, d), p(h, d), 0])),
    HOURS.map((h) => DAYS_LEFT.map((d) => [0, 1 - p(h, d), p(h, d)])),
    HOURS.map(() => DAYS_LEFT.map(() => [0, 0, 1])),
  ];
}

/**
 * #8 and #9: round half up of a weighted mean of levels, floor(sum / total + 1/2), in integer arithmetic so a mean
 * of exactly x.5 always rounds up: (2·sum + total) div (2·total). `sum` is Σ u_i·level_i and `total` is Σ u_i for
 * whole-number weights u_i (all 1 for Exam difficulty and for Overall mastery without coverage weights).
 */
export function halfUpLevel(sum: number, total: number): number {
  return Math.floor((2 * sum + total) / (2 * total));
}

/** P(X + Y <= u) for X ~ U[0, a], Y ~ U[0, b], 0 <= a <= b, b > 0: the trapezoid CDF of hand_built_v3. */
function uniformSumCdf(u: number, a: number, b: number): number {
  if (u <= 0) return 0;
  if (u >= a + b) return 1;
  if (u < a) return (u * u) / (2 * a * b);
  if (u <= b) return (u - a / 2) / b;
  const r = a + b - u;
  return 1 - (r * r) / (2 * a * b);
}

/**
 * #12 P(Final % bin | Coursework % bin, Exam % bin) for exam weight w: [11][11][11]. final = (1 − w)·coursework +
 * w·exam with each parent uniform within its bin; the CDF of the sum of the two uniforms is evaluated at the 12
 * bin edges and differenced (the same piecewise form and operation order as final_pct_table).
 */
export function finalPctTable(w: number): number[][][] {
  if (!(w >= 0 && w <= 1)) throw new Error("w (the exam's share of the final grade) must be between 0 and 1");
  const n = PCT_BINS.length;
  return Array.from({ length: n }, (_, c) =>
    Array.from({ length: n }, (_, e) => {
      const start = (1 - w) * PCT_EDGES[c] + w * PCT_EDGES[e];
      const p = (1 - w) * (PCT_EDGES[c + 1] - PCT_EDGES[c]);
      const q = w * (PCT_EDGES[e + 1] - PCT_EDGES[e]);
      const [a, b] = [Math.min(p, q), Math.max(p, q)];
      const cdf = PCT_EDGES.map((edge) => uniformSumCdf(edge - start, a, b));
      return cdf.slice(1).map((v, k) => v - cdf[k]);
    }),
  );
}

/** P(final >= t) from an 11-bin distribution: the bin containing t is spread uniformly over its interval. */
export function pAtLeast(dist: readonly number[], t: number): number {
  if (dist.length !== PCT_BINS.length || !Number.isFinite(t)) throw new Error(`dist must hold ${PCT_BINS.length} probabilities and t must be finite`);
  let total = 0;
  for (let k = 0; k < dist.length; k++) {
    const share = (PCT_EDGES[k + 1] - t) / (PCT_EDGES[k + 1] - PCT_EDGES[k]);
    total += dist[k] * Math.min(Math.max(share, 0), 1);
  }
  return total;
}
