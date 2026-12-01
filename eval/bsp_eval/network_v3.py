"""The v3 grade and stress networks of docs/design-v3.md (Grade network, Stress network, Inference),
built in pgmpy for any K from 3 to 8 modules and queried with pgmpy's built-in VariableElimination.

Research basis: discrete Bayesian networks with exact inference by variable elimination (Koller &
Friedman, Probabilistic Graphical Models, ch. 9); plate notation with parameter tying, one table
shared by every repetition of a node (ibid., ch. 6). No probability is typed here: the learned,
linking, hand-built and prior tables come from a `cpts-v3.json` dict, and the deterministic tables
(#8, #9, #12) from the generators in `bsp_priors.hand_built_v3`.

Node names are the cpts-v3.json table names, `module_difficulty_1..K` and `mastery_1..K` for the
plate, and `exam_difficulty`, `overall_mastery`, `final_pct` for the deterministic nodes. Study
hours is a root set as evidence; there is no node for the action, the utility or the plan.
"""

import json
from pathlib import Path

import numpy as np
from bsp_priors.constants_v3 import K_MAX, K_MIN, PCT_BINS, STRESS_WEIGHTS
from bsp_priors.hand_built_v3 import (
    exam_difficulty_table,
    final_pct_table,
    overall_mastery_table,
    p_at_least,
)
from pgmpy.factors.discrete import TabularCPD
from pgmpy.inference import VariableElimination
from pgmpy.models import DiscreteBayesianNetwork

GRADE_ROOTS = ["course_difficulty", "study_so_far", "days_left", "study_hours", "coursework_pct"]
STRESS_NODES = ["load_now", "base_load_tomorrow", "stress_now", "load_tomorrow", "stress_next"]


def load_cpts(path: Path | str) -> dict:
    """Read a cpts-v3.json file (design-v3, Learning the tables: schema)."""
    return json.loads(Path(path).read_text())


def _cpd(node: str, table: dict, parents: list[str] | None = None, values: list | None = None) -> TabularCPD:
    """A TabularCPD from a cpts-v3.json table, whose values nest parents in order, then the state.

    `parents` renames the table's parents to node names (needed for the plate); `values` overrides
    the table's own values (the per-course linking table).
    """
    names = list(table.get("parents", []))
    parents = parents or names
    states = list(table["states"])
    arr = np.asarray(table["values"] if values is None else values, dtype=float)
    parent_states = [list(table["parent_states"][p]) for p in names]
    # TabularCPD wants (child states, parent combinations) with the last parent varying fastest,
    # which is C order of the nested list once the child axis is moved to the front.
    return TabularCPD(node, len(states), arr.reshape(-1, len(states)).T, parents or None,
                      [len(s) for s in parent_states] or None,
                      state_names={node: states, **dict(zip(parents, parent_states))})


def _det_cpd(node: str, table: np.ndarray, parents: list[str], states: list, parent_states: list[list]) -> TabularCPD:
    """A TabularCPD from a generator array (parents in order, child state last)."""
    return TabularCPD(node, len(states), table.reshape(-1, len(states)).T, parents, [len(s) for s in parent_states],
                      state_names={node: states, **dict(zip(parents, parent_states))})


def _network(cpds: list[TabularCPD]) -> DiscreteBayesianNetwork:
    net = DiscreteBayesianNetwork()
    for c in cpds:
        net.add_node(c.variable)
        net.add_edges_from((p, c.variable) for p in c.variables[1:])
    net.add_cpds(*cpds)
    net.check_model()
    return net


def build_grade_network(cpts: dict, K: int, w: float, coverage: list[int] | None = None,
                        course: str | None = None) -> DiscreteBayesianNetwork:
    """The grade network for one course: 13 + 2(K - 1) nodes (design-v3, Grade network).

    K modules on the exam (K_MIN..K_MAX); w is the exam's weight in the final grade; `coverage`
    gives the K modules' whole-number coverage weights for Overall mastery (equal when None);
    `course` picks that course's linking table under `exam_pct.by_course`, else the pooled one.
    Parameter tying: every D_i gets the one `module_difficulty` table and every M_i the one
    `mastery` table.
    """
    if not K_MIN <= K <= K_MAX:
        raise ValueError(f"K must be between {K_MIN} and {K_MAX}")
    t = cpts["tables"]
    ds = [f"module_difficulty_{i}" for i in range(1, K + 1)]
    ms = [f"mastery_{i}" for i in range(1, K + 1)]
    diff, levels, pct = t["module_difficulty"]["states"], t["mastery"]["states"], t["coursework_pct"]["states"]
    linking = (t["exam_pct"].get("by_course") or {}).get(course) if course else None
    if isinstance(linking, dict):  # a per-course entry may be a whole table or its values alone
        linking = linking["values"]
    cpds = [_cpd(n, t[n]) for n in GRADE_ROOTS]
    cpds += [_cpd(d, t["module_difficulty"], ["course_difficulty"]) for d in ds]
    cpds += [_cpd(m, t["mastery"], ["study_so_far", d]) for m, d in zip(ms, ds)]
    cpds += [
        _cpd("preparation", t["preparation"]),
        _det_cpd("exam_difficulty", exam_difficulty_table(K), ds, diff, [diff] * K),
        _det_cpd("overall_mastery", overall_mastery_table(K, coverage), ms, levels, [levels] * K),
        _cpd("exam_standing", t["exam_standing"]),
        _cpd("exam_pct", t["exam_pct"], values=linking),
        _det_cpd("final_pct", final_pct_table(w), ["coursework_pct", "exam_pct"], pct, [pct, pct]),
    ]
    return _network(cpds)


def build_stress_network(cpts: dict) -> DiscreteBayesianNetwork:
    """The stress network: nodes #14 to #18 plus Days left and Study hours (design-v3, Stress network)."""
    t = cpts["tables"]
    return _network([_cpd(n, t[n]) for n in ["days_left", "study_hours", *STRESS_NODES]])


def _grade_order(model: DiscreteBayesianNetwork, evidence: dict) -> list[str]:
    """Elimination order for the Final % query: every M_i, then every D_i, then the rest.

    The deterministic #8 and #9 each join all K modules, so the order sets the cost: eliminating
    M_1..M_K first, then D_1..D_K, keeps every intermediate factor at K + 4 variables or fewer
    (Study so far, Course difficulty, Exam difficulty, Overall mastery and the D_i): about 0.04 s
    per K = 8 query. pgmpy's MinFill heuristic took 4 s for the six hours values at K = 6 and did
    not finish K = 8 in several minutes. The order changes the cost only, never the answer.
    """
    nodes = set(model.nodes()) - set(evidence) - {"final_pct"}
    plate = [n for p in ("mastery_", "module_difficulty_") for n in sorted(nodes) if n.startswith(p)]
    return plate + sorted(nodes - set(plate))


def query_final(model: DiscreteBayesianNetwork, evidence: dict, hours: int) -> list[float]:
    """P(Final % bin | evidence, Study hours = hours): 11 floats in PCT_BINS order, by VariableElimination."""
    ev = {**evidence, "study_hours": hours}
    f = VariableElimination(model).query(["final_pct"], ev, elimination_order=_grade_order(model, ev),
                                          show_progress=False)
    return [float(f.get_value(final_pct=b)) for b in PCT_BINS]


def p_final_at_least(model: DiscreteBayesianNetwork, evidence: dict, hours: int, t: float) -> float:
    """P(final >= t | evidence, Study hours = hours), spreading the bin that contains t uniformly."""
    return p_at_least(query_final(model, evidence, hours), t)


def query_stress(model: DiscreteBayesianNetwork, evidence: dict, hours: int) -> list[float]:
    """P(Stress next | evidence, Study hours = min(hours, 5)): 3 floats in the table's state order, by VariableElimination."""
    states = model.get_cpds("stress_next").state_names["stress_next"]
    f = VariableElimination(model).query(["stress_next"], {**evidence, "study_hours": min(hours, 5)},
                                         show_progress=False)
    return [float(f.get_value(stress_next=s)) for s in states]


def expected_stress_next(model: DiscreteBayesianNetwork, evidence: dict, hours: int) -> float:
    """E[stress next | evidence, Study hours = min(hours, 5)] with weights 0 / 0.5 / 1, by VariableElimination.

    `hours` is the day's total over all courses; above 5 it is evaluated at 5 (design-v3, Inference:
    multi-course days). `evidence["days_left"]` is the nearest exam among the day's courses, chosen
    by the caller.
    """
    return sum(wt * p for wt, p in zip(STRESS_WEIGHTS, query_stress(model, evidence, hours)))


def stress_curve(model: DiscreteBayesianNetwork, evidence: dict, max_hours: int) -> list[float]:
    """S(h) = expected_stress_next for h = 0..max_hours total hours."""
    return [expected_stress_next(model, evidence, h) for h in range(max_hours + 1)]
