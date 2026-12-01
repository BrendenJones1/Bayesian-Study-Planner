import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { finalPctTable, halfUpLevel, loadTomorrowTable, pAtLeast, preparationTable } from "./tables";

const root = new URL("../../../../", import.meta.url);
const cpts = JSON.parse(readFileSync(new URL("priors/tables/cpts-v3.json", root), "utf8"));
const flat = (x: unknown): number[] => (Array.isArray(x) ? x.flatMap(flat) : [x as number]);
const maxDiff = (a: unknown, b: unknown) => Math.max(...flat(a).map((v, i) => Math.abs(v - flat(b)[i])));

describe("hand-built tables regenerated from the constants equal the published ones", () => {
  it("#7 Preparation equals cpts-v3.json's table", () => {
    expect(flat(preparationTable())).toHaveLength(flat(cpts.tables.preparation.values).length);
    expect(maxDiff(preparationTable(), cpts.tables.preparation.values)).toBeLessThan(1e-12);
  });

  it("#17 Load tomorrow equals cpts-v3.json's table", () => {
    expect(flat(loadTomorrowTable())).toHaveLength(flat(cpts.tables.load_tomorrow.values).length);
    expect(maxDiff(loadTomorrowTable(), cpts.tables.load_tomorrow.values)).toBeLessThan(1e-12);
  });
});

describe("deterministic rules", () => {
  it("#8 and #9 round a mean of exactly x.5 up, in integer arithmetic", () => {
    expect(halfUpLevel(1, 2)).toBe(1); // mean 0.5
    expect(halfUpLevel(3, 2)).toBe(2); // mean 1.5
    expect(halfUpLevel(4, 3)).toBe(1); // mean 1.33
    expect(halfUpLevel(5, 3)).toBe(2); // mean 1.67
    expect(halfUpLevel(0, 8)).toBe(0);
    expect(halfUpLevel(16, 8)).toBe(2);
  });

  it("#12 rows are distributions; w = 0 gives the coursework bin and w = 1 the exam bin", () => {
    for (const w of [0, 0.35, 0.5, 1])
      for (const row of finalPctTable(w).flat()) expect(row.reduce((a, b) => a + b, 0)).toBeCloseTo(1, 12);
    expect(finalPctTable(0)[3][8][3]).toBe(1);
    expect(finalPctTable(1)[3][8][8]).toBe(1);
    expect(() => finalPctTable(1.1)).toThrow(/between 0 and 1/);
  });

  it("p_at_least counts bins at or above t, and spreads the bin that contains t", () => {
    const d = [0, 0, 0, 0, 0, 0, 0.5, 0.5, 0, 0, 0]; // 72-75 and 76-79
    expect(pAtLeast(d, 72)).toBeCloseTo(1, 15);
    expect(pAtLeast(d, 74)).toBeCloseTo(0.75, 15);
    expect(pAtLeast(d, 80)).toBe(0);
  });
});
