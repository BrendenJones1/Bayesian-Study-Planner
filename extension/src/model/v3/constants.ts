/**
 * v3 state lists and assumed numbers: the TypeScript mirror of priors/bsp_priors/constants_v3.py (invariant 5f).
 * Each assumed number is a setting or a stated assumption, never fitted; its sensitivity check (#210) is named in
 * constants_v3.py. `ASSUMED_CONSTANTS` must equal the `constants` block of priors/tables/cpts-v3.json, and a test
 * compares every value, so the two languages cannot drift.
 */

// --- State names, index 0 first everywhere (docs/design-v3.md, Grade network and Stress network) ---------------

export const LEVELS3 = ["low", "med", "high"] as const; // Study so far, Mastery, Preparation, Load, Stress
export const DIFFICULTY3 = ["easy", "med", "hard"] as const; // Course, module and exam difficulty
export const DAYS_LEFT = ["le2", "d3_7", "gt7"] as const; // <=2, 3-7, >7 days to the exam
export const HOURS = [0, 1, 2, 3, 4, 5] as const; // Study hours: the six actions per course per day (5i)
export const DECILES = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10] as const; // Exam standing, 1 = lowest
export const PCT_BINS = ["<50", "50-54", "55-59", "60-63", "64-67", "68-71", "72-75", "76-79", "80-84", "85-89", "90-100"] as const;
/** Bin i is the half-open percent interval [PCT_EDGES[i], PCT_EDGES[i + 1]); the last is closed at 100. */
export const PCT_EDGES = [0, 50, 55, 60, 64, 68, 72, 76, 80, 85, 90, 100] as const;

export type DaysLeft = (typeof DAYS_LEFT)[number];

// --- Assumed numbers (see constants_v3.py for each one's basis and sensitivity check) -------------------------

export const THETA = 0.2; // chance per study hour that tomorrow's load moves up one level (#17)
export const CRAM: Readonly<Record<DaysLeft, number>> = { le2: 1.5, d3_7: 1.0, gt7: 0.5 }; // cram factor (#17)
export const PREP_BASE = 0.75; // preparation levels per level of Study so far (#7)
export const PREP_GAIN = 1.5; // G: levels gained from 5 hours at spacing 1 (#7)
export const PREP_DIMINISH = 0.7; // rho: diminishing returns per extra hour (#7)
export const PREP_SPACING: Readonly<Record<DaysLeft, number>> = { le2: 0.6, d3_7: 1.0, gt7: 1.2 }; // m(days left) (#7)
export const PREP_WINDOW_DAYS = 14;
export const LAMBDA_PRESETS = { grades: 0.1, balanced: 0.4, wellbeing: 1.0 } as const;
export const DAILY_CAP_HOURS = 6;
export const LOAD_WINDOW_DAYS = 3;
export const LOAD_CUTS = { low_max: 0, med_max: 1 } as const;
export const STRESS_WEIGHTS = [0.0, 0.5, 1.0] as const; // weights on Stress next = low / med / high
export const MODULE_DIFFICULTY_POINTS = 5;
export const STUDY_SPACING_CUTS = { low_max: 2, med_max: 4 } as const;
export const LINKING_MIN_STUDENTS = 300;
export const MASTERY_RANK_SCOPE = "course_relative"; // the publish_v3 variant of the committed tables (issue #270)

/** Every assumed number by its constants_v3.py name: the same keys and values as cpts-v3.json's `constants`. */
export const ASSUMED_CONSTANTS = {
  THETA,
  CRAM,
  PREP_BASE,
  PREP_GAIN,
  PREP_DIMINISH,
  PREP_SPACING,
  PREP_WINDOW_DAYS,
  LAMBDA_PRESETS,
  DAILY_CAP_HOURS,
  LOAD_WINDOW_DAYS,
  LOAD_CUTS,
  STRESS_WEIGHTS,
  MODULE_DIFFICULTY_POINTS,
  STUDY_SPACING_CUTS,
  LINKING_MIN_STUDENTS,
  MASTERY_RANK_SCOPE,
} as const;
