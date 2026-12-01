"""Simulated students for the v3 demo pipeline (docs/design-v3.md, "Evaluation and demonstration").

SIMULATED DATA ONLY. No field here comes from a real student, a real Canvas account or any
dataset; the course codes are real UBC courses so that each one picks up its own course difficulty
and linking table from cpts-v3.json, nothing more.

Each persona is plain data, written to match the design's description of the type before any plan
was computed (struggling: mastery mostly low, little study so far, coursework near or below the
target, heavy load; typical: med; advanced: high, coursework above the target). Days are counted
from the planned day: an exam `exam_in_days=4` is four days after it. Scores and weights are
fractions of the final grade (0.62, not 62).
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Course:
    """One course with an upcoming exam, as the extension would read it from Canvas."""

    code: str  # a UBC course code; picks course difficulty and the linking table from cpts-v3.json
    exam_in_days: int  # whole days from the planned day to the exam
    K: int  # modules on the exam, 3 to 8
    w: float  # the exam's share of the final grade
    target: float  # grade target t
    coursework_score: float  # weighted mean on graded coursework so far (c)
    graded_weight: float  # share of the final grade graded so far (G), at most 1 - w
    mastery: tuple[str | None, ...]  # K entries: low / med / high for a graded module, None if ungraded
    difficulty: tuple[str | None, ...]  # K entries: easy / med / hard when class statistics are visible, else None
    study_so_far: str | None  # low / med / high from the timer or an override; None if unobserved
    coverage: tuple[int, ...] | None = None  # whole-number coverage weights of the K modules; equal when None

    def __post_init__(self) -> None:
        if not len(self.mastery) == len(self.difficulty) == self.K:
            raise ValueError(f"{self.code}: mastery and difficulty need K = {self.K} entries each")
        if self.graded_weight > 1 - self.w + 1e-9:
            raise ValueError(f"{self.code}: graded coursework {self.graded_weight} exceeds the coursework share {1 - self.w}")


@dataclass(frozen=True)
class Persona:
    """A simulated student on one planned day."""

    name: str
    description: str
    courses: tuple[Course, ...]
    deadlines: tuple[int, ...]  # other dated Canvas items worth points, in days from the planned day
    stress_tap: str | None  # low / med / high tapped on the planned day, or None
    lam: str  # LAMBDA_PRESETS key: grades, balanced or wellbeing
    hours: int  # manual hours for the day, used when there is no free/busy data
    busy: tuple[tuple[float, float], ...] = ()  # busy intervals on the planned day, local hours (9.5 = 09:30)
    stored: tuple[tuple[str, float, float, int], ...] = ()  # planner blocks already on the calendar that day:
    # (course, start hour, end hour, the action's hours), as if written by an earlier run


STRUGGLING = Persona(
    name="struggling",
    description="Three exams in 4 to 9 days, mostly low mastery, little study so far, coursework near or "
                "below the target, two assignments due in the next two days.",
    courses=(
        Course("MATH 100", exam_in_days=4, K=5, w=0.5, target=0.64, coursework_score=0.62, graded_weight=0.45,
               mastery=("low", "low", "med", None, None), difficulty=("hard", None, "med", None, None),
               study_so_far="low"),
        Course("CHEM 121", exam_in_days=6, K=4, w=0.45, target=0.60, coursework_score=0.58, graded_weight=0.5,
               mastery=("low", "med", None, None), difficulty=(None, None, None, None), study_so_far="low"),
        Course("ECON 101", exam_in_days=9, K=6, w=0.5, target=0.60, coursework_score=0.61, graded_weight=0.4,
               mastery=("med", "low", "low", None, None, None), difficulty=(None, "hard", None, None, None, None),
               study_so_far=None),
    ),
    deadlines=(0, 1),
    stress_tap="high",
    lam="balanced",
    hours=6,
)

TYPICAL = Persona(
    name="typical",
    description="Three exams in 3 to 10 days, med mastery and study so far, coursework around the target, "
                "busy 09:00-18:00 with classes and work.",
    courses=(
        Course("MATH 200", exam_in_days=3, K=4, w=0.4, target=0.72, coursework_score=0.74, graded_weight=0.5,
               mastery=("med", "med", "high", None), difficulty=("med", None, None, None), study_so_far="med"),
        Course("COSC 111", exam_in_days=5, K=5, w=0.45, target=0.72, coursework_score=0.71, graded_weight=0.45,
               mastery=("med", "low", "med", None, None), difficulty=(None, None, None, None, None),
               study_so_far="med"),
        Course("MATH 221", exam_in_days=10, K=6, w=0.5, target=0.68, coursework_score=0.75, graded_weight=0.35,
               mastery=("med", "med", None, None, None, None), difficulty=(None, None, None, None, None, None),
               study_so_far=None),
    ),
    deadlines=(1,),
    stress_tap=None,
    lam="balanced",
    hours=4,
    busy=((9, 18),),
)

ADVANCED = Persona(
    name="advanced",
    description="Two exams in 3 and 8 days, high mastery, high study so far, coursework well above the "
                "target, nothing else due.",
    courses=(
        Course("MATH 101", exam_in_days=3, K=6, w=0.5, target=0.85, coursework_score=0.91, graded_weight=0.45,
               mastery=("high", "high", "high", "med", None, None), difficulty=("hard", None, None, None, None, None),
               study_so_far="high"),
        Course("ECON 101", exam_in_days=8, K=4, w=0.4, target=0.80, coursework_score=0.90, graded_weight=0.55,
               mastery=("high", "high", "med", None), difficulty=(None, None, None, None), study_so_far="high"),
    ),
    deadlines=(),
    stress_tap=None,
    lam="balanced",
    hours=6,
)

PERSONAS: dict[str, Persona] = {p.name: p for p in (STRUGGLING, TYPICAL, ADVANCED)}

# A re-plan that clears the day. Last night's run put two blocks on this day's calendar; since then
# the last coursework marks came in and settle both targets by arithmetic alone (bounds first, 5g):
# ECON 101 is taken for a pass (50%) and is already locked in, and MATH 101's 85% is out of reach.
REST_DAY = Persona(
    name="rest-day",
    description="Both remaining targets settled by bounds after the last coursework marks; last night's "
                "blocks for the day are still on the calendar.",
    courses=(
        Course("ECON 101", exam_in_days=3, K=4, w=0.3, target=0.50, coursework_score=0.80, graded_weight=0.7,
               mastery=("med", "high", "med", "med"), difficulty=(None, None, None, None), study_so_far="med"),
        Course("MATH 101", exam_in_days=5, K=5, w=0.4, target=0.85, coursework_score=0.70, graded_weight=0.6,
               mastery=("med", "med", "low", "med", None), difficulty=(None, None, None, None, None),
               study_so_far="med"),
    ),
    deadlines=(),
    stress_tap=None,
    lam="balanced",
    hours=6,
    stored=(("ECON 101", 8, 10, 2), ("MATH 101", 10, 13, 3)),
)

SCENARIOS: dict[str, Persona] = {REST_DAY.name: REST_DAY}
