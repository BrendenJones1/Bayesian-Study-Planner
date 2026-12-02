"""Named scenarios built from the personas, and the results table the report and video quote.

SIMULATED DATA ONLY (see `bsp_eval.personas`). Every scenario is a persona changed with
`dataclasses.replace`, planned by the real demo pipeline (`bsp_eval.demo.pipeline.decide`: bounds,
pgmpy variable elimination on the grade and stress networks, the exact DP) on a given set of
tables. Nothing here estimates a probability or tunes a number: a scenario is plain data, fixed
before any plan was computed, and the file `eval/results/personas_v3.md` reports what the model
does with it, including where the model does not do what the course project asks for
(docs/design-v3.md, "Evaluation and demonstration": a failed relation is a finding to report,
not a reason to adjust a persona).

The two table variants are the committed `priors/tables/cpts-v3.json` (`course_relative`, the default since
issue #270: mastery ranked within the whole presentation, exam standing from every assessment as an exam
proxy) and the in-memory `within_assessment` build of `bsp_priors.publish_v3.build` (the previous default:
mastery ranked within each assessment). The second is never committed.

CLI: python -m bsp_eval.scenarios --out eval/results/personas_v3.md
"""

from __future__ import annotations

import argparse
from collections.abc import Sequence
from dataclasses import dataclass, replace
from pathlib import Path

from bsp_priors.constants_v3 import LAMBDA_PRESETS
from bsp_priors.publish_v3 import build as build_cpts

from bsp_eval.decision import ACTIONS, compare
from bsp_eval.demo.pipeline import (
    CPTS_PATH,
    DEFAULT_DATE,
    Day,
    budget,
    decide,
    persona_busy,
    stored_records,
)
from bsp_eval.network_v3 import load_cpts
from bsp_eval.personas import (
    ADVANCED,
    PERSONAS,
    SCENARIOS,
    STRUGGLING,
    TYPICAL,
    Course,
    Persona,
)

COMMITTED, OTHER = "course_relative", "within_assessment"  # the committed tables and the in-memory comparison
SWEEP_LAMBDAS = (0.1, 0.4, 0.5, 1, 2, 5, 10, 20, 50)  # the three presets 0.5 / 1 / 2 (#286) and six other values, for issue #218 Q21
DAYS_LEFT_DAYS = {"gt7": 10, "d3_7": 5, "le2": 2}  # exam_in_days that give each Days left state
PRESETS = tuple(LAMBDA_PRESETS)  # grades, balanced, wellbeing

# A student far below a target that the bounds do not settle. Bounds first (5g) allows every target up to
# "full marks on everything still ungraded", but the grade network keeps the ungraded coursework at the
# current average, so the network can give such a target P = 0 at every hour (UNREACHABLE below). FAR_BELOW is
# the case that is far below but still reachable in the network: coursework 50% on 30% graded and an exam worth
# half the grade put the network's best case at 75%, the target is 70%, so the exam must score about 90%.
# Struggling evidence, one course, so only the EU table can send this student to rest.
FAR_BELOW = Persona(
    name="far-below",
    description="One exam in 4 days, target 70% with coursework at 50% on 30% graded (the exam must score about "
                "90%), low mastery, low study so far, high stress tapped.",
    courses=(Course("MATH 100", exam_in_days=4, K=5, w=0.5, target=0.70, coursework_score=0.50, graded_weight=0.3,
                    mastery=("low", "low", "low", None, None), difficulty=(None,) * 5, study_so_far="low"),),
    deadlines=(0, 1),
    stress_tap="high",
    lam="wellbeing",
    hours=6,
)

# The same student with a target the bounds let through but the network gives P = 0 at every hour (coursework
# 45%, target 80%: best case in the network 72.5%, best case by bounds 83.5%).
UNREACHABLE = replace(FAR_BELOW, name="unreachable-in-network", description=(
    "The far-below student with an 80% target and coursework at 45% on 30% graded: inside the bounds' range "
    "(best case 83.5%), above everything the network can reach (72.5%)."),
    courses=(replace(FAR_BELOW.courses[0], target=0.80, coursework_score=0.45),))

# One day with three courses the student is differently placed in: strong in MATH 101, weak in CHEM 121,
# in between in MATH 200 (the first course of each persona), with the exams spread over 3 to 6 days.
MIXED = Persona(
    name="mixed",
    description="Three exams in 3 to 6 days: MATH 101 taken from the advanced student, CHEM 121 from the struggling "
                "student and MATH 200 from the typical student, with their evidence and targets unchanged.",
    courses=(ADVANCED.courses[0], replace(STRUGGLING.courses[1], exam_in_days=6),
             replace(TYPICAL.courses[0], exam_in_days=5)),
    deadlines=(1,),
    stress_tap=None,
    lam="balanced",
    hours=6,
)


@dataclass(frozen=True)
class Scenario:
    name: str
    group: str  # persona, lambda, difficulty, days-left, far-below, multi-course or rest-day
    persona: Persona
    what: str  # what differs from the base student, for the results table


def with_difficulty(persona: Persona, level: str, modules: str = "all") -> Persona:
    """The same student with every module (or only the graded, or only the ungraded ones) at `level`."""
    def one(c: Course) -> Course:
        hit = [m is not None if modules == "graded" else m is None if modules == "ungraded" else True
               for m in c.mastery]
        return replace(c, difficulty=tuple(level if h else None for h in hit))
    return replace(persona, courses=tuple(one(c) for c in persona.courses))


def first_course_alone(persona: Persona, days_state: str) -> Persona:
    """The persona's first course on its own, its exam moved to the Days left state's `exam_in_days`."""
    return replace(persona, courses=(replace(persona.courses[0], exam_in_days=DAYS_LEFT_DAYS[days_state]),))


def build_scenarios() -> list[Scenario]:
    out = [Scenario(f"persona-{n}", "persona", p, "the persona as written, Balanced") for n, p in PERSONAS.items()]
    out += [Scenario(f"lambda-{n}-{preset}", "lambda", replace(p, lam=preset), f"lambda = {LAMBDA_PRESETS[preset]}")
            for n, p in PERSONAS.items() for preset in PRESETS]
    out += [Scenario(f"difficulty-{n}-{level}-{modules}", "difficulty", with_difficulty(p, level, modules),
                     f"{level}: {label}")
            for n, p in PERSONAS.items() for level in ("easy", "hard")
            for modules, label in (("all", "all modules"), ("graded", "graded modules only"),
                                   ("ungraded", "ungraded modules only"))]
    out += [Scenario(f"days-left-{n}-{state}", "days-left", first_course_alone(p, state),
                     f"first course alone, exam in {DAYS_LEFT_DAYS[state]} days ({state})")
            for n, p in PERSONAS.items() for state in DAYS_LEFT_DAYS]
    out += [Scenario(f"far-below-{preset}", "far-below", replace(FAR_BELOW, lam=preset), f"lambda = {LAMBDA_PRESETS[preset]}")
            for preset in PRESETS]
    out += [Scenario(f"unreachable-in-network-{preset}", "far-below", replace(UNREACHABLE, lam=preset),
                     f"P = 0 at every hour, lambda = {LAMBDA_PRESETS[preset]}") for preset in ("grades", "wellbeing")]
    out.append(Scenario("multi-course-mixed", "multi-course", MIXED, "strong, weak and middling courses on one day"))
    out += [Scenario(n, "rest-day", p, "both targets settled by bounds") for n, p in SCENARIOS.items()]
    return out


def plan_day(persona: Persona, cpts: dict) -> Day:
    """One persona planned the way `python -m bsp_eval.demo` plans it: busy time or manual hours give H."""
    busy = persona_busy(persona, DEFAULT_DATE) or None
    H, _, source = budget(DEFAULT_DATE, busy, persona.hours, stored_records(persona, DEFAULT_DATE))
    return decide(persona, cpts, DEFAULT_DATE, H, persona.lam, source)


def row(scenario: Scenario, day: Day, variant: str) -> dict:
    return {"scenario": scenario.name, "group": scenario.group, "what": scenario.what, "variant": variant,
            "persona": scenario.persona.name, "lam_name": day.lam_name, "lam": day.lam, "H": day.H,
            "plan": day.plan, "total": sum(day.result.dp.hours), "eu": day.result.dp.eu,
            "p": {c.code: day.p[i] for i, c in enumerate(day.courses)},
            "bounds": {c.code: (b.reason if b else None) for c, b in zip(day.courses, day.bounds)},
            "s": day.s}


def run_all(cpts: dict) -> list[dict]:
    """One row per scenario on these tables: plan, total hours, EU, and per course P(final >= t) at 0 to 5 h."""
    return [row(s, plan_day(s.persona, cpts), cpts["variant"]) for s in build_scenarios()]


def lambda_sweep(cpts: dict, lambdas: Sequence[float] = SWEEP_LAMBDAS) -> dict[str, list[tuple[float, dict[str, int]]]]:
    """Each persona's (and the far-below student's) plan at every lambda, from one set of queries per student.

    The networks do not depend on lambda (stress never changes P(grade), 5e), so the P and S of the
    student's own day are re-used and only the DP is run again.
    """
    out = {}
    for name, persona in {**PERSONAS, FAR_BELOW.name: FAR_BELOW}.items():
        day = plan_day(persona, cpts)
        fixed = [b is not None for b in day.bounds]
        out[name] = [(lam, dict(zip(day.codes, compare(day.p, day.s, lam, day.H, fixed=fixed).dp.hours)))
                     for lam in lambdas]
    return out


def sweep_thresholds(sweep: list[tuple[float, dict[str, int]]]) -> tuple[float | None, float | None]:
    """(smallest lambda whose plan differs from the plan at the first lambda, smallest lambda with a rest day)."""
    first = sweep[0][1]
    changes = next((lam for lam, plan in sweep if plan != first), None)
    rest = next((lam for lam, plan in sweep if not any(plan.values())), None)
    return changes, rest


def by_name(rows: list[dict]) -> dict[str, dict]:
    return {r["scenario"]: r for r in rows}


def p_falls(rows: list[dict]) -> list[tuple[str, str, str, int]]:
    """(scenario, variant, course, hours) wherever P(final >= t) at `hours` + 1 is lower than at `hours`."""
    return [(r["scenario"], r["variant"], c, h) for r in rows for c, p in r["p"].items()
            for h in range(len(ACTIONS) - 1) if p[h + 1] < p[h] - 1e-12]


# ------------------------------------------------------------------ the results file

NEVER = "never in this range"


def _plan(r: dict) -> str:
    return ", ".join(f"{c} {h}" for c, h in r["plan"].items()) + f" ({r['total']} h)"


def _lam(x: float | None) -> str:
    return NEVER if x is None else f"{x:g}"


def _verdict(rows: dict[str, dict], a: str, b: str) -> str:
    return f"{'identical' if rows[a]['plan'] == rows[b]['plan'] else 'different'} ({_plan(rows[a])} vs {_plan(rows[b])})"


def findings(d: dict[str, dict], r: dict[str, dict], sweeps: dict[str, dict], falls: list) -> list[str]:
    """The findings, written from the rows, so they cannot disagree with the tables below them."""
    variants = ((f"{COMMITTED} (committed)", d), (OTHER, r))
    out = ["Q1 (difficulty): the same student with all modules easy vs all modules hard gets plans that are, under the "
           + "; under the ".join(f"{label}: " + ", ".join(f"{n} {_verdict(rows, f'difficulty-{n}-easy-all', f'difficulty-{n}-hard-all')}"
                                                 for n in PERSONAS) for label, rows in variants) + "."]
    same = {label: [n for n in PERSONAS if len({tuple(rows[f"lambda-{n}-{p}"]["plan"].values()) for p in PRESETS}) == 1]
            for label, rows in variants}
    presets = " / ".join(f"{x:g}" for x in LAMBDA_PRESETS.values())
    out.append(f"Q21 (lambda): the three presets {presets} give the same plan for "
               + " and for ".join(f"{len(v)} of {len(PERSONAS)} personas under {label}" for label, v in same.items())
               + ". Smallest lambda in the sweep (0.1 to 50) at which a persona's plan changes, committed tables: "
               + "; ".join(f"{n} {_lam(sweep_thresholds(s)[0])}" for n, s in sweeps[COMMITTED].items() if n in PERSONAS)
               + "; and at which it becomes a rest day: "
               + "; ".join(f"{n} {_lam(sweep_thresholds(s)[1])}" for n, s in sweeps[COMMITTED].items() if n in PERSONAS) + ".")
    out.append("Known behaviour (far below the target): the far-below student (target 70%, coursework 50%) at Well-being "
               f"first, lambda {LAMBDA_PRESETS['wellbeing']:g}, "
               + "; ".join(f"{label}: " + ("rests" if rows["far-below-wellbeing"]["total"] == 0 else f"is given {_plan(rows['far-below-wellbeing'])}")
                           + f" (Balanced: {_plan(rows['far-below-balanced'])}; Grades first: {_plan(rows['far-below-grades'])})"
                           for label, rows in variants)
               + ". Smallest lambda in the sweep at which this student rests: "
               + "; ".join(f"{label} {_lam(sweep_thresholds(sweeps[v]['far-below'])[1])}"
                           for label, v in ((f"{COMMITTED} (committed)", COMMITTED), (OTHER, OTHER))) + ".")
    top = max(max(p) for p in d["unreachable-in-network-grades"]["p"].values())
    out.append("Bounds first lets a target through that the network cannot reach: an 80% target on 45% coursework is inside "
               f"the bounds' range (best case 83.5%), but the network keeps ungraded coursework at the current average, so "
               f"its largest P(final >= t) is {top:.4f} and the student rests at every lambda: no hour can change a "
               "probability of 0, so this is not the threshold-reward behaviour (unreachable-in-network-*).")
    out.append("Days left (the first course alone at gt7, d3_7 and le2), the total hours chosen: "
               + "; ".join(f"{label}: " + ", ".join(f"{n} {'/'.join(str(rows[f'days-left-{n}-{s}']['total']) for s in DAYS_LEFT_DAYS)}"
                                                    for n in PERSONAS) for label, rows in variants) + ".")
    out.append("The struggling persona's first course gets "
               f"{d['persona-struggling']['plan']['MATH 100']} h under the committed {COMMITTED} tables and "
               f"{r['persona-struggling']['plan']['MATH 100']} h under {OTHER}.")
    out.append(f"P(final >= t) falls with hours in {len(falls)} (scenario, variant, course, hour) cases in this file"
               + (f", for example {falls[0][0]} / {falls[0][1]} / {falls[0][2]} from {falls[0][3]} h to {falls[0][3] + 1} h." if falls else "."))
    return out


def render(default_rows: list[dict], relative_rows: list[dict], default_sweeps: dict, relative_sweeps: dict) -> str:
    """The results file, deterministic: no time, no path, no random number."""
    d, r = by_name(default_rows), by_name(relative_rows)
    sweeps = {COMMITTED: default_sweeps, OTHER: relative_sweeps}
    L = ["# Personas and difficulty scenarios (v3): findings first, then the tables", ""]
    L += [f"- {f}" for f in findings(d, r, sweeps, p_falls(default_rows) + p_falls(relative_rows))]
    L += [("- These are questions for the project owner (issue #218, Q1 and Q21). Nothing in this file was tuned: no "
           "persona, constant, target or scenario was changed to make a relation hold."), "",
          ("Simulated students only (`eval/bsp_eval/personas.py`, `eval/bsp_eval/scenarios.py`). Regenerate with "
          "`python -m bsp_eval.scenarios --out eval/results/personas_v3.md`; `eval/tests/test_personas_v3.py` "
          "regenerates it and compares. Planned day 2026-12-07. Plan = hours per course in exam order. "
          "EU = the plan's expected utility, the sum of P(final >= t) minus lambda times E[stress next]. "
          f"**{COMMITTED}** = the committed `priors/tables/cpts-v3.json` (the default since issue #270); **{OTHER}** = "
          f"`python -m bsp_priors.publish_v3 --variant {OTHER}`, the previous default, built in memory, never committed."), "",
          f"## Plans, {COMMITTED} (committed) and {OTHER} side by side", "",
          f"| Scenario | What | lambda | H | {COMMITTED} plan | {COMMITTED} EU | {OTHER} plan | {OTHER} EU |",
          "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    for name, a in d.items():
        b = r[name]
        L.append(f"| {name} | {a['what']} | {a['lam_name']} ({_lam(a['lam'])}) | {a['H']} | {_plan(a)} | {a['eu']:.4f} "
                 f"| {_plan(b)} | {b['eu']:.4f} |")
    L += ["", "## Lambda sweep (issue #218, Q21)", "",
          ("The plan of each student at each lambda, on the student's own day, as total hours (hours per course). "
          "Changes at: the smallest lambda in the sweep whose plan differs from the plan at lambda 0.1. "
          "Rests at: the smallest lambda at which every course gets 0 h."), ""]
    for variant, sw in sweeps.items():
        L += [f"### {variant}", "", "| Student | " + " | ".join(_lam(x) for x in SWEEP_LAMBDAS) + " | Changes at | Rests at |",
              "| --- | " + " | ".join("---" for _ in SWEEP_LAMBDAS) + " | --- | --- |"]
        for n, s in sw.items():
            ch, rest = sweep_thresholds(s)
            L.append(f"| {n} | " + " | ".join(f"{sum(p.values())} h ({'/'.join(map(str, p.values()))})" for _, p in s)
                     + f" | {_lam(ch)} | {_lam(rest)} |")
        L.append("")
    L += ["## P(final >= t) for every scenario, course and action", "",
          "Six values per course, 0 h to 5 h. A course settled by bounds shows 0 or 1 at every hour (no query).", "",
          "| Scenario | Variant | Course | 0 h | 1 h | 2 h | 3 h | 4 h | 5 h |", "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for name in d:
        for variant, rows in ((COMMITTED, d), (OTHER, r)):
            L += [f"| {name} | {variant} | {c} | " + " | ".join(f"{x:.4f}" for x in p) + " |"
                  for c, p in rows[name]["p"].items()]
    return "\n".join(L) + "\n"


def results_text() -> str:
    """The whole results file from the committed tables and the in-memory within_assessment build."""
    default, relative = load_cpts(CPTS_PATH), build_cpts(variant=OTHER)
    return render(run_all(default), run_all(relative), lambda_sweep(default), lambda_sweep(relative))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m bsp_eval.scenarios", description=__doc__.split("\n")[0])
    ap.add_argument("--out", type=Path, default=Path("eval/results/personas_v3.md"))
    a = ap.parse_args(argv)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(results_text())
    print(f"Wrote {a.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
