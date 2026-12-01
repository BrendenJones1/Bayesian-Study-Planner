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
