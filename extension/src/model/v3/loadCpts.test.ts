import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { ASSUMED_CONSTANTS } from "./constants";
import { queryFinal } from "./infer";
import { bundledCptsV3, validateCptsV3 } from "./loadCpts";

const root = new URL("../../../../", import.meta.url);
const load = (path: string) => JSON.parse(readFileSync(new URL(path, root), "utf8"));
const file = load("priors/tables/cpts-v3.json");
const v2 = load("priors/tables/cpts.json");
const copy = <T>(x: T): T => JSON.parse(JSON.stringify(x));
const TABLES = [
  "course_difficulty", "study_so_far", "days_left", "study_hours", "module_difficulty", "mastery", "preparation", "exam_standing",
  "exam_pct", "coursework_pct", "load_now", "base_load_tomorrow", "stress_now", "load_tomorrow", "stress_next",
];
const query = { K: 3, w: 0.4, coverage: null, course: "MATH 100", evidence: { days_left: "d3_7", coursework_pct: "72-75" } };

describe("the loader validates cpts-v3.json (model_version 3.x, every table present, rows sum to 1) and rejects a v2 file with a clear message", () => {
  it("accepts the published cpts-v3.json and returns the same tables", () => {
    const cpts = validateCptsV3(file);
    expect(cpts.model_version).toMatch(/^3\./);
    expect(Object.keys(cpts.tables).sort()).toEqual([...TABLES].sort());
    expect(queryFinal(cpts, query, 2)).toEqual(queryFinal(file, query, 2));
  });

  it("rejects a v2 cpts.json with a message that says it is a v2 file and names cpts-v3.json", () => {
    expect(() => validateCptsV3(v2)).toThrow(/v2 tables file \(cpts\.json, model_version 2\.2\.0\); the v3 planner needs cpts-v3\.json \(model_version 3\.x\)/);
    const unversioned = copy(v2);
    delete unversioned.model_version;
    expect(() => validateCptsV3(unversioned)).toThrow(/v2 tables file/);
  });

  it("rejects any model_version other than 3.x", () => {
    for (const version of ["4.0.0", "30.1.0", "", undefined, 3]) {
      const bad = { ...copy(file), model_version: version };
      expect(() => validateCptsV3(bad)).toThrow(/model_version/);
    }
  });

  it.each(TABLES)("rejects a file without the table %s", (name) => {
    const bad = copy(file);
    delete bad.tables[name];
    expect(() => validateCptsV3(bad)).toThrow(`cpts-v3.json has no table "${name}"`);
  });

  it.each(TABLES)("rejects a row of %s that does not sum to 1", (name) => {
    const bad = copy(file);
    let row = bad.tables[name].values;
    while (Array.isArray(row[0])) row = row[row.length - 1];
    row[0] += 0.01;
    expect(() => validateCptsV3(bad)).toThrow(`Table "${name}" has a row that does not sum to 1`);
  });

  it("rejects a per-course linking table whose row does not sum to 1", () => {
    const bad = copy(file);
    bad.tables.exam_pct.by_course["MATH 100"].values[3][5] += 0.01;
    expect(() => validateCptsV3(bad)).toThrow('Table "exam_pct.by_course["MATH 100"]" has a row that does not sum to 1');
  });

  it("rejects a table with unexpected parents or states", () => {
    const parents = copy(file);
    parents.tables.mastery.parents = ["module_difficulty", "study_so_far"];
    expect(() => validateCptsV3(parents)).toThrow('Table "mastery" has unexpected parents');
    const states = copy(file);
    states.tables.stress_now.states = ["high", "med", "low"];
    expect(() => validateCptsV3(states)).toThrow('Table "stress_now" has unexpected states');
    const hours = copy(file);
    hours.tables.preparation.parent_states.study_hours = [0, 1, 2];
    expect(() => validateCptsV3(hours)).toThrow('Table "preparation" has unexpected states for parent study_hours');
  });

  it("rejects a zero in a learned or linking table but allows one in a hand-built table (invariant 5a)", () => {
    for (const name of ["course_difficulty", "mastery", "exam_standing", "stress_next", "exam_pct"]) {
      const bad = copy(file);
      let row = bad.tables[name].values;
      while (Array.isArray(row[0])) row = row[0];
      row[1] += row[0];
      row[0] = 0;
      expect(() => validateCptsV3(bad)).toThrow(`Table "${name}" has a zero entry`);
    }
    const linking = copy(file);
    const row = linking.tables.exam_pct.by_course["MATH 100"].values[0];
    [row[0], row[1]] = [0, row[0] + row[1]];
    expect(() => validateCptsV3(linking)).toThrow('Table "exam_pct.by_course["MATH 100"]" has a zero entry');
    expect(JSON.stringify(file.tables.preparation.values)).toMatch(/\b0(\.0)?\b/); // the hand-built #7 has zeros and passes
  });

  it("returns a deeply frozen private copy: later edits to the input or the result cannot change a table", () => {
    const input = copy(file);
    const cpts = validateCptsV3(input);
    const before = queryFinal(cpts, query, 2);
    input.tables.study_so_far.values.splice(0, 3, 0.8, 0.1, 0.1);
    expect(queryFinal(cpts, query, 2)).toEqual(before);
    expect(Object.isFrozen(cpts.tables.study_so_far.values)).toBe(true);
    expect(Object.isFrozen(cpts.tables.exam_pct.by_course!["MATH 100"])).toBe(true);
    expect(() => {
      (cpts.tables.study_so_far.values as number[])[0] = 0.9;
    }).toThrow(TypeError);
  });

  it("checks the cut points and the courses block it reads", () => {
    const W = copy(file);
    W.cut_points.load_deadlines_window_days = 0;
    expect(() => validateCptsV3(W)).toThrow(/load_deadlines_window_days/);
    const pts = copy(file);
    pts.cut_points.module_difficulty_points = 8;
    expect(() => validateCptsV3(pts)).toThrow(/module_difficulty_points/);
    const courses = copy(file);
    courses.courses["MATH 100"].course_difficulty = "very hard";
    expect(() => validateCptsV3(courses)).toThrow('courses["MATH 100"]');
  });

  it("the bundled file is the published priors/tables/cpts-v3.json and passes", () => {
    const cpts = bundledCptsV3();
    expect(JSON.parse(JSON.stringify(cpts))).toEqual(file);
    expect(Object.isFrozen(cpts)).toBe(true);
  });
});

describe("the loader refuses constants that differ from the compiled ASSUMED_CONSTANTS, naming the constant", () => {
  it.each(Object.keys(ASSUMED_CONSTANTS))("a changed %s is refused with its name and both values", (name) => {
    const bad = copy(file);
    const v = bad.constants[name];
    bad.constants[name] = typeof v === "number" ? v + 1 : typeof v === "string" ? `${v}x` : Array.isArray(v) ? [...v, 1] : { ...v, extra: 1 };
    expect(() => validateCptsV3(bad)).toThrow(new RegExp(`^Constant ${name} in cpts-v3\\.json \\(.+\\) differs from the one this extension was built with \\(.+\\)`));
  });

  it("a missing or an unknown constant is refused by name", () => {
    const missing = copy(file);
    delete missing.constants.THETA;
    expect(() => validateCptsV3(missing)).toThrow("cpts-v3.json has no constant THETA");
    const extra = copy(file);
    extra.constants.NEW_KNOB = 1;
    expect(() => validateCptsV3(extra)).toThrow("cpts-v3.json has a constant NEW_KNOB that this extension was not built with");
  });
});
