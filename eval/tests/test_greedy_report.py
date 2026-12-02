"""Issue #211: greedy versus DP report, one test per acceptance criterion (named after it).

Offline, on the published priors/tables/cpts-v3.json. The three sources (simulated runs, named scenarios,
synthetic instances) are built once and shared; `render` of them is compared with the committed file.
"""

import re
from pathlib import Path

import pytest
from bsp_eval import greedy_report as gr
from bsp_eval.decision import ACTIONS, TIE_TOL, format_eu_table

ROOT = Path(__file__).parents[2]
COMMITTED = ROOT / "eval" / "results" / "greedy_vs_dp.md"
PACKAGE = ROOT / "eval" / "bsp_eval"


@pytest.fixture(scope="module")
def sources():
    return gr.collect()


@pytest.fixture(scope="module")
def text(sources) -> str:
    return gr.render(*sources)


def table(text: str, heading: str) -> list[list[str]]:
    """The cells of each body row of the table under the `## heading` line."""
    section = text.split(f"\n{heading}\n", 1)[1].split("\n## ", 1)[0]
    rows = [r for r in section.splitlines() if r.startswith("|")][2:]
    return [[c.strip() for c in r.strip("|").split("|")] for r in rows]


def summary(text: str) -> dict[str, list[str]]:
    return {r[0][0]: r for r in table(text, "## Summary")}


def test_for_every_persona_and_simulated_day_whether_greedy_found_the_dp_optimum_and_its_eu_loss(sources, text):
    a = sources[0]
    rows = table(text, "## Source A rows: every simulated run")
    assert len(rows) == len(a) > 0
    labels = {r[0] for r in rows}
    for week in gr.PERSONA_WEEKS:
        for seed in gr.SEEDS:
            for day in range(1, 8):  # every planned day has a night run
                assert f"{week} seed {seed} day {day} night" in labels
    assert any(label.endswith("on-demand") for label in labels)  # on-demand runs are included too
    for r, x in zip(rows, a, strict=True):
        assert r[0] == x.label
        assert (r[6] == "yes") == (float(r[7]) == 0.0) == x.optimal  # "optimal" and "loss 0" are the same thing
        assert float(r[7]) == pytest.approx(x.loss, abs=1e-8)
        assert x.loss == 0.0 or x.loss > TIE_TOL
    named = table(text, "## Source B rows: the named scenarios")
    assert [r[0] for r in named] == [x.label for x in sources[1]]
    assert len(named) == 46


def test_the_report_states_the_optimality_rate_the_average_loss_and_the_worst_loss_and_shows_the_worst_cases_eu_table(
        sources, text):
    a, b, _c = sources
    assert [len(s) for s in sources] == [len(a), 46, gr.SYNTHETIC_COUNT]
    for source, items in zip("ABC", sources, strict=True):
        st = gr.stats(items)
        row = summary(text)[source]
        assert int(row[1]) == st["n"] and int(row[2]) == st["optimal"]
        assert row[3] == f"{st['rate']:.1%}"
        assert float(row[4]) == pytest.approx(st["mean_all"], abs=1e-8)
        assert float(row[5]) == pytest.approx(st["mean_lost"], abs=1e-8)
        assert float(row[6]) == pytest.approx(st["worst"], abs=1e-8)
    bad = gr.worst(a + b)
    assert bad.loss > 0  # seeds 1 and 2 of the simulated weeks include runs where greedy loses
    assert format_eu_table(bad.p, bad.s, bad.lam, bad.result.dp.hours, bad.codes) in text
    assert f"- DP plan: {gr._plan_text(bad.codes, bad.result.dp.hours)}" in text
    assert f"- Greedy plan: {gr._plan_text(bad.codes, bad.result.greedy.hours)}" in text
    assert bad.loss == max(x.loss for x in a + b)


def test_it_includes_at_least_one_instance_where_greedy_fails_and_explains_it_by_the_threshold_reward(sources, text):
    a, b, c = sources
    failing = [x for x in a + b + c if not x.optimal]
    assert failing
    # the design's worked example, reproduced: greedy stops at 0 h, the DP finds 3 h
    ex = gr.worked_example()
    assert ex.greedy.hours == (0,) and ex.greedy.eu == pytest.approx(0.30)
    assert ex.dp.hours == (3,) and ex.dp.eu == pytest.approx(0.48)
    assert "- Greedy: 0 h, EU 0.30" in text and "- DP: 3 h, EU 0.48" in text
    # the paragraph names the threshold reward and is followed by numbers from the worst case
    why = text.split("\n## Why greedy can fail here\n", 1)[1].split("\n## ", 1)[0]
    assert "threshold" in why and "P(final >= t)" in why and "diminish" in why
    # the worst case's two-sentence explanation is computed from its own numbers
    bad = gr.worst(a + b)
    explanation = gr.explain(bad)
    assert len(re.findall(r"\.(?: |$)", explanation.replace("P(final>=t)", ""))) >= 2
    assert f"{bad.result.greedy_loss:.4f}" in explanation and f"{bad.result.dp.eu:.4f}" in explanation
    assert explanation in text
    # by kind of p row: greedy is optimal on concave rows and can fail on threshold rows
    kinds = {k: gr.stats([x for x in c if x.kind == k]) for k in gr.KINDS}
    assert kinds["concave"]["optimal"] == kinds["concave"]["n"]
    assert kinds["threshold"]["optimal"] < kinds["threshold"]["n"]
    assert kinds["arbitrary"]["optimal"] < kinds["arbitrary"]["n"]
    assert gr.worst(c).kind != "concave"
    assert {x.kind for x in c} == set(gr.KINDS) and all(x.kind == "" for x in a + b)


def test_the_dp_never_loses_to_greedy_and_the_synthetic_instances_are_seeded(sources):
    for items in sources:
        for x in items:
            assert x.result.greedy_loss >= -len(x.codes) * TIE_TOL, x.label  # the DP is exact
            assert all(len(row) == len(ACTIONS) for row in x.p)
    again = gr.synthetic_instances()
    assert [(x.p, x.s, x.lam, x.H) for x in again] == [(x.p, x.s, x.lam, x.H) for x in sources[2]]
    assert {x.lam for x in sources[2]} == set(gr.SYNTHETIC_LAMBDAS)
    assert {len(x.codes) for x in sources[2]} == {1, 2, 3, 4, 5} and min(x.H for x in sources[2]) == 0


def test_python_m_bsp_eval_greedy_report_writes_it_and_a_test_checks_the_three_summary_numbers_are_present_and_consistent_with_the_rows(
        sources, text, tmp_path):
    out = tmp_path / "greedy_vs_dp.md"
    assert gr.main(["--out", str(out)]) == 0
    assert out.read_text() == COMMITTED.read_text() == text  # deterministic: regenerating gives the committed file

    s = summary(COMMITTED.read_text())
    assert set(s) == {"A", "B", "C"}  # three sources, no pooled row
    listed = {"A": table(text, "## Source A rows: every simulated run"),
              "B": table(text, "## Source B rows: the named scenarios")}
    for source in "AB":
        losses = [float(r[7]) for r in listed[source]]
        lost = [x for x in losses if x > 0]
        n = len(losses)
        assert int(s[source][1]) == n and int(s[source][2]) == n - len(lost)
        assert s[source][3] == f"{(n - len(lost)) / n:.1%}"
        assert float(s[source][4]) == pytest.approx(sum(losses) / n, abs=1e-7)
        assert float(s[source][5]) == pytest.approx(sum(lost) / len(lost) if lost else 0.0, abs=1e-7)
        assert float(s[source][6]) == pytest.approx(max(losses), abs=1e-7)
    # source C lists only the instances where greedy loses; the others are optimal by subtraction
    lost_c = [float(r[7]) for r in table(text, "## Source C rows: the synthetic instances where greedy loses")]
    n = int(s["C"][1])
    assert n == gr.SYNTHETIC_COUNT and int(s["C"][2]) == n - len(lost_c)
    assert s["C"][3] == f"{(n - len(lost_c)) / n:.1%}"
    assert float(s["C"][4]) == pytest.approx(sum(lost_c) / n, abs=1e-7)
    assert float(s["C"][5]) == pytest.approx(sum(lost_c) / len(lost_c), abs=1e-7)
    assert float(s["C"][6]) == pytest.approx(max(lost_c), abs=1e-7)
    kinds = table(text, "## Source C by kind of p row")
    assert sum(int(r[1]) for r in kinds) == n and sum(int(r[2]) for r in kinds) == n - len(lost_c)


def test_greedy_is_never_used_to_choose_a_plan_invariant_5k():
    """Only decision.py (the solver), greedy_report.py (this measurement) and the demo's printed comparison use it."""
    use = re.compile(r"solve_greedy|\.greedy\b")
    allowed = {PACKAGE / "decision.py", PACKAGE / "greedy_report.py"}
    hits = []
    for path in sorted(PACKAGE.rglob("*.py")):
        if path in allowed:
            continue
        for n, line in enumerate(path.read_text().splitlines(), 1):
            if use.search(line):
                hits.append((path.relative_to(PACKAGE).as_posix(), n, line.strip()))
    assert [h[0] for h in hits] == ["demo/pipeline.py"] * len(hits)
    assert hits and all("Greedy plan:" in h[2] for h in hits)  # the demo's report lines, which only print the comparison
    assert "never chooses a plan (invariant 5k)" in COMMITTED.read_text()
