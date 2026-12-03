# Personas and difficulty scenarios (v3): findings first, then the tables

- Q1 (difficulty): the same student with all modules easy vs all modules hard gets plans that are, under the course_relative (committed): struggling different (MATH 100 2, CHEM 121 2, ECON 101 2 (6 h) vs MATH 100 1, CHEM 121 3, ECON 101 2 (6 h)), typical different (MATH 200 2, COSC 111 1, MATH 221 2 (5 h) vs MATH 200 2, COSC 111 2, MATH 221 1 (5 h)), advanced identical (MATH 101 1, ECON 101 1 (2 h) vs MATH 101 1, ECON 101 1 (2 h)); under the within_assessment: struggling identical (MATH 100 0, CHEM 121 3, ECON 101 3 (6 h) vs MATH 100 0, CHEM 121 3, ECON 101 3 (6 h)), typical identical (MATH 200 2, COSC 111 2, MATH 221 1 (5 h) vs MATH 200 2, COSC 111 2, MATH 221 1 (5 h)), advanced identical (MATH 101 1, ECON 101 1 (2 h) vs MATH 101 1, ECON 101 1 (2 h)).
- Q21 (lambda): the three presets 0.5 / 1 / 2 give the same plan for 3 of 3 personas under course_relative (committed) and for 3 of 3 personas under within_assessment. Smallest lambda in the sweep (0.1 to 50) at which a persona's plan changes, committed tables: struggling 20; typical never in this range; advanced 10; and at which it becomes a rest day: struggling 20; typical never in this range; advanced 20.
- Known behaviour (far below the target): the far-below student (target 70%, coursework 50%) at Well-being first, lambda 2, course_relative (committed): is given MATH 100 3 (3 h) (Balanced: MATH 100 5 (5 h); Grades first: MATH 100 5 (5 h)); within_assessment: rests (Balanced: MATH 100 0 (0 h); Grades first: MATH 100 1 (1 h)). Smallest lambda in the sweep at which this student rests: course_relative (committed) 5; within_assessment 1.
- Bounds first lets a target through that the network cannot reach: an 80% target on 45% coursework is inside the bounds' range (best case 83.5%), but the network keeps ungraded coursework at the current average, so its largest P(final >= t) is 0.0000 and the student rests at every lambda: no hour can change a probability of 0, so this is not the threshold-reward behaviour (unreachable-in-network-*).
- Days left (the first course alone at gt7, d3_7 and le2), the total hours chosen: course_relative (committed): struggling 5/5/5, typical 3/4/5, advanced 1/1/2; within_assessment: struggling 5/5/5, typical 3/4/5, advanced 1/1/2.
- The struggling persona's first course gets 2 h under the committed course_relative tables and 0 h under within_assessment.
- P(final >= t) falls with hours in 0 (scenario, variant, course, hour) cases in this file.
- These are questions for the project owner (issue #218, Q1 and Q21). Nothing in this file was tuned: no persona, constant, target or scenario was changed to make a relation hold.

Simulated students only (`eval/bsp_eval/personas.py`, `eval/bsp_eval/scenarios.py`). Regenerate with `python -m bsp_eval.scenarios --out eval/results/personas_v3.md`; `eval/tests/test_personas_v3.py` regenerates it and compares. Planned day 2026-12-07. Plan = hours per course in exam order. EU = the plan's expected utility, the sum of P(final >= t) minus lambda times E[stress next]. **course_relative** = the committed `priors/tables/cpts-v3.json` (the default since issue #270); **within_assessment** = `python -m bsp_priors.publish_v3 --variant within_assessment`, the previous default, built in memory, never committed.

## Plans, course_relative (committed) and within_assessment side by side

| Scenario | What | lambda | H | course_relative plan | course_relative EU | within_assessment plan | within_assessment EU |
| --- | --- | --- | --- | --- | --- | --- | --- |
| persona-struggling | the persona as written, Balanced | balanced (1) | 6 | MATH 100 2, CHEM 121 2, ECON 101 2 (6 h) | 1.0778 | MATH 100 0, CHEM 121 3, ECON 101 3 (6 h) | 1.0952 |
| persona-typical | the persona as written, Balanced | balanced (1) | 5 | MATH 200 2, COSC 111 2, MATH 221 1 (5 h) | 1.3960 | MATH 200 2, COSC 111 2, MATH 221 1 (5 h) | 1.4203 |
| persona-advanced | the persona as written, Balanced | balanced (1) | 6 | MATH 101 1, ECON 101 1 (2 h) | 0.9829 | MATH 101 1, ECON 101 1 (2 h) | 1.1117 |
| lambda-struggling-grades | lambda = 0.5 | grades (0.5) | 6 | MATH 100 2, CHEM 121 2, ECON 101 2 (6 h) | 1.4345 | MATH 100 0, CHEM 121 3, ECON 101 3 (6 h) | 1.4519 |
| lambda-struggling-balanced | lambda = 1.0 | balanced (1) | 6 | MATH 100 2, CHEM 121 2, ECON 101 2 (6 h) | 1.0778 | MATH 100 0, CHEM 121 3, ECON 101 3 (6 h) | 1.0952 |
| lambda-struggling-wellbeing | lambda = 2.0 | wellbeing (2) | 6 | MATH 100 2, CHEM 121 2, ECON 101 2 (6 h) | 0.3644 | MATH 100 0, CHEM 121 3, ECON 101 3 (6 h) | 0.3818 |
| lambda-typical-grades | lambda = 0.5 | grades (0.5) | 5 | MATH 200 2, COSC 111 2, MATH 221 1 (5 h) | 1.6652 | MATH 200 2, COSC 111 2, MATH 221 1 (5 h) | 1.6895 |
| lambda-typical-balanced | lambda = 1.0 | balanced (1) | 5 | MATH 200 2, COSC 111 2, MATH 221 1 (5 h) | 1.3960 | MATH 200 2, COSC 111 2, MATH 221 1 (5 h) | 1.4203 |
| lambda-typical-wellbeing | lambda = 2.0 | wellbeing (2) | 5 | MATH 200 2, COSC 111 2, MATH 221 1 (5 h) | 0.8576 | MATH 200 2, COSC 111 2, MATH 221 1 (5 h) | 0.8819 |
| lambda-advanced-grades | lambda = 0.5 | grades (0.5) | 6 | MATH 101 1, ECON 101 1 (2 h) | 1.2382 | MATH 101 1, ECON 101 1 (2 h) | 1.3670 |
| lambda-advanced-balanced | lambda = 1.0 | balanced (1) | 6 | MATH 101 1, ECON 101 1 (2 h) | 0.9829 | MATH 101 1, ECON 101 1 (2 h) | 1.1117 |
| lambda-advanced-wellbeing | lambda = 2.0 | wellbeing (2) | 6 | MATH 101 1, ECON 101 1 (2 h) | 0.4723 | MATH 101 1, ECON 101 1 (2 h) | 0.6011 |
| difficulty-struggling-easy-all | easy: all modules | balanced (1) | 6 | MATH 100 2, CHEM 121 2, ECON 101 2 (6 h) | 1.9316 | MATH 100 0, CHEM 121 3, ECON 101 3 (6 h) | 1.0934 |
| difficulty-struggling-easy-graded | easy: graded modules only | balanced (1) | 6 | MATH 100 2, CHEM 121 2, ECON 101 2 (6 h) | 1.4052 | MATH 100 0, CHEM 121 3, ECON 101 3 (6 h) | 1.0970 |
| difficulty-struggling-easy-ungraded | easy: ungraded modules only | balanced (1) | 6 | MATH 100 2, CHEM 121 2, ECON 101 2 (6 h) | 1.4171 | MATH 100 0, CHEM 121 3, ECON 101 3 (6 h) | 1.0919 |
| difficulty-struggling-hard-all | hard: all modules | balanced (1) | 6 | MATH 100 1, CHEM 121 3, ECON 101 2 (6 h) | 0.5976 | MATH 100 0, CHEM 121 3, ECON 101 3 (6 h) | 1.0995 |
| difficulty-struggling-hard-graded | hard: graded modules only | balanced (1) | 6 | MATH 100 2, CHEM 121 2, ECON 101 2 (6 h) | 0.8064 | MATH 100 0, CHEM 121 3, ECON 101 3 (6 h) | 1.0966 |
| difficulty-struggling-hard-ungraded | hard: ungraded modules only | balanced (1) | 6 | MATH 100 2, CHEM 121 2, ECON 101 2 (6 h) | 0.7150 | MATH 100 0, CHEM 121 3, ECON 101 3 (6 h) | 1.0984 |
| difficulty-typical-easy-all | easy: all modules | balanced (1) | 5 | MATH 200 2, COSC 111 1, MATH 221 2 (5 h) | 2.0664 | MATH 200 2, COSC 111 2, MATH 221 1 (5 h) | 1.4047 |
| difficulty-typical-easy-graded | easy: graded modules only | balanced (1) | 5 | MATH 200 1, COSC 111 2, MATH 221 2 (5 h) | 1.7766 | MATH 200 2, COSC 111 2, MATH 221 1 (5 h) | 1.4225 |
| difficulty-typical-easy-ungraded | easy: ungraded modules only | balanced (1) | 5 | MATH 200 2, COSC 111 2, MATH 221 1 (5 h) | 1.7087 | MATH 200 2, COSC 111 2, MATH 221 1 (5 h) | 1.4029 |
| difficulty-typical-hard-all | hard: all modules | balanced (1) | 5 | MATH 200 2, COSC 111 2, MATH 221 1 (5 h) | 0.9825 | MATH 200 2, COSC 111 2, MATH 221 1 (5 h) | 1.4219 |
| difficulty-typical-hard-graded | hard: graded modules only | balanced (1) | 5 | MATH 200 2, COSC 111 2, MATH 221 1 (5 h) | 1.1815 | MATH 200 2, COSC 111 2, MATH 221 1 (5 h) | 1.4219 |
| difficulty-typical-hard-ungraded | hard: ungraded modules only | balanced (1) | 5 | MATH 200 1, COSC 111 2, MATH 221 2 (5 h) | 1.1668 | MATH 200 2, COSC 111 2, MATH 221 1 (5 h) | 1.4202 |
| difficulty-advanced-easy-all | easy: all modules | balanced (1) | 6 | MATH 101 1, ECON 101 1 (2 h) | 1.3085 | MATH 101 1, ECON 101 1 (2 h) | 1.0935 |
| difficulty-advanced-easy-graded | easy: graded modules only | balanced (1) | 6 | MATH 101 1, ECON 101 1 (2 h) | 1.1898 | MATH 101 1, ECON 101 1 (2 h) | 1.1117 |
| difficulty-advanced-easy-ungraded | easy: ungraded modules only | balanced (1) | 6 | MATH 101 1, ECON 101 1 (2 h) | 1.1013 | MATH 101 1, ECON 101 1 (2 h) | 1.0935 |
| difficulty-advanced-hard-all | hard: all modules | balanced (1) | 6 | MATH 101 1, ECON 101 1 (2 h) | 0.8123 | MATH 101 1, ECON 101 1 (2 h) | 1.1150 |
| difficulty-advanced-hard-graded | hard: graded modules only | balanced (1) | 6 | MATH 101 1, ECON 101 1 (2 h) | 0.8782 | MATH 101 1, ECON 101 1 (2 h) | 1.1117 |
| difficulty-advanced-hard-ungraded | hard: ungraded modules only | balanced (1) | 6 | MATH 101 1, ECON 101 1 (2 h) | 0.9113 | MATH 101 1, ECON 101 1 (2 h) | 1.1150 |
| days-left-struggling-gt7 | first course alone, exam in 10 days (gt7) | balanced (1) | 6 | MATH 100 5 (5 h) | -0.2632 | MATH 100 5 (5 h) | -0.3139 |
| days-left-struggling-d3_7 | first course alone, exam in 5 days (d3_7) | balanced (1) | 6 | MATH 100 5 (5 h) | -0.2873 | MATH 100 5 (5 h) | -0.3280 |
| days-left-struggling-le2 | first course alone, exam in 2 days (le2) | balanced (1) | 6 | MATH 100 5 (5 h) | -0.3233 | MATH 100 5 (5 h) | -0.3412 |
| days-left-typical-gt7 | first course alone, exam in 10 days (gt7) | balanced (1) | 5 | MATH 200 3 (3 h) | 0.1753 | MATH 200 3 (3 h) | 0.1939 |
| days-left-typical-d3_7 | first course alone, exam in 5 days (d3_7) | balanced (1) | 5 | MATH 200 4 (4 h) | 0.1708 | MATH 200 4 (4 h) | 0.1895 |
| days-left-typical-le2 | first course alone, exam in 2 days (le2) | balanced (1) | 5 | MATH 200 5 (5 h) | 0.1501 | MATH 200 5 (5 h) | 0.1706 |
| days-left-advanced-gt7 | first course alone, exam in 10 days (gt7) | balanced (1) | 6 | MATH 101 1 (1 h) | 0.1473 | MATH 101 1 (1 h) | 0.2415 |
| days-left-advanced-d3_7 | first course alone, exam in 5 days (d3_7) | balanced (1) | 6 | MATH 101 1 (1 h) | 0.1420 | MATH 101 1 (1 h) | 0.2363 |
| days-left-advanced-le2 | first course alone, exam in 2 days (le2) | balanced (1) | 6 | MATH 101 2 (2 h) | 0.0718 | MATH 101 2 (2 h) | 0.1661 |
| far-below-grades | lambda = 0.5 | grades (0.5) | 6 | MATH 100 5 (5 h) | -0.2605 | MATH 100 1 (1 h) | -0.3094 |
| far-below-balanced | lambda = 1.0 | balanced (1) | 6 | MATH 100 5 (5 h) | -0.6172 | MATH 100 0 (0 h) | -0.6597 |
| far-below-wellbeing | lambda = 2.0 | wellbeing (2) | 6 | MATH 100 3 (3 h) | -1.3265 | MATH 100 0 (0 h) | -1.3597 |
| unreachable-in-network-grades | P = 0 at every hour, lambda = 0.5 | grades (0.5) | 6 | MATH 100 0 (0 h) | -0.3500 | MATH 100 0 (0 h) | -0.3500 |
| unreachable-in-network-wellbeing | P = 0 at every hour, lambda = 2.0 | wellbeing (2) | 6 | MATH 100 0 (0 h) | -1.4000 | MATH 100 0 (0 h) | -1.4000 |
| multi-course-mixed | strong, weak and middling courses on one day | balanced (1) | 6 | MATH 101 1, MATH 200 2, CHEM 121 3 (6 h) | 1.5076 | MATH 101 1, MATH 200 3, CHEM 121 2 (6 h) | 1.6349 |
| rest-day | both targets settled by bounds | balanced (1) | 6 | ECON 101 0, MATH 101 0 (0 h) | 0.4932 | ECON 101 0, MATH 101 0 (0 h) | 0.4932 |

## Lambda sweep (issue #218, Q21)

The plan of each student at each lambda, on the student's own day, as total hours (hours per course). Changes at: the smallest lambda in the sweep whose plan differs from the plan at lambda 0.1. Rests at: the smallest lambda at which every course gets 0 h.

### course_relative

| Student | 0.1 | 0.4 | 0.5 | 1 | 2 | 5 | 10 | 20 | 50 | Changes at | Rests at |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| struggling | 6 h (2/2/2) | 6 h (2/2/2) | 6 h (2/2/2) | 6 h (2/2/2) | 6 h (2/2/2) | 6 h (2/2/2) | 6 h (2/2/2) | 0 h (0/0/0) | 0 h (0/0/0) | 20 | 20 |
| typical | 5 h (2/2/1) | 5 h (2/2/1) | 5 h (2/2/1) | 5 h (2/2/1) | 5 h (2/2/1) | 5 h (2/2/1) | 5 h (2/2/1) | 5 h (2/2/1) | 5 h (2/2/1) | never in this range | never in this range |
| advanced | 2 h (1/1) | 2 h (1/1) | 2 h (1/1) | 2 h (1/1) | 2 h (1/1) | 2 h (1/1) | 1 h (1/0) | 0 h (0/0) | 0 h (0/0) | 10 | 20 |
| far-below | 5 h (5) | 5 h (5) | 5 h (5) | 5 h (5) | 3 h (3) | 0 h (0) | 0 h (0) | 0 h (0) | 0 h (0) | 2 | 5 |

### within_assessment

| Student | 0.1 | 0.4 | 0.5 | 1 | 2 | 5 | 10 | 20 | 50 | Changes at | Rests at |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| struggling | 6 h (0/3/3) | 6 h (0/3/3) | 6 h (0/3/3) | 6 h (0/3/3) | 6 h (0/3/3) | 1 h (0/0/1) | 0 h (0/0/0) | 0 h (0/0/0) | 0 h (0/0/0) | 5 | 10 |
| typical | 5 h (2/2/1) | 5 h (2/2/1) | 5 h (2/2/1) | 5 h (2/2/1) | 5 h (2/2/1) | 5 h (2/2/1) | 5 h (2/2/1) | 5 h (2/2/1) | 5 h (2/2/1) | never in this range | never in this range |
| advanced | 2 h (1/1) | 2 h (1/1) | 2 h (1/1) | 2 h (1/1) | 2 h (1/1) | 2 h (1/1) | 1 h (1/0) | 0 h (0/0) | 0 h (0/0) | 10 | 20 |
| far-below | 5 h (5) | 2 h (2) | 1 h (1) | 0 h (0) | 0 h (0) | 0 h (0) | 0 h (0) | 0 h (0) | 0 h (0) | 0.4 | 1 |

## P(final >= t) for every scenario, course and action

Six values per course, 0 h to 5 h. A course settled by bounds shows 0 or 1 at every hour (no query).

| Scenario | Variant | Course | 0 h | 1 h | 2 h | 3 h | 4 h | 5 h |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| persona-struggling | course_relative | MATH 100 | 0.3281 | 0.3654 | 0.3914 | 0.4077 | 0.4185 | 0.4261 |
| persona-struggling | course_relative | CHEM 121 | 0.6645 | 0.7043 | 0.7322 | 0.7475 | 0.7570 | 0.7636 |
| persona-struggling | course_relative | ECON 101 | 0.5950 | 0.6420 | 0.6676 | 0.6791 | 0.6845 | 0.6883 |
| persona-struggling | within_assessment | MATH 100 | 0.3644 | 0.3691 | 0.3724 | 0.3777 | 0.3822 | 0.3854 |
| persona-struggling | within_assessment | CHEM 121 | 0.7300 | 0.7412 | 0.7490 | 0.7545 | 0.7583 | 0.7609 |
| persona-struggling | within_assessment | ECON 101 | 0.6595 | 0.6747 | 0.6845 | 0.6898 | 0.6922 | 0.6939 |
| persona-typical | course_relative | MATH 200 | 0.6411 | 0.6739 | 0.6918 | 0.7044 | 0.7075 | 0.7075 |
| persona-typical | course_relative | COSC 111 | 0.4335 | 0.4659 | 0.4858 | 0.4997 | 0.5032 | 0.5032 |
| persona-typical | course_relative | MATH 221 | 0.7228 | 0.7568 | 0.7719 | 0.7780 | 0.7802 | 0.7817 |
| persona-typical | within_assessment | MATH 200 | 0.6840 | 0.6963 | 0.7122 | 0.7234 | 0.7261 | 0.7261 |
| persona-typical | within_assessment | COSC 111 | 0.4419 | 0.4545 | 0.4715 | 0.4835 | 0.4864 | 0.4864 |
| persona-typical | within_assessment | MATH 221 | 0.7601 | 0.7750 | 0.7830 | 0.7870 | 0.7884 | 0.7894 |
| persona-advanced | course_relative | MATH 101 | 0.5767 | 0.6067 | 0.6067 | 0.6067 | 0.6067 | 0.6067 |
| persona-advanced | course_relative | ECON 101 | 0.8701 | 0.8869 | 0.8869 | 0.8869 | 0.8869 | 0.8869 |
| persona-advanced | within_assessment | MATH 101 | 0.6714 | 0.7009 | 0.7009 | 0.7009 | 0.7009 | 0.7009 |
| persona-advanced | within_assessment | ECON 101 | 0.9089 | 0.9214 | 0.9214 | 0.9214 | 0.9214 | 0.9214 |
| lambda-struggling-grades | course_relative | MATH 100 | 0.3281 | 0.3654 | 0.3914 | 0.4077 | 0.4185 | 0.4261 |
| lambda-struggling-grades | course_relative | CHEM 121 | 0.6645 | 0.7043 | 0.7322 | 0.7475 | 0.7570 | 0.7636 |
| lambda-struggling-grades | course_relative | ECON 101 | 0.5950 | 0.6420 | 0.6676 | 0.6791 | 0.6845 | 0.6883 |
| lambda-struggling-grades | within_assessment | MATH 100 | 0.3644 | 0.3691 | 0.3724 | 0.3777 | 0.3822 | 0.3854 |
| lambda-struggling-grades | within_assessment | CHEM 121 | 0.7300 | 0.7412 | 0.7490 | 0.7545 | 0.7583 | 0.7609 |
| lambda-struggling-grades | within_assessment | ECON 101 | 0.6595 | 0.6747 | 0.6845 | 0.6898 | 0.6922 | 0.6939 |
| lambda-struggling-balanced | course_relative | MATH 100 | 0.3281 | 0.3654 | 0.3914 | 0.4077 | 0.4185 | 0.4261 |
| lambda-struggling-balanced | course_relative | CHEM 121 | 0.6645 | 0.7043 | 0.7322 | 0.7475 | 0.7570 | 0.7636 |
| lambda-struggling-balanced | course_relative | ECON 101 | 0.5950 | 0.6420 | 0.6676 | 0.6791 | 0.6845 | 0.6883 |
| lambda-struggling-balanced | within_assessment | MATH 100 | 0.3644 | 0.3691 | 0.3724 | 0.3777 | 0.3822 | 0.3854 |
| lambda-struggling-balanced | within_assessment | CHEM 121 | 0.7300 | 0.7412 | 0.7490 | 0.7545 | 0.7583 | 0.7609 |
| lambda-struggling-balanced | within_assessment | ECON 101 | 0.6595 | 0.6747 | 0.6845 | 0.6898 | 0.6922 | 0.6939 |
| lambda-struggling-wellbeing | course_relative | MATH 100 | 0.3281 | 0.3654 | 0.3914 | 0.4077 | 0.4185 | 0.4261 |
| lambda-struggling-wellbeing | course_relative | CHEM 121 | 0.6645 | 0.7043 | 0.7322 | 0.7475 | 0.7570 | 0.7636 |
| lambda-struggling-wellbeing | course_relative | ECON 101 | 0.5950 | 0.6420 | 0.6676 | 0.6791 | 0.6845 | 0.6883 |
| lambda-struggling-wellbeing | within_assessment | MATH 100 | 0.3644 | 0.3691 | 0.3724 | 0.3777 | 0.3822 | 0.3854 |
| lambda-struggling-wellbeing | within_assessment | CHEM 121 | 0.7300 | 0.7412 | 0.7490 | 0.7545 | 0.7583 | 0.7609 |
| lambda-struggling-wellbeing | within_assessment | ECON 101 | 0.6595 | 0.6747 | 0.6845 | 0.6898 | 0.6922 | 0.6939 |
| lambda-typical-grades | course_relative | MATH 200 | 0.6411 | 0.6739 | 0.6918 | 0.7044 | 0.7075 | 0.7075 |
| lambda-typical-grades | course_relative | COSC 111 | 0.4335 | 0.4659 | 0.4858 | 0.4997 | 0.5032 | 0.5032 |
| lambda-typical-grades | course_relative | MATH 221 | 0.7228 | 0.7568 | 0.7719 | 0.7780 | 0.7802 | 0.7817 |
| lambda-typical-grades | within_assessment | MATH 200 | 0.6840 | 0.6963 | 0.7122 | 0.7234 | 0.7261 | 0.7261 |
| lambda-typical-grades | within_assessment | COSC 111 | 0.4419 | 0.4545 | 0.4715 | 0.4835 | 0.4864 | 0.4864 |
| lambda-typical-grades | within_assessment | MATH 221 | 0.7601 | 0.7750 | 0.7830 | 0.7870 | 0.7884 | 0.7894 |
| lambda-typical-balanced | course_relative | MATH 200 | 0.6411 | 0.6739 | 0.6918 | 0.7044 | 0.7075 | 0.7075 |
| lambda-typical-balanced | course_relative | COSC 111 | 0.4335 | 0.4659 | 0.4858 | 0.4997 | 0.5032 | 0.5032 |
| lambda-typical-balanced | course_relative | MATH 221 | 0.7228 | 0.7568 | 0.7719 | 0.7780 | 0.7802 | 0.7817 |
| lambda-typical-balanced | within_assessment | MATH 200 | 0.6840 | 0.6963 | 0.7122 | 0.7234 | 0.7261 | 0.7261 |
| lambda-typical-balanced | within_assessment | COSC 111 | 0.4419 | 0.4545 | 0.4715 | 0.4835 | 0.4864 | 0.4864 |
| lambda-typical-balanced | within_assessment | MATH 221 | 0.7601 | 0.7750 | 0.7830 | 0.7870 | 0.7884 | 0.7894 |
| lambda-typical-wellbeing | course_relative | MATH 200 | 0.6411 | 0.6739 | 0.6918 | 0.7044 | 0.7075 | 0.7075 |
| lambda-typical-wellbeing | course_relative | COSC 111 | 0.4335 | 0.4659 | 0.4858 | 0.4997 | 0.5032 | 0.5032 |
| lambda-typical-wellbeing | course_relative | MATH 221 | 0.7228 | 0.7568 | 0.7719 | 0.7780 | 0.7802 | 0.7817 |
| lambda-typical-wellbeing | within_assessment | MATH 200 | 0.6840 | 0.6963 | 0.7122 | 0.7234 | 0.7261 | 0.7261 |
| lambda-typical-wellbeing | within_assessment | COSC 111 | 0.4419 | 0.4545 | 0.4715 | 0.4835 | 0.4864 | 0.4864 |
| lambda-typical-wellbeing | within_assessment | MATH 221 | 0.7601 | 0.7750 | 0.7830 | 0.7870 | 0.7884 | 0.7894 |
| lambda-advanced-grades | course_relative | MATH 101 | 0.5767 | 0.6067 | 0.6067 | 0.6067 | 0.6067 | 0.6067 |
| lambda-advanced-grades | course_relative | ECON 101 | 0.8701 | 0.8869 | 0.8869 | 0.8869 | 0.8869 | 0.8869 |
| lambda-advanced-grades | within_assessment | MATH 101 | 0.6714 | 0.7009 | 0.7009 | 0.7009 | 0.7009 | 0.7009 |
| lambda-advanced-grades | within_assessment | ECON 101 | 0.9089 | 0.9214 | 0.9214 | 0.9214 | 0.9214 | 0.9214 |
| lambda-advanced-balanced | course_relative | MATH 101 | 0.5767 | 0.6067 | 0.6067 | 0.6067 | 0.6067 | 0.6067 |
| lambda-advanced-balanced | course_relative | ECON 101 | 0.8701 | 0.8869 | 0.8869 | 0.8869 | 0.8869 | 0.8869 |
| lambda-advanced-balanced | within_assessment | MATH 101 | 0.6714 | 0.7009 | 0.7009 | 0.7009 | 0.7009 | 0.7009 |
| lambda-advanced-balanced | within_assessment | ECON 101 | 0.9089 | 0.9214 | 0.9214 | 0.9214 | 0.9214 | 0.9214 |
| lambda-advanced-wellbeing | course_relative | MATH 101 | 0.5767 | 0.6067 | 0.6067 | 0.6067 | 0.6067 | 0.6067 |
| lambda-advanced-wellbeing | course_relative | ECON 101 | 0.8701 | 0.8869 | 0.8869 | 0.8869 | 0.8869 | 0.8869 |
| lambda-advanced-wellbeing | within_assessment | MATH 101 | 0.6714 | 0.7009 | 0.7009 | 0.7009 | 0.7009 | 0.7009 |
| lambda-advanced-wellbeing | within_assessment | ECON 101 | 0.9089 | 0.9214 | 0.9214 | 0.9214 | 0.9214 | 0.9214 |
| difficulty-struggling-easy-all | course_relative | MATH 100 | 0.7200 | 0.7624 | 0.7921 | 0.8017 | 0.8050 | 0.8073 |
| difficulty-struggling-easy-all | course_relative | CHEM 121 | 0.9016 | 0.9216 | 0.9356 | 0.9397 | 0.9408 | 0.9416 |
| difficulty-struggling-easy-all | course_relative | ECON 101 | 0.8779 | 0.9037 | 0.9173 | 0.9202 | 0.9220 | 0.9232 |
| difficulty-struggling-easy-all | within_assessment | MATH 100 | 0.3546 | 0.3597 | 0.3632 | 0.3683 | 0.3726 | 0.3757 |
| difficulty-struggling-easy-all | within_assessment | CHEM 121 | 0.7385 | 0.7496 | 0.7573 | 0.7629 | 0.7669 | 0.7697 |
| difficulty-struggling-easy-all | within_assessment | ECON 101 | 0.6595 | 0.6747 | 0.6842 | 0.6893 | 0.6916 | 0.6932 |
| difficulty-struggling-easy-graded | course_relative | MATH 100 | 0.5512 | 0.5965 | 0.6281 | 0.6408 | 0.6468 | 0.6510 |
| difficulty-struggling-easy-graded | course_relative | CHEM 121 | 0.7116 | 0.7475 | 0.7726 | 0.7855 | 0.7930 | 0.7983 |
| difficulty-struggling-easy-graded | course_relative | ECON 101 | 0.6500 | 0.6925 | 0.7178 | 0.7290 | 0.7356 | 0.7403 |
| difficulty-struggling-easy-graded | within_assessment | MATH 100 | 0.3644 | 0.3691 | 0.3724 | 0.3777 | 0.3822 | 0.3854 |
| difficulty-struggling-easy-graded | within_assessment | CHEM 121 | 0.7300 | 0.7412 | 0.7490 | 0.7545 | 0.7583 | 0.7609 |
| difficulty-struggling-easy-graded | within_assessment | ECON 101 | 0.6617 | 0.6770 | 0.6864 | 0.6916 | 0.6939 | 0.6956 |
| difficulty-struggling-easy-ungraded | course_relative | MATH 100 | 0.4822 | 0.5232 | 0.5519 | 0.5671 | 0.5763 | 0.5826 |
| difficulty-struggling-easy-ungraded | course_relative | CHEM 121 | 0.7514 | 0.7851 | 0.8087 | 0.8211 | 0.8285 | 0.8337 |
| difficulty-struggling-easy-ungraded | course_relative | ECON 101 | 0.7103 | 0.7490 | 0.7699 | 0.7787 | 0.7829 | 0.7859 |
| difficulty-struggling-easy-ungraded | within_assessment | MATH 100 | 0.3546 | 0.3597 | 0.3632 | 0.3683 | 0.3726 | 0.3757 |
| difficulty-struggling-easy-ungraded | within_assessment | CHEM 121 | 0.7385 | 0.7496 | 0.7573 | 0.7629 | 0.7669 | 0.7697 |
| difficulty-struggling-easy-ungraded | within_assessment | ECON 101 | 0.6576 | 0.6728 | 0.6826 | 0.6878 | 0.6902 | 0.6919 |
| difficulty-struggling-hard-all | course_relative | MATH 100 | 0.1784 | 0.2174 | 0.2448 | 0.2633 | 0.2761 | 0.2851 |
| difficulty-struggling-hard-all | course_relative | CHEM 121 | 0.4140 | 0.4810 | 0.5280 | 0.5560 | 0.5742 | 0.5869 |
| difficulty-struggling-hard-all | course_relative | ECON 101 | 0.4391 | 0.5039 | 0.5376 | 0.5524 | 0.5583 | 0.5624 |
| difficulty-struggling-hard-all | within_assessment | MATH 100 | 0.3705 | 0.3750 | 0.3782 | 0.3835 | 0.3882 | 0.3915 |
| difficulty-struggling-hard-all | within_assessment | CHEM 121 | 0.7259 | 0.7372 | 0.7451 | 0.7504 | 0.7542 | 0.7568 |
| difficulty-struggling-hard-all | within_assessment | ECON 101 | 0.6616 | 0.6768 | 0.6867 | 0.6919 | 0.6943 | 0.6959 |
| difficulty-struggling-hard-graded | course_relative | MATH 100 | 0.2322 | 0.2717 | 0.2993 | 0.3176 | 0.3302 | 0.3390 |
| difficulty-struggling-hard-graded | course_relative | CHEM 121 | 0.5097 | 0.5700 | 0.6121 | 0.6374 | 0.6538 | 0.6652 |
| difficulty-struggling-hard-graded | course_relative | ECON 101 | 0.5174 | 0.5771 | 0.6083 | 0.6221 | 0.6275 | 0.6314 |
| difficulty-struggling-hard-graded | within_assessment | MATH 100 | 0.3644 | 0.3691 | 0.3724 | 0.3777 | 0.3822 | 0.3854 |
| difficulty-struggling-hard-graded | within_assessment | CHEM 121 | 0.7300 | 0.7412 | 0.7490 | 0.7545 | 0.7583 | 0.7609 |
| difficulty-struggling-hard-graded | within_assessment | ECON 101 | 0.6608 | 0.6760 | 0.6859 | 0.6912 | 0.6935 | 0.6951 |
| difficulty-struggling-hard-ungraded | course_relative | MATH 100 | 0.2637 | 0.3009 | 0.3269 | 0.3438 | 0.3553 | 0.3633 |
| difficulty-struggling-hard-ungraded | course_relative | CHEM 121 | 0.4552 | 0.5172 | 0.5607 | 0.5863 | 0.6028 | 0.6144 |
| difficulty-struggling-hard-ungraded | course_relative | ECON 101 | 0.4434 | 0.5059 | 0.5409 | 0.5572 | 0.5648 | 0.5702 |
| difficulty-struggling-hard-ungraded | within_assessment | MATH 100 | 0.3705 | 0.3750 | 0.3782 | 0.3835 | 0.3882 | 0.3915 |
| difficulty-struggling-hard-ungraded | within_assessment | CHEM 121 | 0.7259 | 0.7372 | 0.7451 | 0.7504 | 0.7542 | 0.7568 |
| difficulty-struggling-hard-ungraded | within_assessment | ECON 101 | 0.6606 | 0.6758 | 0.6855 | 0.6909 | 0.6933 | 0.6950 |
| difficulty-typical-easy-all | course_relative | MATH 200 | 0.8757 | 0.8899 | 0.8946 | 0.8979 | 0.8987 | 0.8987 |
| difficulty-typical-easy-all | course_relative | COSC 111 | 0.7584 | 0.7796 | 0.7832 | 0.7858 | 0.7864 | 0.7864 |
| difficulty-typical-easy-all | course_relative | MATH 221 | 0.9107 | 0.9245 | 0.9306 | 0.9320 | 0.9327 | 0.9331 |
| difficulty-typical-easy-all | within_assessment | MATH 200 | 0.6656 | 0.6779 | 0.6943 | 0.7057 | 0.7085 | 0.7085 |
| difficulty-typical-easy-all | within_assessment | COSC 111 | 0.4473 | 0.4600 | 0.4774 | 0.4895 | 0.4925 | 0.4925 |
| difficulty-typical-easy-all | within_assessment | MATH 221 | 0.7561 | 0.7715 | 0.7791 | 0.7830 | 0.7842 | 0.7851 |
| difficulty-typical-easy-graded | course_relative | MATH 200 | 0.8458 | 0.8624 | 0.8677 | 0.8715 | 0.8724 | 0.8724 |
| difficulty-typical-easy-graded | course_relative | COSC 111 | 0.6439 | 0.6688 | 0.6774 | 0.6834 | 0.6849 | 0.6849 |
| difficulty-typical-easy-graded | course_relative | MATH 221 | 0.7229 | 0.7578 | 0.7752 | 0.7826 | 0.7858 | 0.7880 |
| difficulty-typical-easy-graded | within_assessment | MATH 200 | 0.6840 | 0.6963 | 0.7122 | 0.7234 | 0.7261 | 0.7261 |
| difficulty-typical-easy-graded | within_assessment | COSC 111 | 0.4419 | 0.4545 | 0.4715 | 0.4835 | 0.4864 | 0.4864 |
| difficulty-typical-easy-graded | within_assessment | MATH 221 | 0.7621 | 0.7772 | 0.7847 | 0.7885 | 0.7898 | 0.7906 |
| difficulty-typical-easy-ungraded | course_relative | MATH 200 | 0.7076 | 0.7381 | 0.7536 | 0.7644 | 0.7671 | 0.7671 |
| difficulty-typical-easy-ungraded | course_relative | COSC 111 | 0.5231 | 0.5540 | 0.5706 | 0.5823 | 0.5852 | 0.5852 |
| difficulty-typical-easy-ungraded | course_relative | MATH 221 | 0.9105 | 0.9229 | 0.9278 | 0.9291 | 0.9295 | 0.9299 |
| difficulty-typical-easy-ungraded | within_assessment | MATH 200 | 0.6656 | 0.6779 | 0.6943 | 0.7057 | 0.7085 | 0.7085 |
| difficulty-typical-easy-ungraded | within_assessment | COSC 111 | 0.4473 | 0.4600 | 0.4774 | 0.4895 | 0.4925 | 0.4925 |
| difficulty-typical-easy-ungraded | within_assessment | MATH 221 | 0.7545 | 0.7697 | 0.7778 | 0.7819 | 0.7833 | 0.7843 |
| difficulty-typical-hard-all | course_relative | MATH 200 | 0.4834 | 0.5347 | 0.5700 | 0.5948 | 0.6009 | 0.6009 |
| difficulty-typical-hard-all | course_relative | COSC 111 | 0.2483 | 0.2849 | 0.3135 | 0.3335 | 0.3384 | 0.3384 |
| difficulty-typical-hard-all | course_relative | MATH 221 | 0.5749 | 0.6374 | 0.6621 | 0.6716 | 0.6738 | 0.6753 |
| difficulty-typical-hard-all | within_assessment | MATH 200 | 0.6861 | 0.6983 | 0.7142 | 0.7253 | 0.7281 | 0.7281 |
| difficulty-typical-hard-all | within_assessment | COSC 111 | 0.4398 | 0.4522 | 0.4692 | 0.4810 | 0.4839 | 0.4839 |
| difficulty-typical-hard-all | within_assessment | MATH 221 | 0.7618 | 0.7769 | 0.7848 | 0.7887 | 0.7899 | 0.7907 |
| difficulty-typical-hard-graded | course_relative | MATH 200 | 0.5050 | 0.5562 | 0.5907 | 0.6148 | 0.6208 | 0.6208 |
| difficulty-typical-hard-graded | course_relative | COSC 111 | 0.3073 | 0.3443 | 0.3720 | 0.3914 | 0.3961 | 0.3961 |
| difficulty-typical-hard-graded | course_relative | MATH 221 | 0.7228 | 0.7572 | 0.7705 | 0.7755 | 0.7767 | 0.7776 |
| difficulty-typical-hard-graded | within_assessment | MATH 200 | 0.6840 | 0.6963 | 0.7122 | 0.7234 | 0.7261 | 0.7261 |
| difficulty-typical-hard-graded | within_assessment | COSC 111 | 0.4419 | 0.4545 | 0.4715 | 0.4835 | 0.4864 | 0.4864 |
| difficulty-typical-hard-graded | within_assessment | MATH 221 | 0.7615 | 0.7766 | 0.7846 | 0.7884 | 0.7896 | 0.7905 |
| difficulty-typical-hard-ungraded | course_relative | MATH 200 | 0.6178 | 0.6519 | 0.6713 | 0.6848 | 0.6882 | 0.6882 |
| difficulty-typical-hard-ungraded | course_relative | COSC 111 | 0.3473 | 0.3808 | 0.4038 | 0.4199 | 0.4239 | 0.4239 |
| difficulty-typical-hard-ungraded | course_relative | MATH 221 | 0.5566 | 0.6204 | 0.6495 | 0.6620 | 0.6662 | 0.6692 |
| difficulty-typical-hard-ungraded | within_assessment | MATH 200 | 0.6861 | 0.6983 | 0.7142 | 0.7253 | 0.7281 | 0.7281 |
| difficulty-typical-hard-ungraded | within_assessment | COSC 111 | 0.4398 | 0.4522 | 0.4692 | 0.4810 | 0.4839 | 0.4839 |
| difficulty-typical-hard-ungraded | within_assessment | MATH 221 | 0.7603 | 0.7752 | 0.7832 | 0.7872 | 0.7886 | 0.7896 |
| difficulty-advanced-easy-all | course_relative | MATH 101 | 0.8348 | 0.8453 | 0.8453 | 0.8453 | 0.8453 | 0.8453 |
| difficulty-advanced-easy-all | course_relative | ECON 101 | 0.9700 | 0.9738 | 0.9738 | 0.9738 | 0.9738 | 0.9738 |
| difficulty-advanced-easy-all | within_assessment | MATH 101 | 0.6525 | 0.6818 | 0.6818 | 0.6818 | 0.6818 | 0.6818 |
| difficulty-advanced-easy-all | within_assessment | ECON 101 | 0.9099 | 0.9223 | 0.9223 | 0.9223 | 0.9223 | 0.9223 |
| difficulty-advanced-easy-graded | course_relative | MATH 101 | 0.7373 | 0.7519 | 0.7519 | 0.7519 | 0.7519 | 0.7519 |
| difficulty-advanced-easy-graded | course_relative | ECON 101 | 0.9420 | 0.9485 | 0.9485 | 0.9485 | 0.9485 | 0.9485 |
| difficulty-advanced-easy-graded | within_assessment | MATH 101 | 0.6714 | 0.7009 | 0.7009 | 0.7009 | 0.7009 | 0.7009 |
| difficulty-advanced-easy-graded | within_assessment | ECON 101 | 0.9089 | 0.9214 | 0.9214 | 0.9214 | 0.9214 | 0.9214 |
| difficulty-advanced-easy-ungraded | course_relative | MATH 101 | 0.6669 | 0.6928 | 0.6928 | 0.6928 | 0.6928 | 0.6928 |
| difficulty-advanced-easy-ungraded | course_relative | ECON 101 | 0.9069 | 0.9192 | 0.9192 | 0.9192 | 0.9192 | 0.9192 |
| difficulty-advanced-easy-ungraded | within_assessment | MATH 101 | 0.6525 | 0.6818 | 0.6818 | 0.6818 | 0.6818 | 0.6818 |
| difficulty-advanced-easy-ungraded | within_assessment | ECON 101 | 0.9099 | 0.9223 | 0.9223 | 0.9223 | 0.9223 | 0.9223 |
| difficulty-advanced-hard-all | course_relative | MATH 101 | 0.4525 | 0.4976 | 0.4976 | 0.4976 | 0.4976 | 0.4976 |
| difficulty-advanced-hard-all | course_relative | ECON 101 | 0.7894 | 0.8253 | 0.8253 | 0.8253 | 0.8253 | 0.8253 |
| difficulty-advanced-hard-all | within_assessment | MATH 101 | 0.6747 | 0.7043 | 0.7043 | 0.7043 | 0.7043 | 0.7043 |
| difficulty-advanced-hard-all | within_assessment | ECON 101 | 0.9088 | 0.9213 | 0.9213 | 0.9213 | 0.9213 | 0.9213 |
| difficulty-advanced-hard-graded | course_relative | MATH 101 | 0.4945 | 0.5414 | 0.5414 | 0.5414 | 0.5414 | 0.5414 |
| difficulty-advanced-hard-graded | course_relative | ECON 101 | 0.8142 | 0.8474 | 0.8474 | 0.8474 | 0.8474 | 0.8474 |
| difficulty-advanced-hard-graded | within_assessment | MATH 101 | 0.6714 | 0.7009 | 0.7009 | 0.7009 | 0.7009 | 0.7009 |
| difficulty-advanced-hard-graded | within_assessment | ECON 101 | 0.9089 | 0.9214 | 0.9214 | 0.9214 | 0.9214 | 0.9214 |
| difficulty-advanced-hard-ungraded | course_relative | MATH 101 | 0.5283 | 0.5604 | 0.5604 | 0.5604 | 0.5604 | 0.5604 |
| difficulty-advanced-hard-ungraded | course_relative | ECON 101 | 0.8396 | 0.8615 | 0.8615 | 0.8615 | 0.8615 | 0.8615 |
| difficulty-advanced-hard-ungraded | within_assessment | MATH 101 | 0.6747 | 0.7043 | 0.7043 | 0.7043 | 0.7043 | 0.7043 |
| difficulty-advanced-hard-ungraded | within_assessment | ECON 101 | 0.9088 | 0.9213 | 0.9213 | 0.9213 | 0.9213 | 0.9213 |
| days-left-struggling-gt7 | course_relative | MATH 100 | 0.3281 | 0.3728 | 0.4030 | 0.4215 | 0.4345 | 0.4435 |
| days-left-struggling-gt7 | within_assessment | MATH 100 | 0.3644 | 0.3701 | 0.3757 | 0.3835 | 0.3890 | 0.3928 |
| days-left-struggling-d3_7 | course_relative | MATH 100 | 0.3281 | 0.3654 | 0.3914 | 0.4077 | 0.4185 | 0.4261 |
| days-left-struggling-d3_7 | within_assessment | MATH 100 | 0.3644 | 0.3691 | 0.3724 | 0.3777 | 0.3822 | 0.3854 |
| days-left-struggling-le2 | course_relative | MATH 100 | 0.3281 | 0.3504 | 0.3661 | 0.3771 | 0.3847 | 0.3901 |
| days-left-struggling-le2 | within_assessment | MATH 100 | 0.3644 | 0.3672 | 0.3692 | 0.3706 | 0.3716 | 0.3722 |
| days-left-typical-gt7 | course_relative | MATH 200 | 0.6411 | 0.6790 | 0.7005 | 0.7075 | 0.7075 | 0.7075 |
| days-left-typical-gt7 | within_assessment | MATH 200 | 0.6840 | 0.7008 | 0.7200 | 0.7261 | 0.7261 | 0.7261 |
| days-left-typical-d3_7 | course_relative | MATH 200 | 0.6411 | 0.6739 | 0.6918 | 0.7044 | 0.7075 | 0.7075 |
| days-left-typical-d3_7 | within_assessment | MATH 200 | 0.6840 | 0.6963 | 0.7122 | 0.7234 | 0.7261 | 0.7261 |
| days-left-typical-le2 | course_relative | MATH 200 | 0.6411 | 0.6636 | 0.6744 | 0.6819 | 0.6872 | 0.6909 |
| days-left-typical-le2 | within_assessment | MATH 200 | 0.6840 | 0.6872 | 0.6967 | 0.7034 | 0.7081 | 0.7114 |
| days-left-advanced-gt7 | course_relative | MATH 101 | 0.5767 | 0.6067 | 0.6067 | 0.6067 | 0.6067 | 0.6067 |
| days-left-advanced-gt7 | within_assessment | MATH 101 | 0.6714 | 0.7009 | 0.7009 | 0.7009 | 0.7009 | 0.7009 |
| days-left-advanced-d3_7 | course_relative | MATH 101 | 0.5767 | 0.6067 | 0.6067 | 0.6067 | 0.6067 | 0.6067 |
| days-left-advanced-d3_7 | within_assessment | MATH 101 | 0.6714 | 0.7009 | 0.7009 | 0.7009 | 0.7009 | 0.7009 |
| days-left-advanced-le2 | course_relative | MATH 101 | 0.5767 | 0.5962 | 0.6067 | 0.6067 | 0.6067 | 0.6067 |
| days-left-advanced-le2 | within_assessment | MATH 101 | 0.6714 | 0.6906 | 0.7009 | 0.7009 | 0.7009 | 0.7009 |
| far-below-grades | course_relative | MATH 100 | 0.0647 | 0.0761 | 0.0840 | 0.0896 | 0.0935 | 0.0963 |
| far-below-grades | within_assessment | MATH 100 | 0.0403 | 0.0420 | 0.0431 | 0.0439 | 0.0445 | 0.0448 |
| far-below-balanced | course_relative | MATH 100 | 0.0647 | 0.0761 | 0.0840 | 0.0896 | 0.0935 | 0.0963 |
| far-below-balanced | within_assessment | MATH 100 | 0.0403 | 0.0420 | 0.0431 | 0.0439 | 0.0445 | 0.0448 |
| far-below-wellbeing | course_relative | MATH 100 | 0.0647 | 0.0761 | 0.0840 | 0.0896 | 0.0935 | 0.0963 |
| far-below-wellbeing | within_assessment | MATH 100 | 0.0403 | 0.0420 | 0.0431 | 0.0439 | 0.0445 | 0.0448 |
| unreachable-in-network-grades | course_relative | MATH 100 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| unreachable-in-network-grades | within_assessment | MATH 100 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| unreachable-in-network-wellbeing | course_relative | MATH 100 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| unreachable-in-network-wellbeing | within_assessment | MATH 100 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| multi-course-mixed | course_relative | MATH 101 | 0.5767 | 0.6067 | 0.6067 | 0.6067 | 0.6067 | 0.6067 |
| multi-course-mixed | course_relative | MATH 200 | 0.6411 | 0.6739 | 0.6918 | 0.7044 | 0.7075 | 0.7075 |
| multi-course-mixed | course_relative | CHEM 121 | 0.6645 | 0.7043 | 0.7322 | 0.7475 | 0.7570 | 0.7636 |
| multi-course-mixed | within_assessment | MATH 101 | 0.6714 | 0.7009 | 0.7009 | 0.7009 | 0.7009 | 0.7009 |
| multi-course-mixed | within_assessment | MATH 200 | 0.6840 | 0.6963 | 0.7122 | 0.7234 | 0.7261 | 0.7261 |
| multi-course-mixed | within_assessment | CHEM 121 | 0.7300 | 0.7412 | 0.7490 | 0.7545 | 0.7583 | 0.7609 |
| rest-day | course_relative | ECON 101 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 |
| rest-day | course_relative | MATH 101 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| rest-day | within_assessment | ECON 101 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 |
| rest-day | within_assessment | MATH 101 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
