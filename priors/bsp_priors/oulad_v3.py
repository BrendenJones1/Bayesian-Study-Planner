"""Build the OULAD CSVs behind learned tables #5, #6 and #10 of the v3 network.

Design: docs/design-v3.md, Learning the tables ("Rules common to the OULAD CSVs", "#5 Module
difficulty", "#6 Mastery", "#10 Exam standing"). One CSV row is one data point of its table; the
tables are counted from the train rows with Laplace smoothing by a later step (issue #188).

  oulad_module_difficulty.csv    #5  P(module difficulty | course difficulty), one row per class
  oulad_mastery.csv              #6  P(mastery | study so far, module difficulty)
  oulad_exam_standing.csv        #10 P(exam standing | overall mastery, preparation, exam difficulty)
  oulad_exam_standing_proxy.csv  #10 as published (issue #270): every assessment as an exam proxy

Research basis: thirds and deciles are mid-rank percentile ranks within one class, the quantity that
transfers between schools through equipercentile linking (Kolen & Brennan, Test Equating, Scaling,
and Linking). Each OULAD assessment stands in for one module of a course (Kuzilek, Hlosta & Zdrahal,
Open University Learning Analytics dataset, Sci. Data 4:170171, 2017). VLE clicks stand in for study:
OULAD has no study hours.

Rules (CLAUDE.md invariants): withdrawals excluded (5h); ranks within one module presentation, never
pooled (5c); a student-level parent uses only that student's data dated strictly before the row's
assessment (5b); 80/20 split by student (5b). No raw score, click count or student id is written.

Run: python -m bsp_priors.oulad_v3 --raw <OULAD csv dir> --out priors/tables/v3
"""

import argparse
from pathlib import Path

import pandas as pd

from bsp_priors.constants_v3 import (
    DECILES,
    DIFFICULTY3,
    LEVELS3,
    MODULE_DIFFICULTY_POINTS,
    PREP_WINDOW_DAYS,
)
from bsp_priors.ingest_oulad import PRES, bucket, label, split_students

# The only columns written, in order: identifiers, split, parents, child. The real-exam CSV also carries
# `overall_mastery_course`, Overall mastery from the `mastery_course` levels: never counted into a table, it is
# the evidence the course_relative tables see on a real exam, for the held-out evaluation (issue #270).
COLUMNS = {
    "oulad_module_difficulty": [*PRES, "id_assessment", "assessment_type", "course_difficulty", "module_difficulty"],
    "oulad_mastery": [*PRES, "id_assessment", "split", "study_so_far", "module_difficulty", "mastery",
                      "mastery_course"],
    "oulad_exam_standing": [*PRES, "id_assessment", "split", "overall_mastery", "preparation", "exam_difficulty",
                            "exam_standing", "overall_mastery_course"],
    "oulad_exam_standing_proxy": [*PRES, "id_assessment", "split", "overall_mastery", "preparation", "exam_difficulty",
                                  "exam_standing"],
}
PARENTS = {
    "oulad_module_difficulty": ["course_difficulty"],
    "oulad_mastery": ["study_so_far", "module_difficulty"],
    "oulad_exam_standing": ["overall_mastery", "preparation", "exam_difficulty"],
    "oulad_exam_standing_proxy": ["overall_mastery", "preparation", "exam_difficulty"],
}
STATES = {
    "course_difficulty": DIFFICULTY3, "module_difficulty": DIFFICULTY3, "exam_difficulty": DIFFICULTY3,
    "study_so_far": LEVELS3, "preparation": LEVELS3, "overall_mastery": LEVELS3,
    "mastery": LEVELS3, "mastery_course": LEVELS3, "overall_mastery_course": LEVELS3, "exam_standing": DECILES,
}


def half_up_mean(total: int | pd.Series, n: int | pd.Series) -> int | pd.Series:
    """Mean of whole-number levels (their sum `total` over `n` of them), rounded half up: floor((2*total + n) / 2n).

    Integer arithmetic, the same rule as the deterministic nodes #8 and #9 (design-v3, Deterministic
    tables). Never Python's round(), which rounds a half to even (round(0.5) == 0). Works on ints and
    on integer Series.
    """
    return (2 * total + n) // (2 * n)


def with_dates(assessments: pd.DataFrame, courses: pd.DataFrame) -> pd.DataFrame:
    """Assessments with a missing date (OULAD leaves 11 exam dates empty) set to the presentation's last day."""
    ass = assessments.merge(courses[[*PRES, "module_presentation_length"]], on=PRES)
    return ass.assign(date=ass.date.fillna(ass.module_presentation_length)).drop(columns="module_presentation_length")


def difficulty_label(gap: float) -> str:
    """A class mean more than MODULE_DIFFICULTY_POINTS above its reference is easy, more than that below is hard."""
    return "easy" if gap > MODULE_DIFFICULTY_POINTS else "hard" if gap < -MODULE_DIFFICULTY_POINTS else "med"


def module_difficulty_rows(scores: pd.DataFrame) -> pd.DataFrame:
    """Table #5: one row per scored non-exam assessment (a class, not a student), from class means only.

    module_difficulty: the assessment's class mean minus the mean class mean of the presentation's scored
    non-exam assessments of the same type (TMA or CMA), cut at +-MODULE_DIFFICULTY_POINTS. Comparing
    within type mirrors conceptDifficulty in the extension. course_difficulty: the presentation's mean
    class mean over its non-exam assessments, in thirds across all presentations; the lowest third is
    hard. `scores` holds the non-missing scores of non-withdrawn students.
    """
    cm = (scores[scores.assessment_type != "Exam"]
          .groupby([*PRES, "id_assessment", "assessment_type", "date"], as_index=False).score.mean())
    gap = cm.score - cm.groupby([*PRES, "assessment_type"]).score.transform("mean")
    cm["module_difficulty"] = gap.map(difficulty_label)
    course = label(bucket(cm.groupby(PRES).score.mean(), 3), DIFFICULTY3[::-1]).rename("course_difficulty")
    return cm.join(course, on=PRES).drop(columns="score")


def activity_third(clicks: pd.DataFrame, students: pd.Index, before: float, days: int | None = None) -> pd.Series:
    """Third, among `students`, of each one's VLE clicks dated strictly before `before`.

    With `days`, only the clicks of the `days` days before `before` count: [before - days, before).
    A student with no clicks in the window counts as zero. `clicks` and `students` are one presentation's.
    """
    window = clicks[clicks.date < before]
    if days is not None:
        window = window[window.date >= before - days]
    total = window.groupby("id_student").sum_click.sum().reindex(students, fill_value=0)
    return label(bucket(total, 3), LEVELS3)


def activity_rows(info: pd.DataFrame, scores: pd.DataFrame, clicks: pd.DataFrame) -> pd.DataFrame:
    """study_so_far and preparation of every non-withdrawn student at every assessment date of the presentation.

    study_so_far ranks all clicks before the date; preparation ranks the clicks of the PREP_WINDOW_DAYS
    days before it (a proxy for exam preparation). Both rank over all the presentation's students.
    """
    out = []
    for (m, p), dates in scores.groupby(PRES).date.unique().items():
        students = pd.Index(info[(info.code_module == m) & (info.code_presentation == p)].id_student)
        cl = clicks[(clicks.code_module == m) & (clicks.code_presentation == p)]
        for d in dates:
            out.append(pd.DataFrame({
                "code_module": m, "code_presentation": p, "date": d, "id_student": students,
                "study_so_far": activity_third(cl, students, d).values,
                "preparation": activity_third(cl, students, d, PREP_WINDOW_DAYS).values,
            }))
    return pd.concat(out, ignore_index=True)


def earlier_mean_level(targets: pd.DataFrame, earlier: pd.DataFrame, column: str) -> pd.Series:
    """Overall mastery (#9 on OULAD) of each target row: the half-up mean of the student's `column` levels
    over that student's rows of `earlier` in the same presentation dated strictly before the target's date.

    Returns level names aligned to `targets`; missing where the student has no earlier scored assessment.
    """
    key = [*PRES, "id_student"]
    pairs = targets[[*key, "date"]].reset_index().merge(earlier[[*key, "date", column]], on=key, suffixes=("", "_e"))
    pairs = pairs[pairs.date_e < pairs.date]
    levels = pairs[column].map(LEVELS3.index).groupby(pairs["index"])
    return label(half_up_mean(levels.sum(), levels.count()) + 1, LEVELS3).reindex(targets.index)


def earlier_course_level(targets: pd.DataFrame, work: pd.DataFrame) -> pd.Series:
    """Overall mastery from presentation-wide ranks known at each target's date (issue #270, invariant 5b).

    For a target row dated d, every score of the student's earlier non-exam assessments (dated strictly before d)
    is ranked into thirds among the presentation's non-exam scores dated strictly before d only, and the levels
    are averaged and rounded half up. No score dated on or after d, the target's own score included, can move the
    parent. This is the rank the extension sees: its course pool is the items dated before now. (`mastery_course`,
    the #6 child, ranks against the whole presentation's pool: it is an outcome, which 5b allows.)

    Returns level names aligned to `targets`; missing where the student has no earlier scored assessment.
    """
    out = pd.Series(index=targets.index, dtype=object)
    key = [*PRES, "date"]
    for (m, p, d), rows in targets.groupby(key).groups.items():
        pool = work[(work.code_module == m) & (work.code_presentation == p) & (work.date < d)]
        if pool.empty:
            continue
        levels = (bucket(pool.score, 3) - 1).groupby(pool.id_student)
        total, n = levels.sum(), levels.count()
        students = targets.loc[rows, "id_student"]
        mean = half_up_mean(total, n).reindex(students.values)
        out.loc[rows] = label(mean + 1, LEVELS3).values
    return out


def exam_difficulty(scores: pd.DataFrame, module: str, presentation: str, date: float) -> str | None:
    """Exam difficulty (#8 on OULAD) of an exam on `date`: the half-up mean level of the module difficulties
    of the presentation's scored non-exam assessments dated strictly before it. A property of the class.

    The labels are taken from the class means dated before the exam only, so nothing dated on or after
    the exam can move them (invariant 5b). In OULAD every non-exam assessment of the six presentations
    with exam scores is dated before the exam, so these are the labels of the #5 CSV.
    """
    before = scores[(scores.code_module == module) & (scores.code_presentation == presentation)
                    & (scores.assessment_type != "Exam") & (scores.date < date)]
    if before.empty:
        return None
    levels = module_difficulty_rows(before).module_difficulty.map(DIFFICULTY3.index)
    return DIFFICULTY3[half_up_mean(int(levels.sum()), len(levels))]


def build_tables(info: pd.DataFrame, courses: pd.DataFrame, assessments: pd.DataFrame,
                 student_assessment: pd.DataFrame, student_vle: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """The four tables, keyed by CSV name. They still carry id_student, score and date for the tests;
    only COLUMNS are written (write_all)."""
    info = info[info.final_result != "Withdrawn"]  # invariant 5h
    ass = with_dates(assessments, courses)
    scores = (
        student_assessment.dropna(subset=["score"])[["id_assessment", "id_student", "score"]]  # no score, no row
        .merge(ass[[*PRES, "id_assessment", "assessment_type", "date"]], on="id_assessment")
        .merge(info[[*PRES, "id_student"]], on=[*PRES, "id_student"])  # inner: drops withdrawn
        .merge(split_students(info.id_student), on="id_student")
    )
    activity = activity_rows(info, scores, student_vle)
    at_date = [*PRES, "date", "id_student"]
    difficulty = module_difficulty_rows(scores)

    work = (scores[scores.assessment_type != "Exam"]
            .merge(difficulty[["id_assessment", "module_difficulty"]], on="id_assessment")
            .merge(activity, on=at_date))
    work["mastery"] = label(work.groupby("id_assessment").score.transform(bucket, 3), LEVELS3)
    work["mastery_course"] = label(work.groupby(PRES).score.transform(bucket, 3), LEVELS3)

    exams = scores[scores.assessment_type == "Exam"].merge(activity, on=at_date)
    exams["exam_standing"] = exams.groupby(PRES).score.transform(bucket, 10)
    exams["overall_mastery"] = earlier_mean_level(exams, work, "mastery")
    exams["overall_mastery_course"] = earlier_course_level(exams, work)
    by_exam = exams.drop_duplicates("id_assessment").set_index("id_assessment")
    exams["exam_difficulty"] = exams.id_assessment.map(
        {a: exam_difficulty(scores, e.code_module, e.code_presentation, e.date) for a, e in by_exam.iterrows()})

    proxy = work.assign(
        exam_standing=work.groupby(PRES).score.transform(bucket, 10),
        overall_mastery=earlier_course_level(work, work),
        exam_difficulty=work.module_difficulty,
    )
    return {
        "oulad_module_difficulty": difficulty,
        "oulad_mastery": work,
        "oulad_exam_standing": exams.dropna(subset=["overall_mastery"]),
        "oulad_exam_standing_proxy": proxy.dropna(subset=["overall_mastery"]),
    }


def parent_counts(df: pd.DataFrame, parents: list[str]) -> pd.DataFrame:
    """Rows (and train rows, for a student-level table) per parent combination; an empty combination shows 0."""
    full = pd.MultiIndex.from_product([STATES[p] for p in parents], names=parents).to_frame(index=False)
    out = full.merge(df.groupby(parents, as_index=False).size().rename(columns={"size": "rows"}), how="left")
    if "split" in df:
        train = df[df.split == "train"].groupby(parents, as_index=False).size().rename(columns={"size": "train"})
        out = out.merge(train, how="left")
    return out.fillna(0).astype({c: int for c in out.columns if c not in parents})


def conditional(df: pd.DataFrame, child: str, parent: str) -> pd.DataFrame:
    """Train-row proportions of `child` given `parent`, not smoothed (the Laplace count is issue #188's)."""
    train = df[df.split == "train"] if "split" in df else df
    return (pd.crosstab(train[parent], train[child], normalize="index")
            .reindex(index=STATES[parent], columns=STATES[child], fill_value=0.0).round(3))


def level_counts(df: pd.DataFrame) -> pd.DataFrame:
    """Assessments and rows per exam_difficulty level of an exam-standing table."""
    by = df.groupby("exam_difficulty")
    out = pd.DataFrame({"assessments": by.id_assessment.nunique(), "rows": by.size()})
    return out.reindex(DIFFICULTY3, fill_value=0).rename_axis("exam_difficulty").reset_index()


def report(tables: dict[str, pd.DataFrame]) -> str:
    """The build log: row counts, counts per parent combination, and the figures behind the two pending questions."""
    lines = []
    for name, df in tables.items():
        train = f", {int((df.split == 'train').sum())} train" if "split" in df else ""
        lines += [f"{name}.csv: {len(df)} rows{train}", parent_counts(df, PARENTS[name]).to_string(index=False), ""]
    lines += ["module_difficulty by course_difficulty (assessments):",
              pd.crosstab(tables["oulad_module_difficulty"].course_difficulty,
                          tables["oulad_module_difficulty"].module_difficulty)
              .reindex(index=DIFFICULTY3, columns=DIFFICULTY3, fill_value=0).to_string(), ""]
    for child in ("mastery", "mastery_course"):
        lines += [f"P({child} | module_difficulty), train rows, not smoothed:",
                  conditional(tables["oulad_mastery"], child, "module_difficulty").to_string(), ""]
    for name, what in (("oulad_exam_standing", "the real exams"), ("oulad_exam_standing_proxy", "the proxy CSV")):
        lines += [f"exam_difficulty levels of {what}:", level_counts(tables[name]).to_string(index=False), ""]
    return "\n".join(lines)


def read_raw(raw: Path) -> tuple[pd.DataFrame, ...]:
    """The five OULAD files, with '?' read as missing. studentVle (10 million rows) is read once, only the
    columns needed, and summed to one row per student and day."""
    info, courses, assessments, student_assessment = (
        pd.read_csv(raw / f"{n}.csv", na_values="?")
        for n in ("studentInfo", "courses", "assessments", "studentAssessment"))
    vle = pd.read_csv(raw / "studentVle.csv", na_values="?", usecols=[*PRES, "id_student", "date", "sum_click"],
                      dtype={"code_module": "category", "code_presentation": "category"})
    daily = vle.groupby([*PRES, "id_student", "date"], as_index=False, observed=True).sum_click.sum()
    return info, courses, assessments, student_assessment, daily.astype({c: str for c in PRES})


def write_all(raw: Path, out: Path) -> dict[str, pd.DataFrame]:
    """Read the OULAD files in raw/, write the four CSVs to out/ and return the tables.

    Only COLUMNS are written, and the rows are sorted by their written values, so the row order carries
    no student identity either.
    """
    tables = build_tables(*read_raw(raw))
    out.mkdir(parents=True, exist_ok=True)
    for name, df in tables.items():
        df[COLUMNS[name]].sort_values(COLUMNS[name]).to_csv(out / f"{name}.csv", index=False)
    return tables


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--raw", type=Path, required=True, help="folder with the raw OULAD csv files")
    ap.add_argument("--out", type=Path, default=Path("priors/tables/v3"))
    args = ap.parse_args(argv)
    print(report(write_all(args.raw, args.out)))


if __name__ == "__main__":
    main()
