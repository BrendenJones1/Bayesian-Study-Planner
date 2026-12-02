## StudentLife: stress now (#16) and stress next (#18)

Built by `python -m bsp_priors.studentlife_v3 --out priors/tables/v3` from the committed aggregate
`priors/tables/studentlife/stress_counts.json` (see `docs/design-v3.md`, Learning the tables).

- `studentlife_stress_now_counts.csv`: `load_now, stress_now, count`, the train count of stress responses per
  combination.
- `studentlife_stress_next_counts.csv`: `stress_now, load_tomorrow, stress_next, count`, the train count of
  pairs of consecutive response days of one student per combination.
- `studentlife_window.json`: the deadline window W. It is 3, a default **not validated on real data**: the raw
  StudentLife files are not on disk, so `validate_window` has only been run on synthetic data.

These are aggregate counts over the train students. No student id, response text or time finer than a day is
written. Row-level StudentLife data stays out of the repo (`docs/data-licences.md`, rule 3).

Source: the StudentLife dataset, Dartmouth College, 2013. Wang et al. 2014, StudentLife (UbiComp 2014).
Modified: stress answers recoded to low / med / high, paired with deadline counts in a W-day window, and
counted per combination.

## OULAD: module difficulty (#5), mastery (#6) and exam standing (#10)

Built by `python -m bsp_priors.oulad_v3 --raw <OULAD csv dir> --out priors/tables/v3` from the raw OULAD
download, where missing values are written `?` (see `docs/design-v3.md`, Learning the tables). The raw files
are not committed.

| File | Table | One row | Rows | Columns |
| --- | --- | --- | --- | --- |
| `oulad_module_difficulty.csv` | #5 P(module difficulty \| course difficulty) | one scored non-exam assessment of one presentation | 182 | `code_module`, `code_presentation`, `id_assessment`, `assessment_type`, `course_difficulty`, `module_difficulty` |
| `oulad_mastery.csv` | #6 P(mastery \| study so far, module difficulty) | one student's score on one non-exam assessment | 155,758 | `code_module`, `code_presentation`, `id_assessment`, `split`, `study_so_far`, `module_difficulty`, `mastery`, `mastery_course` |
| `oulad_exam_standing.csv` | #10 of the `within_assessment` variant only; the real exams for the held-out evaluation | one student's final-exam score | 4,954 | `code_module`, `code_presentation`, `id_assessment`, `split`, `overall_mastery`, `preparation`, `exam_difficulty`, `exam_standing`, `overall_mastery_course` |
| `oulad_exam_standing_proxy.csv` | #10 P(exam standing \| overall mastery, preparation, exam difficulty), as published | one student's score on one non-exam assessment, treated as an exam | 134,583 | the same as `oulad_exam_standing.csv`, without `overall_mastery_course` |

Difficulty columns are `easy` / `med` / `hard`. `study_so_far`, `mastery`, `mastery_course`, `overall_mastery`,
`overall_mastery_course` and `preparation` are `low` / `med` / `high`. `exam_standing` is a decile, 1 (lowest) to
10. `split` is `train` or `test`, assigned by student (80/20, fixed seed); tables are counted on `train`. The
published tables (`publish_v3`, default variant `course_relative`; Brenden, issue #218, Dec 2) count #6 on
`mastery_course` (the third of the score's rank among all the presentation's non-exam scores) and #10 on the
proxy CSV. `mastery` and `oulad_exam_standing.csv` are used only by `publish_v3 --variant within_assessment`,
the previous default, kept for comparison. `overall_mastery_course` is Overall mastery from the `mastery_course`
levels: never counted, it is the evidence the published tables see on a real exam in the held-out evaluation.

No student id, raw score or click count is written, and withdrawn students are excluded.

Source: Open University Learning Analytics Dataset (OULAD),
https://archive.ics.uci.edu/dataset/349/open+university+learning+analytics+dataset
Licence: CC BY 4.0, https://creativecommons.org/licenses/by/4.0/
Modified: aggregated and discretised (thirds, deciles and difficulty labels within each module presentation).

Cite both:
- Kuzilek J., Hlosta M., Zdrahal Z. Open University Learning Analytics dataset.
  Sci. Data 4:170171, doi: 10.1038/sdata.2017.171 (2017).
- Kuzilek, J., Hlosta, M., & Zdrahal, Z. (2015). Open University Learning Analytics
  dataset [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5KK69.

## UBC Grades: linking (#11) and course difficulty (#1 evidence)

Built by
`python -m bsp_priors.linking_v3 --bins priors/tables/ubc_grade_bins.csv --out priors/tables/v3/ubc_linking_counts.csv --difficulty-out priors/tables/v3/ubc_course_difficulty.csv`
from the committed `priors/tables/ubc_grade_bins.csv` (see `docs/design-v3.md`, Learning the tables, "#11 Linking").

| File | Table | One row | Columns |
| --- | --- | --- | --- |
| `ubc_linking_counts.csv` | #11 P(exam % bin \| exam standing decile) | one (course, decile, bin) cell of the equipercentile linking counts, before smoothing; the block `pooled` is all courses, then one block per course with at least 300 students | `course`, `decile`, `bin`, `count` |
| `ubc_course_difficulty.csv` | #1 course difficulty labels | one UBCO course | `course`, `course_difficulty` |

`count` is the number of students (fractional where a bin straddles a decile boundary) over the last five years in the
file, 2021 to 2025. `course_difficulty` is `easy` / `med` / `hard`: thirds of a course's average grade relative to its
department's average over the same years. No raw score crosses between datasets.

Source: UBC PAIR grade distributions, compiled at github.com/DonneyF/ubc-pair-grade-data.
Grade distribution data: UBC PAIR (source: github.com/DonneyF/ubc-pair-grade-data).
Modified: summed over years and counted into deciles and percent bins; course difficulty is a rank within the school.
Used by the project owner's decision; see `docs/data-licences.md` (written consent from UBC is not on file).
