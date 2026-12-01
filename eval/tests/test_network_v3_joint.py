"""An independent check of the pgmpy wiring in network_v3: the same K = 3 queries by plain numpy, no pgmpy.

The joint is the product of every table of design-v3's grade (or stress) network, read from cpts-v3.json and the
generators in bsp_priors.hand_built_v3. Evidence slices a table at the observed state; the answer is the sum of
the product over every other node, written as one np.einsum (`optimize` only picks the order of the sums, not
their value). If a parent were swapped, a table transposed or a state misnamed in network_v3, these numbers
would not agree with pgmpy's.
"""

import string
from pathlib import Path

import numpy as np
import pytest
from bsp_eval.network_v3 import (
    build_grade_network,
    build_stress_network,
    expected_stress_next,
    load_cpts,
    query_final,
    query_stress,
)
from bsp_priors.constants_v3 import HOURS, PCT_BINS, STRESS_WEIGHTS
from bsp_priors.hand_built_v3 import (
    exam_difficulty_table,
    final_pct_table,
    overall_mastery_table,
)

CPTS = load_cpts(Path(__file__).parents[2] / "priors" / "tables" / "cpts-v3.json")
T = CPTS["tables"]
W = 0.37  # not 0.5: at 0.5 the Final % table is symmetric in coursework and exam
K = 3
GRADE_EVIDENCE = {
    "nothing but the always-known": {"days_left": "d3_7", "coursework_pct": "72-75"},
    "course difficulty and study known": {"days_left": "le2", "coursework_pct": "55-59", "course_difficulty": "hard",
                                          "study_so_far": "low"},
    "some graded": {"days_left": "gt7", "coursework_pct": "80-84", "mastery_1": "high", "mastery_3": "low",
                    "module_difficulty_1": "easy"},
    "difficulty without mastery": {"days_left": "d3_7", "coursework_pct": "64-67", "module_difficulty_2": "hard",
                                   "module_difficulty_3": "hard", "study_so_far": "high"},
    "all graded": {"days_left": "le2", "coursework_pct": "90-100", "course_difficulty": "easy", "study_so_far": "med",
                   "mastery_1": "med", "mastery_2": "high", "mastery_3": "low", "module_difficulty_1": "hard",
                   "module_difficulty_2": "easy", "module_difficulty_3": "med"},
}
STRESS_EVIDENCE = [
    {"days_left": "le2", "load_now": "high", "base_load_tomorrow": "low"},
    {"days_left": "d3_7", "load_now": "low", "base_load_tomorrow": "high", "stress_now": "med"},
    {"days_left": "gt7", "load_now": "med", "base_load_tomorrow": "med", "stress_now": "high"},
]


def _factor(node: str, table: dict, parents: list[str] | None = None) -> tuple[np.ndarray, list[str]]:
    """A learned table as (array, axis names): parents first, the node's own state last."""
    parents = parents or table.get("parents", [])
    dims = [len(table["parent_states"][p]) for p in table.get("parents", [])] + [len(table["states"])]
    return np.asarray(table["values"], dtype=float).reshape(dims), [*parents, node]


def _states(node: str) -> list:
    """State names of a node: the plate nodes share one table, the deterministic ones take their parents' states."""
    base = node.rstrip("0123456789").rstrip("_")  # module_difficulty_2 -> module_difficulty
    own = {"exam_difficulty": T["module_difficulty"]["states"], "overall_mastery": T["mastery"]["states"],
           "final_pct": PCT_BINS}
    return own.get(base) or T[base]["states"]


def _joint_answer(factors: list[tuple[np.ndarray, list[str]]], evidence: dict, query: str) -> np.ndarray:
    """sum over every node but `query` of the product of the factors, evidence slices applied, normalised."""
    names = sorted({n for _, axes in factors for n in axes})
    letter = dict(zip(names, string.ascii_letters))
    operands, subscripts = [], []
    for arr, axes in factors:
        for pos, n in reversed(list(enumerate(axes))):  # slice observed axes from the back so positions hold
            if n in evidence:
                arr = np.take(arr, _states(n).index(evidence[n]), axis=pos)
        operands.append(arr)
        subscripts.append("".join(letter[n] for n in axes if n not in evidence))
    out = np.einsum(",".join(subscripts) + "->" + letter[query], *operands, optimize=True)
    return out / out.sum()


def _grade_factors() -> list[tuple[np.ndarray, list[str]]]:
    ds, ms = [f"module_difficulty_{i}" for i in range(1, K + 1)], [f"mastery_{i}" for i in range(1, K + 1)]
    f = [_factor(n, T[n]) for n in ("course_difficulty", "study_so_far", "days_left", "study_hours", "coursework_pct",
                                    "preparation", "exam_standing", "exam_pct")]
    f += [_factor(d, T["module_difficulty"], ["course_difficulty"]) for d in ds]
    f += [_factor(m, T["mastery"], ["study_so_far", d]) for m, d in zip(ms, ds)]
    f += [(exam_difficulty_table(K), [*ds, "exam_difficulty"]), (overall_mastery_table(K), [*ms, "overall_mastery"]),
          (final_pct_table(W), ["coursework_pct", "exam_pct", "final_pct"])]
    return f


@pytest.mark.parametrize("name", GRADE_EVIDENCE)
def test_k3_final_pct_by_plain_numpy_joint_matches_pgmpy_to_1e_9(name):
    ev = GRADE_EVIDENCE[name]
    model = build_grade_network(CPTS, K, W)
    for h in HOURS:
        by_joint = _joint_answer(_grade_factors(), {**ev, "study_hours": h}, "final_pct")
        assert len(by_joint) == len(PCT_BINS)
        np.testing.assert_allclose(query_final(model, ev, h), by_joint, rtol=0, atol=1e-9, err_msg=f"{name}, {h} h")


def test_k3_the_numpy_joint_responds_to_w_so_the_check_cannot_pass_by_ignoring_it():
    ev = {**GRADE_EVIDENCE["all graded"], "study_hours": 3}
    other = _joint_answer([*_grade_factors()[:-1], (final_pct_table(0.5), ["coursework_pct", "exam_pct", "final_pct"])],
                          ev, "final_pct")
    assert np.abs(other - _joint_answer(_grade_factors(), ev, "final_pct")).max() > 1e-3


@pytest.mark.parametrize("ev", STRESS_EVIDENCE, ids=lambda e: e["days_left"])
def test_stress_next_by_plain_numpy_joint_matches_pgmpy_and_expected_stress_to_1e_9(ev):
    model = build_stress_network(CPTS)
    factors = [_factor(n, T[n]) for n in ("days_left", "study_hours", "load_now", "base_load_tomorrow", "stress_now",
                                          "load_tomorrow", "stress_next")]
    for total in range(7):  # a total of 6 hours is evaluated at 5
        by_joint = _joint_answer(factors, {**ev, "study_hours": min(total, 5)}, "stress_next")
        np.testing.assert_allclose(query_stress(model, ev, total), by_joint, rtol=0, atol=1e-9)
        assert expected_stress_next(model, ev, total) == pytest.approx(float(by_joint @ STRESS_WEIGHTS), abs=1e-9)
