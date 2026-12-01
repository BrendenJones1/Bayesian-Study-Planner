"""Issue #202: shared/fixtures/inference-v3.json is what pgmpy answers on cpts-v3.json now, and it covers the required cases.

The TypeScript port (extension/src/model/v3/) reads the same file, so these tests keep both implementations
pinned to one set of vectors.
"""

import importlib.util
import json
import math
from pathlib import Path

import pytest
from bsp_eval.network_v3 import (
    build_grade_network,
    build_stress_network,
    expected_stress_next,
    load_cpts,
    p_final_at_least,
    query_final,
)
from bsp_priors.constants_v3 import DAYS_LEFT, HOURS, PCT_BINS

ROOT = Path(__file__).parents[2]
FIXTURE = ROOT / "shared" / "fixtures" / "inference-v3.json"
README = ROOT / "shared" / "fixtures" / "README.md"
_spec = importlib.util.spec_from_file_location("make_fixtures_v3", ROOT / "eval" / "make_fixtures_v3.py")
assert _spec and _spec.loader
gen = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(gen)
FX = json.loads(FIXTURE.read_text())
GRADE, STRESS = FX["grade"], FX["stress"]
CPTS = load_cpts(gen.CPTS)
REGEN_HINT = "run: python eval/make_fixtures_v3.py"


@pytest.fixture(scope="module")
def regenerated() -> dict:
    return json.loads(gen.render(gen.build()))


def _differences(a, b, path="$", tol=1e-12) -> list[str]:
    """Where two parsed JSON values differ: structure and strings exactly, floats within tol."""
    if isinstance(a, dict) and isinstance(b, dict):
        if list(a) != list(b):
            return [f"{path}: keys {list(a)} != {list(b)}"]
        return [d for k in a for d in _differences(a[k], b[k], f"{path}.{k}", tol)]
    if isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            return [f"{path}: length {len(a)} != {len(b)}"]
        return [d for i, (x, y) in enumerate(zip(a, b)) for d in _differences(x, y, f"{path}[{i}]", tol)]
    if isinstance(a, float) and isinstance(b, float):
        return [] if math.isclose(a, b, rel_tol=0, abs_tol=tol) else [f"{path}: {a!r} != {b!r}"]
    return [] if a == b and type(a) is type(b) else [f"{path}: {a!r} != {b!r}"]


def test_criterion_5_the_fixture_was_made_from_the_committed_cpts_v3_json():
    """Fails with the reason when the tables changed and the fixture was not regenerated."""
    assert FX["cpts_sha256"] == gen.cpts_sha256(CPTS) and FX["model_version"] == CPTS["model_version"], (
        f"inference-v3.json was made from other tables than priors/tables/cpts-v3.json (model {FX['model_version']} vs "
        f"{CPTS['model_version']}); the committed vectors are stale. {REGEN_HINT}")


def test_criterion_5_regenerating_gives_the_committed_file_within_1e_12(regenerated):
    diffs = _differences(FX, regenerated)
    assert not diffs, f"{len(diffs)} differences beyond 1e-12, first: {diffs[:3]}. {REGEN_HINT}"


def test_criterion_5_the_generator_is_deterministic():
    assert gen.render(gen.build()) == gen.render(gen.build())


def test_criterion_5_the_committed_file_is_one_vector_per_line_and_under_1_mb():
    text = FIXTURE.read_text()
    assert len(text) < 1_000_000
    assert text.count("\n") == len(GRADE) + len(STRESS) + 3  # one per vector, plus the two array openers and the file end


def test_criterion_5_the_comparison_catches_a_changed_number_and_a_changed_structure():
    assert _differences(FX, FX) == []
    moved = json.loads(FIXTURE.read_text())
    moved["grade"][0]["final_pct"][0][0] += 1e-9
    assert _differences(FX, moved)
    moved["grade"][0]["final_pct"][0][0] = FX["grade"][0]["final_pct"][0][0] + 1e-13
    assert _differences(FX, moved) == []
    moved["stress"].pop()
    assert _differences(FX, moved)


def test_criterion_1_grade_vectors_cover_k_3_4_and_6_each_with_all_six_hours_values():
    assert {v["K"] for v in GRADE} == {3, 4, 6}
    assert FX["hours"] == HOURS == [0, 1, 2, 3, 4, 5] and FX["pct_bins"] == PCT_BINS
    assert 40 <= len(GRADE) <= 80
    for v in GRADE:
        assert set(v) == {"name", "K", "w", "coverage", "course", "t", "evidence", "final_pct", "p_at_least"}
        assert len(v["final_pct"]) == len(v["p_at_least"]) == 6  # indexed by hours 0..5
        for dist, p in zip(v["final_pct"], v["p_at_least"]):
            assert len(dist) == 11 and math.isclose(sum(dist), 1.0, abs_tol=1e-12)
            assert 0.0 <= p <= 1.0
        assert len(v["coverage"] or [0] * v["K"]) == v["K"]
    assert len({v["name"] for v in GRADE}) == len(GRADE)


def test_criterion_1_each_vector_records_enough_to_rebuild_the_query_and_pgmpy_answers_it():
    """Rebuilds from the recorded fields alone, one vector per K and the course ones, through p_final_at_least."""
    picks = [next(v for v in GRADE if v["K"] == K) for K in (3, 4, 6)] + [v for v in GRADE if v["course"]]
    for v in picks:
        model = build_grade_network(CPTS, v["K"], v["w"], v["coverage"], v["course"])
        for h in HOURS:
            assert query_final(model, v["evidence"], h) == pytest.approx(v["final_pct"][h], abs=1e-12), v["name"]
            assert p_final_at_least(model, v["evidence"], h, v["t"]) == pytest.approx(v["p_at_least"][h], abs=1e-12)


def test_criterion_1_targets_and_w_include_values_that_expose_swapped_arguments():
    assert {v["w"] for v in GRADE} >= {0.3, 0.4, 0.6} and len({v["w"] for v in GRADE}) >= 5
    assert any(v["t"] == 74 for v in GRADE)  # inside the 72-75 bin
    assert any(v["t"] in (50, 90) for v in GRADE)  # on bin edges
    assert len({v["t"] for v in GRADE}) >= 6


def _graded(v: dict, prefix: str) -> int:
    return sum(k.startswith(prefix) for k in v["evidence"])


def _modules(v: dict, prefix: str) -> set[str]:
    return {k.removeprefix(prefix) for k in v["evidence"] if k.startswith(prefix)}


def test_criterion_2_vectors_cover_all_some_and_no_modules_graded_for_every_k():
    for K in (3, 4, 6):
        counts = {_graded(v, "mastery_") for v in GRADE if v["K"] == K}
        assert 0 in counts and K in counts and counts & set(range(1, K)), K


def test_criterion_2_vectors_cover_module_difficulty_study_and_course_difficulty_observed_and_unobserved():
    for K in (3, 4, 6):
        vs = [v for v in GRADE if v["K"] == K]
        for node in ("study_so_far", "course_difficulty"):
            assert any(node in v["evidence"] for v in vs) and any(node not in v["evidence"] for v in vs), (K, node)
        diffs = {_graded(v, "module_difficulty_") for v in vs}
        assert 0 in diffs and K in diffs and diffs & set(range(1, K)), K
        # difficulty on a module without its mastery, and mastery on a module without its difficulty, both occur
        assert any(_modules(v, "module_difficulty_") - _modules(v, "mastery_") for v in vs)
        assert any(_modules(v, "mastery_") - _modules(v, "module_difficulty_") for v in vs)


def test_criterion_2_vectors_cover_every_days_left_state_for_every_k_and_always_set_coursework():
    for K in (3, 4, 6):
        assert {v["evidence"]["days_left"] for v in GRADE if v["K"] == K} == set(DAYS_LEFT)
    assert all("coursework_pct" in v["evidence"] and "study_hours" not in v["evidence"] for v in GRADE)


def test_criterion_2_vectors_cover_coverage_weights_given_and_absent_and_pooled_and_course_linking_tables():
    for K in (3, 4, 6):
        coverages = [v["coverage"] for v in GRADE if v["K"] == K]
        assert None in coverages and any(c and len(set(c)) > 1 for c in coverages), K
        assert all(c is None or all(isinstance(x, int) for x in c) for c in coverages)
    courses = {v["course"] for v in GRADE}
    assert None in courses and len(courses - {None}) >= 2
    assert courses - {None} <= set(CPTS["tables"]["exam_pct"]["by_course"])
    # the course's own table changes the answer: the pooled twin has the same evidence but another distribution
    twin = next(v for v in GRADE if v["name"].endswith("pooled twin"))
    own = next(v for v in GRADE if v["course"] == "ANTH 100" and v["evidence"] == twin["evidence"])
    assert max(abs(a - b) for a, b in zip(twin["final_pct"][3], own["final_pct"][3])) > 1e-3


def test_criterion_3_stress_vectors_cover_every_hours_value_0_to_5_and_total_6_evaluated_at_5():
    assert FX["total_hours"] == [0, 1, 2, 3, 4, 5, 6]
    for v in STRESS:
        assert set(v) == {"name", "evidence", "stress_next", "expected_stress"}
        assert len(v["stress_next"]) == len(v["expected_stress"]) == 7
        assert all(len(d) == 3 and math.isclose(sum(d), 1.0, abs_tol=1e-12) for d in v["stress_next"])
        assert v["stress_next"][6] == v["stress_next"][5] and v["expected_stress"][6] == v["expected_stress"][5]
        for d, s in zip(v["stress_next"], v["expected_stress"]):
            assert math.isclose(s, sum(w * p for w, p in zip(FX["stress_weights"], d)), abs_tol=1e-12)


def test_criterion_3_stress_vectors_cover_every_days_left_state_with_and_without_a_tap():
    assert FX["stress_states"] == ["low", "med", "high"] and FX["stress_weights"] == [0.0, 0.5, 1.0]
    keys = {(v["evidence"]["days_left"], v["evidence"]["load_now"], v["evidence"]["base_load_tomorrow"],
             v["evidence"].get("stress_now")) for v in STRESS}
    levels = ["low", "med", "high"]
    assert keys == {(d, a, b, tap) for d in DAYS_LEFT for a in levels for b in levels for tap in (None, *levels)}
    assert len(keys) == len(STRESS) == 108
    assert all(set(v["evidence"]) - {"stress_now"} == {"days_left", "load_now", "base_load_tomorrow"} for v in STRESS)


def test_criterion_4_stress_vectors_are_what_expected_stress_next_answers_for_the_recorded_evidence():
    model = build_stress_network(CPTS)
    for v in STRESS[::7]:
        for total, s in enumerate(v["expected_stress"]):
            assert expected_stress_next(model, v["evidence"], total) == pytest.approx(s, abs=1e-12), v["name"]


def test_criterion_6_the_readme_describes_the_v3_file():
    text = README.read_text()
    assert "inference-v3.json" in text and "make_fixtures_v3.py" in text
    for field in ("model_version", "cpts_sha256", "final_pct", "p_at_least", "stress_next", "expected_stress",
                  "coverage", "course", "evidence", "total_hours"):
        assert field in text, field
