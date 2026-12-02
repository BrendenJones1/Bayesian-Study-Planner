/**
 * Loads cpts-v3.json, the v3 tables (docs/design-v3.md, Learning the tables: the cpts-v3.json schema). The file is
 * bundled with the extension (imported here from priors/tables; the popup and the nightly job both reach it through
 * bundledCptsV3) until the Pages workflow publishes it; no new host is contacted (rule 1).
 *
 * The loader only checks; it never turns counts into probabilities (rule 4). It refuses a file whose `constants`
 * differ from the compiled ASSUMED_CONSTANTS, because the hand-built tables #7 and #17 are regenerated from the
 * compiled constants (./tables) and would silently disagree with the file's learned tables.
 */
import bundled from "../../../../priors/tables/cpts-v3.json";
import { ASSUMED_CONSTANTS, DAYS_LEFT, DECILES, DIFFICULTY3, HOURS, LEVELS3, MODULE_DIFFICULTY_POINTS, PCT_BINS } from "./constants";
import { type CptsV3, type CptTable, readTable, type State } from "./infer";

export type Difficulty3 = (typeof DIFFICULTY3)[number];

/** A validated cpts-v3.json, deeply frozen. */
export interface CptsV3File extends CptsV3 {
  model_version: string;
  cut_points: {
    /** W: Load now counts deadlines in [today, today + W - 1]. */
    load_deadlines_window_days: number;
    load: { low_max: number; med_max: number };
    module_difficulty_points: number;
    study_spacing_days_per_week: { low_max: number; med_max: number };
  };
  /** Course difficulty per UBC course code ("MATH 100"), from UBC Grades. */
  courses: Record<string, { course_difficulty: Difficulty3; students: number }>;
}

type Kind = "learned" | "linking" | "hand_built" | "prior";
/** The 15 stored tables: parents with their states, the node's states, and the kind (learned and linking have no zeros, 5a). */
const SPECS: Record<string, [Kind, [string, readonly State[]][], readonly State[]]> = {
  course_difficulty: ["learned", [], DIFFICULTY3],
  study_so_far: ["learned", [], LEVELS3],
  days_left: ["prior", [], DAYS_LEFT],
  study_hours: ["hand_built", [], HOURS],
  module_difficulty: ["learned", [["course_difficulty", DIFFICULTY3]], DIFFICULTY3],
  mastery: ["learned", [["study_so_far", LEVELS3], ["module_difficulty", DIFFICULTY3]], LEVELS3],
  preparation: ["hand_built", [["study_so_far", LEVELS3], ["study_hours", HOURS], ["days_left", DAYS_LEFT]], LEVELS3],
  exam_standing: ["learned", [["overall_mastery", LEVELS3], ["preparation", LEVELS3], ["exam_difficulty", DIFFICULTY3]], DECILES],
  exam_pct: ["linking", [["exam_standing", DECILES]], PCT_BINS],
  coursework_pct: ["prior", [], PCT_BINS],
  load_now: ["prior", [], LEVELS3],
  base_load_tomorrow: ["prior", [], LEVELS3],
  stress_now: ["learned", [["load_now", LEVELS3]], LEVELS3],
  load_tomorrow: ["hand_built", [["base_load_tomorrow", LEVELS3], ["study_hours", HOURS], ["days_left", DAYS_LEFT]], LEVELS3],
  stress_next: ["learned", [["stress_now", LEVELS3], ["load_tomorrow", LEVELS3]], LEVELS3],
};

const isObject = (x: unknown): x is Record<string, unknown> => typeof x === "object" && x !== null && !Array.isArray(x);

/** Deep equality for JSON values (numbers, strings, arrays, plain objects). */
function same(a: unknown, b: unknown): boolean {
  if (Array.isArray(a) || Array.isArray(b))
    return Array.isArray(a) && Array.isArray(b) && a.length === b.length && a.every((x, i) => same(x, b[i]));
  if (isObject(a) && isObject(b)) {
    const ka = Object.keys(a).sort();
    const kb = Object.keys(b).sort();
    return same(ka, kb) && ka.every((k) => same(a[k], b[k]));
  }
  return a === b;
}

/** Throws unless the file's constants are exactly the compiled ASSUMED_CONSTANTS; the message names the first difference. */
function checkConstants(file: unknown): void {
  if (!isObject(file)) throw new Error("cpts-v3.json has no constants block");
  const compiled: Record<string, unknown> = ASSUMED_CONSTANTS;
  for (const name of Object.keys(compiled)) {
    if (!Object.hasOwn(file, name)) throw new Error(`cpts-v3.json has no constant ${name}; this extension was built with ${name} = ${JSON.stringify(compiled[name])}`);
    if (!same(file[name], compiled[name]))
      throw new Error(
        `Constant ${name} in cpts-v3.json (${JSON.stringify(file[name])}) differs from the one this extension was built with (${JSON.stringify(compiled[name])}); rebuild one from the other`,
      );
  }
  for (const name of Object.keys(file))
    if (!Object.hasOwn(compiled, name)) throw new Error(`cpts-v3.json has a constant ${name} that this extension was not built with`);
}

function checkTable(name: string, table: CptTable | undefined): void {
  const [kind, parents, states] = SPECS[name];
  const check = (label: string, values?: CptTable["values"]) => {
    const flat = readTable(label, table, parents, states, values);
    if ((kind === "learned" || kind === "linking") && flat.some((x) => x === 0))
      throw new Error(`Table "${label}" has a zero entry; learned and linking tables are Laplace smoothed and never 0 (invariant 5a)`);
  };
  check(name);
  if (name !== "exam_pct") return;
  const byCourse = table?.by_course;
  if (!isObject(byCourse)) throw new Error('Table "exam_pct" has no by_course block');
  for (const code of Object.keys(byCourse)) {
    const entry = byCourse[code];
    check(`exam_pct.by_course["${code}"]`, isObject(entry) ? (entry as { values: CptTable["values"] }).values : entry);
  }
}

function checkCutPoints(c: unknown): void {
  const cut = c as CptsV3File["cut_points"] | undefined;
  const W = cut?.load_deadlines_window_days;
  if (!Number.isInteger(W) || (W as number) < 1) throw new Error("cpts-v3.json cut_points.load_deadlines_window_days must be a whole number of days, at least 1");
  const load = cut?.load;
  if (!load || !Number.isFinite(load.low_max) || !Number.isFinite(load.med_max) || load.low_max > load.med_max)
    throw new Error("cpts-v3.json cut_points.load must hold low_max <= med_max");
  // Module difficulty is labelled by conceptDifficulty (../evidence), whose cut is the compiled constant.
  if (cut?.module_difficulty_points !== MODULE_DIFFICULTY_POINTS)
    throw new Error(`cpts-v3.json cut_points.module_difficulty_points must equal MODULE_DIFFICULTY_POINTS (${MODULE_DIFFICULTY_POINTS})`);
}

function checkCourses(courses: unknown): void {
  if (!isObject(courses)) throw new Error("cpts-v3.json has no courses block");
  for (const [code, v] of Object.entries(courses))
    if (!isObject(v) || !(DIFFICULTY3 as readonly unknown[]).includes(v.course_difficulty))
      throw new Error(`cpts-v3.json courses["${code}"] has no course_difficulty of easy, med or hard`);
}

function deepFreeze<T>(x: T): T {
  if (typeof x === "object" && x !== null && !Object.isFrozen(x)) {
    Object.freeze(x);
    for (const v of Object.values(x)) deepFreeze(v);
  }
  return x;
}

/**
 * Checks a parsed cpts-v3.json and returns a deeply frozen copy: model_version 3.x; every one of the 15 tables
 * present with the expected parents and states and every row summing to 1; no zero in a learned or linking table
 * (each per-course linking table included); constants equal to ASSUMED_CONSTANTS; cut points and the courses block
 * well formed. Throws an Error with a message naming the problem; a v2 cpts.json is refused as such.
 */
export function validateCptsV3(parsed: unknown): CptsV3File {
  if (!isObject(parsed)) throw new Error("cpts-v3.json is not a JSON object");
  // Checked and frozen as a private copy, so nothing the caller does to its object later can change a table.
  const data = structuredClone(parsed);
  const version = data.model_version;
  const isV2 =
    (typeof version === "string" && version.split(".")[0] === "2") || "hand_built" in data || (isObject(data.tables) && "grade_map" in data.tables);
  if (isV2)
    throw new Error(`This is a v2 tables file (cpts.json, model_version ${String(version)}); the v3 planner needs cpts-v3.json (model_version 3.x)`);
  if (typeof version !== "string" || version.split(".")[0] !== "3")
    throw new Error(`cpts-v3.json model_version is ${JSON.stringify(version)}; this extension reads 3.x`);
  checkConstants(data.constants);
  checkCutPoints(data.cut_points);
  checkCourses(data.courses);
  if (!isObject(data.tables)) throw new Error("cpts-v3.json has no tables");
  const tables = data.tables as Record<string, CptTable>;
  for (const name of Object.keys(SPECS)) {
    if (!Object.hasOwn(tables, name)) throw new Error(`cpts-v3.json has no table "${name}"`);
    checkTable(name, tables[name]);
  }
  return deepFreeze(data) as unknown as CptsV3File;
}

/** The cpts-v3.json bundled with this build (priors/tables/cpts-v3.json), validated and frozen. Call it once and keep the result. */
export function bundledCptsV3(): CptsV3File {
  return validateCptsV3(bundled);
}
