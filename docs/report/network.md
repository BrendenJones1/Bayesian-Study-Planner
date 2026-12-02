# The Bayesian network

> Spec: "Basically do the 1-person option but with an expanded network that includes additional observable variables and associated data to learn the CPTs in the network." The network "considers variables like concept difficulty, current stress level, and days remaining until the exam".

The model is two discrete Bayesian networks that share two root nodes. The **grade network** (nodes #1 to #13) predicts a course's final grade; the **stress network** (nodes #14 to #18) predicts tomorrow's stress. Concept difficulty is Difficulty Dᵢ (#5), one node per module on the exam; current stress is Stress now (#16); days remaining is Days left (#3). The networks hold only random variables. The action, the utility and the plan search sit outside them, in a decision layer ([actions-and-utility.md](actions-and-utility.md)). For an exam covering K = 3 modules the two networks have 22 random variables.

## Diagram

The same diagram is in the README and in `docs/design-v3.md`; a test checks that the three copies are identical.

```mermaid
flowchart TD
  subgraph SHARED["Shared roots, always known"]
    n3["3 Days left"]
    n4["4 Study hours"]:::hand
  end
  subgraph GRADE["Grade network"]
    n1["1 Course difficulty"]
    n2["2 Study so far"]
    n13["13 Coursework %"]
    subgraph PLATE["per module, i = 1…K (3 to 8)"]
      n5["5 Difficulty D_i"]:::learned
      n6["6 Mastery M_i"]:::learned
    end
    n7["7 Preparation"]:::hand
    n8["8 Exam difficulty"]:::det
    n9["9 Overall mastery"]:::det
    n10["10 Exam standing"]:::learned
    n11["11 Exam %"]:::linking
    n12["12 Final % (query)"]:::detQuery
  end
  subgraph STRESS["Stress network"]
    n14["14 Load now"]
    n15["15 Base load tomorrow"]
    n16["16 Stress now"]:::learned
    n17["17 Load tomorrow"]:::hand
    n18["18 Stress next (query)"]:::learnedQuery
  end
  n1 --> n5
  n2 --> n6
  n5 --> n6
  n2 --> n7
  n4 --> n7
  n3 --> n7
  n5 --> n8
  n6 --> n9
  n9 --> n10
  n7 --> n10
  n8 --> n10
  n10 --> n11
  n13 --> n12
  n11 --> n12
  n14 --> n16
  n15 --> n17
  n4 --> n17
  n3 --> n17
  n16 --> n18
  n17 --> n18
  classDef learned fill:#cfe8ff,stroke:#1f6feb,color:#111111
  classDef linking fill:#e5d4ff,stroke:#8250df,color:#111111
  classDef hand fill:#fff1c2,stroke:#9a6700,color:#111111
  classDef det fill:#e6e6e6,stroke:#57606a,color:#111111
  classDef learnedQuery fill:#cfe8ff,stroke:#cf222e,stroke-width:4px,color:#111111
  classDef detQuery fill:#e6e6e6,stroke:#cf222e,stroke-width:4px,color:#111111
```

Legend: blue = learned from data (#5, #6, #10, #16, #18); purple = linking table (#11); yellow = hand-built (#4, #7, #17); grey = deterministic (#8, #9, #12); unshaded = root with a prior (#3, #13, #14 and #15 are always observed; #1 and #2 may be unobserved); thick red border = query variable (Final %, Stress next).

## Grade network

States are listed in index order. For difficulty, `hard` is the highest level.

| # | Node | States | Parents | Table | Evidence in use |
| --- | --- | --- | --- | --- | --- |
| 1 | Course difficulty | `easy`, `med`, `hard` | — | Prior counted from OULAD | Observed: the course's historical average against its department's, UBC Grades 2021 to 2025. Unobserved for a course not in the file |
| 2 | Study so far | `low`, `med`, `high` | — | Prior counted from OULAD | Evidence order is override, then study timer (study days per week over the counting period, cut at the points in `cpts-v3.json`), then inferred from graded modules. The popup, Plan today and the nightly plan all supply it |
| 3 | Days left | `le2`, `d3_7`, `gt7` | — | Uniform prior, unused | Always observed, from the exam date |
| 4 | Study hours | `0`, `1`, `2`, `3`, `4`, `5` | — | Hand-built uniform prior, unused | Always set by the decision layer, to each action in turn |
| 5 | Difficulty Dᵢ | `easy`, `med`, `hard` | #1 | **Learned, OULAD** | Observed when module i has a graded item with visible class statistics (class mean against course mean, ±5 points); otherwise predicted from #1 |
| 6 | Mastery Mᵢ | `low`, `med`, `high` | #2, #5 | **Learned, OULAD** (one shared table; each score ranked among all the non-exam scores of its presentation, so a hard module lowers mastery) | Observed: the third of the student's module score ranked against the whole course's score distribution, approximated from each graded item's Canvas statistics; predicted when not graded or when the statistics are hidden |
| 7 | Preparation | `low`, `med`, `high` | #2, #4, #3 | Hand-built rule: rises with study so far and hours, each extra hour adds less, more benefit with more days left | Never observed |
| 8 | Exam difficulty | `easy`, `med`, `hard` | D₁ … D_K | Deterministic: mean of the levels, rounded half up | Never observed |
| 9 | Overall mastery | `low`, `med`, `high` | M₁ … M_K | Deterministic: coverage-weighted mean of the levels, rounded half up | Never observed |
| 10 | Exam standing | deciles `1` … `10` | #9, #7, #8 | **Learned, OULAD** (every assessment as an exam proxy, all 27 parent combinations, so Exam difficulty matters) | Never observed |
| 11 | Exam % | 11 UBC Grades bins, `<50` … `90-100` | #10 | **Linking table**, UBC Grades, smoothed | Never observed |
| 12 | Final % | the same 11 bins | #13, #11 (and the constant w) | Deterministic: (1 − w)·coursework + w·exam | **Query variable**: P(final ≥ t) |
| 13 | Coursework % | the same 11 bins | — | Uniform prior, unused | Observed from Canvas |

Constants, not nodes: the exam's weight w in the final grade, the coverage weights of the K modules, and the course's linking table. Coursework % feeds only Final %, so a module score is never counted twice.

The causal story the grade network follows: a course's difficulty shapes each module's difficulty; module difficulty and the student's study so far shape mastery of each module; overall mastery, preparation for the exam and the exam's difficulty shape the student's standing in the class on the exam; standing maps to an exam percent in this course; and the exam percent and coursework make the final grade.

## Stress network

| # | Node | States | Parents | Table | Evidence in use |
| --- | --- | --- | --- | --- | --- |
| 14 | Load now | `low`, `med`, `high` | — | Uniform prior, unused | Always observed: deadlines in [today, today + W − 1], local days: dated Canvas items worth points, and exams from a Canvas assignment, a Canvas calendar event or manual entry, each exam once; 0 is low, 1 is med, 2 or more is high |
| 15 | Base load tomorrow | `low`, `med`, `high` | — | Uniform prior, unused | Always observed: the same window shifted one day |
| 16 | Stress now | `low`, `med`, `high` | #14 | **Learned, StudentLife** | Set as evidence when the student has tapped a level today (the popup stores the tap locally with its local date, and the popup's plan, Plan today and the nightly plan read it); otherwise inferred from Load now through the table. It enters only the stress query, so it never changes P(final ≥ t) |
| 17 | Load tomorrow | `low`, `med`, `high` | #15, #4, #3 | Hand-built: study moves the load up one level with chance min(1, θ·hours·cram) | Never observed |
| 18 | Stress next | `low`, `med`, `high` | #16, #17 | **Learned, StudentLife** | **Query variable**: E[stress next] |

W is the deadline window, 3 days by default. θ = 0.2 per hour and the cram factors 1.5 / 1.0 / 0.5 for `le2` / `d3_7` / `gt7` are assumed numbers, not learned: StudentLife has no study-hours data, so the one bridge from study to stress, #17, is an assumption with a sensitivity check. Every table, with an explanation of its parameters, is in the [CPT appendix](cpt-appendix.md).

## Plate notation and parameter tying

Nodes #5 and #6 sit on a plate: they repeat once for each module the exam covers, i = 1 … K. K is the number of modules on that exam, at least 3 and capped at 8. When Canvas links fewer than 3 modules to an exam and the student has not chosen any, the extension uses K = 3 with none of the modules observed (issue #218, Q33). **Parameter tying:** every Dᵢ uses the same table P(D | Course difficulty), and every Mᵢ uses the same table P(M | Study so far, D). Each table is learned once and copied K times, so a larger K adds variables but no parameters. Since issue #270 (Brenden's decision on issue #218, Dec 2) both #6 and #10 are the `course_relative` tables, so module difficulty reaches the grade through both paths: a hard module lowers predicted mastery, and a hard exam lowers Exam standing. Exam difficulty (#8) and Overall mastery (#9) have all K copies as parents; their tables are generated by code from K, with 3^K parent combinations.

**When one module's difficulty informs another's.** With Course difficulty observed and no module mastery observed, evidence on Dᵢ changes nothing about another module's Dⱼ. Once masteries are observed this no longer holds: the path Dᵢ → Mᵢ ← Study so far → Mⱼ ← Dⱼ is open when Mᵢ and Mⱼ are observed and Study so far is not. Decision pending (issue #218, Q12): how the report words this condition.

## Size: 22 random variables at K = 3

The two networks have 16 + 2K random variables: the 16 nodes off the plate, plus Dᵢ and Mᵢ for each of the K modules. For an exam covering K = 3 modules that is 22 (source: docs/design-v3.md) random variables; at the cap, K = 8, it is 32 (source: docs/design-v3.md). In use, the planner builds one grade network per course and one stress network per day, because a multi-course day gives the two queries different values of Days left and Study hours ([inference.md](inference.md)).

**Why the ~10-variable cap does not apply.** The cap is part of the 1-person option: "keep your network to ~10 variables or less". This project is the 2-person option, done solo, which asks for "an expanded network that includes additional observable variables and associated data to learn the CPTs in the network". The added variables are the ones the 2-person option asks for: observable evidence from Canvas and the student (Coursework %, Load now, Base load tomorrow, module scores) and the five tables learned from data ([learning.md](learning.md)). The network also has to model the difficulty of 3 or more concepts, which the plate does with one Dᵢ and one Mᵢ per module.

## What changed from v2

The instructor's feedback on v2 (Nov 20, 2026) made three points, and v3 applies each:

1. **No action inside the network.** v2 had an Action node. In v3 the networks hold only random variables; Study hours is an ordinary root that the decision layer sets as evidence, and the action, the expected utility and the plan search sit outside.
2. **Model what causes each variable, then find data for each table.** v2's nodes followed the datasets (Perf thirds, Timeliness, Graded so far, Item weight, Final standing). v3's grade network follows the causal story above, with study and preparation as the levers, and each learned table was then matched to a dataset that measures it.
3. **Narrow the scope.** Less weight on back-testing against OULAD, and the personal offset model is parked as future work.

Removed from v2: the Action node, Study before the exam, Timeliness, Graded so far, Item weight, Perf thirds (replaced by mastery), Final standing, the Grade | Final standing table, and the deciles bridge between OULAD and UBC final standings. The v2 code and tables are kept in the repository, marked parked and off the active path. Kept from v2: Laplace-smoothed learning from CSVs, the pgmpy and TypeScript parity tests, the privacy rules, Google Calendar and the nightly re-plan.
