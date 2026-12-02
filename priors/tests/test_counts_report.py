"""Tests for counts_report: one per acceptance criterion of issue #188, named after it."""

import csv
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
from bsp_priors import counts_report as cr
from bsp_priors import publish_v3 as pub

DOC = Path(__file__).resolve().parents[2] / "docs" / "v3-data-counts.md"


def _rows(path: Path) -> list[dict]:
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def _table_line(report: str, start: str) -> list[str]:
    line = next(ln for ln in report.splitlines() if ln.startswith(start))
    return [cell.strip() for cell in line.strip("|").split("|")]


@pytest.fixture(scope="module")
def report() -> str:
    return cr.render()


def test_criterion_8_report_gives_rows_free_parameters_per_parameter_and_smallest_count(report):
    nxt = _rows(pub.V3 / "studentlife_stress_next_counts.csv")
    rows = sum(int(r["count"]) for r in nxt)
    smallest = min(sum(int(r["count"]) for r in nxt if (r["stress_now"], r["load_tomorrow"]) == u)
                   for u in {(r["stress_now"], r["load_tomorrow"]) for r in nxt})
    cells = _table_line(report, "| #18")
    assert cells[2:] == [f"{rows:,}", "9", "18", f"{rows / 18:,.1f}", f"{smallest:,}", "0", "pass"]
    # #10 as published (issue #270): the proxy CSV on all 27 parent combinations; train rows only
    train = [r for r in _rows(pub.V3 / "oulad_exam_standing_proxy.csv") if r["split"] == "train"]
    built = _table_line(report, "| #10 Exam standing")
    assert built[1] == "`oulad_exam_standing_proxy.csv`"
    assert built[2:5] == [f"{len(train):,}", "27", "243"] and built[7] == "0"
    # every learned table and the linking table has a line; #11 has the pooled and the per-course range
    for start in ("| #5 ", "| #6 ", "| #16 ", "| #11 Exam %", "| #11 per-course"):
        assert len(_table_line(report, start)) == 9
    pooled = _table_line(report, "| #11 Exam %")
    n = sum(float(r["count"]) for r in _rows(pub.V3 / "ubc_linking_counts.csv") if r["course"] == "pooled")
    assert pooled[2:6] == [f"{n:,.0f}", "10", "100", f"{n / 100:,.1f}"]
    assert " to " in _table_line(report, "| #11 per-course")[5]


def test_criterion_9_report_flags_tables_below_10_per_parameter_and_combinations_with_no_data(tmp_path):
    t = tmp_path / "v3"
    shutil.copytree(pub.V3, t)
    # #18 cut to a handful of pairs: below 10 per parameter, and three parent combinations have no pair at all
    kept = [r for r in _rows(pub.V3 / "studentlife_stress_next_counts.csv") if r["stress_now"] != "high"]
    for r in kept:
        r["count"] = "2"
    with (t / "studentlife_stress_next_counts.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(kept[0]))
        w.writeheader()
        w.writerows(kept)
    flagged = cr.render(t).split("## Flagged")[1]
    assert "#18 Stress next given Stress now, Load tomorrow: 3 of 9 parent combinations have no data." in flagged
    assert "data points per free parameter, below 10." in flagged
    assert _table_line(cr.render(t), "| #18")[-1] == "FLAG"


def test_criterion_9_report_flags_the_committed_data_as_questions(report):
    flagged = report.split("## Flagged")[1]
    assert "per-course tables" in flagged and "below 10 data points per free parameter" in flagged
    for n in ("#5", "#6", "#10", "#16", "#18"):  # these pass
        assert n not in flagged


def test_issue_270_counts_per_free_parameter_are_recomputed_for_6_and_10_and_every_learned_table_has_at_least_10(
        report):
    """#6 is counted on `mastery_course`, #10 on the proxy CSV (27 rows), both train rows only; every learned table
    (#5, #6, #10, #16, #18) and root prior has at least 10 data points per free parameter and no empty combination."""
    mastery = [r for r in _rows(pub.V3 / "oulad_mastery.csv") if r["split"] == "train"]
    six = _table_line(report, "| #6 ")
    assert "mastery_course" in six[0] and six[2:6] == [f"{len(mastery):,}", "9", "18", f"{len(mastery) / 18:,.1f}"]
    proxy = [r for r in _rows(pub.V3 / "oulad_exam_standing_proxy.csv") if r["split"] == "train"]
    ten = _table_line(report, "| #10 ")
    assert ten[2:6] == [f"{len(proxy):,}", "27", "243", f"{len(proxy) / 243:,.1f}"]
    for start in ("| #5 ", "| #6 ", "| #10 ", "| #16 ", "| #18 ", "| #1 ", "| #2 "):
        cells = _table_line(report, start)
        assert float(cells[5].replace(",", "")) >= 10 and cells[7] == "0" and cells[8] == "pass", start


def test_committed_report_is_the_output_of_the_command(report):
    assert DOC.read_text() == report


def test_cli_writes_the_report_to_out(tmp_path):
    out = tmp_path / "docs" / "counts.md"
    subprocess.run([sys.executable, "-m", "bsp_priors.counts_report", "--out", str(out)], check=True,
                   capture_output=True)
    assert out.read_text() == DOC.read_text()


# --- issue #274: does expected stress rise with load (#218 Q35, Q15) ---------------------------------------

CPTS = pub.TABLES / "cpts-v3.json"
LIMITATIONS = DOC.parent / "report" / "limitations.md"


def _stress_rows(report: str) -> dict[str, list[str]]:
    """The Stress now rows of the new section as {level: cells}."""
    section = report.split("## Does expected stress rise with load?")[1].split("## Flagged")[0]
    rows = {}
    for ln in section.splitlines():
        cells = [c.strip() for c in ln.strip("|").split("|")]
        if ln.startswith("| ") and cells[0] in ("low", "med", "high"):
            rows[cells[0]] = cells
    return rows


def test_criterion_1_section_gives_e_stress_next_for_every_row_and_monotonicity_per_stress_now_level(report):
    # recomputed by hand from the committed JSON and the 0 / 0.5 / 1 weights, not through counts_report
    t = json.loads(CPTS.read_text())["tables"]["stress_next"]["values"]
    rows = _stress_rows(report)
    assert set(rows) == {"low", "med", "high"}
    for i, level in enumerate(("low", "med", "high")):
        e = [0.5 * t[i][j][1] + t[i][j][2] for j in range(3)]
        assert rows[level][1:4] == [f"{x:.4f}" for x in e]
        assert rows[level][4].startswith("yes" if e[0] <= e[1] <= e[2] else "no")
    med = [0.5 * t[1][j][1] + t[1][j][2] for j in range(3)]
    assert [round(x, 3) for x in med] == [0.464, 0.529, 0.511]  # the reviewer's figures in #218 Q35
    assert rows["med"][4].startswith("no (falls by up to 0.0179") and rows["high"][4] == "yes"
    assert "non-decreasing in load: no" in report.split("The same check on #16")[1]


def test_criterion_2_section_is_regenerated_from_the_tables_not_hard_coded(tmp_path, report):
    cpts = json.loads(CPTS.read_text())
    cpts["tables"]["stress_next"]["values"][1][2] = [0.1, 0.1, 0.8]  # med x high load: now clearly rising
    altered = tmp_path / "cpts.json"
    altered.write_text(json.dumps(cpts))
    changed = cr.render(cpts=altered)
    assert changed != report
    assert _stress_rows(changed)["med"][3] == "0.8500" and _stress_rows(changed)["med"][4] == "yes"
    # the committed file is what the command writes, and the command reads the tables named by --cpts
    out = tmp_path / "counts.md"
    subprocess.run([sys.executable, "-m", "bsp_priors.counts_report", "--out", str(out), "--cpts", str(altered)],
                   check=True, capture_output=True)
    assert out.read_text() == changed
    assert _stress_rows(DOC.read_text()) == _stress_rows(cr.render())


def test_criterion_3_limitations_states_the_measured_result_with_a_source_marker(report):
    text = LIMITATIONS.read_text()
    med = _stress_rows(report)["med"]
    quoted = f"{med[1]}, {med[2]} and {med[3]} (source: docs/v3-data-counts.md)"
    assert quoted in text
    assert "non-decreasing in load for Stress now = low and high, and not for med" in text
    assert "not monotone" in text.lower()
