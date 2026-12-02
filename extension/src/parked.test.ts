// Issue #216: the v2 network, the v2 plan search and the personal offset are parked, not deleted.
// These tests walk the import graph from the extension's entry points and check that v2 is off it.
import { existsSync, readFileSync } from "node:fs";
import path from "node:path";
import ts from "typescript";
import { describe, expect, it } from "vitest";

/** Run by vitest from extension/. Paths below are relative to it. */
const ROOT = process.cwd();
const read = (p: string) => readFileSync(path.join(ROOT, p), "utf8");

/**
 * Entry points: the script popup.html loads, and the source file vite.config.ts gives as the `background` input (the
 * name public/manifest.json's service_worker, background.js, is built from).
 */
function entryPoints(): string[] {
  const popup = /<script[^>]*src="\/?([^"]+)"/.exec(read("popup.html"))?.[1];
  const background = /background:\s*"([^"]+)"/.exec(read("vite.config.ts"))?.[1];
  expect(popup, "popup.html names a script").toBeTruthy();
  expect(background, "vite.config.ts names a background input").toBeTruthy();
  expect(JSON.parse(read("public/manifest.json")).background.service_worker).toBe("background.js");
  return [popup!, background!];
}

/** Every import, re-export and dynamic import specifier in a file. Type-only imports are counted too (stricter). */
const specifiers = (file: string) => ts.preProcessFile(read(file), true, true).importedFiles.map((f) => f.fileName);

function resolve(from: string, spec: string): string | null {
  if (!spec.startsWith(".")) return null; // a package
  const base = path.normalize(path.join(path.dirname(from), spec));
  const hit = [base, `${base}.ts`, `${base}.tsx`, `${base}/index.ts`, `${base}/index.tsx`].find(
    (c) => existsSync(path.join(ROOT, c)) && /\.(tsx?|json)$/.test(c),
  );
  if (!hit) throw new Error(`${from}: cannot resolve ${spec}`);
  return hit;
}

/** Every file reachable from the entry points, test files excluded by construction (nothing active imports one). */
function activePath(): Set<string> {
  const seen = new Set<string>();
  const todo = entryPoints();
  while (todo.length) {
    const f = todo.pop()!;
    if (seen.has(f)) continue;
    seen.add(f);
    if (f.endsWith(".json")) continue;
    for (const s of specifiers(f)) {
      const t = resolve(f, s);
      if (t) todo.push(t);
    }
  }
  return seen;
}

/** The v2-only files: the v2 inference, plan search and tables loader, and what only they use. Each has a header. */
const PARKED_TS: { file: string; test: string }[] = [
  { file: "src/model/infer.ts", test: "src/model/infer.test.ts" },
  { file: "src/model/query.ts", test: "src/model/query.test.ts" },
  { file: "src/model/encode.ts", test: "src/model/encode.test.ts" },
  { file: "src/model/stress.ts", test: "src/model/stress.test.ts" },
  { file: "src/model/bounds.ts", test: "src/model/bounds.test.ts" },
  { file: "src/model/constants.ts", test: "src/model/stress.test.ts" }, // THETA, ITEM_WEIGHT_CUT, ACTION_HOURS: used by the v2 files and their tests
  { file: "src/planner/plan.ts", test: "src/planner/plan.test.ts" },
  { file: "src/planner/utility.ts", test: "src/planner/utility.test.ts" },
  { file: "src/priors/cpts.ts", test: "src/priors/cpts.test.ts" },
];
/** Files v2 and v3 both use: not parked, and the active path may import them. */
const SHARED_TS = ["src/model/shared.ts", "src/model/evidence.ts", "src/planner/availability.ts"];
const V2_TABLES = "../priors/tables/cpts.json";
const HEADER = /^\/\/ Parked \(v2\)\. Not on the active path since \d{4}-\d{2}-\d{2}; kept as history\. See docs\/design-v3\.md, Out of scope and future work\./;

describe("issue 216, criterion 1: no module on the active path imports the v2 inference, the v2 plan search or the offset", () => {
  const active = activePath();

  it("the walk reaches the v3 popup, planner and calendar code, so it is not vacuous", () => {
    for (const f of [
      "src/ui/main.tsx",
      "src/background.ts",
      "src/ui/Tonight.tsx",
      "src/planner/planDay.ts",
      "src/planner/dp.ts",
      "src/planner/nightly.ts",
      "src/planner/replan.ts",
      "src/calendar/freebusy.ts",
      "src/model/v3/infer.ts",
      "src/model/v3/evidence.ts",
      "../priors/tables/cpts-v3.json",
    ])
      expect(active.has(f), f).toBe(true);
  });

  it("no parked v2 file and not the v2 tables file is reachable from the popup or the background worker", () => {
    expect([...active].filter((f) => PARKED_TS.some((p) => p.file === f) || f === V2_TABLES)).toEqual([]);
  });

  it("nothing reachable imports a module named for the offset", () => {
    for (const f of active) if (!f.endsWith(".json")) expect(specifiers(f).filter((s) => /offset/i.test(s)), f).toEqual([]);
  });

  it("the files v2 and v3 share are not marked parked", () => {
    for (const f of SHARED_TS) expect(read(f), f).not.toMatch(HEADER);
  });
});

describe("issue 216, criterion 2: the v2 TypeScript model and planner files are marked parked and their tests still run", () => {
  it.each(PARKED_TS)("$file has the parked header and still exists, with its test $test", ({ file, test }) => {
    expect(existsSync(path.join(ROOT, file)), file).toBe(true);
    expect(existsSync(path.join(ROOT, test)), test).toBe(true);
    expect(read(file).split("\n")[0]).toMatch(HEADER);
  });
});

describe("issue 216, criterion 4: the three-value ACTION_HOURS constant is not used by any active code", () => {
  it("no file on the active path mentions ACTION_HOURS or the v2 action names", () => {
    for (const f of activePath()) {
      if (f.endsWith(".json")) continue;
      expect(read(f), f).not.toMatch(/ACTION_HOURS|\["Intense", "Light", "Rest"\]/);
    }
  });
});

describe("issue 216, criterion 5: nothing is deleted", () => {
  // The branch-level check is `git diff --diff-filter=D --name-only origin/main...HEAD` (empty; shown in the PR body). Here: the
  // parked code is all still in the tree.
  it("every parked file, the v2 tables and their tests are present", () => {
    expect(existsSync(path.join(ROOT, V2_TABLES))).toBe(true);
    for (const { file, test } of PARKED_TS) for (const f of [file, test]) expect(existsSync(path.join(ROOT, f)), f).toBe(true);
  });
});
