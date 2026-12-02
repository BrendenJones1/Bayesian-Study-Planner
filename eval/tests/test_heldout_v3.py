"""Issue #209: held-out calibration on OULAD, one test per acceptance criterion (named after it).

The raw OULAD files are not in CI and the committed CSVs carry no student id, so anything that needs ids
(no student in both splits) runs on small synthetic in-memory frames of the shape `build_tables` returns,
and the CSV-based parts regenerate the committed results from the committed CSVs.
"""

import json
import math
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from bsp_eval import heldout_v3 as h
from bsp_eval.network_v3 import build_grade_network, load_cpts
from bsp_priors.ingest_oulad import split_students
from pgmpy.inference import VariableElimination

ROOT = Path(__file__).parents[2]
TABLES = ROOT / "priors" / "tables" / "v3"
CPTS = ROOT / "priors" / "tables" / "cpts-v3.json"
RESULTS = ROOT / "eval" / "results" / "heldout_v3"
LEVELS = ["low", "med", "high"]


def synthetic_exams(n: int = 600, seed: int = 0, split: str | None = None) -> pd.DataFrame:
    """Exam rows whose standing follows Overall mastery (and a little Preparation), with ids and a split by student."""
    rng = np.random.default_rng(seed)
    om = rng.integers(0, 3, n)
    prep = rng.integers(0, 3, n)
    standing = np.clip(np.round(2 + 3 * om + 0.7 * prep + rng.normal(0, 1.5, n)), 1, 10).astype(int)
    ids = np.arange(n) // 2  # two exam rows per student
    df = pd.DataFrame({"id_student": ids, "overall_mastery": [LEVELS[i] for i in om],
                       "preparation": [LEVELS[i] for i in prep], "exam_difficulty": "med", "exam_standing": standing})
    return df.merge(split_students(df.id_student), on="id_student") if split is None else df.assign(split=split)


def synthetic_mastery(n: int = 900, seed: int = 1) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    study = rng.integers(0, 3, n)
    mastery = np.clip(study + rng.integers(-1, 2, n), 0, 2)
    df = pd.DataFrame({"id_student": np.arange(n) // 3, "study_so_far": [LEVELS[i] for i in study],
                       "module_difficulty": "med", "mastery": [LEVELS[i] for i in mastery]})
    return df.merge(split_students(df.id_student), on="id_student")


# --- criterion 1 --------------------------------------------------------------------------------------


def test_tables_are_learned_on_train_students_only_and_scored_on_test_students_only_no_student_in_both():
    exams, mastery = synthetic_exams(), synthetic_mastery()
    train, test = h.assert_no_student_in_both(exams, mastery)
    assert train > 0 and test > 0
    # a student labelled train in one frame and test in another is refused
    bad = exams.copy()
    bad.loc[bad.id_student == 0, "split"] = "train"
    bad.loc[bad.id_student == 1, "split"] = "test"
    clash = pd.concat([bad, bad.assign(split=lambda d: d.split.map({"train": "test", "test": "train"}))])
    with pytest.raises(ValueError, match="in both"):
        h.assert_no_student_in_both(clash)

    # predictions depend on the train rows only: rewriting every test outcome moves no prediction ...
    tr, te = h.split_rows(exams)
    base = h.predict(tr, te, "exam_standing", h.DECILES, ["overall_mastery", "preparation"])
    scrambled = pd.concat([tr, te.assign(exam_standing=1)])
    assert np.array_equal(base, h.predict(*h.split_rows(scrambled), "exam_standing", h.DECILES,
                                          ["overall_mastery", "preparation"]))
    # ... and rewriting a train outcome does
    moved = pd.concat([tr.assign(exam_standing=10), te])
    assert not np.array_equal(base, h.predict(*h.split_rows(moved), "exam_standing", h.DECILES,
                                              ["overall_mastery", "preparation"]))
    # scores are on the test rows only
    assert h.evaluate_multiclass(exams, "exam_standing", ["overall_mastery"], {})["n_test"] == len(te)


def test_published_tables_are_counted_on_train_rows_only():
    tables = h.read_tables(TABLES)
    assert h.published_tables_are_train_counts(tables, json.loads(CPTS.read_text()), TABLES)
    # a file counted on all rows (test included) is detected
    cpts = json.loads(CPTS.read_text())
    cpts["tables"]["mastery"]["counts"][0][0][0] += 1
    assert not h.published_tables_are_train_counts(tables, cpts, TABLES)


# --- criterion 2 --------------------------------------------------------------------------------------


def test_multiclass_brier_and_log_loss_on_held_out_rows_against_a_marginal_baseline():
    # hand-computed: p = (0.5, 0.25, 0.25), y = class 0 -> Brier 0.25 + 0.0625 + 0.0625, log-loss ln 2
    brier, ll = h.row_losses(np.array([[0.5, 0.25, 0.25]]), np.array([0]))
    assert brier[0] == pytest.approx(0.375) and ll[0] == pytest.approx(math.log(2))

    exams, mastery = synthetic_exams(), synthetic_mastery()
    for df, child, model, base in ((mastery, "mastery", ["study_so_far", "module_difficulty"], "marginal"),
                                   (exams, "exam_standing", ["overall_mastery", "preparation"], "marginal")):
        r = h.evaluate_multiclass(df, child, model, {"marginal": []})
        assert set(r["scores"]) == {"model", base}
        for s in r["scores"].values():
            assert s["brier"] > 0 and s["log_loss"] > 0
        assert r["model_minus"][base]["brier"]["beats"]  # the synthetic outcome depends on the parents
        # the baseline is the Laplace-smoothed train marginal: n(x) + 1 over N + |X|, scored on test
        train, test = h.split_rows(df)
        states = h.STATES[child]
        p = np.array([(sum(train[child] == x) + 1) / (len(train) + len(states)) for x in states])
        y = test[child].map(states.index).to_numpy()
        b, _ = h.row_losses(np.tile(p, (len(y), 1)), y)
        assert r["scores"]["marginal"]["brier"] == pytest.approx(b.mean())


def test_committed_csv_results_cover_mastery_and_exam_standing_against_the_marginal():
    m = json.loads((RESULTS / "metrics.json").read_text())
    for name in ("mastery", "exam_standing"):
        assert {"model", "marginal"} <= set(m[name]["scores"])
        assert m[name]["n_test"] > 0 and m[name]["n_train"] > m[name]["n_test"]


# --- criterion 3 --------------------------------------------------------------------------------------


def test_end_to_end_two_targets_with_brier_log_loss_and_10_bin_calibration_against_coursework_only():
    exams = synthetic_exams(1200)
    for k in h.TARGETS.values():
        r = h.evaluate_end_to_end(exams, k)
        assert r["k"] == k and len(h.TARGETS) == 2
        assert set(r["scores"]) == {"model", "coursework_only", "marginal"}
        for p, s in r["scores"].items():
            assert {"brier", "log_loss", "ece"} <= set(s)
            table = r["calibration"][p]
            assert len(table) == 10
            assert sum(c["n"] for c in table) == r["n_test"]
            assert set(table[0]) == {"bin", "n", "mean_predicted", "observed"}
        assert r["model_minus"]["coursework_only"]["brier"]["beats"]  # Preparation helps in the synthetic data
        assert 0 < r["base_rate_test"] < 1


def test_end_to_end_coursework_only_baseline_uses_overall_mastery_alone():
    exams = synthetic_exams(1200)
    r = h.evaluate_end_to_end(exams, 5)
    train, test = h.split_rows(exams)
    top = (train.exam_standing >= 6).astype(int)
    for level in LEVELS:  # Laplace-smoothed P(top half | overall mastery = level), counted on train
        sel = train.overall_mastery == level
        expect = (top[sel].sum() + 1) / (sel.sum() + 2)
        p = h.predict(train.assign(top=top), test, "top", h.BINARY, ["overall_mastery"])[:, 1]
        assert np.allclose(p[(test.overall_mastery == level).to_numpy()], expect)
    # shuffling Preparation in the test rows changes the model's score, not the coursework-only one
    other = pd.concat([train, test.assign(preparation="med")])
    r2 = h.evaluate_end_to_end(other, 5)
    assert r2["scores"]["coursework_only"] == r["scores"]["coursework_only"]
    assert r2["scores"]["model"] != r["scores"]["model"]


def test_end_to_end_probability_equals_pgmpy_inference_on_the_published_network():
    """The model's P(top k deciles) is the Exam standing column the network returns, for each parent combination."""
    cpts = load_cpts(CPTS)
    net = build_grade_network(cpts, 3, 0.5)
    ve = VariableElimination(net)
    table = cpts["tables"]["exam_standing"]["values"]
    for i, om in enumerate(LEVELS):
        for j, prep in enumerate(LEVELS):
            ev = {**{f"mastery_{n}": om for n in (1, 2, 3)}, **{f"module_difficulty_{n}": "med" for n in (1, 2, 3)},
                  "preparation": prep}
            q = ve.query(["exam_standing"], ev, show_progress=False)
            got = [float(q.get_value(exam_standing=d)) for d in h.DECILES]
            assert got == pytest.approx(table[i][j][1])  # exam difficulty med


# --- criteria 4 and 5 ---------------------------------------------------------------------------------


def test_cli_writes_metrics_json_and_calibration_plot_png(tmp_path):
    pytest.importorskip("matplotlib")
    h.main(["--tables", str(TABLES), "--out", str(tmp_path)])
    assert json.loads((tmp_path / "metrics.json").read_text())["end_to_end"]
    assert (tmp_path / "calibration.png").read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"


def test_committed_results_are_regenerated_from_the_committed_csvs_and_the_readme_quotes_them(tmp_path):
    (tmp_path / h.RAW_INFO).write_text((RESULTS / h.RAW_INFO).read_text())
    h.main(["--tables", str(TABLES), "--out", str(tmp_path), "--no-plot"])
    assert json.loads((tmp_path / "metrics.json").read_text()) == json.loads((RESULTS / "metrics.json").read_text())
    committed = (RESULTS / "README.md").read_text()
    m = json.loads((RESULTS / "metrics.json").read_text())
    raw = json.loads((RESULTS / h.RAW_INFO).read_text())
    command = "python -m bsp_eval.heldout_v3 --raw <OULAD csv dir> --tables priors/tables/v3 --out eval/results/heldout_v3"
    assert committed == h.render_readme(m, raw, command, plot=True)
    for name in ("mastery", "exam_standing"):
        assert f"{m[name]['scores']['model']['brier']:.4f}" in committed
        assert f"{m[name]['scores']['model']['log_loss']:.4f}" in committed
    for r in m["end_to_end"].values():
        assert f"{r['scores']['model']['brier']:.4f}" in committed
    assert "python -m bsp_eval.heldout_v3" in committed and "--tables priors/tables/v3 --out eval/results/heldout_v3" in committed
    assert (RESULTS / "calibration.png").read_bytes()[:4] == b"\x89PNG"
    assert raw["students_in_both"] == 0 and raw["rebuilt_frames_equal_committed_csvs"]


# --- criterion 6 --------------------------------------------------------------------------------------


def test_readme_says_plainly_when_the_model_does_not_beat_the_baseline():
    m = json.loads((RESULTS / "metrics.json").read_text())
    worse = json.loads(json.dumps(m))
    for d in worse["mastery"]["model_minus"]["marginal"].values():
        d.update(diff=0.01, beats=False, clearly=False)  # se is about 0.001, so this is clearly worse
    text = h.render_readme(worse, None, "cmd", plot=False)
    lines = text.split("**Verdict, in plain words.**")[1].splitlines()
    assert any("mastery (#6): the model is clearly worse than the marginal baseline (beyond 2 se) on both metrics" in ln
               for ln in lines[:12])
    one = json.loads(json.dumps(m))
    one["mastery"]["model_minus"]["marginal"]["log_loss"].update(diff=0.0, se=1.0)
    line = next(ln for ln in h.verdict(one) if ln.startswith("- mastery") and "marginal" in ln)
    assert "on Brier the model is clearly better than the marginal baseline" in line
    assert "on log-loss the model shows no clear difference from the marginal baseline (within 2 se)" in line


def test_no_verdict_line_for_a_difference_within_2_se_says_beats_or_better():
    m = json.loads((RESULTS / "metrics.json").read_text())
    lines = [ln for ln in h.verdict(m) if "coursework-only" in ln]
    # the committed results (issue #270): every coursework-only comparison is beyond 2 se, better on the exam-proxy
    # rows the table is counted from, worse on the real exams (#10 and both end-to-end outcomes)
    assert len(lines) == 4
    assert lines[0].startswith("- exam_standing (#10)") and "clearly better than the coursework-only" in lines[0]
    for ln in lines[1:]:
        assert "clearly worse than the coursework-only baseline (beyond 2 se)" in ln and "beats" not in ln
    # any difference inside 2 se, whatever its sign, is never described as a win or a loss
    for diff in (-0.0019, 0.0, 0.0019):
        fake = json.loads(json.dumps(m))
        for d in fake["exam_standing"]["model_minus"]["coursework_only"].values():
            d.update(diff=diff, se=0.001)
        line = next(ln for ln in h.verdict(fake) if ln.startswith("- exam_standing") and "coursework-only" in ln)
        assert "no clear difference" in line and "beats" not in line and "better" not in line and "worse" not in line


def test_readme_compares_ece_across_predictors_and_describes_the_calibration_bins():
    m = json.loads((RESULTS / "metrics.json").read_text())
    for r in m["end_to_end"].values():
        text = " ".join(h.calibration_text(r))
        s = r["scores"]
        assert "n-weighted mean" in text and "not comparable across predictors" in text
        for base in ("coursework_only", "marginal"):
            word = "higher than" if round(s["model"]["ece"], 4) > round(s[base]["ece"], 4) else "lower than"
            assert f"{word} {base}'s ({s[base]['ece']:.4f})" in text
        populated = [c for c in r["calibration"]["model"] if c["n"]]
        assert all(f"(n = {c['n']}," in text for c in populated)  # every populated bin is described, with its n
    # the committed numbers (issue #270): the model's ECE is above coursework_only's and the marginal's at both outcomes
    assert all(r["scores"]["model"]["ece"] > r["scores"]["coursework_only"]["ece"] for r in m["end_to_end"].values())
    for t in ("top_three_deciles", "top_half"):
        assert "higher than marginal's" in " ".join(h.calibration_text(m["end_to_end"][t]))
    committed = (RESULTS / "README.md").read_text()
    assert "\n\n".join(h.calibration_text(m["end_to_end"]["top_half"])) in committed


def test_cluster_robust_se_by_student_and_the_readme_reports_it_for_mastery():
    rng = np.random.default_rng(3)
    d = rng.normal(size=400)
    # one row per cluster: the cluster-robust se is the per-row se up to the G / (G - 1) factor
    assert h.cluster_se(d, np.arange(400)) == pytest.approx(d.std(ddof=1) / 20, rel=0.01)
    # each value repeated 5 times in a cluster: the clustered se is sqrt(5) times the per-row one
    rep = np.repeat(d, 5)
    assert h.cluster_se(rep, np.repeat(np.arange(400), 5)) == pytest.approx(
        math.sqrt(5) * rep.std(ddof=1) / math.sqrt(2000), rel=0.02)
    frame = synthetic_mastery()  # module difficulty varies, so the model differs from study_so_far_only
    frame["module_difficulty"] = np.where(rng.random(len(frame)) < 0.5, "easy", "hard")
    check = h.mastery_cluster_check(frame)
    assert set(check["marginal"]["brier"]) == {"iid_se", "cluster_se", "ratio"}
    raw = json.loads((RESULTS / h.RAW_INFO).read_text())
    assert set(raw["mastery_cluster_check"]) == {"rows_per_test_student", "marginal", "study_so_far_only"}
    m = json.loads((RESULTS / "metrics.json").read_text())
    lines = [ln for ln in h.verdict(m, raw) if ln.startswith("- mastery")]
    assert len(lines) == 2 and all("clustered by student" in ln for ln in lines)
    assert all("optimistic" in ln for ln in h.verdict(m) if ln.startswith("- mastery"))  # no raw run: caveat on the line


def test_readme_top_states_the_brier_definition_and_range_log_base_and_class_rank_caveat():
    committed = (RESULTS / "README.md").read_text()
    top = committed.split("## What was run")[0]
    assert "0 (perfect) to 2" in top and "natural log" in top and "(p - y)^2, 0 to 1" in top
    assert "ranks within a class computed over all its students, test students included" in top
    assert "share those labels" in top


def test_readme_summary_sentence_on_what_preparation_adds_over_earlier_coursework():
    m = json.loads((RESULTS / "metrics.json").read_text())
    sentence = ("On 1,013 held-out real exam rows, the published Exam standing table (learned on every assessment as an "
                "exam proxy, with Preparation, a click-activity proxy, and Exam difficulty) is clearly worse than a "
                "coursework-only predictor learned on the real exams, in every Brier and log-loss comparison")
    assert sentence in h.preparation_sentence(m)
    assert sentence in (RESULTS / "README.md").read_text().split("**Verdict")[0]  # in the summary, above the verdict
    # the claim is conditional on the numbers: one clear gain anywhere and it is not written
    better = json.loads(json.dumps(m))
    better["exam_standing_real_exams"]["model_minus"]["coursework_only"]["brier"].update(diff=-0.05, se=0.001)
    assert "clearly worse" not in h.preparation_sentence(better)
    # the previous default's wording, for a metrics file without the real-exam line
    old = {k: v for k, v in m.items() if k != "exam_standing_real_exams"}
    for r in (old["exam_standing"], *old["end_to_end"].values()):
        for x in ("brier", "log_loss"):
            r["model_minus"]["coursework_only"][x].update(diff=0.0, se=1.0)
    assert "gives no measurable gain in Brier score or log-loss" in h.preparation_sentence(old)


# --- issue #270: the course-relative tables -------------------------------------------------------------


def test_issue_270_held_out_scores_the_published_course_relative_tables_and_the_previous_default_for_comparison():
    m = json.loads((RESULTS / "metrics.json").read_text())
    assert m["variant"] == "course_relative" and m["previous_default"]["variant"] == "within_assessment"
    tables = h.read_tables(TABLES)
    # #6 is scored on mastery_course; #10 on the proxy CSV's test rows, and on the real exams with overall_mastery_course
    f = h.variant_frames(tables)
    assert (f["mastery"]["mastery"] == tables["oulad_mastery"]["mastery_course"]).all()
    assert (f["exams"]["overall_mastery"] == tables["oulad_exam_standing"]["overall_mastery_course"]).all()
    proxy_test = int((tables["oulad_exam_standing_proxy"]["split"] == "test").sum())
    exam_test = int((tables["oulad_exam_standing"]["split"] == "test").sum())
    assert m["exam_standing"]["n_test"] == proxy_test and m["exam_standing"]["model_parents"] == h.EXAM_PARENTS[
        "course_relative"]
    assert m["exam_standing_real_exams"]["n_test"] == exam_test == m["end_to_end"]["top_half"]["n_test"]
    assert m["exam_standing_real_exams"]["n_train_model"] == int((tables["oulad_exam_standing_proxy"]["split"]
                                                                  == "train").sum())
    # the before/after table in the README quotes both
    readme = (RESULTS / "README.md").read_text()
    assert "## Before and after issue #270" in readme
    b = m["previous_default"]
    assert f"{b['exam_standing']['brier']:.4f} | {m['exam_standing_real_exams']['scores']['model']['brier']:.4f}" in readme
    assert b == h._rounded(h.model_scores(h.evaluate(tables, "within_assessment")))


def test_issue_270_the_real_exam_model_is_counted_on_the_proxy_train_rows_and_the_baselines_on_the_real_exams():
    exams, proxy = synthetic_exams(600, seed=2), synthetic_exams(900, seed=5)
    parents = ["overall_mastery", "preparation"]
    r = h.evaluate_multiclass(exams, "exam_standing", parents, {"marginal": []}, model_train=proxy)
    tr_p, _ = h.split_rows(proxy)
    tr_e, te_e = h.split_rows(exams)
    y = te_e["exam_standing"].map(h.DECILES.index).to_numpy()
    model = h.row_losses(h.predict(tr_p, te_e, "exam_standing", h.DECILES, parents), y)
    base = h.row_losses(h.predict(tr_e, te_e, "exam_standing", h.DECILES, []), y)
    assert r["scores"]["model"]["brier"] == pytest.approx(model[0].mean())
    assert r["scores"]["marginal"]["brier"] == pytest.approx(base[0].mean())
    assert r["n_train_model"] == len(tr_p) and r["n_train"] == len(tr_e)
    e2e = h.evaluate_end_to_end(exams, 5, proxy, parents)
    assert e2e["n_train_model"] == len(tr_p) and e2e["model_parents"] == parents
