/**
 * Decision layer of the v3 design (docs/design-v3.md, "Decision layer"): a port of eval/bsp_eval/decision.py,
 * held to it by shared/fixtures/decision-v3.json. Copy the Python step for step; do not "improve" it here.
 *
 * p[c][a] = P(final >= t_c | evidence, hours = a) for course c and each action a in ACTIONS (index = hours);
 * s[h] = E[stress next | evidence, total hours = h]. The expected utility of a plan (one action per course) is
 *
 *     EU(plan) = sum_c p[c][h_c] - lam * s[sum_c h_c]
 *
 * and the plan is the one maximising it within the hours budget H (maximum expected utility: Russell & Norvig,
 * Artificial Intelligence: A Modern Approach, "Making Simple Decisions"). Stress only enters through lam * s (5e).
 *
 * solveDp is the resource-allocation dynamic programme over courses and total hours (Bellman 1957, Dynamic
 * Programming; a multiple-choice knapsack, Kellerer, Pferschy & Pisinger 2004). It is exact for any p.
 * solveGreedy is marginal allocation (Fox 1966, Management Science 13(3)): optimal only when returns per hour
 * diminish, which a threshold-shaped P(final >= t) does not guarantee. It is for comparison only and never
 * chooses a plan (invariant 5k); nothing outside this file may import it.
 *
 * Tie rule. Two EUs are tied when they differ by at most TIE_TOL. Among tied plans the one with fewer total
 * hours wins; among tied plans with the same total, the one that is lexicographically largest in course order
 * wins (hours go to the earlier course). Course order is the order of the rows of p.
 */

export const ACTIONS = [0, 1, 2, 3, 4, 5] as const; // hours per course per day; all six are first-class (5i)
export const TIE_TOL = 1e-9; // the tolerance to which pgmpy and this port agree on p and s

const MAX_HOURS = ACTIONS[ACTIONS.length - 1];

/** One course taking one action alone, every other course at 0 h. */
export interface EuRow {
  hours: number;
  p: number; // P(final >= t | hours)
  eStress: number; // E[stress next | total hours = hours]
  stressTerm: number; // lam * eStress
  eu: number; // p - stressTerm
}

export interface Plan {
  hours: number[]; // one action per course, in course order
  total: number;
  eu: number;
}

export interface Comparison {
  dp: Plan; // the plan to act on
  greedy: Plan; // reported only
  greedyLoss: number; // dp.eu - greedy.eu, >= 0 up to float rounding
}

/** Every course has all six actions and s covers total hours 0..top. */
function check(p: readonly (readonly number[])[], s: readonly number[], top: number): void {
  p.forEach((row, c) => {
    if (row.length !== ACTIONS.length) {
      throw new Error(`course ${c} has ${row.length} values; every course needs six, hours 0 to 5 (invariant 5i)`);
    }
  });
  if (s.length <= top) throw new Error(`s must give E[stress next] for total hours 0..${top}; got ${s.length} values`);
}

/**
 * The largest total the plan can use, min(H, what the courses can hold), and fixed and lo with their defaults filled in.
 * A course can hold 5 h, or only its floor lo when it is fixed.
 */
function budget(
  p: readonly (readonly number[])[],
  s: readonly number[],
  H: number,
  fixedIn: readonly boolean[] | undefined,
  loIn: readonly number[] | undefined,
): { top: number; fixed: readonly boolean[]; lo: readonly number[] } {
  if (!Number.isInteger(H) || H < 0) throw new Error(`H must be a whole number of hours >= 0; got ${H}`);
  const fixed = fixedIn ?? p.map(() => false);
  if (fixed.length !== p.length) throw new Error(`fixed needs one flag per course; got ${fixed.length} for ${p.length} courses`);
  const lo = loIn ?? p.map(() => 0);
  if (lo.length !== p.length || lo.some((l) => !(ACTIONS as readonly number[]).includes(l))) {
    throw new Error(`lo needs one floor from ${ACTIONS.join(", ")} per course; got ${lo.join(", ")} for ${p.length} courses`);
  }
  const floor = lo.reduce((a, l) => a + l, 0);
  if (floor > H) throw new Error(`the floors total ${floor} h, over the budget H = ${H} h`);
  const top = Math.min(H, p.reduce((a, _, c) => a + (fixed[c] ? lo[c] : MAX_HOURS), 0));
  check(p, s, top);
  return { top, fixed, lo };
}

/** EU of a plan: the sum of p[c][h_c], added in course order, minus lam * s[total hours]. */
export function planEu(p: readonly (readonly number[])[], s: readonly number[], lam: number, hours: readonly number[]): number {
  if (hours.length !== p.length || hours.some((h) => !(ACTIONS as readonly number[]).includes(h))) {
    throw new Error(`a plan is one action from ${ACTIONS.join(", ")} per course; got ${hours.join(", ")} for ${p.length} courses`);
  }
  const total = hours.reduce((a, h) => a + h, 0);
  check(p, s, total);
  let grade = 0;
  hours.forEach((h, c) => {
    grade += p[c][h];
  });
  return grade - lam * s[total];
}

/**
 * For every course, six rows (one per action): P(final >= t), the stress term and the EU. Each row is that
 * course taking that action alone, so its stress is s[hours] and its EU is p - lam * s[hours]. Needs s[0..5]
 * whatever the budget, because all six actions are always shown (invariant 5i).
 */
export function euTable(p: readonly (readonly number[])[], s: readonly number[], lam: number): EuRow[][] {
  check(p, s, MAX_HOURS);
  return p.map((row) =>
    ACTIONS.map((a) => ({ hours: a, p: row[a], eStress: s[a], stressTerm: lam * s[a], eu: row[a] - lam * s[a] })),
  );
}

interface Cell {
  grade: number; // the grade sum
  alloc: number[]; // the allocation (one action per course so far) reaching it
}

/** True when allocation a is lexicographically larger than b (same length). */
function later(a: readonly number[], b: readonly number[]): boolean {
  for (let i = 0; i < a.length; i++) if (a[i] !== b[i]) return a[i] > b[i];
  return false;
}

/** Among the candidates tied for the largest grade sum, the one that favours the earlier course. */
function lead(cands: Cell[]): Cell | null {
  if (cands.length === 0) return null;
  const high = Math.max(...cands.map((c) => c.grade));
  let pick: Cell | null = null;
  for (const c of cands) {
    if (c.grade >= high - TIE_TOL && (pick === null || later(c.alloc, pick.alloc))) pick = c;
  }
  return pick;
}

/**
 * The plan maximising sum_c p[c][h_c] - lam * s[sum h_c] subject to sum h_c <= H. Exact (Bellman 1957).
 * After each course, best[h] holds the largest grade sum the courses so far reach with exactly h hours and the
 * allocation that reaches it; then EU*(h) = G(h) - lam * s[h] and the smallest h within TIE_TOL of the best is
 * taken. A fixed course takes 0 h whatever p and s say (invariant 5g). s must cover total hours
 * 0..min(H, 5 * courses not fixed). The EU returned is the plan's own (planEu), within n * TIE_TOL of the maximum.
 *
 * lo (default 0 for every course) is a per-course floor: a course's options are lo[c]..5, and a fixed course takes
 * exactly lo[c]. H then budgets the total, floors included. It is for hours already studied today (design-v3, Decision
 * layer, "Hours already studied today"); the Python fixtures never set it.
 */
export function solveDp(
  p: readonly (readonly number[])[],
  s: readonly number[],
  lam: number,
  H: number,
  fixedIn?: readonly boolean[],
  loIn?: readonly number[],
): Plan {
  const { top, fixed, lo } = budget(p, s, H, fixedIn, loIn);
  let best: (Cell | null)[] = [{ grade: 0, alloc: [] }, ...Array<null>(top).fill(null)]; // null: no allocation uses exactly h hours
  p.forEach((row, c) => {
    const acts = fixed[c] ? [lo[c]] : ACTIONS.filter((a) => a >= lo[c]);
    const prev = best;
    best = Array.from({ length: top + 1 }, (_, h) => {
      const cands: Cell[] = [];
      for (const a of acts) {
        const before = a <= h ? prev[h - a] : null;
        if (before) cands.push({ grade: before.grade + row[a], alloc: [...before.alloc, a] });
      }
      return lead(cands);
    });
  });
  let high = -Infinity;
  const reach: { eu: number; h: number; alloc: number[] }[] = [];
  best.forEach((cell, h) => {
    if (!cell) return;
    const eu = cell.grade - lam * s[h];
    reach.push({ eu, h, alloc: cell.alloc });
    if (eu > high) high = eu;
  });
  const chosen = reach.filter((r) => r.eu >= high - TIE_TOL).reduce((a, b) => (b.h < a.h ? b : a)); // fewer total hours
  return { hours: chosen.alloc, total: chosen.h, eu: planEu(p, s, lam, chosen.alloc) };
}

/**
 * Marginal allocation (Fox 1966). FOR COMPARISON ONLY: never used to choose the plan (invariant 5k).
 * Starts from 0 h everywhere and adds one hour at a time to the course whose next hour has the largest marginal
 * EU gain, p[c][h_c + 1] - p[c][h_c] - lam * (s[total + 1] - s[total]), the earlier course on a tie. Stops when
 * the budget is spent or no single hour raises EU by more than TIE_TOL. A fixed course stays at 0 h.
 */
export function solveGreedy(
  p: readonly (readonly number[])[],
  s: readonly number[],
  lam: number,
  H: number,
  fixedIn?: readonly boolean[],
): Plan {
  const { top, fixed } = budget(p, s, H, fixedIn, undefined);
  const hours = p.map(() => 0);
  for (let total = 0; total < top; total++) {
    const cost = lam * (s[total + 1] - s[total]);
    const gains = new Map<number, number>();
    hours.forEach((h, c) => {
      if (h < MAX_HOURS && !fixed[c]) gains.set(c, p[c][h + 1] - p[c][h] - cost);
    });
    const high = Math.max(...gains.values());
    if (high <= TIE_TOL) break;
    const c = Math.min(...[...gains].filter(([, g]) => g >= high - TIE_TOL).map(([k]) => k));
    hours[c] += 1;
  }
  return { hours, total: hours.reduce((a, h) => a + h, 0), eu: planEu(p, s, lam, hours) };
}

/** The DP plan, the greedy plan and the EU greedy loses. The plan to act on is always .dp. */
export function compare(
  p: readonly (readonly number[])[],
  s: readonly number[],
  lam: number,
  H: number,
  fixed?: readonly boolean[],
): Comparison {
  const dp = solveDp(p, s, lam, H, fixed);
  const greedy = solveGreedy(p, s, lam, H, fixed);
  return { dp, greedy, greedyLoss: dp.eu - greedy.eu };
}
