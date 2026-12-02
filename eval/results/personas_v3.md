# Personas and difficulty scenarios (v3): findings first, then the tables

- Q1 (difficulty): the same student with all modules easy vs all modules hard gets plans that are, under the course_relative (committed): struggling identical (MATH 100 2, CHEM 121 2, ECON 101 2 (6 h) vs MATH 100 2, CHEM 121 2, ECON 101 2 (6 h)), typical different (MATH 200 2, COSC 111 1, MATH 221 2 (5 h) vs MATH 200 2, COSC 111 2, MATH 221 1 (5 h)), advanced identical (MATH 101 1, ECON 101 1 (2 h) vs MATH 101 1, ECON 101 1 (2 h)); under the within_assessment: struggling identical (MATH 100 0, CHEM 121 3, ECON 101 3 (6 h) vs MATH 100 0, CHEM 121 3, ECON 101 3 (6 h)), typical identical (MATH 200 2, COSC 111 2, MATH 221 1 (5 h) vs MATH 200 2, COSC 111 2, MATH 221 1 (5 h)), advanced identical (MATH 101 1, ECON 101 1 (2 h) vs MATH 101 1, ECON 101 1 (2 h)).
- Q21 (lambda): the three presets 0.1 / 0.4 / 1.0 give the same plan for 3 of 3 personas under course_relative (committed) and for 3 of 3 personas under within_assessment. Smallest lambda in the sweep (0.1 to 50) at which a persona's plan changes, committed tables: struggling 20; typical never in this range; advanced 10; and at which it becomes a rest day: struggling 20; typical never in this range; advanced 20.
- Known behaviour (far below the target): the far-below student (target 70%, coursework 50%) at Well-being first, lambda 1.0, course_relative (committed): is given MATH 100 4 (4 h) (Balanced: MATH 100 5 (5 h); Grades first: MATH 100 5 (5 h)); within_assessment: rests (Balanced: MATH 100 2 (2 h); Grades first: MATH 100 5 (5 h)). Smallest lambda in the sweep at which this student rests: course_relative (committed) 10; within_assessment 1.
- Bounds first lets a target through that the network cannot reach: an 80% target on 45% coursework is inside the bounds' range (best case 83.5%), but the network keeps ungraded coursework at the current average, so its largest P(final >= t) is 0.0000 and the student rests at every lambda: no hour can change a probability of 0, so this is not the threshold-reward behaviour (unreachable-in-network-*).
- Days left (the first course alone at gt7, d3_7 and le2), the total hours chosen: course_relative (committed): struggling 5/5/5, typical 3/4/5, advanced 1/1/2; within_assessment: struggling 5/5/5, typical 3/4/5, advanced 1/1/2.
- The struggling persona's first course gets 2 h under the committed course_relative tables and 0 h under within_assessment.
- P(final >= t) falls with hours in 0 (scenario, variant, course, hour) cases in this file.
- These are questions for the project owner (issue #218, Q1 and Q21). Nothing in this file was tuned: no persona, constant, target or scenario was changed to make a relation hold.

Simulated students only (`eval/bsp_eval/personas.py`, `eval/bsp_eval/scenarios.py`). Regenerate with `python -m bsp_eval.scenarios --out eval/results/personas_v3.md`; `eval/tests/test_personas_v3.py` regenerates it and compares. Planned day 2026-12-07. Plan = hours per course in exam order. EU = the plan's expected utility, the sum of P(final >= t) minus lambda times E[stress next]. **course_relative** = the committed `priors/tables/cpts-v3.json` (the default since issue #270); **within_assessment** = `python -m bsp_priors.publish_v3 --variant within_assessment`, the previous default, built in memory, never committed.

## Plans, course_relative (committed) and within_assessment side by side

| Scenario | What | lambda | H | course_relative plan | course_relative EU | within_assessment plan | within_assessment EU |
| --- | --- | --- | --- | --- | --- | --- | --- |
| persona-struggling | the persona as written, Balanced | balanced (0.4) | 6 | MATH 100 2, CHEM 121 2, ECON 101 2 (6 h) | 1.5708 | MATH 100 0, CHEM 121 3, ECON 101 3 (6 h) | 1.5233 |
| persona-typical | the persona as written, Balanced | balanced (0.4) | 5 | MATH 200 2, COSC 111 2, MATH 221 1 (5 h) | 1.7623 | MATH 200 2, COSC 111 2, MATH 221 1 (5 h) | 1.7434 |
| persona-advanced | the persona as written, Balanced | balanced (0.4) | 6 | MATH 101 1, ECON 101 1 (2 h) | 1.3175 | MATH 101 1, ECON 101 1 (2 h) | 1.4181 |
| lambda-struggling-grades | lambda = 0.1 | grades (0.1) | 6 | MATH 100 2, CHEM 121 2, ECON 101 2 (6 h) | 1.7848 | MATH 100 0, CHEM 121 3, ECON 101 3 (6 h) | 1.7373 |
| lambda-struggling-balanced | lambda = 0.4 | balanced (0.4) | 6 | MATH 100 2, CHEM 121 2, ECON 101 2 (6 h) | 1.5708 | MATH 100 0, CHEM 121 3, ECON 101 3 (6 h) | 1.5233 |
| lambda-struggling-wellbeing | lambda = 1.0 | wellbeing (1) | 6 | MATH 100 2, CHEM 121 2, ECON 101 2 (6 h) | 1.1427 | MATH 100 0, CHEM 121 3, ECON 101 3 (6 h) | 1.0952 |
| lambda-typical-grades | lambda = 0.1 | grades (0.1) | 5 | MATH 200 2, COSC 111 2, MATH 221 1 (5 h) | 1.9239 | MATH 200 2, COSC 111 2, MATH 221 1 (5 h) | 1.9049 |
| lambda-typical-balanced | lambda = 0.4 | balanced (0.4) | 5 | MATH 200 2, COSC 111 2, MATH 221 1 (5 h) | 1.7623 | MATH 200 2, COSC 111 2, MATH 221 1 (5 h) | 1.7434 |
| lambda-typical-wellbeing | lambda = 1.0 | wellbeing (1) | 5 | MATH 200 2, COSC 111 2, MATH 221 1 (5 h) | 1.4393 | MATH 200 2, COSC 111 2, MATH 221 1 (5 h) | 1.4203 |
| lambda-advanced-grades | lambda = 0.1 | grades (0.1) | 6 | MATH 101 1, ECON 101 1 (2 h) | 1.4706 | MATH 101 1, ECON 101 1 (2 h) | 1.5713 |
| lambda-advanced-balanced | lambda = 0.4 | balanced (0.4) | 6 | MATH 101 1, ECON 101 1 (2 h) | 1.3175 | MATH 101 1, ECON 101 1 (2 h) | 1.4181 |
| lambda-advanced-wellbeing | lambda = 1.0 | wellbeing (1) | 6 | MATH 101 1, ECON 101 1 (2 h) | 1.0111 | MATH 101 1, ECON 101 1 (2 h) | 1.1117 |
| difficulty-struggling-easy-all | easy: all modules | balanced (0.4) | 6 | MATH 100 2, CHEM 121 2, ECON 101 2 (6 h) | 2.3910 | MATH 100 0, CHEM 121 3, ECON 101 3 (6 h) | 1.5214 |
| difficulty-struggling-easy-graded | easy: graded modules only | balanced (0.4) | 6 | MATH 100 2, CHEM 121 2, ECON 101 2 (6 h) | 1.9055 | MATH 100 0, CHEM 121 3, ECON 101 3 (6 h) | 1.5251 |
| difficulty-struggling-easy-ungraded | easy: ungraded modules only | balanced (0.4) | 6 | MATH 100 2, CHEM 121 2, ECON 101 2 (6 h) | 1.8895 | MATH 100 0, CHEM 121 3, ECON 101 3 (6 h) | 1.5200 |
| difficulty-struggling-hard-all | hard: all modules | balanced (0.4) | 6 | MATH 100 2, CHEM 121 2, ECON 101 2 (6 h) | 1.0933 | MATH 100 0, CHEM 121 3, ECON 101 3 (6 h) | 1.5276 |
| difficulty-struggling-hard-graded | hard: graded modules only | balanced (0.4) | 6 | MATH 100 2, CHEM 121 2, ECON 101 2 (6 h) | 1.2818 | MATH 100 0, CHEM 121 3, ECON 101 3 (6 h) | 1.5246 |
| difficulty-struggling-hard-ungraded | hard: ungraded modules only | balanced (0.4) | 6 | MATH 100 2, CHEM 121 2, ECON 101 2 (6 h) | 1.2067 | MATH 100 0, CHEM 121 3, ECON 101 3 (6 h) | 1.5265 |
| difficulty-typical-easy-all | easy: all modules | balanced (0.4) | 5 | MATH 200 2, COSC 111 1, MATH 221 2 (5 h) | 2.4079 | MATH 200 2, COSC 111 2, MATH 221 1 (5 h) | 1.7277 |
| difficulty-typical-easy-graded | easy: graded modules only | balanced (0.4) | 5 | MATH 200 1, COSC 111 2, MATH 221 2 (5 h) | 2.1328 | MATH 200 2, COSC 111 2, MATH 221 1 (5 h) | 1.7455 |
| difficulty-typical-easy-ungraded | easy: ungraded modules only | balanced (0.4) | 5 | MATH 200 2, COSC 111 2, MATH 221 1 (5 h) | 2.0637 | MATH 200 2, COSC 111 2, MATH 221 1 (5 h) | 1.7260 |
| difficulty-typical-hard-all | hard: all modules | balanced (0.4) | 5 | MATH 200 2, COSC 111 2, MATH 221 1 (5 h) | 1.2529 | MATH 200 2, COSC 111 2, MATH 221 1 (5 h) | 1.7449 |
| difficulty-typical-hard-graded | hard: graded modules only | balanced (0.4) | 5 | MATH 200 2, COSC 111 2, MATH 221 1 (5 h) | 1.4833 | MATH 200 2, COSC 111 2, MATH 221 1 (5 h) | 1.7450 |
| difficulty-typical-hard-ungraded | hard: ungraded modules only | balanced (0.4) | 5 | MATH 200 1, COSC 111 2, MATH 221 2 (5 h) | 1.4897 | MATH 200 2, COSC 111 2, MATH 221 1 (5 h) | 1.7432 |
| difficulty-advanced-easy-all | easy: all modules | balanced (0.4) | 6 | MATH 101 1, ECON 101 1 (2 h) | 1.6356 | MATH 101 1, ECON 101 1 (2 h) | 1.3998 |
| difficulty-advanced-easy-graded | easy: graded modules only | balanced (0.4) | 6 | MATH 101 1, ECON 101 1 (2 h) | 1.5203 | MATH 101 1, ECON 101 1 (2 h) | 1.4181 |
| difficulty-advanced-easy-ungraded | easy: ungraded modules only | balanced (0.4) | 6 | MATH 101 1, ECON 101 1 (2 h) | 1.4409 | MATH 101 1, ECON 101 1 (2 h) | 1.3998 |
| difficulty-advanced-hard-all | hard: all modules | balanced (0.4) | 6 | MATH 101 1, ECON 101 1 (2 h) | 1.1036 | MATH 101 1, ECON 101 1 (2 h) | 1.4213 |
| difficulty-advanced-hard-graded | hard: graded modules only | balanced (0.4) | 6 | MATH 101 1, ECON 101 1 (2 h) | 1.1775 | MATH 101 1, ECON 101 1 (2 h) | 1.4181 |
| difficulty-advanced-hard-ungraded | hard: ungraded modules only | balanced (0.4) | 6 | MATH 101 1, ECON 101 1 (2 h) | 1.2369 | MATH 101 1, ECON 101 1 (2 h) | 1.4213 |
| days-left-struggling-gt7 | first course alone, exam in 10 days (gt7) | balanced (0.4) | 6 | MATH 100 5 (5 h) | 0.1939 | MATH 100 5 (5 h) | 0.1101 |
| days-left-struggling-d3_7 | first course alone, exam in 5 days (d3_7) | balanced (0.4) | 6 | MATH 100 5 (5 h) | 0.1739 | MATH 100 5 (5 h) | 0.1001 |
| days-left-struggling-le2 | first course alone, exam in 2 days (le2) | balanced (0.4) | 6 | MATH 100 5 (5 h) | 0.1373 | MATH 100 5 (5 h) | 0.0869 |
| days-left-typical-gt7 | first course alone, exam in 10 days (gt7) | balanced (0.4) | 5 | MATH 200 3 (3 h) | 0.5093 | MATH 200 3 (3 h) | 0.5133 |
| days-left-typical-d3_7 | first course alone, exam in 5 days (d3_7) | balanced (0.4) | 5 | MATH 200 4 (4 h) | 0.5075 | MATH 200 4 (4 h) | 0.5115 |
| days-left-typical-le2 | first course alone, exam in 2 days (le2) | balanced (0.4) | 5 | MATH 200 5 (5 h) | 0.4886 | MATH 200 5 (5 h) | 0.4951 |
| days-left-advanced-gt7 | first course alone, exam in 10 days (gt7) | balanced (0.4) | 6 | MATH 101 1 (1 h) | 0.4435 | MATH 101 1 (1 h) | 0.5172 |
| days-left-advanced-d3_7 | first course alone, exam in 5 days (d3_7) | balanced (0.4) | 6 | MATH 101 1 (1 h) | 0.4414 | MATH 101 1 (1 h) | 0.5151 |
| days-left-advanced-le2 | first course alone, exam in 2 days (le2) | balanced (0.4) | 6 | MATH 101 2 (2 h) | 0.4134 | MATH 101 2 (2 h) | 0.4870 |
| far-below-grades | lambda = 0.1 | grades (0.1) | 6 | MATH 100 5 (5 h) | 0.0528 | MATH 100 5 (5 h) | -0.0265 |
| far-below-balanced | lambda = 0.4 | balanced (0.4) | 6 | MATH 100 5 (5 h) | -0.1612 | MATH 100 2 (2 h) | -0.2390 |
| far-below-wellbeing | lambda = 1.0 | wellbeing (1) | 6 | MATH 100 4 (4 h) | -0.5892 | MATH 100 0 (0 h) | -0.6597 |
| unreachable-in-network-grades | P = 0 at every hour, lambda = 0.1 | grades (0.1) | 6 | MATH 100 0 (0 h) | -0.0700 | MATH 100 0 (0 h) | -0.0700 |
| unreachable-in-network-wellbeing | P = 0 at every hour, lambda = 1.0 | wellbeing (1) | 6 | MATH 100 0 (0 h) | -0.7000 | MATH 100 0 (0 h) | -0.7000 |
| multi-course-mixed | strong, weak and middling courses on one day | balanced (0.4) | 6 | MATH 101 1, MATH 200 2, CHEM 121 3 (6 h) | 1.8816 | MATH 101 1, MATH 200 3, CHEM 121 2 (6 h) | 1.9580 |
| rest-day | both targets settled by bounds | balanced (0.4) | 6 | ECON 101 0, MATH 101 0 (0 h) | 0.7973 | ECON 101 0, MATH 101 0 (0 h) | 0.7973 |

## Lambda sweep (issue #218, Q21)

The plan of each student at each lambda, on the student's own day, as total hours (hours per course). Changes at: the smallest lambda in the sweep whose plan differs from the plan at lambda 0.1. Rests at: the smallest lambda at which every course gets 0 h.

### course_relative

| Student | 0.1 | 0.4 | 1 | 2 | 5 | 10 | 20 | 50 | Changes at | Rests at |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| struggling | 6 h (2/2/2) | 6 h (2/2/2) | 6 h (2/2/2) | 6 h (2/2/2) | 6 h (2/2/2) | 6 h (2/2/2) | 0 h (0/0/0) | 0 h (0/0/0) | 20 | 20 |
| typical | 5 h (2/2/1) | 5 h (2/2/1) | 5 h (2/2/1) | 5 h (2/2/1) | 5 h (2/2/1) | 5 h (2/2/1) | 5 h (2/2/1) | 5 h (2/2/1) | never in this range | never in this range |
| advanced | 2 h (1/1) | 2 h (1/1) | 2 h (1/1) | 2 h (1/1) | 2 h (1/1) | 1 h (1/0) | 0 h (0/0) | 0 h (0/0) | 10 | 20 |
| far-below | 5 h (5) | 5 h (5) | 4 h (4) | 3 h (3) | 1 h (1) | 0 h (0) | 0 h (0) | 0 h (0) | 1 | 10 |

### within_assessment

| Student | 0.1 | 0.4 | 1 | 2 | 5 | 10 | 20 | 50 | Changes at | Rests at |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| struggling | 6 h (0/3/3) | 6 h (0/3/3) | 6 h (0/3/3) | 6 h (0/3/3) | 1 h (0/0/1) | 0 h (0/0/0) | 0 h (0/0/0) | 0 h (0/0/0) | 5 | 10 |
| typical | 5 h (2/2/1) | 5 h (2/2/1) | 5 h (2/2/1) | 5 h (2/2/1) | 5 h (2/2/1) | 5 h (2/2/1) | 5 h (2/2/1) | 5 h (2/2/1) | never in this range | never in this range |
| advanced | 2 h (1/1) | 2 h (1/1) | 2 h (1/1) | 2 h (1/1) | 2 h (1/1) | 1 h (1/0) | 0 h (0/0) | 0 h (0/0) | 10 | 20 |
| far-below | 5 h (5) | 2 h (2) | 0 h (0) | 0 h (0) | 0 h (0) | 0 h (0) | 0 h (0) | 0 h (0) | 0.4 | 1 |

## P(final >= t) for every scenario, course and action

Six values per course, 0 h to 5 h. A course settled by bounds shows 0 or 1 at every hour (no query).

| Scenario | Variant | Course | 0 h | 1 h | 2 h | 3 h | 4 h | 5 h |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| persona-struggling | course_relative | MATH 100 | 0.3523 | 0.3946 | 0.4242 | 0.4411 | 0.4518 | 0.4593 |
| persona-struggling | course_relative | CHEM 121 | 0.6786 | 0.7197 | 0.7485 | 0.7638 | 0.7731 | 0.7795 |
| persona-struggling | course_relative | ECON 101 | 0.6084 | 0.6571 | 0.6835 | 0.6949 | 0.7003 | 0.7040 |
| persona-struggling | within_assessment | MATH 100 | 0.3644 | 0.3691 | 0.3724 | 0.3777 | 0.3822 | 0.3854 |
| persona-struggling | within_assessment | CHEM 121 | 0.7300 | 0.7412 | 0.7490 | 0.7545 | 0.7583 | 0.7609 |
| persona-struggling | within_assessment | ECON 101 | 0.6595 | 0.6747 | 0.6845 | 0.6898 | 0.6922 | 0.6939 |
| persona-typical | course_relative | MATH 200 | 0.6532 | 0.6873 | 0.7059 | 0.7189 | 0.7222 | 0.7222 |
| persona-typical | course_relative | COSC 111 | 0.4494 | 0.4827 | 0.5031 | 0.5173 | 0.5208 | 0.5208 |
| persona-typical | course_relative | MATH 221 | 0.7345 | 0.7688 | 0.7839 | 0.7900 | 0.7921 | 0.7937 |
| persona-typical | within_assessment | MATH 200 | 0.6840 | 0.6963 | 0.7122 | 0.7234 | 0.7261 | 0.7261 |
| persona-typical | within_assessment | COSC 111 | 0.4419 | 0.4545 | 0.4715 | 0.4835 | 0.4864 | 0.4864 |
| persona-typical | within_assessment | MATH 221 | 0.7601 | 0.7750 | 0.7830 | 0.7870 | 0.7884 | 0.7894 |
| persona-advanced | course_relative | MATH 101 | 0.5946 | 0.6273 | 0.6273 | 0.6273 | 0.6273 | 0.6273 |
| persona-advanced | course_relative | ECON 101 | 0.8765 | 0.8944 | 0.8944 | 0.8944 | 0.8944 | 0.8944 |
| persona-advanced | within_assessment | MATH 101 | 0.6714 | 0.7009 | 0.7009 | 0.7009 | 0.7009 | 0.7009 |
| persona-advanced | within_assessment | ECON 101 | 0.9089 | 0.9214 | 0.9214 | 0.9214 | 0.9214 | 0.9214 |
| lambda-struggling-grades | course_relative | MATH 100 | 0.3523 | 0.3946 | 0.4242 | 0.4411 | 0.4518 | 0.4593 |
| lambda-struggling-grades | course_relative | CHEM 121 | 0.6786 | 0.7197 | 0.7485 | 0.7638 | 0.7731 | 0.7795 |
| lambda-struggling-grades | course_relative | ECON 101 | 0.6084 | 0.6571 | 0.6835 | 0.6949 | 0.7003 | 0.7040 |
| lambda-struggling-grades | within_assessment | MATH 100 | 0.3644 | 0.3691 | 0.3724 | 0.3777 | 0.3822 | 0.3854 |
| lambda-struggling-grades | within_assessment | CHEM 121 | 0.7300 | 0.7412 | 0.7490 | 0.7545 | 0.7583 | 0.7609 |
| lambda-struggling-grades | within_assessment | ECON 101 | 0.6595 | 0.6747 | 0.6845 | 0.6898 | 0.6922 | 0.6939 |
| lambda-struggling-balanced | course_relative | MATH 100 | 0.3523 | 0.3946 | 0.4242 | 0.4411 | 0.4518 | 0.4593 |
| lambda-struggling-balanced | course_relative | CHEM 121 | 0.6786 | 0.7197 | 0.7485 | 0.7638 | 0.7731 | 0.7795 |
| lambda-struggling-balanced | course_relative | ECON 101 | 0.6084 | 0.6571 | 0.6835 | 0.6949 | 0.7003 | 0.7040 |
| lambda-struggling-balanced | within_assessment | MATH 100 | 0.3644 | 0.3691 | 0.3724 | 0.3777 | 0.3822 | 0.3854 |
| lambda-struggling-balanced | within_assessment | CHEM 121 | 0.7300 | 0.7412 | 0.7490 | 0.7545 | 0.7583 | 0.7609 |
| lambda-struggling-balanced | within_assessment | ECON 101 | 0.6595 | 0.6747 | 0.6845 | 0.6898 | 0.6922 | 0.6939 |
| lambda-struggling-wellbeing | course_relative | MATH 100 | 0.3523 | 0.3946 | 0.4242 | 0.4411 | 0.4518 | 0.4593 |
| lambda-struggling-wellbeing | course_relative | CHEM 121 | 0.6786 | 0.7197 | 0.7485 | 0.7638 | 0.7731 | 0.7795 |
| lambda-struggling-wellbeing | course_relative | ECON 101 | 0.6084 | 0.6571 | 0.6835 | 0.6949 | 0.7003 | 0.7040 |
| lambda-struggling-wellbeing | within_assessment | MATH 100 | 0.3644 | 0.3691 | 0.3724 | 0.3777 | 0.3822 | 0.3854 |
| lambda-struggling-wellbeing | within_assessment | CHEM 121 | 0.7300 | 0.7412 | 0.7490 | 0.7545 | 0.7583 | 0.7609 |
| lambda-struggling-wellbeing | within_assessment | ECON 101 | 0.6595 | 0.6747 | 0.6845 | 0.6898 | 0.6922 | 0.6939 |
| lambda-typical-grades | course_relative | MATH 200 | 0.6532 | 0.6873 | 0.7059 | 0.7189 | 0.7222 | 0.7222 |
| lambda-typical-grades | course_relative | COSC 111 | 0.4494 | 0.4827 | 0.5031 | 0.5173 | 0.5208 | 0.5208 |
| lambda-typical-grades | course_relative | MATH 221 | 0.7345 | 0.7688 | 0.7839 | 0.7900 | 0.7921 | 0.7937 |
| lambda-typical-grades | within_assessment | MATH 200 | 0.6840 | 0.6963 | 0.7122 | 0.7234 | 0.7261 | 0.7261 |
| lambda-typical-grades | within_assessment | COSC 111 | 0.4419 | 0.4545 | 0.4715 | 0.4835 | 0.4864 | 0.4864 |
| lambda-typical-grades | within_assessment | MATH 221 | 0.7601 | 0.7750 | 0.7830 | 0.7870 | 0.7884 | 0.7894 |
| lambda-typical-balanced | course_relative | MATH 200 | 0.6532 | 0.6873 | 0.7059 | 0.7189 | 0.7222 | 0.7222 |
| lambda-typical-balanced | course_relative | COSC 111 | 0.4494 | 0.4827 | 0.5031 | 0.5173 | 0.5208 | 0.5208 |
| lambda-typical-balanced | course_relative | MATH 221 | 0.7345 | 0.7688 | 0.7839 | 0.7900 | 0.7921 | 0.7937 |
| lambda-typical-balanced | within_assessment | MATH 200 | 0.6840 | 0.6963 | 0.7122 | 0.7234 | 0.7261 | 0.7261 |
| lambda-typical-balanced | within_assessment | COSC 111 | 0.4419 | 0.4545 | 0.4715 | 0.4835 | 0.4864 | 0.4864 |
| lambda-typical-balanced | within_assessment | MATH 221 | 0.7601 | 0.7750 | 0.7830 | 0.7870 | 0.7884 | 0.7894 |
| lambda-typical-wellbeing | course_relative | MATH 200 | 0.6532 | 0.6873 | 0.7059 | 0.7189 | 0.7222 | 0.7222 |
| lambda-typical-wellbeing | course_relative | COSC 111 | 0.4494 | 0.4827 | 0.5031 | 0.5173 | 0.5208 | 0.5208 |
| lambda-typical-wellbeing | course_relative | MATH 221 | 0.7345 | 0.7688 | 0.7839 | 0.7900 | 0.7921 | 0.7937 |
| lambda-typical-wellbeing | within_assessment | MATH 200 | 0.6840 | 0.6963 | 0.7122 | 0.7234 | 0.7261 | 0.7261 |
| lambda-typical-wellbeing | within_assessment | COSC 111 | 0.4419 | 0.4545 | 0.4715 | 0.4835 | 0.4864 | 0.4864 |
| lambda-typical-wellbeing | within_assessment | MATH 221 | 0.7601 | 0.7750 | 0.7830 | 0.7870 | 0.7884 | 0.7894 |
| lambda-advanced-grades | course_relative | MATH 101 | 0.5946 | 0.6273 | 0.6273 | 0.6273 | 0.6273 | 0.6273 |
| lambda-advanced-grades | course_relative | ECON 101 | 0.8765 | 0.8944 | 0.8944 | 0.8944 | 0.8944 | 0.8944 |
| lambda-advanced-grades | within_assessment | MATH 101 | 0.6714 | 0.7009 | 0.7009 | 0.7009 | 0.7009 | 0.7009 |
| lambda-advanced-grades | within_assessment | ECON 101 | 0.9089 | 0.9214 | 0.9214 | 0.9214 | 0.9214 | 0.9214 |
| lambda-advanced-balanced | course_relative | MATH 101 | 0.5946 | 0.6273 | 0.6273 | 0.6273 | 0.6273 | 0.6273 |
| lambda-advanced-balanced | course_relative | ECON 101 | 0.8765 | 0.8944 | 0.8944 | 0.8944 | 0.8944 | 0.8944 |
| lambda-advanced-balanced | within_assessment | MATH 101 | 0.6714 | 0.7009 | 0.7009 | 0.7009 | 0.7009 | 0.7009 |
| lambda-advanced-balanced | within_assessment | ECON 101 | 0.9089 | 0.9214 | 0.9214 | 0.9214 | 0.9214 | 0.9214 |
| lambda-advanced-wellbeing | course_relative | MATH 101 | 0.5946 | 0.6273 | 0.6273 | 0.6273 | 0.6273 | 0.6273 |
| lambda-advanced-wellbeing | course_relative | ECON 101 | 0.8765 | 0.8944 | 0.8944 | 0.8944 | 0.8944 | 0.8944 |
| lambda-advanced-wellbeing | within_assessment | MATH 101 | 0.6714 | 0.7009 | 0.7009 | 0.7009 | 0.7009 | 0.7009 |
| lambda-advanced-wellbeing | within_assessment | ECON 101 | 0.9089 | 0.9214 | 0.9214 | 0.9214 | 0.9214 | 0.9214 |
| difficulty-struggling-easy-all | course_relative | MATH 100 | 0.7314 | 0.7798 | 0.8136 | 0.8242 | 0.8277 | 0.8301 |
| difficulty-struggling-easy-all | course_relative | CHEM 121 | 0.8957 | 0.9214 | 0.9393 | 0.9444 | 0.9457 | 0.9466 |
| difficulty-struggling-easy-all | course_relative | ECON 101 | 0.8747 | 0.9068 | 0.9234 | 0.9266 | 0.9285 | 0.9299 |
| difficulty-struggling-easy-all | within_assessment | MATH 100 | 0.3546 | 0.3597 | 0.3632 | 0.3683 | 0.3726 | 0.3757 |
| difficulty-struggling-easy-all | within_assessment | CHEM 121 | 0.7385 | 0.7496 | 0.7573 | 0.7629 | 0.7669 | 0.7697 |
| difficulty-struggling-easy-all | within_assessment | ECON 101 | 0.6595 | 0.6747 | 0.6842 | 0.6893 | 0.6916 | 0.6932 |
| difficulty-struggling-easy-graded | course_relative | MATH 100 | 0.5828 | 0.6320 | 0.6664 | 0.6794 | 0.6851 | 0.6891 |
| difficulty-struggling-easy-graded | course_relative | CHEM 121 | 0.7224 | 0.7605 | 0.7872 | 0.8002 | 0.8076 | 0.8128 |
| difficulty-struggling-easy-graded | course_relative | ECON 101 | 0.6651 | 0.7106 | 0.7373 | 0.7483 | 0.7548 | 0.7593 |
| difficulty-struggling-easy-graded | within_assessment | MATH 100 | 0.3644 | 0.3691 | 0.3724 | 0.3777 | 0.3822 | 0.3854 |
| difficulty-struggling-easy-graded | within_assessment | CHEM 121 | 0.7300 | 0.7412 | 0.7490 | 0.7545 | 0.7583 | 0.7609 |
| difficulty-struggling-easy-graded | within_assessment | ECON 101 | 0.6617 | 0.6770 | 0.6864 | 0.6916 | 0.6939 | 0.6956 |
| difficulty-struggling-easy-ungraded | course_relative | MATH 100 | 0.4993 | 0.5431 | 0.5738 | 0.5895 | 0.5986 | 0.6051 |
| difficulty-struggling-easy-ungraded | course_relative | CHEM 121 | 0.7587 | 0.7938 | 0.8183 | 0.8308 | 0.8381 | 0.8432 |
| difficulty-struggling-easy-ungraded | course_relative | ECON 101 | 0.7213 | 0.7613 | 0.7827 | 0.7916 | 0.7958 | 0.7987 |
| difficulty-struggling-easy-ungraded | within_assessment | MATH 100 | 0.3546 | 0.3597 | 0.3632 | 0.3683 | 0.3726 | 0.3757 |
| difficulty-struggling-easy-ungraded | within_assessment | CHEM 121 | 0.7385 | 0.7496 | 0.7573 | 0.7629 | 0.7669 | 0.7697 |
| difficulty-struggling-easy-ungraded | within_assessment | ECON 101 | 0.6576 | 0.6728 | 0.6826 | 0.6878 | 0.6902 | 0.6919 |
| difficulty-struggling-hard-all | course_relative | MATH 100 | 0.2148 | 0.2643 | 0.2989 | 0.3208 | 0.3355 | 0.3458 |
| difficulty-struggling-hard-all | course_relative | CHEM 121 | 0.4106 | 0.4850 | 0.5371 | 0.5667 | 0.5852 | 0.5982 |
| difficulty-struggling-hard-all | course_relative | ECON 101 | 0.4390 | 0.5075 | 0.5426 | 0.5579 | 0.5640 | 0.5684 |
| difficulty-struggling-hard-all | within_assessment | MATH 100 | 0.3705 | 0.3750 | 0.3782 | 0.3835 | 0.3882 | 0.3915 |
| difficulty-struggling-hard-all | within_assessment | CHEM 121 | 0.7259 | 0.7372 | 0.7451 | 0.7504 | 0.7542 | 0.7568 |
| difficulty-struggling-hard-all | within_assessment | ECON 101 | 0.6616 | 0.6768 | 0.6867 | 0.6919 | 0.6943 | 0.6959 |
| difficulty-struggling-hard-graded | course_relative | MATH 100 | 0.2622 | 0.3101 | 0.3437 | 0.3646 | 0.3783 | 0.3879 |
| difficulty-struggling-hard-graded | course_relative | CHEM 121 | 0.5002 | 0.5675 | 0.6146 | 0.6408 | 0.6571 | 0.6685 |
| difficulty-struggling-hard-graded | course_relative | ECON 101 | 0.5147 | 0.5770 | 0.6088 | 0.6225 | 0.6280 | 0.6319 |
| difficulty-struggling-hard-graded | within_assessment | MATH 100 | 0.3644 | 0.3691 | 0.3724 | 0.3777 | 0.3822 | 0.3854 |
| difficulty-struggling-hard-graded | within_assessment | CHEM 121 | 0.7300 | 0.7412 | 0.7490 | 0.7545 | 0.7583 | 0.7609 |
| difficulty-struggling-hard-graded | within_assessment | ECON 101 | 0.6608 | 0.6760 | 0.6859 | 0.6912 | 0.6935 | 0.6951 |
| difficulty-struggling-hard-ungraded | course_relative | MATH 100 | 0.2928 | 0.3372 | 0.3683 | 0.3867 | 0.3987 | 0.4070 |
| difficulty-struggling-hard-ungraded | course_relative | CHEM 121 | 0.4560 | 0.5244 | 0.5723 | 0.5991 | 0.6159 | 0.6276 |
| difficulty-struggling-hard-ungraded | course_relative | ECON 101 | 0.4478 | 0.5147 | 0.5515 | 0.5683 | 0.5762 | 0.5818 |
| difficulty-struggling-hard-ungraded | within_assessment | MATH 100 | 0.3705 | 0.3750 | 0.3782 | 0.3835 | 0.3882 | 0.3915 |
| difficulty-struggling-hard-ungraded | within_assessment | CHEM 121 | 0.7259 | 0.7372 | 0.7451 | 0.7504 | 0.7542 | 0.7568 |
| difficulty-struggling-hard-ungraded | within_assessment | ECON 101 | 0.6606 | 0.6758 | 0.6855 | 0.6909 | 0.6933 | 0.6950 |
| difficulty-typical-easy-all | course_relative | MATH 200 | 0.8740 | 0.8916 | 0.8980 | 0.9025 | 0.9036 | 0.9036 |
| difficulty-typical-easy-all | course_relative | COSC 111 | 0.7650 | 0.7909 | 0.7952 | 0.7983 | 0.7991 | 0.7991 |
| difficulty-typical-easy-all | course_relative | MATH 221 | 0.9088 | 0.9267 | 0.9344 | 0.9362 | 0.9369 | 0.9375 |
| difficulty-typical-easy-all | within_assessment | MATH 200 | 0.6656 | 0.6779 | 0.6943 | 0.7057 | 0.7085 | 0.7085 |
| difficulty-typical-easy-all | within_assessment | COSC 111 | 0.4473 | 0.4600 | 0.4774 | 0.4895 | 0.4925 | 0.4925 |
| difficulty-typical-easy-all | within_assessment | MATH 221 | 0.7561 | 0.7715 | 0.7791 | 0.7830 | 0.7842 | 0.7851 |
| difficulty-typical-easy-graded | course_relative | MATH 200 | 0.8454 | 0.8658 | 0.8724 | 0.8770 | 0.8781 | 0.8781 |
| difficulty-typical-easy-graded | course_relative | COSC 111 | 0.6580 | 0.6862 | 0.6954 | 0.7018 | 0.7034 | 0.7034 |
| difficulty-typical-easy-graded | course_relative | MATH 221 | 0.7337 | 0.7692 | 0.7869 | 0.7943 | 0.7975 | 0.7997 |
| difficulty-typical-easy-graded | within_assessment | MATH 200 | 0.6840 | 0.6963 | 0.7122 | 0.7234 | 0.7261 | 0.7261 |
| difficulty-typical-easy-graded | within_assessment | COSC 111 | 0.4419 | 0.4545 | 0.4715 | 0.4835 | 0.4864 | 0.4864 |
| difficulty-typical-easy-graded | within_assessment | MATH 221 | 0.7621 | 0.7772 | 0.7847 | 0.7885 | 0.7898 | 0.7906 |
| difficulty-typical-easy-ungraded | course_relative | MATH 200 | 0.7178 | 0.7504 | 0.7668 | 0.7782 | 0.7810 | 0.7810 |
| difficulty-typical-easy-ungraded | course_relative | COSC 111 | 0.5362 | 0.5688 | 0.5863 | 0.5986 | 0.6016 | 0.6016 |
| difficulty-typical-easy-ungraded | course_relative | MATH 221 | 0.9105 | 0.9260 | 0.9321 | 0.9336 | 0.9341 | 0.9345 |
| difficulty-typical-easy-ungraded | within_assessment | MATH 200 | 0.6656 | 0.6779 | 0.6943 | 0.7057 | 0.7085 | 0.7085 |
| difficulty-typical-easy-ungraded | within_assessment | COSC 111 | 0.4473 | 0.4600 | 0.4774 | 0.4895 | 0.4925 | 0.4925 |
| difficulty-typical-easy-ungraded | within_assessment | MATH 221 | 0.7545 | 0.7697 | 0.7778 | 0.7819 | 0.7833 | 0.7843 |
| difficulty-typical-hard-all | course_relative | MATH 200 | 0.4565 | 0.5109 | 0.5442 | 0.5675 | 0.5732 | 0.5732 |
| difficulty-typical-hard-all | course_relative | COSC 111 | 0.2497 | 0.2856 | 0.3111 | 0.3289 | 0.3333 | 0.3333 |
| difficulty-typical-hard-all | course_relative | MATH 221 | 0.5507 | 0.6130 | 0.6366 | 0.6454 | 0.6475 | 0.6490 |
| difficulty-typical-hard-all | within_assessment | MATH 200 | 0.6861 | 0.6983 | 0.7142 | 0.7253 | 0.7281 | 0.7281 |
| difficulty-typical-hard-all | within_assessment | COSC 111 | 0.4398 | 0.4522 | 0.4692 | 0.4810 | 0.4839 | 0.4839 |
| difficulty-typical-hard-all | within_assessment | MATH 221 | 0.7618 | 0.7769 | 0.7848 | 0.7887 | 0.7899 | 0.7907 |
| difficulty-typical-hard-graded | course_relative | MATH 200 | 0.4774 | 0.5327 | 0.5663 | 0.5897 | 0.5955 | 0.5955 |
| difficulty-typical-hard-graded | course_relative | COSC 111 | 0.3061 | 0.3419 | 0.3666 | 0.3838 | 0.3881 | 0.3881 |
| difficulty-typical-hard-graded | course_relative | MATH 221 | 0.7312 | 0.7658 | 0.7790 | 0.7840 | 0.7851 | 0.7860 |
| difficulty-typical-hard-graded | within_assessment | MATH 200 | 0.6840 | 0.6963 | 0.7122 | 0.7234 | 0.7261 | 0.7261 |
| difficulty-typical-hard-graded | within_assessment | COSC 111 | 0.4419 | 0.4545 | 0.4715 | 0.4835 | 0.4864 | 0.4864 |
| difficulty-typical-hard-graded | within_assessment | MATH 221 | 0.7615 | 0.7766 | 0.7846 | 0.7884 | 0.7896 | 0.7905 |
| difficulty-typical-hard-ungraded | course_relative | MATH 200 | 0.6281 | 0.6635 | 0.6834 | 0.6973 | 0.7007 | 0.7007 |
| difficulty-typical-hard-ungraded | course_relative | COSC 111 | 0.3594 | 0.3932 | 0.4152 | 0.4306 | 0.4344 | 0.4344 |
| difficulty-typical-hard-ungraded | course_relative | MATH 221 | 0.5326 | 0.5978 | 0.6264 | 0.6380 | 0.6420 | 0.6449 |
| difficulty-typical-hard-ungraded | within_assessment | MATH 200 | 0.6861 | 0.6983 | 0.7142 | 0.7253 | 0.7281 | 0.7281 |
| difficulty-typical-hard-ungraded | within_assessment | COSC 111 | 0.4398 | 0.4522 | 0.4692 | 0.4810 | 0.4839 | 0.4839 |
| difficulty-typical-hard-ungraded | within_assessment | MATH 221 | 0.7603 | 0.7752 | 0.7832 | 0.7872 | 0.7886 | 0.7896 |
| difficulty-advanced-easy-all | course_relative | MATH 101 | 0.8447 | 0.8624 | 0.8624 | 0.8624 | 0.8624 | 0.8624 |
| difficulty-advanced-easy-all | course_relative | ECON 101 | 0.9723 | 0.9775 | 0.9775 | 0.9775 | 0.9775 | 0.9775 |
| difficulty-advanced-easy-all | within_assessment | MATH 101 | 0.6525 | 0.6818 | 0.6818 | 0.6818 | 0.6818 | 0.6818 |
| difficulty-advanced-easy-all | within_assessment | ECON 101 | 0.9099 | 0.9223 | 0.9223 | 0.9223 | 0.9223 | 0.9223 |
| difficulty-advanced-easy-graded | course_relative | MATH 101 | 0.7513 | 0.7710 | 0.7710 | 0.7710 | 0.7710 | 0.7710 |
| difficulty-advanced-easy-graded | course_relative | ECON 101 | 0.9458 | 0.9535 | 0.9535 | 0.9535 | 0.9535 | 0.9535 |
| difficulty-advanced-easy-graded | within_assessment | MATH 101 | 0.6714 | 0.7009 | 0.7009 | 0.7009 | 0.7009 | 0.7009 |
| difficulty-advanced-easy-graded | within_assessment | ECON 101 | 0.9089 | 0.9214 | 0.9214 | 0.9214 | 0.9214 | 0.9214 |
| difficulty-advanced-easy-ungraded | course_relative | MATH 101 | 0.6889 | 0.7181 | 0.7181 | 0.7181 | 0.7181 | 0.7181 |
| difficulty-advanced-easy-ungraded | course_relative | ECON 101 | 0.9139 | 0.9271 | 0.9271 | 0.9271 | 0.9271 | 0.9271 |
| difficulty-advanced-easy-ungraded | within_assessment | MATH 101 | 0.6525 | 0.6818 | 0.6818 | 0.6818 | 0.6818 | 0.6818 |
| difficulty-advanced-easy-ungraded | within_assessment | ECON 101 | 0.9099 | 0.9223 | 0.9223 | 0.9223 | 0.9223 | 0.9223 |
| difficulty-advanced-hard-all | course_relative | MATH 101 | 0.4392 | 0.4886 | 0.4886 | 0.4886 | 0.4886 | 0.4886 |
| difficulty-advanced-hard-all | course_relative | ECON 101 | 0.7793 | 0.8193 | 0.8193 | 0.8193 | 0.8193 | 0.8193 |
| difficulty-advanced-hard-all | within_assessment | MATH 101 | 0.6747 | 0.7043 | 0.7043 | 0.7043 | 0.7043 | 0.7043 |
| difficulty-advanced-hard-all | within_assessment | ECON 101 | 0.9088 | 0.9213 | 0.9213 | 0.9213 | 0.9213 | 0.9213 |
| difficulty-advanced-hard-graded | course_relative | MATH 101 | 0.4835 | 0.5364 | 0.5364 | 0.5364 | 0.5364 | 0.5364 |
| difficulty-advanced-hard-graded | course_relative | ECON 101 | 0.8067 | 0.8454 | 0.8454 | 0.8454 | 0.8454 | 0.8454 |
| difficulty-advanced-hard-graded | within_assessment | MATH 101 | 0.6714 | 0.7009 | 0.7009 | 0.7009 | 0.7009 | 0.7009 |
| difficulty-advanced-hard-graded | within_assessment | ECON 101 | 0.9089 | 0.9214 | 0.9214 | 0.9214 | 0.9214 | 0.9214 |
| difficulty-advanced-hard-ungraded | course_relative | MATH 101 | 0.5397 | 0.5746 | 0.5746 | 0.5746 | 0.5746 | 0.5746 |
| difficulty-advanced-hard-ungraded | course_relative | ECON 101 | 0.8430 | 0.8665 | 0.8665 | 0.8665 | 0.8665 | 0.8665 |
| difficulty-advanced-hard-ungraded | within_assessment | MATH 101 | 0.6747 | 0.7043 | 0.7043 | 0.7043 | 0.7043 | 0.7043 |
| difficulty-advanced-hard-ungraded | within_assessment | ECON 101 | 0.9088 | 0.9213 | 0.9213 | 0.9213 | 0.9213 | 0.9213 |
| days-left-struggling-gt7 | course_relative | MATH 100 | 0.3523 | 0.4030 | 0.4364 | 0.4547 | 0.4676 | 0.4765 |
| days-left-struggling-gt7 | within_assessment | MATH 100 | 0.3644 | 0.3701 | 0.3757 | 0.3835 | 0.3890 | 0.3928 |
| days-left-struggling-d3_7 | course_relative | MATH 100 | 0.3523 | 0.3946 | 0.4242 | 0.4411 | 0.4518 | 0.4593 |
| days-left-struggling-d3_7 | within_assessment | MATH 100 | 0.3644 | 0.3691 | 0.3724 | 0.3777 | 0.3822 | 0.3854 |
| days-left-struggling-le2 | course_relative | MATH 100 | 0.3523 | 0.3777 | 0.3954 | 0.4079 | 0.4166 | 0.4227 |
| days-left-struggling-le2 | within_assessment | MATH 100 | 0.3644 | 0.3672 | 0.3692 | 0.3706 | 0.3716 | 0.3722 |
| days-left-typical-gt7 | course_relative | MATH 200 | 0.6532 | 0.6926 | 0.7150 | 0.7222 | 0.7222 | 0.7222 |
| days-left-typical-gt7 | within_assessment | MATH 200 | 0.6840 | 0.7008 | 0.7200 | 0.7261 | 0.7261 | 0.7261 |
| days-left-typical-d3_7 | course_relative | MATH 200 | 0.6532 | 0.6873 | 0.7059 | 0.7189 | 0.7222 | 0.7222 |
| days-left-typical-d3_7 | within_assessment | MATH 200 | 0.6840 | 0.6963 | 0.7122 | 0.7234 | 0.7261 | 0.7261 |
| days-left-typical-le2 | course_relative | MATH 200 | 0.6532 | 0.6766 | 0.6878 | 0.6956 | 0.7011 | 0.7049 |
| days-left-typical-le2 | within_assessment | MATH 200 | 0.6840 | 0.6872 | 0.6967 | 0.7034 | 0.7081 | 0.7114 |
| days-left-advanced-gt7 | course_relative | MATH 101 | 0.5946 | 0.6273 | 0.6273 | 0.6273 | 0.6273 | 0.6273 |
| days-left-advanced-gt7 | within_assessment | MATH 101 | 0.6714 | 0.7009 | 0.7009 | 0.7009 | 0.7009 | 0.7009 |
| days-left-advanced-d3_7 | course_relative | MATH 101 | 0.5946 | 0.6273 | 0.6273 | 0.6273 | 0.6273 | 0.6273 |
| days-left-advanced-d3_7 | within_assessment | MATH 101 | 0.6714 | 0.7009 | 0.7009 | 0.7009 | 0.7009 | 0.7009 |
| days-left-advanced-le2 | course_relative | MATH 101 | 0.5946 | 0.6158 | 0.6273 | 0.6273 | 0.6273 | 0.6273 |
| days-left-advanced-le2 | within_assessment | MATH 101 | 0.6714 | 0.6906 | 0.7009 | 0.7009 | 0.7009 | 0.7009 |
| far-below-grades | course_relative | MATH 100 | 0.0843 | 0.1005 | 0.1118 | 0.1179 | 0.1216 | 0.1241 |
| far-below-grades | within_assessment | MATH 100 | 0.0403 | 0.0420 | 0.0431 | 0.0439 | 0.0445 | 0.0448 |
| far-below-balanced | course_relative | MATH 100 | 0.0843 | 0.1005 | 0.1118 | 0.1179 | 0.1216 | 0.1241 |
| far-below-balanced | within_assessment | MATH 100 | 0.0403 | 0.0420 | 0.0431 | 0.0439 | 0.0445 | 0.0448 |
| far-below-wellbeing | course_relative | MATH 100 | 0.0843 | 0.1005 | 0.1118 | 0.1179 | 0.1216 | 0.1241 |
| far-below-wellbeing | within_assessment | MATH 100 | 0.0403 | 0.0420 | 0.0431 | 0.0439 | 0.0445 | 0.0448 |
| unreachable-in-network-grades | course_relative | MATH 100 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| unreachable-in-network-grades | within_assessment | MATH 100 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| unreachable-in-network-wellbeing | course_relative | MATH 100 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| unreachable-in-network-wellbeing | within_assessment | MATH 100 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| multi-course-mixed | course_relative | MATH 101 | 0.5946 | 0.6273 | 0.6273 | 0.6273 | 0.6273 | 0.6273 |
| multi-course-mixed | course_relative | MATH 200 | 0.6532 | 0.6873 | 0.7059 | 0.7189 | 0.7222 | 0.7222 |
| multi-course-mixed | course_relative | CHEM 121 | 0.6786 | 0.7197 | 0.7485 | 0.7638 | 0.7731 | 0.7795 |
| multi-course-mixed | within_assessment | MATH 101 | 0.6714 | 0.7009 | 0.7009 | 0.7009 | 0.7009 | 0.7009 |
| multi-course-mixed | within_assessment | MATH 200 | 0.6840 | 0.6963 | 0.7122 | 0.7234 | 0.7261 | 0.7261 |
| multi-course-mixed | within_assessment | CHEM 121 | 0.7300 | 0.7412 | 0.7490 | 0.7545 | 0.7583 | 0.7609 |
| rest-day | course_relative | ECON 101 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 |
| rest-day | course_relative | MATH 101 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| rest-day | within_assessment | ECON 101 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 |
| rest-day | within_assessment | MATH 101 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
