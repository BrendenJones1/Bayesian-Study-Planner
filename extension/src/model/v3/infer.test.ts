import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { HOURS } from "./constants";
import { type CptsV3, expectedStressNext, type GradeQuery, pFinalAtLeast, queryFinal, queryStress } from "./infer";

const root = new URL("../../../../", import.meta.url);
const load = (path: string) => JSON.parse(readFileSync(new URL(path, root), "utf8"));
const cpts: CptsV3 = load("priors/tables/cpts-v3.json");
const fx = load("shared/fixtures/inference-v3.json");
const TOL: number = fx.tolerance;

interface GradeVector extends GradeQuery {
  name: string;
  t: number;
  final_pct: number[][];
  p_at_least: number[];
}
interface StressVector {
  name: string;
  evidence: Record<string, string>;
  stress_next: number[][];
  expected_stress: number[];
}
const grade: GradeVector[] = fx.grade;
const stress: StressVector[] = fx.stress;
const copy = <T>(x: T): T => JSON.parse(JSON.stringify(x));
const maxDiff = (a: number[], b: number[]) => Math.max(...a.map((v, i) => Math.abs(v - b[i])));

const gradeCases = grade.flatMap((v) => HOURS.map((h) => ({ label: `K = ${v.K}, hours = ${h}: ${v.name}`, v, h })));
const stressCases = stress.flatMap((v) => fx.total_hours.map((h: number) => ({ label: `total hours = ${h}: ${v.name}`, v, h })));

describe("queryFinal matches the Final % distribution and P(final >= t) of every grade vector within 1e-9", () => {
  it.each(gradeCases)("$label", ({ v, h }) => {
    expect(TOL).toBe(1e-9);
    const dist = queryFinal(cpts, v, h);
    expect(dist).toHaveLength(11);
    expect(maxDiff(dist, v.final_pct[h])).toBeLessThan(TOL);
    expect(Math.abs(pFinalAtLeast(cpts, v, h, v.t) - v.p_at_least[h])).toBeLessThan(TOL);
  });
});

describe("expectedStressNext matches every stress vector within 1e-9, including total hours 6", () => {
  it.each(stressCases)("$label", ({ v, h }) => {
    expect(maxDiff(queryStress(cpts, v.evidence, h), v.stress_next[h])).toBeLessThan(TOL);
    expect(Math.abs(expectedStressNext(cpts, v.evidence, h) - v.expected_stress[h])).toBeLessThan(TOL);
  });
});

describe("vectors for K = 3, 4 and 6 and all six hours values each run as a named test case", () => {
  it("the grade cases cover K = 3, 4, 6 and hours 0 to 5, one named case per vector and hours value", () => {
    expect([...new Set(grade.map((v) => v.K))].sort()).toEqual([3, 4, 6]);
    expect(fx.hours).toEqual([...HOURS]);
    for (const v of grade) expect(v.final_pct).toHaveLength(HOURS.length);
    expect(gradeCases).toHaveLength(grade.length * HOURS.length);
    expect(new Set(gradeCases.map((c) => c.label)).size).toBe(gradeCases.length);
  });

  it("the stress cases cover total hours 0 to 6, one named case per vector and total", () => {
    expect(fx.total_hours).toEqual([0, 1, 2, 3, 4, 5, 6]);
    expect(stressCases).toHaveLength(stress.length * 7);
    expect(new Set(stressCases.map((c) => c.label)).size).toBe(stressCases.length);
  });
});

describe("no code path estimates a learned or linking table from data in the extension", () => {
  const q = grade.find((v) => v.course !== null)!;

  it("learned and linking tables are used as published: their counts are never read", () => {
    const noCounts = copy(cpts) as CptsV3 & { tables: Record<string, { counts?: unknown; by_course?: Record<string, { counts?: unknown }> }> };
    for (const tab of Object.values(noCounts.tables)) {
      delete tab.counts;
      for (const c of Object.values(tab.by_course ?? {})) delete c.counts;
    }
    expect(queryFinal(noCounts, q, 3)).toEqual(queryFinal(cpts, q, 3));
    expect(queryStress(noCounts, stress[0].evidence, 3)).toEqual(queryStress(cpts, stress[0].evidence, 3));
  });

  it("the course's own linking table is read from by_course, others fall back to the pooled one", () => {
    const bent = copy(cpts);
    const own = bent.tables.exam_pct.by_course![q.course!] as { values: number[][] };
    own.values = own.values.map((row) => row.map((_, k) => (k === 10 ? 1 : 0)));
    expect(queryFinal(bent, { ...q, w: 1 }, 3)[10]).toBeCloseTo(1, 12);
    expect(queryFinal(cpts, { ...q, course: "NOT A COURSE" }, 3)).toEqual(queryFinal(cpts, { ...q, course: null }, 3));
  });

  it("the loader rejects a table whose rows do not sum to 1", () => {
    const bent = copy(cpts);
    (bent.tables.mastery.values as number[][][])[1][2][0] += 0.01;
    expect(() => queryFinal(bent, q, 0)).toThrow(/does not sum to 1/);
    const linking = copy(cpts);
    ((linking.tables.exam_pct.by_course![q.course!] as { values: number[][] }).values)[4][4] += 0.01;
    expect(() => queryFinal(linking, q, 0)).toThrow(/does not sum to 1/);
    const stressBent = copy(cpts);
    (stressBent.tables.stress_next.values as number[][][])[0][0][0] -= 0.01;
    expect(() => queryStress(stressBent, stress[0].evidence, 0)).toThrow(/does not sum to 1/);
  });

  it("the loader rejects a table with the wrong shape or state order", () => {
    const bent = copy(cpts);
    bent.tables.exam_standing.parents = ["preparation", "overall_mastery", "exam_difficulty"];
    expect(() => queryFinal(bent, q, 0)).toThrow(/unexpected parents/);
    const states = copy(cpts);
    states.tables.mastery.states = ["high", "med", "low"];
    expect(() => queryFinal(states, q, 0)).toThrow(/unexpected states/);
  });
});

describe("a K = 8 query for all six hours values takes under 200 ms", () => {
  const k8: GradeQuery = {
    K: 8,
    w: 0.45,
    coverage: [1, 2, 3, 1, 2, 3, 1, 2],
    course: null,
    evidence: { days_left: "d3_7", coursework_pct: "72-75", mastery_1: "high", mastery_2: "med", module_difficulty_2: "hard", mastery_5: "low" },
  };

  it("six K = 8 queries run in under 200 ms", () => {
    const t0 = performance.now();
    for (const h of HOURS) queryFinal(cpts, k8, h);
    expect(performance.now() - t0).toBeLessThan(200);
  });

  it("each K = 8 distribution sums to 1 and P(final >= t) does not fall as hours rise", () => {
    let last = -Infinity;
    for (const h of HOURS) {
      const dist = queryFinal(cpts, k8, h);
      expect(dist.reduce((a, b) => a + b, 0)).toBeCloseTo(1, 12);
      const p = pFinalAtLeast(cpts, k8, h, 74);
      expect(p).toBeGreaterThanOrEqual(last - 1e-12);
      last = p;
    }
  });
});

describe("stress evidence never changes queryFinal (invariant 5e)", () => {
  it("bending every stress-network table leaves every grade answer unchanged", () => {
    const bent = copy(cpts);
    for (const name of ["stress_now", "stress_next", "load_now", "base_load_tomorrow"]) {
      const tab = bent.tables[name];
      const rotate = (x: unknown): unknown => (Array.isArray(x) && typeof x[0] === "number" ? [...x.slice(1), x[0]] : (x as unknown[]).map(rotate));
      tab.values = rotate(tab.values) as number[];
    }
    for (const v of grade) for (const h of HOURS) expect(queryFinal(bent, v, h)).toEqual(queryFinal(cpts, v, h));
    expect(queryStress(bent, stress[0].evidence, 2)).not.toEqual(queryStress(cpts, stress[0].evidence, 2));
  });

  it("stress nodes are not accepted as grade evidence", () => {
    for (const node of ["stress_now", "load_now", "base_load_tomorrow", "stress_next", "load_tomorrow"])
      expect(() => queryFinal(cpts, { ...grade[0], evidence: { ...grade[0].evidence, [node]: "high" } }, 2)).toThrow(/not a node/);
  });
});

describe("queries reject bad input", () => {
  const v = grade[0];
  it("K outside 3..8, hours outside 0..5, unknown states and missing always-known evidence", () => {
    expect(() => queryFinal(cpts, { ...v, K: 2 }, 0)).toThrow(/K must be/);
    expect(() => queryFinal(cpts, { ...v, K: 9 }, 0)).toThrow(/K must be/);
    expect(() => queryFinal(cpts, v, 6)).toThrow(/hours/);
    expect(() => queryFinal(cpts, v, 1.5)).toThrow(/hours/);
    expect(() => queryFinal(cpts, { ...v, evidence: { ...v.evidence, mastery_1: "top" } }, 0)).toThrow(/not one of/);
    expect(() => queryFinal(cpts, { ...v, evidence: { ...v.evidence, [`mastery_${v.K + 1}`]: "low" } }, 0)).toThrow(/not a node/);
    expect(() => queryFinal(cpts, { ...v, evidence: { coursework_pct: "72-75" } }, 0)).toThrow(/days_left/);
    expect(() => queryFinal(cpts, { ...v, coverage: [1, 0.5, 1].slice(0, v.K) }, 0)).toThrow(/coverage/);
    expect(() => queryStress(cpts, { days_left: "le2", load_now: "low" }, 0)).toThrow(/base_load_tomorrow/);
  });
});

describe("hardening from the #237 review: no stale cache and an own-key by_course lookup", () => {
  const q = grade.find((v) => v.course !== null)!;

  it("a table edited in place is read afresh on the next query (no per-array cache)", () => {
    const live = copy(cpts);
    const before = queryFinal(live, q, 2);
    (live.tables.study_so_far.values as number[]).splice(0, 3, 0.8, 0.1, 0.1); // same array object, new numbers
    expect(queryFinal(live, q, 2)).toEqual(queryFinal(copy(live), q, 2));
    expect(queryFinal(live, q, 2)).not.toEqual(before);
  });

  it("a course code that names an Object.prototype property uses the pooled linking table", () => {
    const pooled = queryFinal(cpts, { ...q, course: null }, 3);
    for (const course of ["constructor", "toString", "__proto__", "hasOwnProperty"])
      expect(queryFinal(cpts, { ...q, course }, 3)).toEqual(pooled);
  });
});
