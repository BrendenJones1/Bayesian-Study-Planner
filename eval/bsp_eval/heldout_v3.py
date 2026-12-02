"""Held-out calibration on OULAD for Mastery (#6), Exam standing (#10) and P(exam standing in the top k deciles).

Question: on students the tables never saw, are the model's probabilities honest? Tables are counted on
the `train` rows of the v3 OULAD CSVs (80/20 split by student, `bsp_priors.ingest_oulad.split_students`),
with the published counting (`bsp_priors.publish_v3.count_rows`, `bsp_priors.fit.smooth`, Laplace
alpha = 1), and every score is on `test` rows. This module REPORTS; it never tunes, never changes a table,
a CSV or a constant, and a model that does not beat its baseline is reported as such (README first lines).

Research basis: the Brier score (Brier, Verification of forecasts expressed in terms of probability, Mon.
Weather Rev. 78, 1950) in its multi-class form, the sum over classes of (p_c - 1[y = c])^2 averaged over
rows (0 = perfect, 2 = worst); for a binary outcome the usual (p - y)^2 (0 to 1). Log-loss is the mean of
-ln p(y), the natural log. Calibration is a reliability table over 10 equal-width bins of the predicted
probability (Murphy & Winkler, A general framework for forecast verification, 1987; DeGroot & Fienberg,
The comparison and evaluation of forecasters, 1983). Differences to a baseline carry a standard error of
the mean per-row difference.

End to end, and what "final >= t" means here. OULAD and UBC connect only through class standing (CLAUDE.md
invariant 5c): the network turns Exam standing (a within-class decile) into a UBC percent through the
linking table #11, and OULAD has no UBC percent. A percent target cannot be scored on OULAD, and no
mapping from OULAD scores to UBC percents is invented. The end-to-end outcome is therefore in standing
terms: P(exam standing in the top k deciles) for k = 5 (top half) and k = 3 (top three deciles), taken from
the network's Exam standing node given the student's evidence (Overall mastery from earlier coursework,
Preparation from the OULAD proxy, Exam difficulty). The baseline "coursework only" predicts the same
outcome from Overall mastery alone, learned on train; "marginal" predicts the train base rate.

Which tables. The published variant of `publish_v3` (`course_relative` since issue #270): #6 on `mastery_course`,
#10 counted on the exam-proxy CSV with all three parents. #10 and the end-to-end outcome are also scored on the real
final exams, with the evidence that variant sees (`overall_mastery_course`), and the previous default
(`within_assessment`) is scored the same way for the before/after table (`previous_default` in metrics.json).

Per-student data. The committed CSVs carry no student id (by design). The CSV-based parts need no id: the
split column is the split. `assert_no_student_in_both` needs ids and runs on the in-memory frames of
`bsp_priors.oulad_v3.build_tables` (`--raw`), once, against the real files; only aggregates are written.

CLI: python -m bsp_eval.heldout_v3 --tables priors/tables/v3 --out eval/results/heldout_v3 [--raw <OULAD dir>]
"""

from __future__ import annotations

import argparse
import json
import math
from collections.abc import Mapping
from pathlib import Path

import numpy as np
import pandas as pd
from bsp_priors.constants_v3 import DECILES
from bsp_priors.fit import ALPHA, smooth
from bsp_priors.oulad_v3 import COLUMNS, STATES, build_tables, read_raw
from bsp_priors.publish_v3 import (
    DEFAULT_VARIANT,
    count_rows,
    learned_inputs,
    values_and_counts,
)

TABLES_DIR = Path("priors/tables/v3")
OUT_DIR = Path("eval/results/heldout_v3")
BINS = 10
# End-to-end outcomes: name -> k, the number of top deciles that count as success (deciles 11-k..10).
TARGETS = {"top_half": 5, "top_three_deciles": 3}
BINARY = [0, 1]
PREDICTORS = {
    "mastery": {"model": ["study_so_far", "module_difficulty"],
                "baselines": {"marginal": [], "study_so_far_only": ["study_so_far"]}},
    # The model parents of #10 depend on the variant (EXAM_PARENTS); these are the within_assessment ones.
    "exam_standing": {"model": ["overall_mastery", "preparation"],
                      "baselines": {"marginal": [], "coursework_only": ["overall_mastery"]}},
}
# #10's parents as each publish_v3 variant counts it (design-v3, #10). course_relative, the published default since
# issue #270, counts all three on the exam-proxy CSV; within_assessment, the previous default, counts the real exams on
# (overall_mastery, preparation), tied across exam_difficulty.
EXAM_PARENTS = {"course_relative": ["overall_mastery", "preparation", "exam_difficulty"],
                "within_assessment": ["overall_mastery", "preparation"]}
PREVIOUS = "within_assessment"
E2E_BASELINES = {"coursework_only": ["overall_mastery"], "marginal": []}
RAW_INFO = "raw_run.json"


# --- data ----------------------------------------------------------------------------------------


STUDENT_CSVS = ("oulad_mastery", "oulad_exam_standing", "oulad_exam_standing_proxy")


def read_tables(tables: Path = TABLES_DIR) -> dict[str, pd.DataFrame]:
    """The three student-level OULAD CSVs this evaluation scores, as written (no student id)."""
    return {name: pd.read_csv(tables / f"{name}.csv", keep_default_na=False) for name in STUDENT_CSVS}


def _decile(df: pd.DataFrame) -> pd.DataFrame:
    return df.assign(exam_standing=df["exam_standing"].astype(float).astype(int))


def variant_frames(tables: Mapping[str, pd.DataFrame], variant: str = DEFAULT_VARIANT) -> dict[str, pd.DataFrame]:
    """The frames one publish_v3 variant is learned from and scored on, with the columns that variant reads.

    - `mastery`: the #6 rows, with `mastery` the child that variant counts (`mastery_course` for course_relative).
    - `exam_table`: the rows #10 is counted on: the exam-proxy CSV for course_relative, the real exams otherwise.
    - `exams`: the real final exams, with `overall_mastery` the evidence that variant sees (from `mastery_course`
      levels, `overall_mastery_course`, for course_relative). The end-to-end outcome is always a real exam.
    """
    relative = variant == "course_relative"
    mastery = tables["oulad_mastery"]
    exams = _decile(tables["oulad_exam_standing"])
    if relative:
        mastery = mastery.assign(mastery=mastery["mastery_course"])
        exams = exams.assign(overall_mastery=exams["overall_mastery_course"])
    table = _decile(tables["oulad_exam_standing_proxy"]) if relative else exams
    return {"mastery": mastery, "exam_table": table, "exams": exams}


def split_rows(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """(train, test) rows by the `split` column, which is by student."""
    return df[df["split"] == "train"], df[df["split"] == "test"]


def assert_no_student_in_both(*frames: pd.DataFrame) -> tuple[int, int]:
    """Raise if any `id_student` is labelled both train and test, in one frame or across frames.

    Returns (train students, test students). Needs the in-memory frames of `build_tables`, which still
    carry `id_student`; the committed CSVs do not.
    """
    ids = pd.concat([f[["id_student", "split"]] for f in frames]).drop_duplicates()
    both = ids.groupby("id_student")["split"].nunique()
    if (both > 1).any():
        raise ValueError(f"{int((both > 1).sum())} students are in both train and test")
    per_split = ids.groupby("split")["id_student"].nunique()
    return int(per_split.get("train", 0)), int(per_split.get("test", 0))


# --- prediction -----------------------------------------------------------------------------------


def predict(train: pd.DataFrame, test: pd.DataFrame, child: str, states: list, parents: list[str]) -> np.ndarray:
    """P(child | parents) counted on `train` only, Laplace alpha = 1, read off for each `test` row: (n, |states|).

    The same counting as the published tables (count_rows, smooth). A test row with a parent combination
    the train rows never show gets the uniform row, as the published tables do.
    """
    counts = count_rows(train, {p: STATES[p] for p in parents}, child, states)
    table = {u: smooth(c, states, ALPHA) for u, c in counts.items()}
    keys = zip(*[test[p] for p in parents], strict=True) if parents else ((),) * len(test)
    return np.array([table[k] for k in keys])


def top_k(df: pd.DataFrame, k: int) -> pd.Series:
    """1 if the student's exam standing is in the top k deciles, else 0."""
    return (df["exam_standing"] >= DECILES[-1] + 1 - k).astype(int)


# --- metrics ---------------------------------------------------------------------------------------


def row_losses(p: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Per-row multi-class Brier score (sum over classes of (p_c - 1[y = c])^2) and log-loss (-ln p_y).

    `p` is (n, C) and `y` the index of the true class per row.
    """
    onehot = np.eye(p.shape[1])[y]
    return ((p - onehot) ** 2).sum(axis=1), -np.log(p[np.arange(len(y)), y])


def row_losses_binary(p1: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Per-row binary Brier score (p - y)^2 and log-loss, from P(y = 1)."""
    return (p1 - y) ** 2, -np.log(np.where(y == 1, p1, 1 - p1))


def summarise(brier: np.ndarray, logloss: np.ndarray) -> dict[str, float]:
    return {"brier": float(brier.mean()), "log_loss": float(logloss.mean())}


def compare(model: tuple[np.ndarray, np.ndarray], base: tuple[np.ndarray, np.ndarray]) -> dict:
    """Mean per-row loss difference model - baseline for each metric, its standard error, and the verdicts.

    Negative is better for the model. `beats` is a strictly lower mean; `clearly` is lower by more than two
    standard errors. Rows of one student are not independent (mastery has several rows per student), so the
    standard error is optimistic there.
    """
    out = {}
    for name, m, b in zip(("brier", "log_loss"), model, base, strict=True):
        d = m - b
        se = float(d.std(ddof=1) / math.sqrt(len(d))) if len(d) > 1 else float("nan")
        out[name] = {"diff": float(d.mean()), "se": se, "beats": bool(d.mean() < 0),
                     "clearly": bool(d.mean() < -2 * se)}
    return out


def calibration_table(p1: np.ndarray, y: np.ndarray, bins: int = BINS) -> list[dict]:
    """Reliability table: per equal-width bin of the predicted P(y = 1), n, mean predicted, observed frequency."""
    idx = np.minimum((p1 * bins).astype(int), bins - 1)
    rows = []
    for b in range(bins):
        m = idx == b
        rows.append({"bin": f"[{b / bins:.1f}, {(b + 1) / bins:.1f}{']' if b == bins - 1 else ')'}", "n": int(m.sum()),
                     "mean_predicted": float(p1[m].mean()) if m.any() else None,
                     "observed": float(y[m].mean()) if m.any() else None})
    return rows


def ece(table: list[dict]) -> float:
    """Expected calibration error: the n-weighted mean of |observed - mean predicted| over the bins."""
    n = sum(r["n"] for r in table)
    return sum(r["n"] * abs(r["observed"] - r["mean_predicted"]) for r in table if r["n"]) / n


# --- evaluation ------------------------------------------------------------------------------------


def _multiclass_losses(df: pd.DataFrame, child: str, model: list[str], baselines: Mapping[str, list[str]],
                       model_train: pd.DataFrame | None = None):
    """(train rows, test rows, per-row (Brier, log-loss) of the model and each baseline on the test rows).

    With `model_train`, the model is counted on that frame's train rows (the published #10 on the exam proxies) and
    scored on `df`'s test rows; the baselines are always counted on `df`'s own train rows.
    """
    train, test = split_rows(df)
    mtrain = train if model_train is None else split_rows(model_train)[0]
    states = STATES[child]
    y = test[child].map(states.index).to_numpy()
    losses = {"model": row_losses(predict(mtrain, test, child, states, model), y)}
    return train, test, losses | {name: row_losses(predict(train, test, child, states, parents), y)
                                  for name, parents in baselines.items()}


def cluster_se(d: np.ndarray, groups: np.ndarray) -> float:
    """Cluster-robust standard error of the mean of `d`, clustered by `groups` (here the student).

    sqrt(G / (G - 1) * sum over clusters of (sum of d_i - mean)^2) / n, for G clusters and n rows
    (the usual one-way cluster-robust variance of a mean, with the G / (G - 1) small-sample factor).
    """
    s = pd.Series(d - d.mean()).groupby(groups).sum()
    g = len(s)
    return float(math.sqrt(g / (g - 1) * (s**2).sum()) / len(d))


def mastery_cluster_check(df: pd.DataFrame) -> dict:
    """For #6, the per-row se of model-minus-baseline against the cluster-robust se by student, and their ratio.

    Needs `id_student`, so it runs only on the in-memory frames of the raw run. Aggregates only.
    """
    _, test, losses = _multiclass_losses(df, "mastery", **_spec("mastery"))
    groups = test["id_student"].to_numpy()
    out = {"rows_per_test_student": float(len(test) / test["id_student"].nunique())}
    for base in PREDICTORS["mastery"]["baselines"]:
        out[base] = {}
        for i, metric in enumerate(METRIC_NAMES):
            d = losses["model"][i] - losses[base][i]
            iid, clu = float(d.std(ddof=1) / math.sqrt(len(d))), cluster_se(d, groups)
            out[base][metric] = {"iid_se": iid, "cluster_se": clu, "ratio": clu / iid}
    return out


def evaluate_multiclass(df: pd.DataFrame, child: str, model: list[str], baselines: Mapping[str, list[str]],
                        model_train: pd.DataFrame | None = None) -> dict:
    """Brier and log-loss of the model and each baseline on the test rows, all learned on train rows (the model's on
    `model_train`'s when given, see `_multiclass_losses`)."""
    train, test, losses = _multiclass_losses(df, child, model, baselines, model_train)
    extra = {} if model_train is None else {"n_train_model": len(split_rows(model_train)[0])}
    return {"n_train": len(train), "n_test": len(test), **extra, "model_parents": model,
            "scores": {name: summarise(*ls) for name, ls in losses.items()},
            "model_minus": {name: compare(losses["model"], losses[name]) for name in baselines}}


def evaluate_end_to_end(exams: pd.DataFrame, k: int, model_train: pd.DataFrame | None = None,
                        model_parents: list[str] | None = None) -> dict:
    """P(exam standing in the top k deciles) on the exams' test rows: the model against coursework-only and the marginal.

    The model is the Exam standing table counted on the train rows of `model_train` (default: `exams`) with
    `model_parents` (default: Overall mastery and Preparation), summed over the top k deciles, which is what the
    network returns for these parents. The baselines are counted on the binary outcome itself, on `exams`' train rows.
    """
    train, test = split_rows(exams)
    mtrain = train if model_train is None else split_rows(model_train)[0]
    deciles = np.array(DECILES)
    parents = model_parents or PREDICTORS["exam_standing"]["model"]
    p = {"model": predict(mtrain, test, "exam_standing", DECILES, parents)[:, deciles > DECILES[-1] - k].sum(axis=1)}
    tr = train.assign(top=top_k(train, k))
    y = top_k(test, k).to_numpy()
    for name, ps in E2E_BASELINES.items():
        p[name] = predict(tr, test, "top", BINARY, ps)[:, 1]
    losses = {name: row_losses_binary(v, y) for name, v in p.items()}
    cal = {name: calibration_table(v, y) for name, v in p.items()}
    return {"k": k, "outcome": f"exam standing in deciles {DECILES[-1] + 1 - k} to {DECILES[-1]}",
            "n_train": len(train), "n_test": len(test), "n_train_model": len(mtrain), "model_parents": parents,
            "base_rate_train": float(tr["top"].mean()),
            "base_rate_test": float(y.mean()),
            "scores": {name: {**summarise(*ls), "ece": ece(cal[name])} for name, ls in losses.items()},
            "model_minus": {name: compare(losses["model"], losses[name]) for name in E2E_BASELINES},
            "calibration": cal}


def published_tables_are_train_counts(tables: dict[str, pd.DataFrame], cpts: dict, tables_dir: Path) -> bool:
    """True if the raw counts in cpts-v3.json equal the train-row counts of the CSVs (and so exclude test rows).

    Recounts #6 and #10 through `publish_v3.learned_inputs` with the file's variant (train rows, same code as the
    published file) and compares with the file's `counts`; also checks that the train rows are all that were counted.
    """
    learned = learned_inputs(tables_dir, cpts["variant"])
    ok = True
    for name in ("mastery", "exam_standing"):
        _, counts = values_and_counts(learned[name])
        got = cpts["tables"][name]["counts"]
        if name == "exam_standing" and "exam_difficulty" not in learned[name].parents:  # tied: every level repeats
            got = [[levels[0] for levels in row] for row in got]
        ok = ok and got == counts
    exam_csv = "oulad_exam_standing_proxy" if cpts["variant"] == "course_relative" else "oulad_exam_standing"
    train_rows = {"mastery": int((tables["oulad_mastery"]["split"] == "train").sum()),
                  "exam_standing": int((tables[exam_csv]["split"] == "train").sum())}
    return bool(ok and all(learned[n].rows == train_rows[n] for n in train_rows))


def evaluate(tables: Mapping[str, pd.DataFrame], variant: str = DEFAULT_VARIANT) -> dict:
    """The whole held-out evaluation of one publish_v3 variant over frames shaped like the v3 CSVs (committed, or
    in-memory with ids).

    #6 and #10 are scored on test rows of the CSVs they are counted from. The end-to-end outcome is a real final
    exam. For course_relative, #10 (counted on the exam proxies) is also scored on the real exams
    (`exam_standing_real_exams`), the like-for-like comparison with the previous default.
    """
    f = variant_frames(tables, variant)
    parents = EXAM_PARENTS[variant]
    base = PREDICTORS["exam_standing"]["baselines"]
    out = {
        "definitions": {
            "learned_on": "split == train", "scored_on": "split == test (students the tables never saw)",
            "brier_multiclass": "mean over rows of sum_c (p_c - 1[y = c])^2, 0 perfect, 2 worst",
            "brier_binary": "mean of (p - y)^2",
            "log_loss": "mean of -ln p(y), natural log",
            "diff": "model minus baseline, mean per row, negative = model better; se = standard error of that mean",
            "end_to_end": "P(exam standing in the top k deciles); a percent target cannot be scored on OULAD",
        },
        "variant": variant,
        "mastery": evaluate_multiclass(f["mastery"], "mastery", **_spec("mastery")),
        "exam_standing": evaluate_multiclass(f["exam_table"], "exam_standing", parents, base),
        "end_to_end": {name: evaluate_end_to_end(f["exams"], k, f["exam_table"], parents) for name, k in TARGETS.items()},
    }
    if variant == "course_relative":
        out["exam_standing_real_exams"] = evaluate_multiclass(f["exams"], "exam_standing", parents, base, f["exam_table"])
    return out


def model_scores(m: dict) -> dict:
    """The model's Brier and log-loss per table and end-to-end outcome of one evaluation, for the before/after table."""
    out = {n: m[n]["scores"]["model"] for n in ("mastery", "exam_standing", "exam_standing_real_exams") if n in m}
    return {"variant": m["variant"], **out,
            "end_to_end": {t: {x: r["scores"]["model"][x] for x in ("brier", "log_loss")}
                           for t, r in m["end_to_end"].items()}}


def _spec(name: str) -> dict:
    return {"model": PREDICTORS[name]["model"], "baselines": PREDICTORS[name]["baselines"]}


# --- the one run against the raw files ---------------------------------------------------------------


def _normal(df: pd.DataFrame, cols: list[str]) -> pd.DataFrame:
    df = df[cols].copy()
    if "exam_standing" in df:
        df["exam_standing"] = df["exam_standing"].astype(float).astype(int)
    return df.astype(str).sort_values(cols).reset_index(drop=True)


def raw_run(raw: Path, tables_dir: Path) -> tuple[dict[str, pd.DataFrame], dict]:
    """Rebuild the in-memory frames from the raw OULAD files (read-only), check the split and the CSVs.

    Raises if a student is in both splits or if the rebuilt frames differ from the committed CSVs. Returns
    the frames (still carrying ids) and aggregate facts only: no id, score or per-student row leaves.
    """
    frames = build_tables(*read_raw(raw))
    train, test = assert_no_student_in_both(*(frames[n] for n in STUDENT_CSVS))
    for name in STUDENT_CSVS:
        cols = COLUMNS[name]
        committed = pd.read_csv(tables_dir / f"{name}.csv", keep_default_na=False)
        if not _normal(frames[name], cols).equals(_normal(committed, cols)):
            raise ValueError(f"{name}: the rebuilt frame differs from the committed CSV")
    return frames, {"students_in_train": train, "students_in_test": test, "students_in_both": 0,
                    "rebuilt_frames_equal_committed_csvs": True,
                    "mastery_cluster_check": mastery_cluster_check(variant_frames(frames)["mastery"]),
                    "note": "ids exist only in memory during the run; nothing per student is written"}


# --- writing ----------------------------------------------------------------------------------------


MULTICLASS = ("mastery", "exam_standing", "exam_standing_real_exams")
BASELINE_NAMES = {"marginal": "the marginal baseline", "coursework_only": "the coursework-only baseline",
                  "study_so_far_only": "the study-so-far-only baseline"}
METRIC_NAMES = {"brier": "Brier", "log_loss": "log-loss"}


def status(d: dict) -> str:
    """'better' or 'worse' when the model-minus-baseline difference is beyond 2 se, else 'none' (no clear difference)."""
    return "better" if d["diff"] < -2 * d["se"] else "worse" if d["diff"] > 2 * d["se"] else "none"


def phrase(st: str, base: str) -> str:
    """The three distinct statements a comparison can support."""
    b = BASELINE_NAMES[base]
    return {"better": f"is clearly better than {b} (beyond 2 se)", "worse": f"is clearly worse than {b} (beyond 2 se)",
            "none": f"shows no clear difference from {b} (within 2 se)"}[st]


def verdict(m: dict, raw: dict | None = None) -> list[str]:
    """One line per comparison, with the differences and their standard errors.

    "clearly better" and "clearly worse" need a difference beyond 2 se; anything inside 2 se is "no clear
    difference", never a win. The #6 lines carry the cluster-robust check of `raw` when there is one.
    """
    lines = []
    parts = [(f"{n} (#{'6' if n == 'mastery' else '10'})", m[n]) for n in MULTICLASS if n in m]
    parts += [(f"P({t['outcome']})", t) for t in m["end_to_end"].values()]
    for label, r in parts:
        for base, d in r["model_minus"].items():
            st = {x: status(d[x]) for x in METRIC_NAMES}
            nums = {x: f"{METRIC_NAMES[x]} {d[x]['diff']:+.4f} (se {d[x]['se']:.4f})" for x in METRIC_NAMES}
            if len(set(st.values())) == 1:
                text = f"the model {phrase(st['brier'], base)} on both metrics: {nums['brier']}, {nums['log_loss']}"
            else:
                text = "; ".join(f"on {METRIC_NAMES[x]} the model {phrase(st[x], base)}: {nums[x]}" for x in METRIC_NAMES)
            note = ""
            if label.startswith("mastery"):
                cc = _cluster(raw)
                note = _cluster_note(d, cc[base]) if cc else _IID_NOTE
            lines.append(f"- {label}: {text}.{note}")
    return lines


_IID_NOTE = " (This se is per row and optimistic: the rows of one student are correlated.)"


def _cluster(raw: dict | None) -> dict | None:
    return (raw or {}).get("mastery_cluster_check")


def _cluster_note(d: dict, cc: dict) -> str:
    """The #6 line's check by student: cluster-robust se per metric, and whether the difference stays beyond 2 se."""
    ses = ", ".join(f"{METRIC_NAMES[x]} se {cc[x]['cluster_se']:.4f} ({cc[x]['ratio']:.1f} times the per-row se)"
                    for x in METRIC_NAMES)
    stays = all(abs(d[x]["diff"]) > 2 * cc[x]["cluster_se"] for x in METRIC_NAMES)
    return (f" Rows of one student are correlated; clustered by student, {ses}, so the difference "
            f"{'stays' if stays else 'does not stay'} beyond 2 se.")


def _f(x: float | None, nd: int = 4) -> str:
    return "n/a" if x is None else f"{x:.{nd}f}"


def preparation_sentence(m: dict) -> str:
    """The sentence the report can quote on what Preparation adds to earlier coursework (model vs coursework_only).

    "No measurable gain" is written only when every Brier and log-loss comparison with coursework_only (#10 and
    both end-to-end outcomes) is within 2 se; otherwise the sentence says a difference was measured.
    """
    exams = m.get("exam_standing_real_exams", m["exam_standing"])
    runs = [exams, *m["end_to_end"].values()]
    st = {status(r["model_minus"]["coursework_only"][x]) for r in runs for x in METRIC_NAMES}
    n = exams["n_test"]
    if "exam_standing_real_exams" in m:  # the published table is learned on exam proxies, the baseline on real exams
        head = (f"**Summary.** On {n:,} held-out real exam rows, the published Exam standing table (learned on every "
                "assessment as an exam proxy, with Preparation, a click-activity proxy, and Exam difficulty) ")
        verdicts = {"worse": "is clearly worse than", "better": "is clearly better than",
                    "none": "shows no clear difference from"}
        tail = ("a coursework-only predictor learned on the real exams, in every Brier and log-loss comparison (#10 and "
                "both end-to-end outcomes; beyond 2 se unless it says no clear difference).")
        if len(st) == 1:
            return head + f"{verdicts[st.pop()]} " + tail
        return head + "differs from a coursework-only predictor learned on the real exams in some comparisons and not " \
                      "in others: see the table below."
    head = f"**Summary.** On {n:,} held-out exam rows, adding Preparation (a click-activity proxy) to earlier coursework "
    if st == {"none"}:
        return head + "gives no measurable gain in Brier score or log-loss."
    return head + "changes Brier score or log-loss beyond 2 se in at least one comparison: see the table below."


def calibration_text(r: dict) -> list[str]:
    """Sentences, computed from the numbers, on ECE across predictors and on the model's populated bins."""
    sc = r["scores"]
    cmp = []
    for base in ("coursework_only", "marginal"):
        a, b = round(sc["model"]["ece"], 4), round(sc[base]["ece"], 4)
        cmp.append(f"{'higher than' if a > b else 'lower than' if a < b else 'equal to'} {base}'s ({_f(sc[base]['ece'])})")
    out = [("ECE (expected calibration error) is the n-weighted mean over the 10 bins of |observed frequency - mean predicted "
            f"probability|, 0 being perfectly calibrated. The model's ECE ({_f(sc['model']['ece'])}) is {cmp[0]} and {cmp[1]}. "
            "ECE has no standard error here and is not comparable across predictors with different numbers of distinct "
            "predictions: the marginal makes one prediction for every student, so its ECE is only the gap between the train "
            "and test base rates.")]
    over, under = [], []
    for c in r["calibration"]["model"]:
        if c["n"]:
            gap = c["mean_predicted"] - c["observed"]
            (over if gap > 0 else under).append(f"{c['bin']} (n = {c['n']}, predicted {_f(c['mean_predicted'])}, "
                                                f"observed {_f(c['observed'])}, by {abs(gap):.4f})")
    out.append("In the model's populated bins it over-predicts in " + ("; ".join(over) or "none") + ", and under-predicts in "
               + ("; ".join(under) or "none") + ".")
    return out


def render_readme(m: dict, raw: dict | None, command: str, plot: bool) -> str:
    """The README of the results folder, every number from `m` (metrics.json)."""
    L = ["# Held-out calibration on OULAD (issues #209 and #270)", "", preparation_sentence(m), "",
         "**Verdict, in plain words.** Tables learned on train students, scored on test students:", "", *verdict(m, raw), ""]
    L += [("**Reading the numbers.** Brier score = the mean over rows of the sum over classes of (p_c - 1[y = c])^2, so for the "
          "3-class and 10-class tables it runs from 0 (perfect) to 2; for the binary end-to-end outcomes it is the mean of "
          "(p - y)^2, 0 to 1. Log-loss is the mean of -ln p(y), natural log. Lower is better for both. `se` is the standard "
          "error of the mean per-row difference between the model and the baseline. Thirds, deciles and difficulty labels are "
          "ranks within a class computed over all its students, test students included, by design (invariant 5c); the model "
          "and every baseline share those labels, and no test row is counted into any table."), ""]
    L += ["## What was run", "", f"```\n{command}\n```", "",
          ("Without `--raw` the same numbers come from the committed CSVs alone (this is what the test regenerates, and what CI "
          "can run): `python -m bsp_eval.heldout_v3 --tables priors/tables/v3 --out eval/results/heldout_v3`."), "",
          (f"Tables: the published variant, `{m['variant']}` (`publish_v3`'s default since issue #270, Brenden's decision on "
          "#218, Dec 2). #6 is counted on the `mastery_course` column of `priors/tables/v3/oulad_mastery.csv` (the third of "
          "the score's rank among all the presentation's non-exam scores) and #10 on `oulad_exam_standing_proxy.csv` (every "
          "non-exam assessment as an exam, all three parents), both on `split == train` with the published counting "
          "(Laplace alpha = 1). #6 and #10 are scored on the `split == test` rows of their own CSVs; #10 is also scored on "
          "the test rows of the real final exams (`oulad_exam_standing.csv`, Overall mastery from `overall_mastery_course`), "
          "and so is the end-to-end outcome. `metrics.json` holds every number below."), ""]
    L += [(f"`priors/tables/cpts-v3.json` counts equal the train-row counts of these CSVs: "
          f"**{m['published_tables_are_train_counts']}** (its #6 and #10 were counted on train rows only)."), ""]
    if raw:
        L += ["## Run against the raw OULAD files (once)", "",
              (f"The in-memory frames of `bsp_priors.oulad_v3.build_tables` (which carry student ids) were rebuilt from the raw "
              f"files: {raw['students_in_train']:,} train students, {raw['students_in_test']:,} test students, "
              f"**{raw['students_in_both']} in both**, and the rebuilt frames equal the committed CSVs, so the numbers here are "
              f"the same whether computed from the CSVs or from the frames. Nothing per student is written."), ""]
    if "previous_default" in m:
        L += before_after(m)
    L += ["## Mastery (#6) and Exam standing (#10), multi-class", "",
          ("`exam_standing` is scored on the exam-proxy test rows it is counted from; `exam_standing_real_exams` is the "
          "same published table scored on the real final exams' test rows, with the baselines counted on the real exams' "
          "train rows."), "",
          "| table | predictor | parents | Brier | log-loss |", "| --- | --- | --- | --- | --- |"]
    for n in (x for x in MULTICLASS if x in m):
        r = m[n]
        for name, s in r["scores"].items():
            parents = r["model_parents"] if name == "model" else PREDICTORS[n.removesuffix("_real_exams")]["baselines"][name]
            ntrain = (f"n train = {r['n_train_model']:,} exam-proxy rows for the model, {r['n_train']:,} for the baselines"
                      if name == "model" and "n_train_model" in r else f"n train = {r['n_train']:,}")
            L.append(f"| {n} (n test = {r['n_test']:,}, {ntrain}) | {name} | "
                     f"{', '.join(parents) or 'none'} | {_f(s['brier'])} | {_f(s['log_loss'])} |")
    L += ["", "Model minus baseline (negative = model better):", "",
          "| table | baseline | Brier diff (se) | log-loss diff (se) |", "| --- | --- | --- | --- |"]
    for n in (x for x in MULTICLASS if x in m):
        for base, d in m[n]["model_minus"].items():
            L.append(f"| {n} | {base} | {d['brier']['diff']:+.4f} ({d['brier']['se']:.4f}) | "
                     f"{d['log_loss']['diff']:+.4f} ({d['log_loss']['se']:.4f}) |")
    L += ["", "## End to end: P(exam standing in the top k deciles)", "",
          ("**Deviation from the issue's wording, P(final >= t) at two targets.** A percent target cannot be scored on OULAD: "
          "the network maps Exam standing to a UBC percent through the linking table #11, OULAD has no UBC percent, and the two "
          "datasets connect only through class standing (CLAUDE.md invariant 5c). No mapping from OULAD scores to UBC percents "
          "is invented. The outcome is in standing terms instead, at two cut points: top half (deciles 6 to 10) and top three "
          "deciles (8 to 10), on the real final exams' test rows. The model is the published Exam standing node, counted on "
          "the exam-proxy train rows, given Overall mastery (from earlier coursework), Preparation (the OULAD proxy: VLE clicks "
          "in the 14 days before the exam) and Exam difficulty, so the hand-built #7 plays no part. Every real exam has "
          "difficulty `med`. **coursework_only** predicts from Overall mastery alone and **marginal** is the base rate, both "
          "learned on the real exams' train rows. The model also uses Preparation, which coursework_only does not."), ""]
    for name, r in m["end_to_end"].items():
        L += [(f"### {name}: {r['outcome']} (n test = {r['n_test']:,}; base rate train {_f(r['base_rate_train'], 3)}, "
              f"test {_f(r['base_rate_test'], 3)})"), "",
              "| predictor | Brier | log-loss | ECE |", "| --- | --- | --- | --- |"]
        L += [f"| {p} | {_f(s['brier'])} | {_f(s['log_loss'])} | {_f(s['ece'])} |" for p, s in r["scores"].items()]
        L += ["", "| baseline | Brier diff (se) | log-loss diff (se) |", "| --- | --- | --- |"]
        L += [f"| {b} | {d['brier']['diff']:+.4f} ({d['brier']['se']:.4f}) | {d['log_loss']['diff']:+.4f} ({d['log_loss']['se']:.4f}) |"
              for b, d in r["model_minus"].items()]
        L += ["", *[x for t in calibration_text(r) for x in (t, "")][:-1]]
        for p in ("model", "coursework_only"):
            L += ["", f"Calibration, {p} (10 equal-width bins of the predicted probability):", "",
                  "| predicted bin | n | mean predicted | observed |", "| --- | --- | --- | --- |"]
            L += [f"| {c['bin']} | {c['n']} | {_f(c['mean_predicted'])} | {_f(c['observed'])} |" for c in r["calibration"][p]]
        L.append("")
    if plot:
        L += ["![Reliability plot](calibration.png)", "", ("`calibration.png`: predicted vs observed, model and coursework_only; "
              "one point per populated bin, area proportional to the bin's n, n written beside it."), ""]
    L += ["## Limits", "",
          ("- The labels of train rows depend on class ranks that include test scores (see the top): this cannot favour the "
          "model over a baseline, but it can move the absolute numbers."),
          ("- #10 is learned from every non-exam assessment treated as an exam, because only 6 presentations of 2 modules have "
          "exam scores; the real-exam test is about a thousand rows. Exam behaviour is approximated by assessment behaviour. "
          "Preparation is a click proxy, not study hours. Exam difficulty is `med` for every real exam."),
          "- Held-out here means other OULAD students of the same presentations, not other presentations, and not UBC students.",
          ("- On the real exams the model's inputs are three-level (Overall mastery, Preparation; Exam difficulty is always "
          "`med`), so it predicts at most 9 distinct probabilities and coursework_only at most 3: most of the 10 calibration "
          "bins are empty, and the table checks calibration at those few points only."),
          "- Nothing was tuned: no table, CSV or constant was changed to produce these numbers.", ""]
    return "\n".join(L)


def before_after(m: dict) -> list[str]:
    """The model's scores under the published tables and under the previous default (`previous_default`), on the same
    test rows where the outcome is the same; #6's outcome itself changed (a different rank), so its rows differ."""
    b, a = m["previous_default"], model_scores(m)
    rows = [("#6 Mastery, test rows of `oulad_mastery.csv` (outcome: `mastery` before, `mastery_course` after)",
             b["mastery"], a["mastery"]),
            ("#10 Exam standing, test rows of the real final exams", b["exam_standing"], a["exam_standing_real_exams"])]
    rows += [(f"End to end: P({m['end_to_end'][t]['outcome']}), real final exams", b["end_to_end"][t], a["end_to_end"][t])
             for t in m["end_to_end"]]
    L = [f"## Before and after issue #270 (`{b['variant']}` against `{a['variant']}`)", "",
         ("The model's scores under the previous default tables and under the published ones, each learned on its own train "
         "rows and scored on the test rows named. Lower is better. Nothing was tuned."), "",
         "| scored on | Brier before | Brier after | log-loss before | log-loss after |", "| --- | --- | --- | --- | --- |"]
    L += [f"| {label} | {_f(x['brier'])} | {_f(y['brier'])} | {_f(x['log_loss'])} | {_f(y['log_loss'])} |"
          for label, x, y in rows]
    return [*L, ""]


def plot_calibration(m: dict, path: Path) -> None:
    """Reliability plot, one panel per end-to-end target. matplotlib is the optional `plot` extra, imported here."""
    try:
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError as e:  # pragma: no cover - exercised only without the extra
        raise SystemExit("the calibration plot needs matplotlib: pip install -e 'eval[plot]'") from e
    fig, axes = plt.subplots(1, len(m["end_to_end"]), figsize=(5.5 * len(m["end_to_end"]), 5), squeeze=False)
    for ax, (name, r) in zip(axes[0], m["end_to_end"].items(), strict=True):
        ax.plot([0, 1], [0, 1], color="0.6", ls="--", lw=1, label="perfect")
        for p, color in (("model", "tab:blue"), ("coursework_only", "tab:orange")):
            rows = [c for c in r["calibration"][p] if c["n"]]
            ax.scatter([c["mean_predicted"] for c in rows], [c["observed"] for c in rows],
                       s=[max(8, 600 * c["n"] / r["n_test"]) for c in rows], color=color, alpha=0.7, label=p)
            for i, c in enumerate(rows):  # n beside each point: model above-left (staggered), coursework_only below-right
                up = p == "model"
                ax.annotate(f"n={c['n']}", (c["mean_predicted"], c["observed"]), color=color, fontsize=7,
                            xytext=(-6, 7 + 10 * (i % 2)) if up else (6, -11), textcoords="offset points",
                            ha="right" if up else "left")
        ax.set(title=f"{name}: {r['outcome']}", xlabel="predicted probability (bin mean)",
               ylabel="observed frequency", xlim=(0, 1), ylim=(0, 1), aspect="equal")
        ax.legend(loc="upper left", fontsize=8)
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)


def _rounded(x):
    """Floats to 9 places, so the sum order of the rows (CSV order or in-memory order) cannot show in the file."""
    if isinstance(x, float):
        return round(x, 9)
    if isinstance(x, dict):
        return {k: _rounded(v) for k, v in x.items()}
    return [_rounded(v) for v in x] if isinstance(x, list) else x


def write_results(m: dict, raw: dict | None, out: Path, command: str, plot: bool = True) -> None:
    """metrics.json, README.md, calibration.png (if `plot`) and the raw-run facts (if any) into `out`."""
    out.mkdir(parents=True, exist_ok=True)
    (out / "metrics.json").write_text(json.dumps(_rounded(m), indent=2) + "\n")
    if raw:
        (out / RAW_INFO).write_text(json.dumps(raw, indent=2) + "\n")
    if plot:
        plot_calibration(m, out / "calibration.png")
    (out / "README.md").write_text(render_readme(m, raw, command, plot))


def run(tables_dir: Path, out: Path, raw_dir: Path | None = None, cpts: Path | None = None,
        command: str = "", plot: bool = True) -> dict:
    """Evaluate and write. With `raw_dir`, scores the in-memory frames after `raw_run`'s checks; else the CSVs."""
    cpts = cpts or tables_dir.parent / "cpts-v3.json"
    committed = read_tables(tables_dir)
    if raw_dir:
        frames, raw = raw_run(raw_dir, tables_dir)
    else:
        frames, raw = committed, (json.loads((out / RAW_INFO).read_text()) if (out / RAW_INFO).exists() else None)
    m = evaluate(frames)
    m["previous_default"] = model_scores(evaluate(frames, PREVIOUS))
    m["published_tables_are_train_counts"] = published_tables_are_train_counts(committed, json.loads(cpts.read_text()),
                                                                              tables_dir)
    write_results(m, raw, out, command, plot)
    return m


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--tables", type=Path, default=TABLES_DIR, help="folder with the v3 CSVs")
    ap.add_argument("--out", type=Path, default=OUT_DIR)
    ap.add_argument("--raw", type=Path, help="folder with the raw OULAD files: score the in-memory frames (read-only)")
    ap.add_argument("--cpts", type=Path, help="cpts-v3.json to check against the train counts (default: next to --tables)")
    ap.add_argument("--no-plot", action="store_true", help="skip calibration.png (matplotlib not installed)")
    a = ap.parse_args(argv)
    command = ("python -m bsp_eval.heldout_v3 " + " ".join(
        ["--raw <OULAD csv dir>"] * bool(a.raw) + [f"--tables {a.tables}", f"--out {a.out}"]))
    run(a.tables, a.out, a.raw, a.cpts, command, plot=not a.no_plot)
    print(f"wrote {a.out}")


if __name__ == "__main__":
    main()
