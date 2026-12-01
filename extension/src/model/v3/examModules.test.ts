import { describe, expect, it } from "vitest";
import { checkExamModules } from "./examModules";

const mods = (n: number) => Array.from({ length: n }, (_, i) => ({ id: 100 + i, unlock_at: null as string | null }));
const ids = (n: number) => mods(n).map((m) => m.id);

describe("Modules on the exam (K)", () => {
  it("an exam with fewer than 3 modules is rejected with a message", () => {
    for (const k of [0, 1, 2]) {
      const r = checkExamModules(ids(k), mods(10));
      expect(r.ok).toBe(false);
      expect(r.message).toMatch(/at least 3/);
    }
    expect(checkExamModules([100, 100, 101], mods(10)).ok).toBe(false); // duplicates count once
  });

  it("3 to 8 modules are accepted unchanged and without a message", () => {
    for (const k of [3, 8]) expect(checkExamModules(ids(k), mods(10))).toEqual({ ok: true, modules: ids(k) });
  });

  it("an exam with more than 8 modules is capped at the 8 most recently released, with a message", () => {
    const r = checkExamModules(ids(10), mods(10));
    expect(r).toMatchObject({ ok: true, modules: ids(10).slice(2) });
    expect(r.message).toMatch(/8 most recently released/);
  });

  it("most recently released goes by unlock_at when every chosen module has one, else by Canvas order", () => {
    // Canvas order 100..109 but unlock dates run backwards: 109 opens first, 100 last.
    const backwards = mods(10).map((m, i) => ({ ...m, unlock_at: `2026-09-${String(20 - i).padStart(2, "0")}T00:00:00Z` }));
    const r = checkExamModules(ids(10), backwards);
    expect(r).toMatchObject({ ok: true, modules: ids(10).slice(0, 8) }); // 108 and 109 opened first and are dropped
    // one module has no date: Canvas order decides
    const partial = backwards.map((m, i) => (i === 3 ? { ...m, unlock_at: null } : m));
    expect(checkExamModules(ids(10), partial)).toMatchObject({ modules: ids(10).slice(2) });
  });
});
