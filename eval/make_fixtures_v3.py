"""Writes shared/fixtures/inference-v3.json: grade and stress queries with the pgmpy answers the TypeScript
port (extension/src/model/v3/) must reproduce to 1e-9 (design-v3, Inference: golden vectors).

Run from the repo root after any change to priors/tables/cpts-v3.json, the networks or the generators:
    python eval/make_fixtures_v3.py
Every number comes from pgmpy VariableElimination through bsp_eval.network_v3, on the published tables.
The file records the model version and a sha256 of the tables it was made from, so a stale copy is
detectable. Seeded, so the output is byte-for-byte the same on every run.
Research basis: pgmpy VariableElimination is the reference (Koller & Friedman, PGM, ch. 9).
"""

import hashlib
import itertools
import json
import random
from pathlib import Path

from bsp_eval.network_v3 import (
    build_grade_network,
    build_stress_network,
    expected_stress_next,
    load_cpts,
    query_final,
    query_stress,
)
from bsp_priors.constants_v3 import DAYS_LEFT, HOURS, PCT_BINS, STRESS_WEIGHTS
from bsp_priors.hand_built_v3 import p_at_least

ROOT = Path(__file__).parents[1]
CPTS = ROOT / "priors" / "tables" / "cpts-v3.json"
OUT = ROOT / "shared" / "fixtures" / "inference-v3.json"
TOLERANCE = 1e-9  # what the TypeScript port must meet; regenerating must agree to 1e-12
KS = (3, 4, 6)
W = [0.5, 0.3, 0.4, 0.6, 0.25, 0.7, 0.35]  # 0.5 makes the Final % table symmetric and hides argument swaps
TARGETS = [50, 64, 72, 74, 80, 90, 60, 85, 68]  # 74 lies inside the 72-75 bin
COURSEWORK = ["<50", "64-67", "72-75", "85-89", "90-100", "55-59", "80-84"]
COVERAGE = {3: [[1, 2, 3], [2, 1, 1]], 4: [[1, 2, 3, 4], [3, 1, 1, 2]], 6: [[1, 1, 2, 2, 3, 5], [4, 1, 1, 1, 2, 3]]}
COURSES = {"ANTH 100": "hard", "APSC 107": "easy"}  # courses with their own exam_pct linking table
MASTERY = ["high", "low", "med", "high", "low", "med"]  # M_i cycled over the modules
DIFFICULTY = ["hard", "easy", "med", "hard", "med", "easy"]  # D_i cycled over the modules


def cpts_sha256(cpts: dict) -> str:
    """Hash of the table content (canonical JSON), so line endings and key order cannot change it."""
    return hashlib.sha256(json.dumps(cpts, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def _scenarios(K: int) -> list[tuple[str, dict]]:
    """Six evidence patterns over K modules, each as (name, parts) with parts for `_evidence`."""
    half = list(range(1, (K + 1) // 2 + 1))
    odd, even = list(range(1, K + 1, 2)), list(range(2, K + 1, 2))
    everyone = list(range(1, K + 1))
    return [
        ("none graded, nothing else known", {}),
        ("none graded, course difficulty and study known", {"cd": "med", "study": "low"}),
        ("some graded, mastery and difficulty, study unobserved", {"m": half, "d": half[:1]}),
        ("some graded, mastery on some modules and difficulty on others, study known",
         {"m": odd, "d": even, "study": "high"}),
        ("all graded, mastery and difficulty, everything known",
         {"m": everyone, "d": everyone, "cd": "hard", "study": "med"}),
        ("all graded, mastery only, study unobserved", {"m": everyone, "cd": "easy"}),
    ]


def _evidence(days: str, cw: str, *, m: list[int] = (), d: list[int] = (), cd: str | None = None,
              study: str | None = None) -> dict:
    """Evidence by node name: Days left and Coursework % always; the rest when known (design-v3, Evidence sets)."""
    ev = {"days_left": days, "coursework_pct": cw}
    if cd:
        ev["course_difficulty"] = cd
    if study:
        ev["study_so_far"] = study
    ev.update({f"module_difficulty_{i}": DIFFICULTY[i - 1] for i in d})
    ev.update({f"mastery_{i}": MASTERY[i - 1] for i in m})
    return ev


def _grade_vector(cpts: dict, name: str, K: int, w: float, coverage: list[int] | None, course: str | None,
                  t: int, evidence: dict) -> dict:
    """One grade query: the 11-bin Final % distribution and P(final >= t) for each of the six hours values."""
    if course:
        assert course in cpts["tables"]["exam_pct"]["by_course"], f"{course} has no linking table"
    model = build_grade_network(cpts, K, w, coverage, course)
    dists = [query_final(model, evidence, h) for h in HOURS]
    return {"name": name, "K": K, "w": w, "coverage": coverage, "course": course, "t": t, "evidence": evidence,
            "final_pct": dists, "p_at_least": [p_at_least(dist, t) for dist in dists]}


def _grade_vectors(cpts: dict) -> list[dict]:
    rng = random.Random(202)
    vectors = []
    for K in KS:
        for scenario, parts in _scenarios(K):
            for days in DAYS_LEFT:
                w, t, cw = rng.choice(W), rng.choice(TARGETS), rng.choice(COURSEWORK)
                coverage = rng.choice([None, *COVERAGE[K]])
                vectors.append(_grade_vector(cpts, f"K={K}, {days}, {scenario}", K, w, coverage, None, t,
                                             _evidence(days, cw, **parts)))
    full = {"m": [1, 2, 3], "d": [1, 2, 3], "cd": "hard", "study": "med"}
    for course, K, days, w, t, cw, coverage, parts in [  # linking tables of single courses; the pooled twin comes first
        (None, 3, "d3_7", 0.4, 74, "72-75", None, full),
        ("ANTH 100", 3, "d3_7", 0.4, 74, "72-75", None, full),
        ("APSC 107", 4, "le2", 0.6, 64, "64-67", COVERAGE[4][0], {"m": [1, 2], "cd": "easy"}),
        ("ANTH 100", 6, "gt7", 0.3, 80, "85-89", COVERAGE[6][1], {"d": [1, 2, 3], "cd": "hard", "study": "low"}),
    ]:
        vectors.append(_grade_vector(cpts, f"K={K}, {days}, " + (f"linking table of {course}" if course else "pooled twin"),
                                     K, w, coverage, course, t, _evidence(days, cw, **parts)))
    return vectors


def _stress_vectors(cpts: dict) -> list[dict]:
    """The full grid of stress evidence: Days left x Load now x Base load tomorrow x (no tap or each Stress now)."""
    t = cpts["tables"]
    model = build_stress_network(cpts)
    taps = [None, *t["stress_now"]["states"]]
    vectors = []
    for days, load, base, tap in itertools.product(DAYS_LEFT, t["load_now"]["states"],
                                                   t["base_load_tomorrow"]["states"], taps):
        ev = {"days_left": days, "load_now": load, "base_load_tomorrow": base}
        if tap:
            ev["stress_now"] = tap
        totals = [*HOURS, HOURS[-1] + 1]  # total hours 6 is evaluated at 5
        vectors.append({"name": f"{days}, load {load}, base {base}, " + (f"tap {tap}" if tap else "no tap"),
                        "evidence": ev, "stress_next": [query_stress(model, ev, h) for h in totals],
                        "expected_stress": [expected_stress_next(model, ev, h) for h in totals]})
    return vectors


def build() -> dict:
    cpts = load_cpts(CPTS)
    return {
        "model_version": cpts["model_version"], "cpts_sha256": cpts_sha256(cpts), "tolerance": TOLERANCE,
        "hours": HOURS, "total_hours": [*HOURS, HOURS[-1] + 1], "pct_bins": PCT_BINS,
        "stress_states": cpts["tables"]["stress_next"]["states"], "stress_weights": STRESS_WEIGHTS,
        "grade": _grade_vectors(cpts), "stress": _stress_vectors(cpts),
    }


def render(data: dict) -> str:
    """One vector per line, so a changed vector shows up as one changed line in a diff."""
    head = json.dumps({k: v for k, v in data.items() if k not in ("grade", "stress")})[:-1]
    lines = [head]
    for key in ("grade", "stress"):
        lines.append(f', "{key}": [\n' + ",\n".join(json.dumps(v) for v in data[key]) + "\n]")
    return "".join(lines) + "}\n"


if __name__ == "__main__":
    data = build()
    OUT.write_text(render(data))
    print(f"wrote {len(data['grade'])} grade and {len(data['stress'])} stress vectors to {OUT}")
