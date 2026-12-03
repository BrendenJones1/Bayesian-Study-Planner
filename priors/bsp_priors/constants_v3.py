"""v3 state lists and the one home of every assumed number (invariant 5f).

Probabilities come from data; the numbers below do not. Each is a setting or a stated assumption,
never fitted, and each carries a comment naming its sensitivity check: the sweep run by
`bsp_eval.sensitivity_v3` (issue #210), with the values of design-v3's assumed-numbers table
(Decision layer). The names of the assumed numbers are listed in `ASSUMED_CONSTANTS` so that the
sweep can prove it covers all of them.

Basis: overview-v3 (Grade network, Stress network, Decision layer) and design-v3 (Learning the
tables, Decision layer). The extension mirrors these values in its own constants module and is held
to them by the shared fixtures.
"""

# --- State names, index 0 first everywhere (overview-v3 node tables) -----------------------------

LEVELS3: list[str] = ["low", "med", "high"]  # Study so far, Mastery, Preparation, Load, Stress
DIFFICULTY3: list[str] = ["easy", "med", "hard"]  # Course, module and exam difficulty
DAYS_LEFT: list[str] = ["le2", "d3_7", "gt7"]  # <=2, 3-7, >7 days to the exam
HOURS: list[int] = [0, 1, 2, 3, 4, 5]  # Study hours: the six actions per course per day
DECILES: list[int] = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]  # Exam standing, 1 = lowest

# UBC Grades' 11 percent bins, named exactly as in priors/tables/ubc_grade_bins.csv.
PCT_BINS: list[str] = ["<50", "50-54", "55-59", "60-63", "64-67", "68-71", "72-75", "76-79", "80-84", "85-89",
                       "90-100"]
# Bin i is the half-open percent interval [PCT_EDGES[i], PCT_EDGES[i + 1]); the last is closed at 100.
PCT_EDGES: list[float] = [0.0, 50.0, 55.0, 60.0, 64.0, 68.0, 72.0, 76.0, 80.0, 85.0, 90.0, 100.0]

# Modules on one exam (one D_i, M_i pair each). A decision (overview-v3: "K is variable, minimum 3,
# capped at 8"), not an assumed number, so it has no sweep.
K_MIN: int = 3
K_MAX: int = 8

# --- Assumed numbers: Load tomorrow (#17) -------------------------------------------------------

# theta: chance per study hour (at cram factor 1) that tomorrow's load moves up one level.
# Assumed, no data ("The study effect on load is assumed, not learned").
# Sensitivity check (#210): theta in {0, 0.1, 0.2, 0.3}; the chosen hours per persona and course.
THETA: float = 0.2

# Cram factor by days left: an hour studied close to the exam adds more to tomorrow's load
# (last-minute cramming stress), an hour studied early adds less.
# Sensitivity check (#210): all three set to 1.0, then each one +/- 0.5; the table shows where a
# chosen action changes.
CRAM: dict[str, float] = {"le2": 1.5, "d3_7": 1.0, "gt7": 0.5}

# --- Assumed numbers: Preparation (#7) ----------------------------------------------------------

# Levels of preparation that one level of Study so far is worth before today's hours: the latent
# score starts at PREP_BASE * s, so past study alone leaves room for today's hours to matter
# (study so far = high starts at 1.5, not at the top of the scale).
# Sensitivity check (#210): base = 0.5 and 1.0; the table shows where a chosen action changes.
PREP_BASE: float = 0.75

# G: levels of preparation gained from 5 hours of study at spacing multiplier 1.
# Sensitivity check (#210): G = 1.0 and 2.0; the table shows where a chosen action changes.
PREP_GAIN: float = 1.5

# rho: each extra hour adds rho times the gain of the hour before it (diminishing returns).
# Sensitivity check (#210): rho = 0.5 and 0.9; the table shows where a chosen action changes.
PREP_DIMINISH: float = 0.7

# m(days left): the same hours prepare more when there are more days left to space the study over.
# Sensitivity check (#210): all three set to 1.0 (no spacing effect); the table shows where a
# chosen action changes.
PREP_SPACING: dict[str, float] = {"le2": 0.6, "d3_7": 1.0, "gt7": 1.2}

# --- Assumed numbers: decision layer and load ---------------------------------------------------

# lambda: weight on E[stress next] in EU = sum_c P_c(final >= t_c) - lambda * S(h). The student's
# setting (Grades first 0.5, Balanced 1, Well-being first 2), never fitted (Brenden, #286, Dec 2,
# replacing 1 / 5 / 20 of #269). E[stress next] rises with study mainly when tomorrow's load is light:
# from 0 to 5 h, median 0.0397 at Base load tomorrow low, 0.0095 at med, 0 at high, over every
# stress-evidence cell (eval/results/sensitivity_v3.md). The old presets were set on the personas,
# whose load is med or high and whose curve rises by at most 0.0134; on real Canvas data Balanced = 5
# planned 0 h for every course on every day (#286).
# Sensitivity check (#210): the chosen hours per persona under each of the three presets, and the
# lambda at which each persona's plan changes.
LAMBDA_PRESETS: dict[str, float] = {"grades": 0.5, "balanced": 1.0, "wellbeing": 2.0}

# Daily cap on total planned study hours: H = min(free time, cap). A setting with a default.
# Sensitivity check (#210): cap = 4 and 8 hours; whether any chosen action changes.
DAILY_CAP_HOURS: int = 6

# W: Canvas deadlines are counted in [day, day + W - 1] for Load now and Base load tomorrow. The
# default; the shipped value is the one with the lowest held-out log-loss in StudentLife.
# Sensitivity check (#210): W in {1, 2, 3, 5, 7}, whether any chosen action changes.
LOAD_WINDOW_DAYS: int = 3

# Weights on Stress next = low / med / high in E[stress next] (the cost side of the utility).
# Sensitivity check (#210): 0 / 0.25 / 1 and 0 / 0.75 / 1; whether any chosen action changes.
STRESS_WEIGHTS: list[float] = [0.0, 0.5, 1.0]

# Load level from the unweighted count of deadlines in the window (#14, #15, and the StudentLife
# tables #16, #18): at most low_max is low, at most med_max is med, more is high (0 / 1 / 2+).
# Sensitivity check (#210): exams counted as 2 deadlines, and deadlines counted by grade weight;
# whether any chosen action changes.
LOAD_CUTS: dict[str, int] = {"low_max": 0, "med_max": 1}

# --- Assumed numbers: learned tables and their evidence -----------------------------------------
# Used by the CSV builders (oulad_v3, linking_v3) and the extension's evidence, not by the
# generators in hand_built_v3.

# Days of VLE activity before the exam that stand in for Preparation in OULAD (#10); OULAD has no
# study hours, so this window is a proxy.
# Sensitivity check (#210): 7 and 28 days.
PREP_WINDOW_DAYS: int = 14

# A module is easy / hard when its class mean is more than this many points above / below the
# course mean, otherwise med (#5 and its Canvas evidence).
# Sensitivity check (#210): +/- 3 and +/- 8 points.
MODULE_DIFFICULTY_POINTS: int = 5

# Study so far from the timer (#2 evidence): study days per week (sum of min(1, minutes / 30)); at
# most low_max is low, at most med_max is med, more is high.
# Sensitivity check (#210): each cut +/- 1.
STUDY_SPACING_CUTS: dict[str, int] = {"low_max": 2, "med_max": 4}

# A course gets its own linking table (#11) only with at least this many students in the pooled
# years (30 per decile); otherwise it uses the table pooled over all courses.
# Sensitivity check (#210): 100 and 1,000 students.
LINKING_MIN_STUDENTS: int = 300

# Which rank defines the Mastery child column (#6), named as the publish_v3 variant it selects:
# "course_relative" ranks a score among all the non-exam assessment scores of its presentation and
# learns Exam standing (#10) from every assessment as an exam proxy (Brenden, issue #218 Q1 and Q2,
# Dec 2); "within_assessment" ranks it within its own assessment and learns #10 from the six real
# exams, tied across Exam difficulty (the default before issue #270).
# Sensitivity check (#210): the `within_assessment` variant of publish_v3.
MASTERY_RANK_SCOPE: str = "course_relative"

# Every assumed number above, by name: the rows of design-v3's assumed-numbers table (Decision
# layer). The sweep (#210) compares its coverage against this tuple.
ASSUMED_CONSTANTS: tuple[str, ...] = (
    "THETA", "CRAM", "PREP_BASE", "PREP_GAIN", "PREP_DIMINISH", "PREP_SPACING", "PREP_WINDOW_DAYS", "LAMBDA_PRESETS",
    "DAILY_CAP_HOURS", "LOAD_WINDOW_DAYS", "LOAD_CUTS", "STRESS_WEIGHTS", "MODULE_DIFFICULTY_POINTS",
    "STUDY_SPACING_CUTS", "LINKING_MIN_STUDENTS", "MASTERY_RANK_SCOPE",
)

# --- Numerical tolerance (not a model assumption, no sweep) -------------------------------------

# Round-half-up guard for Overall mastery (#9) when the coverage weights are not whole numbers: a
# weighted mean within ROUND_EPS below a half is treated as the half, so floating-point error in
# sum(w_i * level_i) / sum(w_i) can never turn a true x.5 into a round-down. Whole-number weights
# (the design-v3 case) use exact integer arithmetic and never need it.
ROUND_EPS: float = 1e-9
