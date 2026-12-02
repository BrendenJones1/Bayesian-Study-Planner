"""Issue #273 (#218 Q24): the monotonicity grid on the committed tables, one test per acceptance criterion.

The grid and its result are in `bsp_eval.monotonicity_v3` and `eval/results/monotonicity_v3.md`. The tests do not
assert that P falls or that it does not: the results file reports that, and the equality test keeps it honest.
"""

import copy
from pathlib import Path

import numpy as np
import pytest
from bsp_eval import monotonicity_v3 as mv
from bsp_eval.demo.pipeline import CPTS_PATH
from bsp_eval.network_v3 import load_cpts
from bsp_priors.constants_v3 import HOURS, PCT_BINS
from bsp_priors.hand_built_v3 import final_pct_table, p_at_least
from bsp_priors.publish_v3 import build as build_cpts

RESULTS = Path(__file__).parents[1] / "results" / "monotonicity_v3.md"


@pytest.fixture(scope="module")
def committed() -> dict:
    return load_cpts(CPTS_PATH)


@pytest.fixture(scope="module")
def previous() -> dict:
    return build_cpts(variant=mv.PREVIOUS_VARIANT)


@pytest.fixture(scope="module")
def cases(committed) -> list[mv.Case]:
    return mv.compute(committed)


def enumerate_p(cpts: dict, s: str, m: str, d: str, cw_bin: str, t: float, h: int) -> float:
    """P(final >= t) by summing the tables by hand, no pgmpy.

    With K = 3 modules all observed at mastery m and difficulty med, Overall mastery is m and Exam difficulty is
    med (the deterministic #9 and #8), so the chain is Preparation (#7) -> Exam standing (#10) -> Exam % (#11);
    Final % is then the exact mixture of coursework bin and Exam % bin (#12), turned into P(>= t) by `p_at_least`.
    """
    tb = cpts["tables"]
    pp = tb["preparation"]["parent_states"]
    prep = np.asarray(tb["preparation"]["values"])[
        pp["study_so_far"].index(s), pp["study_hours"].index(h), pp["days_left"].index(d)]
    ps = tb["exam_standing"]["parent_states"]
    rows = np.asarray(tb["exam_standing"]["values"])[ps["overall_mastery"].index(m), :, ps["exam_difficulty"].index("med")]
    exam_dist = prep @ rows @ np.asarray(tb["exam_pct"]["values"])  # P(Exam % bin)
    final_dist = np.asarray(final_pct_table(mv.W))[PCT_BINS.index(cw_bin)].T @ exam_dist
    return p_at_least(final_dist, t)


# ---- criterion 1: a grid defined in code and documented; the file holds the count, the largest drop, the evidence

def test_the_grid_is_243_cases_documented_in_the_docstring_and_each_has_six_hours(cases):
    assert len(cases) == 3 * 3 * 3 * 3 * 3 == 243
    assert {len(c.p) for c in cases} == {len(HOURS)} == {6}
    for part in ("Study so far", "uniform mastery", "Days left", "coursework bin", "target", "243", "different grid"):
        assert part in mv.__doc__
    assert (mv.K, mv.W, mv.MODULE_DIFFICULTY, mv.TARGETS) == (3, 0.5, "med", (60, 72, 85))


def test_the_results_file_states_the_count_the_largest_drop_and_the_evidence_of_each_fall(cases, previous):
    text = RESULTS.read_text()
    falling = [c for c in cases if c.falls]
    assert f"**{len(falling)} of 243 cases**" in text
    assert f"**Largest single drop on the committed tables: {max(c.largest_drop for c in cases):.6f}**" in text
    assert f"## Cases where P(final >= t) falls, committed tables ({len(falling)} of 243)" in text
    old = mv.compute(previous)
    old_falling = [c for c in old if c.falls]
    assert f"**{len(old_falling)} of 243 cases** fall" in text
    assert f"**largest drop {max(c.largest_drop for c in old):.6f}**" in text
    for c in old_falling:  # one row of evidence for every fall
        assert f"| {c.study_so_far} | {c.mastery} | {c.days_left} | {c.coursework_bin} ({c.coursework}) | {c.target} |" in text


def test_a_fall_means_p_drops_by_more_than_1e_12_between_consecutive_hours():
    def case(p):
        return mv.Case("low", "low", "le2", "near", "72-75", 72, tuple(p))

    assert not case([0.5, 0.5, 0.5, 0.5, 0.5, 0.5]).falls
    assert not case([0.5, 0.5 - 1e-13, 0.6, 0.6, 0.6, 0.6]).falls
    c = case([0.5, 0.6, 0.58, 0.59, 0.5, 0.7])
    assert c.falls and c.drops[3] == pytest.approx(0.09) and c.largest_drop == pytest.approx(0.09) and c.drop_step == 3


# ---- criterion 2: the committed file is what the command produces

def test_the_committed_results_file_equals_the_command_output(committed, previous):
    assert RESULTS.read_text() == mv.results_text(committed, previous)


# ---- criterion 3: the tables are not altered, and cases are recomputed independently

def test_the_tables_are_read_never_changed_by_the_grid(committed):
    before = copy.deepcopy(committed)
    mv.compute(committed)
    assert committed == before


@pytest.mark.parametrize("s,m,d,cw_bin,t", [("low", "high", "gt7", "72-75", 72), ("med", "med", "d3_7", "85-89", 85),
                                            ("high", "low", "le2", "60-63", 60)])
def test_a_case_recomputed_by_hand_enumeration_from_the_json_matches_pgmpy(cases, committed, s, m, d, cw_bin, t):
    case = next(c for c in cases if (c.study_so_far, c.mastery, c.days_left, c.coursework_bin, c.target)
                == (s, m, d, cw_bin, t))
    by_hand = [enumerate_p(committed, s, m, d, cw_bin, t, h) for h in HOURS]
    assert case.p == pytest.approx(by_hand, abs=1e-9)


def test_a_fall_on_the_previous_tables_is_reproduced_by_hand_enumeration(previous):
    s, m, d, cw_bin, t = "low", "med", "gt7", "85-89", 85  # the largest drop on those tables, 0 h to 1 h
    p0, p1 = (enumerate_p(previous, s, m, d, cw_bin, t, h) for h in (0, 1))
    assert p0 - p1 == pytest.approx(0.006398, abs=1e-6)


def test_preparation_does_not_fall_as_hours_rise_in_the_hand_built_table_7(committed):
    v = np.asarray(committed["tables"]["preparation"]["values"])  # study_so_far, hours, days_left, preparation
    for k in (1, 2):
        tail = v[..., k:].sum(axis=-1)
        assert np.all(np.diff(tail, axis=1) >= -1e-12)
