# Inference task and query variables

> Spec: "identify the inference task and which variable(s) you query (be sure to document this)" and "use a built-in inference algorithm to make your query".

The planner asks two questions for every course c and every action a (the hours of study for that course on the planned day): the chance that the course's final grade reaches the student's target t, P(Final % ≥ t | evidence, hours = a), from the grade network; and the expected stress tomorrow, E[Stress next | evidence, hours = a], from the stress network. The query variables are **Final %** (node #12) and **Stress next** (node #18). Both queries are answered exactly with pgmpy's `VariableElimination`. The planner's TypeScript port is held to pgmpy by golden vectors. Node numbers refer to the node tables in [network.md](network.md).

## The inference task

Let e_c be the evidence for course c, e_s the evidence for the stress network, a ∈ A = {0, 1, 2, 3, 4, 5} the hours for one course, and h the day's total hours over all planned courses. The task is to compute, for every course and every action,

```latex
p_c(a) = P(\text{Final \%} \ge t_c \mid e_c, \ \text{Study hours} = a)
```

and, for every total h the plan can reach,

```latex
S(h) = \mathbb{E}[\tilde s(\text{Stress next}) \mid e_s, \ \text{Study hours} = \min(h, 5)], \qquad \tilde s(\text{low}, \text{med}, \text{high}) = (0, 0.5, 1)
```

t_c is the student's grade target for course c (any UBC letter boundary from 50 to 90; default 72). The weights 0, 0.5 and 1 turn the three stress states into a number between 0 and 1; they are an assumed number with a sensitivity check ([limitations.md](limitations.md)). For one course on its own, the task is exactly the spec's pair P(Final % ≥ t | evidence, hours = a) and E[Stress next | evidence, hours = a].

Study hours (#4) is never queried. It is a root node that the decision layer sets as evidence to each action in turn ([actions-and-utility.md](actions-and-utility.md)).

## Query variables

| Query variable | Network | States | What is returned | How the planner uses it |
| --- | --- | --- | --- | --- |
| Final % (#12) | Grade network, one per course | 11 UBC Grades bins: `<50`, `50-54`, `55-59`, `60-63`, `64-67`, `68-71`, `72-75`, `76-79`, `80-84`, `85-89`, `90-100` | The 11-bin posterior; `p_at_least` sums the bins at or above t and spreads the bin that contains t uniformly | The reward term p_c(a) |
| Stress next (#18) | Stress network, one per day | `low`, `med`, `high` | The 3-state posterior; S = 0·P(low) + 0.5·P(med) + 1·P(high) | The cost term S(h) |

**Why these two.** The spec asks for a utility that "balances exam success against student stress". Final % is the node that measures exam success in the unit the student cares about: it combines the predicted exam mark with the coursework already earned, using the exam's weight w from the syllabus. A target t turns it into one number between 0 and 1. Stress next is tomorrow's stress, the first day on which tonight's choice of hours can change stress. Stress now (#16) is today's stress and cannot be changed by the plan. No other node is queried. The intermediate nodes (mastery, preparation, exam standing, exam %) are summed out.

Stress never changes P(grade): no edge joins the two networks, and the only nodes they share, Days left (#3) and Study hours (#4), are always in the evidence. Every path between the networks passes through one of them as a fork, so the networks are d-separated given the evidence (Koller & Friedman 2009).

## Evidence sets

| Query | Always in the evidence | When available |
| --- | --- | --- |
| Grade (per course) | Days left, Study hours (the action), Coursework % | Course difficulty (when the course is in the UBC Grades file); Mastery Mᵢ for graded modules; Difficulty Dᵢ for graded modules whose class statistics Canvas shows; Study so far (the model takes it as evidence when given; the extension supplies it from the student's override or the study timer, see below) |
| Stress (per day) | Days left (the nearest exam), Study hours (the day's total, capped at 5), Load now, Base load tomorrow | Stress now (a tap the student made today: the popup offers low, med or high for today's stress, stores the tap on the device with its local date, and the popup's plan, Plan today and the nightly plan all take a tap dated today as evidence; without one, Stress now is not observed and is inferred from Load now) |

Each piece of evidence comes from Canvas (GET requests only) or the student's own input; for Study so far the extension uses the first of three sources that applies: the level the student set by hand (until their next timer session for that course, or until they clear it); else the timer, which gives study days per week over the course's counting period (since its last exam, else its start, else the day the timer was first used), cut into low, med and high at the cut points in `cpts-v3.json`; else none, and the node is inferred (this includes a course whose timer sessions all predate its counting period, which is unobserved, not low). The popup's plan, Plan today and the nightly plan all read it through one function (`extension/src/planner/studySoFar.ts`). An unobserved node is summed out. When Study so far is unobserved, graded modules' mastery updates it backward through table #6, and the updated Study so far predicts the mastery of the modules not yet graded. This is how the planner works for a student who never logs study time.

## Algorithm

**pgmpy `VariableElimination`, exact.** The networks are built from `priors/tables/cpts-v3.json` in `eval/bsp_eval/network_v3.py`:

| Function | What it does |
| --- | --- |
| `build_grade_network(cpts, K, w, coverage=None, course=None)` | One grade network per course, with that course's number of modules K, coverage weights, exam weight w and linking table |
| `build_stress_network(cpts)` | The stress network |
| `query_final(model, evidence, hours)` | The 11-bin posterior of Final % with Study hours set to `hours` |
| `p_final_at_least(model, evidence, hours, t)` | P(Final % ≥ t) from that posterior |
| `query_stress(model, evidence, hours)`, `expected_stress_next(model, evidence, hours)` | The 3-state posterior of Stress next, and its weighted mean |
| `stress_curve(model, evidence, max_hours)` | S(h) for every total from 0 to `max_hours` |

No probability is typed into `eval/`. Every table comes from `cpts-v3.json` or from the generators of the hand-built and deterministic tables. Written out, the grade query is

```latex
P(F \mid e, a) \propto \sum P(C)\, P(S)\, \prod_{i=1}^{K} P(D_i \mid C)\, P(M_i \mid S, D_i)\; P(\bar D \mid D_1, \dots, D_K)\; P(\bar M \mid M_1, \dots, M_K)\; P(\text{Prep} \mid S, a, \text{days})\; P(X \mid \bar M, \text{Prep}, \bar D)\; P(E \mid X)\; P(F \mid cw, E; w)
```

with the sum over every unobserved node. C is Course difficulty (#1), S Study so far (#2), Dᵢ and Mᵢ the difficulty and mastery of module i (#5, #6), D̄ Exam difficulty (#8), M̄ Overall mastery (#9), Prep Preparation (#7), X Exam standing (#10), E Exam % (#11), F Final % (#12), cw the observed Coursework % (#13) and w the exam's weight. The stress query is

```latex
P(S' \mid e, h) = \sum_{s,\, l'} P(s \mid \text{load now})\; P(l' \mid \text{base load}, \min(h, 5), \text{days})\; P(S' \mid s, l')
```

with s the Stress now state (#16), l' the Load tomorrow state (#17) and S' Stress next (#18). When the student has tapped a stress level today, s is fixed at it instead of summed; without a tap, s is summed with weight P(s | load now). The tap enters only this query, so it changes E[stress next] and never P(final ≥ t).

**Bounds come before inference.** If arithmetic on the graded coursework already settles the target (out of reach even with full marks on everything left, or met even with zero on everything left), the course gets P = 0 or 1 for every action, with the reason shown, and is not queried.

## The TypeScript port and the golden vectors

The Chrome extension runs the same queries in `extension/src/model/v3/infer.ts` (`queryFinal`, `pFinalAtLeast`, `queryStress`, `expectedStressNext`). It is exact, but it does not enumerate the 3^(2K) joint states of the module nodes. Given Course difficulty and Study so far the K modules are independent, so the distributions of the level sums behind Exam difficulty and Overall mastery are built by convolution and the rest of the chain is a short sum. It reads the learned and linking tables from `cpts-v3.json` as published and never re-estimates them. It regenerates the hand-built and deterministic tables from constants that mirror `priors/bsp_priors/constants_v3.py`, and a test compares every constant with the JSON.

**How it is held to pgmpy.**

- `eval/make_fixtures_v3.py` writes `shared/fixtures/inference-v3.json` from pgmpy. It holds 58 grade vectors (source: shared/fixtures/README.md) and 108 stress vectors (source: shared/fixtures/README.md). The grade vectors cover K = 3, 4 and 6; all, some and no modules graded; module difficulty observed and unobserved; Study so far observed and unobserved; every Days left state; coverage weights given and absent; a course's own linking table and the pooled one. Each records the Final % distribution and P(final ≥ t) at all six hours values. The stress vectors cover every combination of Days left, Load now and Base load tomorrow, with no tap and with each tap, at total hours 0 to 6.
- `extension/src/model/v3/infer.test.ts` checks every grade vector at every hours value, and every stress vector at every total, against the TypeScript result. The tolerance is 1e-9 (source: shared/fixtures/README.md), on every bin of the distributions and on P(final ≥ t) and E[stress next].
- `eval/tests/test_fixtures_v3.py` regenerates the file from pgmpy and fails on any difference beyond 1e-12 (source: shared/fixtures/README.md). The file records a hash of the tables it was built from, so a stale copy is detected when `cpts-v3.json` changes.
- The decision layer has its own vectors: `shared/fixtures/decision-v3.json`, 74 cases (source: shared/fixtures/README.md), which the Python and TypeScript solvers must match exactly in their plans and within 1e-9 in their expected utility.

These tests run in CI on every pull request. What they verify is that the port computes the same numbers as pgmpy on these vectors. They do not verify that the numbers are good predictions; the held-out evaluation in [learning.md](learning.md) addresses that.

## Multi-course days: the stress query

The stress cost depends on the day's total hours h = Σ h_c, but Study hours has states 0 to 5. The stress query therefore uses min(h, 5). With the assumed θ = 0.2 this is exact whenever the cram factor is at least 1 (the nearest exam 7 days away or less), because the chance that study raises tomorrow's load already reaches 1 at 5 hours. When every exam is more than 7 days away it understates the cost of hours beyond 5. Days left in the stress query is the nearest dated exam across all courses, planned or not (issue #218, Q34), whatever hours each course receives, so S(h) is one curve for the whole day. Whether the cram factor should follow each course's own Days left is a question for the project owner (issue #218, Q5).
