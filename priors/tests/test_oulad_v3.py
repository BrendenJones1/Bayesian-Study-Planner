"""Issue #183: the OULAD CSV builders for tables #5, #6 and #10. One test per acceptance criterion.

Every frame is synthetic and built here; the raw OULAD files are never read (CI does not have them).
"""

from pathlib import Path

import numpy as np
import pandas as pd
from bsp_priors import oulad_v3 as v

PRES = ["code_module", "code_presentation"]
FILES = {"info": "studentInfo", "courses": "courses", "assessments": "assessments",
         "student_assessment": "studentAssessment", "student_vle": "studentVle"}
V3 = Path(v.__file__).resolve().parents[1] / "tables" / "v3"
RANKS = {"oulad_mastery": ["mastery", "mastery_course", "study_so_far"],
         "oulad_exam_standing": ["exam_standing", "overall_mastery", "preparation", "overall_mastery_course"],
         "oulad_exam_standing_proxy": ["exam_standing", "overall_mastery", "preparation"]}


def frames(assessments, scores, clicks=(), withdrawn=(), pres="2013J", length=100):
    """One presentation of module AAA: assessments (id, type, date), scores {id: {student: score}}, clicks (student, day, n)."""
    students = sorted({s for by in scores.values() for s in by} | {c[0] for c in clicks})
    return {
        "info": pd.DataFrame([("AAA", pres, s, "Withdrawn" if s in withdrawn else "Pass") for s in students],
                             columns=[*PRES, "id_student", "final_result"]),
        "courses": pd.DataFrame([("AAA", pres, length)], columns=[*PRES, "module_presentation_length"]),
        "assessments": pd.DataFrame([("AAA", pres, a, kind, date, 0) for a, kind, date in assessments],
                                    columns=[*PRES, "id_assessment", "assessment_type", "date", "weight"]),
        "student_assessment": pd.DataFrame([(a, s, 0, 0, x) for a, by in scores.items() for s, x in by.items()],
                                           columns=["id_assessment", "id_student", "date_submitted", "is_banked",
                                                    "score"]),
        "student_vle": pd.DataFrame([("AAA", pres, s, 1, day, n) for s, day, n in clicks],
                                    columns=[*PRES, "id_student", "id_site", "date", "sum_click"]),
    }


def join(*sets):
    return {k: pd.concat([s[k] for s in sets], ignore_index=True) for k in sets[0]}


def col(df, column, assessment):
    """{student: value} of one column for one assessment."""
    return df[df.id_assessment == assessment].set_index("id_student")[column].to_dict()


def write_raw(d, raw: Path) -> Path:
    """The frames as OULAD writes them: missing values are '?'."""
    raw.mkdir()
    for k, name in FILES.items():
        d[k].to_csv(raw / f"{name}.csv", index=False, na_rep="?")
    return raw


WITHDRAWN = {1041, 1042, 1043, 1044, 2041, 2042, 2043, 2044}
ITEMS = [(1, "TMA", 20, 10), (2, "CMA", 30, 0), (3, "TMA", 40, 0), (4, "CMA", 50, 8), (5, "TMA", 60, -10),
         (6, "CMA", 100, -8), (7, "Exam", None, 0)]  # id, type, date, class offset; the CMA on day 100 is on exam day


def make(seed=1):
    """Two presentations with the same students, clicks and score ranks, on different score scales.

    2014J is 2013J with every score halved (student ids + 1000, assessment ids + 100). 2013J leaves its exam
    date missing (the last day, 100); 2014J states it. Four students per presentation withdrew; their
    scores and clicks are extreme, so including them would move the ranks.
    """
    rng = np.random.default_rng(seed)
    scores, clicks = {a: {} for a, *_ in ITEMS}, []
    for s in range(1001, 1045):
        gone, ability = s in WITHDRAWN, rng.random()
        for a, _, _, offset in ITEMS:
            if rng.random() < 0.9:
                scores[a][s] = 100.0 if gone else 30 + 40 * ability + offset + 5 * rng.random()
        clicks += [(s, day, 10_000 if gone else int(1 + 20 * ability * rng.random())) for day in range(-5, 105, 5)]
    first = frames([i[:3] for i in ITEMS], scores, clicks, WITHDRAWN)
    second = frames([(a + 100, kind, 100 if date is None else date) for a, kind, date, _ in ITEMS],
                    {a + 100: {s + 1000: x / 2 for s, x in by.items()} for a, by in scores.items()},
                    [(s + 1000, day, n) for s, day, n in clicks], WITHDRAWN, pres="2014J")
    return join(first, second)


def exam_frames():
    """Ten students, TMAs on days 10 and 20, a TMA on exam day (50) and the exam. Thirds of 10 are 3 / 4 / 3."""
    s = range(1, 11)
    a1 = {i: 60 + 2 * i for i in s}  # class mean 71: students 1-3 low, 4-7 med, 8-10 high
    a2 = {st: 49 + 2 * r for r, st in enumerate([1, 4, 8, 2, 5, 6, 9, 3, 7, 10])}  # mean 58, lowest score first
    a3 = {i: 83 - 2 * i for i in s}  # mean 72, dated on exam day: not before the exam
    exam = {i: 10 * i - 5 for i in s}
    clicks = [(1, 35, 500), (2, 36, 100), (3, 49, 6), (4, 50, 900),  # the window is days 36 to 49
              (5, 40, 10), (6, 40, 20), (7, 40, 30), (8, 40, 40), (9, 40, 50), (10, 40, 60)]
    return frames([(1, "TMA", 10), (2, "TMA", 20), (3, "TMA", 50), (4, "Exam", 50)],
                  {1: a1, 2: a2, 3: a3, 4: exam}, clicks)


def scale_frames():
    """Six students; the second TMA is scored 100 points higher than the first, so the two rank scopes differ."""
    s = range(1, 7)
    return frames([(1, "TMA", 10), (2, "TMA", 20), (3, "Exam", 50)],
                  {1: {i: 10.0 * i for i in s}, 2: {i: 100 + 10.0 * i for i in s}, 3: {i: float(i) for i in s}},
                  [(i, 15, i) for i in s])


def test_cli_writes_the_csvs_with_the_design_columns(tmp_path: Path, capsys):
    raw, out = write_raw(make(), tmp_path / "raw"), tmp_path / "out"
    v.main(["--raw", str(raw), "--out", str(out)])
    assert sorted(p.name for p in out.iterdir()) == sorted(f"{n}.csv" for n in v.COLUMNS)
    design = {
        "oulad_module_difficulty": ["code_module", "code_presentation", "id_assessment", "assessment_type",
                                    "course_difficulty", "module_difficulty"],
        "oulad_mastery": ["code_module", "code_presentation", "id_assessment", "split", "study_so_far",
                          "module_difficulty", "mastery", "mastery_course"],
        "oulad_exam_standing": ["code_module", "code_presentation", "id_assessment", "split", "overall_mastery",
                                "preparation", "exam_difficulty", "exam_standing", "overall_mastery_course"],
    }
    design["oulad_exam_standing_proxy"] = design["oulad_exam_standing"][:-1]
    for name, columns in design.items():
        df = pd.read_csv(out / f"{name}.csv")
        assert list(df.columns) == columns and len(df) > 0, name


def test_module_difficulty_one_row_per_scored_non_exam_assessment_5_point_cut_and_course_thirds():
    def class_scores(first, means, zero=None):  # two students per class, plus an optional withdrawn one scoring 0
        return {a: {first: m - 5, first + 1: m + 5} | ({zero: 0} if zero else {}) for a, m in means.items()}

    high = frames([(1, "TMA", 10), (2, "TMA", 20), (3, "TMA", 30), (4, "CMA", 40), (5, "Exam", 50), (6, "TMA", 45)],
                  class_scores(1, {1: 80, 2: 70, 3: 60, 4: 90, 5: 50}, zero=9), withdrawn={9})
    mid = frames([(11, "TMA", 10), (12, "TMA", 20), (13, "TMA", 30)], class_scores(101, {11: 55, 12: 50, 13: 45}),
                 pres="2014J")
    low = frames([(21, "TMA", 10)], class_scores(201, {21: 30}), pres="2014B")
    d = v.build_tables(**join(high, mid, low))["oulad_module_difficulty"].set_index("id_assessment")
    # one row per scored non-exam assessment: not the exam (5), not the TMA nobody has a score for (6)
    assert sorted(d.index) == [1, 2, 3, 4, 11, 12, 13, 21]
    # TMAs against the TMA mean of 70: +10, 0, -10. The CMA is alone in its type (against all four it would be easy).
    # A gap of exactly 5 points is med.
    assert d.module_difficulty.to_dict() == {1: "easy", 2: "med", 3: "hard", 4: "med",
                                             11: "med", 12: "med", 13: "med", 21: "med"}
    # presentation means 75, 50 and 30: thirds across the three presentations, the lowest is hard
    assert d.groupby("code_presentation").course_difficulty.unique().map(list).to_dict() == {
        "2013J": ["easy"], "2014J": ["med"], "2014B": ["hard"]}


def test_mastery_third_within_assessment_and_study_so_far_from_clicks_strictly_before():
    s = range(1, 7)
    clicks = [(1, -3, 5), (2, 0, 10), (3, 5, 20), (4, 9, 30), (5, 9, 40),
              (6, 10, 1000), (1, 20, 5000)]  # dated on an assessment day: not before it
    d = frames([(1, "TMA", 10), (2, "TMA", 20)], {1: {i: 10.0 * i for i in s}, 2: {i: 70 - 10.0 * i for i in s}}, clicks)
    m = v.build_tables(**d)["oulad_mastery"]
    assert len(m) == 12  # one row per student and assessment
    assert col(m, "mastery", 1) == {1: "low", 2: "low", 3: "med", 4: "med", 5: "high", 6: "high"}
    assert col(m, "mastery", 2) == {1: "high", 2: "high", 3: "med", 4: "med", 5: "low", 6: "low"}
    # day 10: student 6 has no earlier click (zero); the click before day 0 counts
    assert col(m, "study_so_far", 1) == {6: "low", 1: "low", 2: "med", 3: "med", 4: "high", 5: "high"}
    # day 20: student 6's 1,000 clicks on day 10 now count; student 1's 5,000 on day 20 do not
    assert col(m, "study_so_far", 2) == {1: "low", 2: "low", 3: "med", 4: "med", 5: "high", 6: "high"}
    assert set(m.module_difficulty) == {"med"}  # both class means are 35


def test_exam_standing_decile_half_up_means_and_preparation_window():
    e = v.build_tables(**exam_frames())["oulad_exam_standing"]
    assert len(e) == 10  # one row per student and exam
    assert col(e, "exam_standing", 4) == {i: i for i in range(1, 11)}
    # mastery levels on the TMAs of days 10 and 20: (0,0) low; (0,1) and (1,0) are 0.5, rounded up to med;
    # (1,2) and (2,1) are 1.5, rounded up to high. The TMA on exam day would change student 1 to med.
    assert col(e, "overall_mastery", 4) == {1: "low", 2: "med", 3: "med", 4: "med", 5: "med", 6: "med", 7: "high",
                                            8: "med", 9: "high", 10: "high"}
    # TMA class means before the exam: 71 and 58 against their mean of 64.5, easy and hard, so med. The TMA on
    # exam day (72) is not in that mean: with it the two would be med and hard, 1.5 -> hard.
    assert set(e.exam_difficulty) == {"med"}
    # clicks on days 36 to 49 only: day 35 (student 1) and exam day (student 4) are outside the 14-day window
    assert col(e, "preparation", 4) == {1: "low", 4: "low", 3: "low", 5: "med", 6: "med", 7: "med", 8: "med",
                                        9: "high", 10: "high", 2: "high"}
    # a student with no scored assessment before the exam has no row
    d = exam_frames()
    d["info"].loc[len(d["info"])] = ("AAA", "2013J", 11, "Pass")
    d["student_assessment"].loc[len(d["student_assessment"])] = (4, 11, 0, 0, 200.0)
    assert 11 not in set(v.build_tables(**d)["oulad_exam_standing"].id_student)


def test_half_up_mean_uses_integer_arithmetic_not_python_round():
    assert [v.half_up_mean(t, 2) for t in (0, 1, 2, 3, 4)] == [0, 1, 1, 2, 2]  # 0.5 -> 1 and 1.5 -> 2
    assert round(0.5) == 0  # what the builder must not do
    assert [v.half_up_mean(t, 3) for t in (1, 2, 4, 5)] == [0, 1, 1, 2]  # 0.33, 0.67, 1.33, 1.67
    assert v.half_up_mean(pd.Series([1, 3]), pd.Series([2, 2])).tolist() == [1, 2]
    # exam difficulty: class means 76, 76, 76 and 52 against 70 are easy, easy, easy, hard: 0.5 -> med, not easy
    classes = pd.DataFrame({"code_module": "AAA", "code_presentation": "2013J", "id_assessment": [1, 2, 3, 4],
                            "assessment_type": "TMA", "date": [10, 20, 30, 40], "score": [76.0, 76.0, 76.0, 52.0]})
    assert v.exam_difficulty(classes, "AAA", "2013J", 50) == "med"
    assert v.exam_difficulty(classes, "AAA", "2013J", 10) is None  # nothing before the exam


def poisoned(d, t):
    """Events dated on or after day t: every click is replaced, and each assessment dated on or after t has its
    scores reversed among the students who took it (so every student's later score changes)."""
    d = {k: f.copy() for k, f in d.items()}
    vle, sa = d["student_vle"], d["student_assessment"]
    vle.loc[vle.date >= t, "sum_click"] = (vle.id_student * 7919) % 1000
    dates = v.with_dates(d["assessments"], d["courses"])
    for a in dates[dates.date >= t].id_assessment:
        rows = (sa.id_assessment == a) & ~sa.id_student.isin(WITHDRAWN)
        sa.loc[rows, "score"] = sa.loc[rows, "score"].values[::-1]
    return d


def shifted(d, t, by=30.0):
    """Every score of every assessment dated on or after day t raised by `by` points (issue #270 review).

    Unlike `poisoned`, which permutes scores within an assessment and so keeps every rank in the presentation's
    pool, a shift moves later scores up against earlier ones: a parent ranked against the whole presentation's
    pool, later scores included, changes.
    """
    d = {k: f.copy() for k, f in d.items()}
    sa = d["student_assessment"]
    dates = v.with_dates(d["assessments"], d["courses"])
    later = sa.id_assessment.isin(dates[dates.date >= t].id_assessment)
    sa.loc[later, "score"] = sa.loc[later, "score"] + by
    return d


# Student-level parents built from ranks or clicks (5b); the class-level difficulty labels are class means, tested
# with the permutation poison above (see docs/design-v3.md, #5 and #10).
STUDENT_PARENTS = {"oulad_mastery": ["study_so_far"], "oulad_exam_standing": ["overall_mastery", "preparation",
                                                                              "overall_mastery_course"],
                   "oulad_exam_standing_proxy": ["overall_mastery", "preparation"]}


def test_issue_270_no_leakage_a_shift_of_later_scores_changes_no_student_level_parent():
    """Scores dated on or after day t moved up by 30 points: no student-level parent of a row dated on or before t
    may change, including the row's own score (the parent ranks only scores dated strictly before the row)."""
    key = ["id_assessment", "id_student"]

    def build(d):
        tables = v.build_tables(**d)
        return {name: tables[name].sort_values(key).reset_index(drop=True) for name in STUDENT_PARENTS}

    base = build(make())
    for t in (30, 40, 100):
        after = build(shifted(make(), t))
        for name, parents in STUDENT_PARENTS.items():
            b, a = base[name], after[name]
            assert b[key].equals(a[key])
            upto = b.date <= t
            if not upto.any():
                continue
            assert b[upto][parents].equals(a[upto][parents]), (name, t)
    # the shift had an effect: later rows' mastery_course (an outcome, allowed to use the whole pool) moved
    after = build(shifted(make(), 40))
    assert not base["oulad_mastery"].mastery_course.equals(after["oulad_mastery"].mastery_course)


def test_no_leakage_event_on_or_after_the_assessment_changes_no_parent_column():
    key = ["id_assessment", "id_student"]

    def build(d):
        tables = v.build_tables(**d)
        return {name: tables[name].sort_values(key).reset_index(drop=True) for name in RANKS}

    base = build(make())
    after = {t: build(poisoned(make(), t)) for t in (40, 100)}  # the second TMA; the exam day
    # the real-exam table only has rows on day 100
    for t, names in ((40, ["oulad_mastery", "oulad_exam_standing_proxy"]), (100, list(RANKS))):
        for name in names:
            b, a, parents = base[name], after[t][name], v.PARENTS[name]
            if name == "oulad_exam_standing":  # the held-out evidence column (#270) obeys 5b like a parent
                parents = [*parents, "overall_mastery_course"]
            assert b[key].equals(a[key])
            upto = b.date <= t
            assert upto.any() and b[upto][parents].equals(a[upto][parents]), (name, t)
    # the poison had an effect: parents of rows dated after day 40 changed, and so did the exam outcomes
    for name, parent in (("oulad_mastery", "study_so_far"), ("oulad_exam_standing_proxy", "overall_mastery"),
                         ("oulad_exam_standing_proxy", "preparation")):
        late = base[name].date > 40
        assert not base[name][late][parent].equals(after[40][name][late][parent]), (name, parent)
    assert not base["oulad_exam_standing"].exam_standing.equals(after[100]["oulad_exam_standing"].exam_standing)
    # class-level event: every score of the TMA dated on exam day drops 50 points, which moves that
    # class mean; the exam rows' parents, exam difficulty included, stay as they were
    d, parents = exam_frames(), v.PARENTS["oulad_exam_standing"]
    d["student_assessment"].loc[d["student_assessment"].id_assessment == 3, "score"] -= 50
    assert v.build_tables(**d)["oulad_exam_standing"][parents].equals(
        v.build_tables(**exam_frames())["oulad_exam_standing"][parents])


def test_ranks_within_presentation_two_score_scales_give_the_same_thirds_and_deciles():
    tables = v.build_tables(**make())
    for name, ranks in RANKS.items():
        df = tables[name]
        one, two = (df[df.code_presentation == p].sort_values(["id_assessment", "id_student"]).reset_index(drop=True)
                    for p in ("2013J", "2014J"))
        assert len(one) > 0 and (two.id_student - one.id_student == 1000).all(), name
        for c in ranks:  # 2014J's scores are half of 2013J's: pooled ranks would put it at the bottom
            assert one[c].equals(two[c]), (name, c)
            assert set(two[c]) == set(v.STATES[c]), (name, c)


def test_withdrawn_students_appear_in_no_csv():
    d = make()
    tables = v.build_tables(**d)
    for name in RANKS:
        assert not set(tables[name].id_student) & WITHDRAWN, name
    # the same tables as if the withdrawn students had never been in the data, class means included
    gone = {k: f[~f.id_student.isin(WITHDRAWN)] if "id_student" in f else f for k, f in d.items()}
    for name, df in v.build_tables(**gone).items():
        assert df.reset_index(drop=True).equals(tables[name].reset_index(drop=True)), name
    # and they would have changed them: their scores and clicks are extreme
    d["info"]["final_result"] = "Pass"
    assert not v.build_tables(**d)["oulad_module_difficulty"].equals(tables["oulad_module_difficulty"])


def test_split_column_is_assigned_by_student_no_student_in_both(tmp_path: Path):
    tables = v.build_tables(**make())
    rows = pd.concat([tables[n][["id_student", "split"]] for n in RANKS])
    assert set(rows.split) == {"train", "test"}
    assert (rows.groupby("id_student").split.nunique() == 1).all()  # the same side in every CSV
    share = rows.drop_duplicates().split.eq("test").mean()
    assert 0.15 < share < 0.25  # 80/20 by student
    v.write_all(write_raw(make(), tmp_path / "raw"), tmp_path)
    for name in RANKS:
        assert set(pd.read_csv(tmp_path / f"{name}.csv").split) == {"train", "test"}
    # table #5 has one row per class, not per student, so it has nothing to split (design-v3)
    assert "split" not in pd.read_csv(tmp_path / "oulad_module_difficulty.csv")


def test_no_raw_score_click_count_or_student_id_in_any_csv(tmp_path: Path):
    v.write_all(write_raw(make(), tmp_path / "raw"), tmp_path)
    identifiers = {"code_module", "code_presentation", "id_assessment", "assessment_type", "split"}
    for name in v.COLUMNS:
        df = pd.read_csv(tmp_path / f"{name}.csv")
        assert not {"id_student", "score", "sum_click", "date", "date_submitted"} & set(df.columns), name
        assert set(df.columns) == set(v.COLUMNS[name])
        for c in set(df.columns) - identifiers:  # every other column holds level names or deciles, nothing raw
            assert set(df[c]) <= set(v.STATES[c]), (name, c)
        assert set(df.id_assessment) <= {a + k for a, *_ in ITEMS for k in (0, 100)}  # assessments, not students


def test_question_mark_is_read_as_missing_and_a_missing_exam_date_is_the_last_day(tmp_path: Path):
    d = exam_frames()
    d["info"].loc[len(d["info"])] = ("AAA", "2013J", 11, "Pass")
    stated = v.build_tables(**d)  # the exam dated on day 50, and no row at all for student 11
    d["courses"]["module_presentation_length"] = 50
    d["assessments"].loc[d["assessments"].assessment_type == "Exam", "date"] = None
    d["student_assessment"].loc[len(d["student_assessment"])] = (1, 11, 0, 0, None)  # submitted, never scored
    raw = write_raw(d, tmp_path / "raw")
    assert "?" in (raw / "assessments.csv").read_text() and "?" in (raw / "studentAssessment.csv").read_text()
    _, courses, assessments, student_assessment, _ = v.read_raw(raw)
    assert assessments.date.isna().sum() == 1 and student_assessment.score.isna().sum() == 1
    assert pd.api.types.is_numeric_dtype(assessments.date) and pd.api.types.is_numeric_dtype(student_assessment.score)
    dated = v.with_dates(assessments, courses)
    assert dated[dated.assessment_type == "Exam"].date.tolist() == [50]  # the presentation's last day
    # the same tables as with the exam dated on day 50; the missing score gives no row
    tables = v.write_all(raw, tmp_path / "out")
    for name in ("oulad_mastery", "oulad_exam_standing"):
        columns = ["id_student", *v.COLUMNS[name]]
        assert tables[name][columns].equals(stated[name][columns]), name
        assert 11 not in set(tables[name].id_student)
    assert set(tables["oulad_exam_standing"].preparation) == {"low", "med", "high"}


def test_mastery_course_and_exam_standing_proxy_rank_against_the_whole_presentation(tmp_path: Path):
    tables = v.build_tables(**scale_frames())
    m, proxy, exam = tables["oulad_mastery"], tables["oulad_exam_standing_proxy"], tables["oulad_exam_standing"]
    thirds = {1: "low", 2: "low", 3: "med", 4: "med", 5: "high", 6: "high"}
    assert col(m, "mastery", 1) == thirds and col(m, "mastery", 2) == thirds  # within each assessment
    # among all 12 scores of the presentation, the first TMA holds ranks 1-6 and the second ranks 7-12
    assert col(m, "mastery_course", 1) == {1: "low", 2: "low", 3: "low", 4: "low", 5: "med", 6: "med"}
    assert col(m, "mastery_course", 2) == {1: "med", 2: "med", 3: "high", 4: "high", 5: "high", 6: "high"}
    # proxy: one row per student per assessment that has an earlier one; the first TMA has none
    assert set(proxy.id_assessment) == {2} and len(proxy) == 6
    assert set(proxy.exam_difficulty) == {"easy"}  # its own module difficulty: 50 points above the TMA mean
    assert col(proxy, "exam_standing", 2) == {1: 6, 2: 7, 3: 8, 4: 8, 5: 9, 6: 10}  # decile among all 12 scores
    # earlier levels ranked among the scores dated before the row only (5b, #270): on day 20 that is the first TMA alone
    assert col(proxy, "overall_mastery", 2) == thirds != col(m, "mastery_course", 1)
    assert col(proxy, "preparation", 2) == thirds  # clicks on day 15, in the 14 days before day 20
    # the real exams (within_assessment variant): overall mastery from `mastery`, standing within the exam;
    # overall_mastery_course is the same mean over the `mastery_course` levels (issue #270, held-out evidence)
    assert col(exam, "overall_mastery", 3) == thirds
    assert col(exam, "overall_mastery_course", 3) == {1: "med", 2: "med", 3: "med", 4: "med", 5: "high", 6: "high"}  # low+med, ..., med+high half up
    assert col(exam, "exam_standing", 3) == {1: 1, 2: 3, 3: 5, 4: 6, 5: 8, 6: 10}
    assert set(exam.exam_difficulty) == {"med"}  # hard and easy average to med
    v.write_all(write_raw(scale_frames(), tmp_path / "raw"), tmp_path)
    assert (tmp_path / "oulad_exam_standing_proxy.csv").exists()
    assert "mastery_course" in pd.read_csv(tmp_path / "oulad_mastery.csv")


def test_builder_prints_p_mastery_given_module_difficulty_both_columns_and_exam_difficulty_counts(tmp_path, capsys):
    df = pd.DataFrame({"split": ["train"] * 4 + ["test"], "module_difficulty": ["hard", "hard", "hard", "hard", "hard"],
                       "mastery": ["low", "low", "low", "med", "high"]})
    p = v.conditional(df, "mastery", "module_difficulty")  # train rows only
    assert p.loc["hard"].tolist() == [0.75, 0.25, 0.0] and p.loc["easy"].tolist() == [0.0, 0.0, 0.0]
    exams = pd.DataFrame({"id_assessment": [7, 7, 8, 9], "exam_difficulty": ["med", "med", "med", "hard"]})
    assert v.level_counts(exams).values.tolist() == [["easy", 0, 0], ["med", 2, 3], ["hard", 1, 1]]

    v.main(["--raw", str(write_raw(make(), tmp_path / "raw")), "--out", str(tmp_path / "out")])
    printed = capsys.readouterr().out
    tables = v.build_tables(**make())
    for child in ("mastery", "mastery_course"):
        assert f"P({child} | module_difficulty)" in printed
        assert v.conditional(tables["oulad_mastery"], child, "module_difficulty").to_string() in printed
    assert "exam_difficulty levels of the real exams" in printed
    assert v.level_counts(tables["oulad_exam_standing"]).to_string(index=False) in printed
    assert v.level_counts(tables["oulad_exam_standing_proxy"]).to_string(index=False) in printed


def test_builder_prints_row_count_and_count_per_parent_combination_of_each_csv(tmp_path, capsys):
    df = pd.DataFrame({"split": ["train", "train", "test"], "study_so_far": ["low", "low", "high"],
                       "module_difficulty": ["med", "med", "hard"]})
    counts = v.parent_counts(df, ["study_so_far", "module_difficulty"])
    assert len(counts) == 9  # every combination is listed, the empty ones with 0
    got = {(r.study_so_far, r.module_difficulty): (r.rows, r.train) for r in counts.itertuples()}
    assert got[("low", "med")] == (2, 2) and got[("high", "hard")] == (1, 0) and got[("med", "easy")] == (0, 0)

    v.main(["--raw", str(write_raw(make(), tmp_path / "raw")), "--out", str(tmp_path / "out")])
    printed = capsys.readouterr().out
    for name, df in v.build_tables(**make()).items():
        written = pd.read_csv(tmp_path / "out" / f"{name}.csv")
        assert len(written) == len(df)
        assert f"{name}.csv: {len(df)} rows" in printed
        counts = v.parent_counts(df, v.PARENTS[name])
        assert counts.to_string(index=False) in printed and counts.rows.sum() == len(df)


def test_committed_csvs_have_the_design_columns_and_states():
    tables = {name: pd.read_csv(V3 / f"{name}.csv") for name in v.COLUMNS}
    for name, df in tables.items():
        assert list(df.columns) == v.COLUMNS[name] and len(df) > 0 and not df.isna().any().any(), name
        for c in v.PARENTS[name]:
            assert set(df[c]) <= set(v.STATES[c]), (name, c)
        if name != "oulad_module_difficulty":
            assert set(df.split) == {"train", "test"}, name
    difficulty, mastery = tables["oulad_module_difficulty"], tables["oulad_mastery"]
    assert set(difficulty.module_difficulty) == set(v.DIFFICULTY3) == set(difficulty.course_difficulty)
    assert set(difficulty.assessment_type) == {"TMA", "CMA"} and difficulty.id_assessment.is_unique
    for c in ("mastery", "mastery_course"):
        assert set(mastery[c]) == set(v.LEVELS3)
    for name in ("oulad_exam_standing", "oulad_exam_standing_proxy"):
        assert set(tables[name].exam_standing) == set(v.DECILES), name
    # the mastery rows carry the label of their assessment from the #5 CSV
    labels = difficulty.set_index("id_assessment").module_difficulty
    assert (mastery.id_assessment.map(labels) == mastery.module_difficulty).all()
    assert (tables["oulad_exam_standing_proxy"].id_assessment.map(labels)
            == tables["oulad_exam_standing_proxy"].exam_difficulty).all()
