import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { ASSUMED_CONSTANTS, DAYS_LEFT, DECILES, DIFFICULTY3, HOURS, LAMBDA_PRESETS, LEVELS3, PCT_BINS } from "./constants";
import { MAX_MODULES, MIN_MODULES } from "./examModules";

const root = new URL("../../../../", import.meta.url);
const cpts = JSON.parse(readFileSync(new URL("priors/tables/cpts-v3.json", root), "utf8"));
const fx = JSON.parse(readFileSync(new URL("shared/fixtures/inference-v3.json", root), "utf8"));
const decisionFx = JSON.parse(readFileSync(new URL("shared/fixtures/decision-v3.json", root), "utf8"));

describe("issue 286: the lambda presets", () => {
  it("LAMBDA_PRESETS is exactly Grades first 0.5, Balanced 1, Well-being first 2, the same values as the Python constants (cpts-v3.json and decision-v3.json are written from them)", () => {
    expect(LAMBDA_PRESETS).toEqual({ grades: 0.5, balanced: 1, wellbeing: 2 });
    expect(Object.keys(LAMBDA_PRESETS)).toEqual(["grades", "balanced", "wellbeing"]);
    expect(cpts.constants.LAMBDA_PRESETS).toEqual(LAMBDA_PRESETS);
    expect(decisionFx.lambda_presets).toEqual(LAMBDA_PRESETS);
  });
});

describe("the TypeScript constants equal the constants block of cpts-v3.json", () => {
  it.each(Object.keys(cpts.constants))("%s", (name) => {
    expect(ASSUMED_CONSTANTS[name as keyof typeof ASSUMED_CONSTANTS]).toEqual(cpts.constants[name]);
  });

  it("the TypeScript module has exactly the JSON's constants, no more and no fewer", () => {
    expect(Object.keys(ASSUMED_CONSTANTS).sort()).toEqual(Object.keys(cpts.constants).sort());
    expect(ASSUMED_CONSTANTS).toEqual(cpts.constants);
  });

  it("the state lists match the tables' states in index order", () => {
    const t = cpts.tables;
    expect(t.study_so_far.states).toEqual([...LEVELS3]);
    expect(t.course_difficulty.states).toEqual([...DIFFICULTY3]);
    expect(t.days_left.states).toEqual([...DAYS_LEFT]);
    expect(t.study_hours.states).toEqual([...HOURS]);
    expect(t.exam_standing.states).toEqual([...DECILES]);
    expect(t.coursework_pct.states).toEqual([...PCT_BINS]);
    expect(fx.pct_bins).toEqual([...PCT_BINS]);
    expect(fx.stress_weights).toEqual(cpts.constants.STRESS_WEIGHTS);
    expect([MIN_MODULES, MAX_MODULES]).toEqual([3, 8]);
  });
});
