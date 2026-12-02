import { readdirSync, readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { describe, expect, it } from "vitest";
import { ACTIONS, TIE_TOL, compare, euTable, planEu, solveDp, solveGreedy } from "./dp";

interface PlanFx {
  hours: number[];
  total: number;
  eu: number;
}
interface Case {
  name: string;
  p: number[][];
  s: number[];
  lam: number;
  H: number;
  fixed: boolean[];
  dp: PlanFx;
  greedy: PlanFx;
}

const root = new URL("../../../", import.meta.url);
const fx = JSON.parse(readFileSync(new URL("shared/fixtures/decision-v3.json", root), "utf8")) as {
  tie_tol: number;
  lambda_presets: Record<string, number>;
  cases: Case[];
};
const FLAT = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0];

describe("the TypeScript decision layer matches the Python fixtures (shared/fixtures/decision-v3.json)", () => {
  it("criterion 1: the fixture has at least 40 cases over 1 to 5 courses, H 0 to 12 and the three lambda presets", () => {
    expect(fx.cases.length).toBeGreaterThanOrEqual(40);
    expect(new Set(fx.cases.map((c) => c.p.length))).toEqual(new Set([1, 2, 3, 4, 5]));
    for (let H = 0; H <= 12; H++) expect(fx.cases.some((c) => c.H === H)).toBe(true);
    // The hand-built tie cases keep the lambdas their arithmetic was designed with (0.1, 0.4, 1), so the cases
    // cover the three presets (1, 5, 20) and may carry others.
    const lams = new Set(fx.cases.map((c) => c.lam));
    for (const v of Object.values(fx.lambda_presets)) expect(lams.has(v)).toBe(true);
    expect(Object.values(fx.lambda_presets)).toHaveLength(3);
    expect(fx.tie_tol).toBe(TIE_TOL);
  });

  it("criterion 2: solveDp reproduces the plan of every fixture case exactly and its EU within 1e-9", () => {
    for (const c of fx.cases) {
      const plan = solveDp(c.p, c.s, c.lam, c.H, c.fixed);
      expect(plan.hours, c.name).toEqual(c.dp.hours);
      expect(plan.total, c.name).toBe(c.dp.total);
      expect(Math.abs(plan.eu - c.dp.eu), c.name).toBeLessThan(1e-9);
    }
  });

  it("criterion 3: solveGreedy reproduces the greedy plan of every fixture case", () => {
    for (const c of fx.cases) {
      const plan = solveGreedy(c.p, c.s, c.lam, c.H, c.fixed);
      expect(plan.hours, c.name).toEqual(c.greedy.hours);
      expect(plan.total, c.name).toBe(c.greedy.total);
      expect(Math.abs(plan.eu - c.greedy.eu), c.name).toBeLessThan(1e-9);
    }
  });

  it("criterion 3: compare returns the DP plan, the greedy plan and the EU greedy loses", () => {
    for (const c of fx.cases) {
      const both = compare(c.p, c.s, c.lam, c.H, c.fixed);
      expect(both.dp.hours, c.name).toEqual(c.dp.hours);
      expect(both.greedy.hours, c.name).toEqual(c.greedy.hours);
      expect(both.greedyLoss).toBeCloseTo(c.dp.eu - c.greedy.eu, 9);
    }
    expect(fx.cases.some((c) => c.dp.eu - c.greedy.eu > 1e-9)).toBe(true); // greedy does lose somewhere
  });

  it("criterion 3: no file under extension/src other than dp.ts (and tests) imports solveGreedy (invariant 5k)", () => {
    const src = fileURLToPath(new URL("../", import.meta.url));
    const files = (readdirSync(src, { recursive: true }) as string[]).filter((f) => /\.tsx?$/.test(f));
    expect(files).toContain("planner/dp.ts");
    const users = files.filter((f) => !/\.test\.tsx?$/.test(f) && f !== "planner/dp.ts" && /\bsolveGreedy\b/.test(readFileSync(src + f, "utf8")));
    expect(users).toEqual([]);
  });

  it("criterion 4: euTable returns six rows per course, hours 0 to 5, whatever the budget", () => {
    for (const c of fx.cases) {
      const table = euTable(c.p, c.s, c.lam);
      expect(table).toHaveLength(c.p.length);
      table.forEach((rows, i) => {
        expect(rows.map((r) => r.hours)).toEqual([...ACTIONS]);
        rows.forEach((r, a) => {
          expect(r.p).toBe(c.p[i][a]);
          expect(r.eStress).toBe(c.s[a]);
          expect(r.stressTerm).toBeCloseTo(c.lam * c.s[a], 12);
          expect(r.eu).toBeCloseTo(c.p[i][a] - c.lam * c.s[a], 12);
        });
      });
    }
    expect(euTable([[0.1, 0.2, 0.35, 0.6, 0.7, 0.72]], [0.2, 0.25, 0.32, 0.41, 0.52, 0.65], 0.4)[0][3].eu).toBeCloseTo(0.6 - 0.164, 12);
  });

  it("criterion 4: a course without exactly six actions, or s too short, is refused", () => {
    for (const width of [3, 5, 7]) {
      const p = [[0.5, 0.5, 0.5, 0.5, 0.5, 0.5], new Array<number>(width).fill(0.5)];
      for (const call of [() => euTable(p, FLAT, 0.4), () => solveDp(p, FLAT, 0.4, 6), () => solveGreedy(p, FLAT, 0.4, 6), () => compare(p, FLAT, 0.4, 6)]) {
        expect(call).toThrow(/six/);
      }
    }
    expect(() => euTable([[0.5, 0.5, 0.5, 0.5, 0.5, 0.5]], [0.1, 0.2, 0.3], 0.4)).toThrow(/0\.\.5/);
    expect(() => solveDp([[0.5, 0.5, 0.5, 0.5, 0.5, 0.5]], [0.1, 0.2], 0.4, 3)).toThrow(/0\.\.3/);
    expect(() => solveDp([[0.5, 0.5, 0.5, 0.5, 0.5, 0.5]], FLAT, 0.4, 2.5)).toThrow(/H must be/);
    expect(() => solveDp([[0.5, 0.5, 0.5, 0.5, 0.5, 0.5]], FLAT, 0.4, -1)).toThrow(/H must be/);
    expect(() => planEu([[0.5, 0.5, 0.5, 0.5, 0.5, 0.5]], FLAT, 0.4, [6])).toThrow(/one action/);
  });

  it("criterion 5: ties go to fewer total hours, then the earlier course, on the fixture's tie cases", () => {
    const same = [0.25, 0.5, 0.75, 0.75, 0.75, 0.75];
    const zeros = [0, 0, 0, 0, 0, 0, 0];
    // fewer total hours
    expect(solveDp([[0.5, 0.75, 0.75, 0.75, 0.75, 0.75]], [0, 0.25, 0.5, 0.75, 1, 1.25], 1.0, 5).hours).toEqual([0]);
    expect(solveDp([[0.5, 0.5, 0.75, 0.75, 0.75, 0.75], [0.5, 0.75, 0.75, 0.75, 0.75, 0.75]], zeros, 0.4, 2).hours).toEqual([0, 1]);
    // the earlier course
    expect(solveDp([same, same], zeros, 0.4, 1).hours).toEqual([1, 0]);
    expect(solveDp([same, same, same], zeros, 0.4, 2).hours).toEqual([2, 0, 0]);
    expect(solveGreedy([same, same, same], zeros, 0.4, 3).hours).toEqual([2, 1, 0]);
    // sums equal on paper but not in floats are still ties
    const row = [0.2, 0.7, 0.7, 0.7, 0.7, 0.7];
    expect(solveDp([row, row, row], zeros, 0.4, 1).hours).toEqual([1, 0, 0]);
    // 5e-10 is a tie, 5e-9 is not
    expect(solveDp([[0.5, ...new Array<number>(5).fill(0.5 + 5e-10)]], zeros, 0.4, 5).hours).toEqual([0]);
    expect(solveDp([[0.5, ...new Array<number>(5).fill(0.5 + 5e-9)]], zeros, 0.4, 5).hours).toEqual([1]);
    // and the committed fixture has such cases by name
    for (const name of ["tie: flat p", "tie: two identical", "tie: three identical", "tie by rounding", "tie within 1e-9"]) {
      expect(fx.cases.some((c) => c.name.startsWith(name)), name).toBe(true);
    }
  });

  it("a fixed course stays at 0 h even where stress falls with hours, and still has six EU rows", () => {
    const fixedCases = fx.cases.filter((c) => c.fixed.some(Boolean));
    expect(fixedCases.length).toBeGreaterThanOrEqual(3);
    for (const c of fixedCases) {
      for (const plan of [solveDp(c.p, c.s, c.lam, c.H, c.fixed), solveGreedy(c.p, c.s, c.lam, c.H, c.fixed)]) {
        c.fixed.forEach((f, i) => f && expect(plan.hours[i], c.name).toBe(0));
      }
      expect(euTable(c.p, c.s, c.lam).every((rows) => rows.length === 6)).toBe(true);
    }
  });

  it("the EU returned is planEu: p summed in course order minus lam times s at the total", () => {
    const p = [[0.1, 0.2, 0.3, 0.4, 0.5, 0.6], [0.2, 0.3, 0.4, 0.5, 0.6, 0.7]];
    const s = [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7];
    expect(planEu(p, s, 0.4, [2, 3])).toBeCloseTo(0.3 + 0.5 - 0.4 * 0.5, 12);
    expect(solveDp(p, s, 0.1, 7).eu).toBe(planEu(p, s, 0.1, solveDp(p, s, 0.1, 7).hours));
  });
});
