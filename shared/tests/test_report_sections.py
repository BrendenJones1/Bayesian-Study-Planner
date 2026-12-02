"""Issue 215: the report sections the spec names, drafted under docs/report/.

Conventions the drafts follow, checked here:
- each file opens (after its title) with a "> Spec:" line whose quoted text is verbatim from the course's project
  description in docs/overview-v3.md;
- a quoted figure is followed by "(source: <repo path>)"; the path must exist and the figure must appear in it;
- every mention of "pending" names an issue number.
"""

import re
from pathlib import Path

import pytest

REPO = Path(__file__).parents[2]
REPORT = REPO / "docs/report"

REQUIRED_HEADINGS = {
    "inference.md": [
        "The inference task", "Query variables", "Evidence sets", "Algorithm",
        "The TypeScript port and the golden vectors", "Multi-course days: the stress query",
    ],
    "actions-and-utility.md": [
        "Action set", "How the spec's examples map onto A", "Why the action is not a node", "Utility function",
        "λ, the student's setting", "Hours budget", "Solver: exact dynamic programming",
        "Greedy, as a comparison only", "Calendar output per action", "What the results show about the trade-off",
    ],
    "learning.md": [
        "Variables of interest", "Smoothing", "The tables, one by one", "Data points per free parameter",
        "Flagged items", "Data sources and licences", "Held-out evaluation",
    ],
    "network.md": [
        "Diagram", "Grade network", "Stress network", "Plate notation and parameter tying",
        "Size: 22 random variables at K = 3", "What changed from v2",
    ],
    "limitations.md": [
        "Limitations stated in the design", "Findings from the evaluation", "Live Google Calendar run",
        "Other open items",
    ],
    "demonstration.md": [
        "Personas", "Difficulty scenarios", "Days left and a multi-course day", "λ and the rest day",
        "Seven-day simulation", "Video sequence",
    ],
}
FILES = list(REQUIRED_HEADINGS)

MERMAID = re.compile(r"```mermaid\n(.*?)```", re.DOTALL)
SOURCE = re.compile(r"\(source: `?([^)`]+?)`?\)")
# A figure: 1,013 or 0.0134 or 47% or 1e-9; not part of a word, an issue number (#218) or a question id (Q21).
FIGURE = re.compile(r"(?<![\w#.,])(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?(?:e-?\d+)?%?")


def read(name):
    return (REPORT / name).read_text()


def section(text, title, level="##"):
    m = re.search(rf"^{level} {re.escape(title)}\n(.*?)(?=^#{{2,{len(level)}}} |\Z)", text, re.MULTILINE | re.DOTALL)
    assert m, f"no section {level} {title}"
    return m.group(1)


def table_row(text, first_cell):
    rows = [ln for ln in text.splitlines() if ln.startswith(f"| {first_cell} |")]
    assert len(rows) == 1, f"expected one table row starting with {first_cell!r}, found {len(rows)}"
    return rows[0]


def counts_rows():
    """Rows of docs/v3-data-counts.md as {label: [cells]}."""
    rows = {}
    for ln in (REPO / "docs/v3-data-counts.md").read_text().splitlines():
        if ln.startswith("| #"):
            cells = [c.strip() for c in ln.strip("|").split("|")]
            rows[cells[0]] = cells
    return rows


# --- Criterion 1 -------------------------------------------------------------------------------------------


def test_inference_md_states_the_task_query_variables_evidence_sets_and_variable_elimination():
    text = read("inference.md")
    task = section(text, "The inference task")
    assert "P(Final % ≥ t | evidence, hours = a)" in text
    assert "E[Stress next | evidence, hours = a]" in text
    assert "P(\\text{Final \\%} \\ge t_c" in task and "\\mathbb{E}[" in task
    queries = section(text, "Query variables")
    assert "| Final % (#12) |" in queries and "| Stress next (#18) |" in queries
    assert "**Why these two.**" in queries
    evidence = section(text, "Evidence sets")
    assert "| Grade (per course) |" in evidence and "| Stress (per day) |" in evidence
    algorithm = section(text, "Algorithm")
    assert "`VariableElimination`" in algorithm and "`eval/bsp_eval/network_v3.py`" in algorithm
    for fn in ("build_grade_network", "build_stress_network", "query_final", "p_final_at_least",
               "expected_stress_next"):
        assert f"`{fn}" in algorithm
        assert f"def {fn}(" in (REPO / "eval/bsp_eval/network_v3.py").read_text()
    port = section(text, "The TypeScript port and the golden vectors")
    assert "shared/fixtures/inference-v3.json" in port and "1e-9" in port
    assert (REPO / "extension/src/model/v3/infer.test.ts").exists()
    assert "min(h, 5)" in section(text, "Multi-course days: the stress query")


# --- Criterion 2 -------------------------------------------------------------------------------------------


def test_actions_and_utility_md_defines_A_maps_the_spec_examples_and_gives_utility_lambda_and_dp():
    text = read("actions-and-utility.md")
    assert "**A = {0, 1, 2, 3, 4, 5} hours per course per day.**" in section(text, "Action set")
    mapping = section(text, "How the spec's examples map onto A")
    intense = table_row(mapping, '(i) "schedule an intense, mandatory 5-hour study block today"')
    light = table_row(mapping, '(ii) "schedule a light 1-hour review session"')
    rest = table_row(mapping, '(iii) "clear the calendar for a rest day"')
    assert "5 h for a course" in intense and "mandatory" in intense
    assert "1 h for a course" in light
    assert "0 h for every course" in rest
    assert "Study hours (#4) is an ordinary root node" in section(text, "Why the action is not a node")
    utility = section(text, "Utility function")
    assert "EU(h) = \\sum_{c=1}^{n} p_c(h_c)" in utility
    for symbol in ("p_c(a)", "S(h)", "λ", "H", "n"):
        assert f"| {symbol} |" in utility, symbol
    lam = section(text, "λ, the student's setting")
    assert "(λ = 0.5)" in lam and "(λ = 1)" in lam and "(λ = 2)" in lam and "never fitted" in lam
    assert "mainly when tomorrow's load is light" in lam  # #286: why the presets are 0.5 / 1 / 2
    assert "0.0397 (source: eval/results/sensitivity_v3.md)" in lam and "0.0134 (source: eval/results/sensitivity_v3.md)" in lam
    assert "H = min(free time, daily cap)" in section(text, "Hours budget")
    dp = section(text, "Solver: exact dynamic programming")
    assert "G_k(h) = \\max_{a \\in A" in dp and "solve_dp" in dp


def test_no_file_describes_the_action_set_as_three_actions():
    pattern = re.compile(r"\b(?:three|3)[\s-]+(?:\w+\s+)?actions?\b", re.IGNORECASE)
    for name in FILES:
        assert not pattern.search(read(name)), f"{name}: {pattern.search(read(name)).group(0)!r}"


# --- Criterion 3 -------------------------------------------------------------------------------------------

LEARNED = {
    5: ("OULAD", "oulad_module_difficulty.csv", "#5 Module difficulty", "#5 Module difficulty given"),
    6: ("OULAD", "oulad_mastery.csv", "#6 Mastery", "#6 Mastery given"),
    10: ("OULAD", "oulad_exam_standing_proxy.csv", "#10 Exam standing", "#10 Exam standing given"),
    16: ("StudentLife", "studentlife_stress_now_counts.csv", "#16 Stress now", "#16 Stress now given"),
    18: ("StudentLife", "studentlife_stress_next_counts.csv", "#18 Stress next", "#18 Stress next given"),
    11: ("UBC Grades", "ubc_linking_counts.csv", "#11 Exam % (the linking table)", "#11 Exam % given Exam standing, pooled"),
}


@pytest.mark.parametrize("node", list(LEARNED))
def test_learning_md_names_each_variable_of_interest_with_source_csv_row_unit_smoothing_and_counts(node):
    source, csv, subsection, counts_label = LEARNED[node]
    text = read("learning.md")
    row = table_row(section(text, "Variables of interest"), str(node))
    cells = [c.strip() for c in re.split(r"(?<!\\)\|", row.strip("|"))]
    assert cells[2].startswith(source) and cells[3] == f"`{csv}`" and cells[4], cells
    assert (REPO / "priors/tables/v3" / csv).exists()
    assert "N(x, u) + 1" in section(text, "Smoothing")
    [counts] = [cells for label, cells in counts_rows().items() if label.startswith(counts_label)]
    per_parameter = counts[5]
    body = section(text, subsection, level="###")
    assert f"**Data points per free parameter:** {per_parameter}" in body, (per_parameter, subsection)
    assert f"| {counts[2]} | {counts[4]} | {per_parameter} |" in section(text, "Data points per free parameter")
    if node == 11:
        assert "(n + 1) / (N/10 + 11)" in body


def test_learning_md_states_the_flagged_counts_and_the_held_out_result_plainly():
    text = read("learning.md")
    flagged = section(text, "Flagged items")
    assert "225 of 305" in flagged and "no longer flagged" in flagged  # #10 counted on the exam proxies (#270)
    heldout = section(text, "Held-out evaluation")
    assert "clearly worse than a coursework-only predictor learned on the real exams" in heldout
    assert "clearly worse than a coursework-only predictor learned on the real exams" in (
        REPO / "eval/results/heldout_v3/README.md").read_text()


# --- Criterion 4 -------------------------------------------------------------------------------------------


def design_limitations():
    design = (REPO / "docs/design-v3.md").read_text()
    body = section(design, "Assumptions and limitations")
    return [lead.rstrip(".,;:") for lead in re.findall(r"^- \*\*(.+?)\*\*", body, re.MULTILINE)]


def test_limitations_md_lists_every_limitation_in_design_v3():
    leads = design_limitations()
    assert len(leads) >= 15, leads
    listed = section(read("limitations.md"), "Limitations stated in the design")
    missing = [lead for lead in leads if f"**{lead}" not in listed]
    assert not missing, missing


def test_limitations_md_states_each_evaluation_finding_and_the_live_run_status():
    text = read("limitations.md")
    findings = section(text, "Findings from the evaluation")
    for title in (
        "Module difficulty changes the plan of two of the three personas at Balanced, partly by construction",
        "The three λ presets give the same plan for the three personas",
        "Expected utility rarely chooses a rest day",
        "P(final ≥ t) is not monotone in hours for some evidence",
        "The learned stress table is not monotone in load",
        "The simulation does not show front-loading or rest days from expected utility",
        "On real exams the published Exam standing table is less accurate than coursework alone",
        "W is a default, not validated",
        "Exam standing is learned from exam proxies",
        "The linking table uses final-grade distributions",
    ):
        assert f"### {title}\n" in findings, title
    live = section(text, "Live Google Calendar run")
    assert live.lstrip().startswith("Partly done.") and "#212" in live  # one live typical run on Dec 2 (#212); the recorded run is pending


def test_report_does_not_call_the_stress_tap_or_the_extension_ics_export_open():
    """#199 (stress tap) and #196 (extension .ics export) are built; no report passage may call either open."""
    items = section(read("limitations.md"), "Other open items")
    assert "#199" not in items and "#196" not in items
    for name in FILES:
        text = read(name)
        assert "storing taps in the extension is open" not in text
        assert "does not store taps" not in text
        assert "extension's own `.ics` export is open" not in text


# --- Criterion 5 -------------------------------------------------------------------------------------------


def test_network_md_gives_node_tables_diagram_and_22_random_variables_at_k3_and_why_the_cap_does_not_apply():
    text = read("network.md")
    grade, stress = section(text, "Grade network"), section(text, "Stress network")
    for n in range(1, 14):
        assert re.search(rf"^\| {n} \| ", grade, re.MULTILINE), n
    for n in range(14, 19):
        assert re.search(rf"^\| {n} \| ", stress, re.MULTILINE), n
    readme = (REPO / "README.md").read_text()
    readme_net = re.search(r"^## The Bayesian network\n(.*?)(?=^## |\Z)", readme, re.MULTILINE | re.DOTALL).group(1)
    assert MERMAID.search(section(text, "Diagram")).group(1) == MERMAID.search(readme_net).group(1)
    size = section(text, "Size: 22 random variables at K = 3")
    assert "16 + 2K" in size and "K = 3 modules that is 22" in size
    assert "~10 variables or less" in size and "does not apply" in size
    assert "Parameter tying" in section(text, "Plate notation and parameter tying")


# --- Criterion 6 -------------------------------------------------------------------------------------------


@pytest.mark.parametrize("name", FILES)
def test_each_file_exists_has_required_headings_and_no_you_will(name):
    path = REPORT / name
    assert path.exists(), name
    text = path.read_text()
    headings = re.findall(r"^## (.+)$", text, re.MULTILINE)
    missing = [h for h in REQUIRED_HEADINGS[name] if h not in headings]
    assert not missing, missing
    assert not re.search(r"\byou will\b", text, re.IGNORECASE)


# --- Conventions --------------------------------------------------------------------------------------------


def spec_text():
    overview = (REPO / "docs/overview-v3.md").read_text()
    return " ".join(section(overview, "Project description (verbatim, from the course)").split())


@pytest.mark.parametrize("name", FILES)
def test_each_file_opens_with_a_spec_sentence_quoted_verbatim(name):
    lines = [ln for ln in read(name).splitlines() if ln.strip()]
    assert lines[0].startswith("# ") and lines[1].startswith("> Spec: "), lines[:2]
    quotes = re.findall(r'"([^"]+)"', lines[1])
    assert quotes
    for q in quotes:
        assert " ".join(q.split()) in spec_text(), q


@pytest.mark.parametrize("name", FILES)
def test_every_figure_with_a_source_marker_is_in_the_named_file(name):
    text = read(name)
    start = 0
    for m in SOURCE.finditer(text):
        path = REPO / m.group(1)
        assert path.is_file(), m.group(1)
        before = text[start:m.start()].splitlines()[-1] if text[start:m.start()].strip() else ""
        start = m.end()
        figures = FIGURE.findall(before)
        if not figures:
            continue
        figure, source = figures[-1], path.read_text()
        tokens = set(FIGURE.findall(source)) | {f.replace(",", "") for f in FIGURE.findall(source)}
        assert figure in tokens or figure.replace(",", "") in tokens, (name, figure, m.group(1))


@pytest.mark.parametrize("variant, hard_marker", [("within_assessment", "0.6656"), ("course_relative", "0.8757")])
def test_difficulty_figures_in_limitations_are_the_source_values_in_the_right_sentence(variant, hard_marker):
    """A figure that occurs elsewhere in the source file (0.6862 for 0.6861) must not pass: take both values from the
    MATH 200 row of each scenario and require them in the sentence that says easy modules and hard modules."""
    source = (REPO / "eval/results/personas_v3.md").read_text()

    def p_at_0h(scenario):
        m = re.search(rf"^\| {scenario} \| {variant} \| MATH 200 \| ([0-9.]+) \|", source, re.MULTILINE)
        assert m, (scenario, variant)
        return m.group(1)

    easy, hard = p_at_0h("difficulty-typical-easy-all"), p_at_0h("difficulty-typical-hard-all")
    assert easy == hard_marker
    assert f"{easy} with easy modules and {hard} (source: eval/results/personas_v3.md) with hard ones" in read("limitations.md")


@pytest.mark.parametrize("name", FILES)
def test_every_pending_mention_names_an_issue_number(name):
    for line in read(name).splitlines():
        if re.search(r"\bpending\b", line, re.IGNORECASE):
            assert re.search(r"#\d+", line), line


@pytest.mark.parametrize("name", FILES)
def test_relative_links_resolve(name):
    for target in re.findall(r"\]\(([^)#]+)\)", read(name)):
        if not target.startswith("http"):
            assert (REPORT / target).resolve().exists(), target


# --- Issue 282: the docs pass after the Dec 2 merges --------------------------------------------------------

DESIGN = REPO / "docs/design-v3.md"
OVERVIEW = REPO / "docs/overview-v3.md"


def flat(text):
    return " ".join(text.split())


def test_q12_every_statement_that_graded_modules_di_update_nothing_adds_before_any_module_is_graded():
    clause = "when Course difficulty is observed and before any module is graded"
    for path in (OVERVIEW, DESIGN, REPORT / "network.md"):
        text = flat(path.read_text())
        assert clause in text.replace("When Course", "when Course"), path.name
        # The old, unconditional wording is gone wherever the sentence is quoted.
        assert not re.search(r"update nothing about other modules when Course difficulty is observed[.\"]", text), path.name
        assert "no module mastery observed" not in text, path.name
    assert "Decision pending (issue #218, Q12)" not in read("network.md")


def test_q39_design_and_report_say_the_end_to_end_check_is_in_standing_terms_and_not_independent():
    design = flat(DESIGN.read_text())
    row = next(ln for ln in DESIGN.read_text().splitlines() if ln.startswith("| **Held-out calibration**"))
    assert "top five deciles" in row and "top three deciles" in row
    assert "not P(final ≥ t) at two targets" in row and "cannot score a percent target" in row
    assert "same CSV as the Exam standing evaluation" in row and "not an independent check" in row
    assert not re.search(r"End to end: P\(final ≥ t\) at two targets", design)
    lead = "The end-to-end held-out check is in standing terms"
    assert lead in design_limitations()
    assert f"**{lead}" in section(read("limitations.md"), "Limitations stated in the design")
    heldout = flat(section(read("learning.md"), "Held-out evaluation"))
    assert "same CSV as the Exam standing evaluation" in heldout and "not an independent check" in heldout
    assert "top five deciles" in heldout and "top three deciles" in heldout
    assert "Decision pending (issue #218; raised in PR #255" not in heldout
    assert "same CSV as the Exam standing evaluation" in flat(read("limitations.md"))
    assert "P(final ≥ t) at two targets" not in flat(OVERVIEW.read_text())


def test_plan_today_report_says_totals_started_blocks_kept_and_the_closed_window_message():
    text = flat(read("actions-and-utility.md"))
    assert "An action is the course's total hours for the day" in text
    assert "A stays {0, 1, 2, 3, 4, 5}" in text and "the set of totals" in text
    assert "have already started count as studied" in text and "the totals d, …, 5" in text
    assert "never moves, patches or deletes them" in text
    message = "Today's study window is closed, so no study time is left today."
    assert message in text
    # The popup copy the report quotes is the copy in the extension.
    assert message in (REPO / "extension/src/ui/Tonight.tsx").read_text()
    assert "Budget H = 0 h, because the study window is closed." in text
    assert "because the study window is closed" in (REPO / "extension/src/ui/LastRun.tsx").read_text()
    assert "not yet studied" in text and "the `.ics` for today leaves those hours out" in text


def test_other_open_items_lists_only_items_still_open_on_github():
    """Open on Dec 2: #201, #279 (and #218, the question thread, which the #279 item cites). #200 is built and
    closed, so it sits in the main text; so do the items Brenden decided on Dec 2."""
    items = section(read("limitations.md"), "Other open items")
    assert set(re.findall(r"#(\d{3})", items)) <= {"201", "218", "279"}
    assert "#200" not in items and "decided" not in items.lower() and "Q33" not in items and "Q30" not in items
    built = section(read("limitations.md"), "Decided and built behaviour")
    assert "issue #200, built" in built and "Q33" in built and "Q30" in built and "Q38" in built
    assert "pending (issue #218, Q5)" not in read("limitations.md")


def test_q24_wording_is_a_probability_and_non_causal():
    text = flat(read("limitations.md"))
    assert "by at most 0.000371 (source: eval/results/monotonicity_v3.md) (about 0.04 percentage points)" in text
    assert "thousandth of a probability point" not in text
    assert "more preparation can lower" not in text and "more study can lower P(final" not in text
    assert "a higher Preparation level is associated with a slightly lower chance in these cells" in text


def test_q35_dip_carries_a_sampling_noise_note_and_the_tap_consequence_matches_the_committed_test():
    text = flat(read("limitations.md"))
    assert "by up to 0.0179 (source: docs/v3-data-counts.md). The StudentLife data are small, 48 students (source: docs/design-v3.md), so a difference of this size may be within sampling noise." in text
    tap = (REPO / "extension/src/ui/stressTap.test.tsx").read_text()
    none_h = re.search(r'expect\(day\(null\)\.courses\[0\]\.hours\)\.toBe\((\d)\)', tap).group(1)
    high_h = re.search(r'expect\(day\("high"\)\.courses\[0\]\.hours\)\.toBe\((\d)\)', tap).group(1)
    assert (none_h, high_h) == ("2", "3")
    assert f"no tap plans {none_h} h and a high stress tap plans {high_h} h (source: extension/src/ui/stressTap.test.tsx)" in text
    assert "a property of the learned table" in text and "with no fix proposed" in text
    assert "the tap can change the chosen hours" in tap and "the tap can change the chosen hours" in text


def test_q42_limitations_state_class_level_difficulty_labels_and_design_no_longer_claims_dated_before_final():
    text = flat(read("limitations.md"))
    lead = "Difficulty labels use the whole presentation's class means"
    assert lead in design_limitations() and f"**{lead}" in section(read("limitations.md"), "Limitations stated in the design")
    assert "later assessments included" in text and "class-level departure from the no-leakage rule" in text
    assert "Part of the difficulty effect is mechanical" in text
    design = flat(DESIGN.read_text())
    assert "all of which are dated before the final exam" not in design
    assert "not: they are computed from all of the presentation's non-exam class means, later assessments included" in design


def test_live_run_status_says_one_live_run_wrote_blocks_and_the_extension_never_called_google():
    """#212, Dec 2: the typical persona's --live run wrote blocks; the recorded sequence is pending; the extension has
    never sent a request to Google (its tests mock fetch)."""
    for name in ("actions-and-utility.md", "limitations.md", "demonstration.md"):
        text = flat(read(name))
        assert "bsp_eval.demo --persona typical --live" in text or "live run of the typical persona" in text, name
        assert "#212" in text, name
        assert "run only in dry-run mode" not in text and "No event has been written to a live Google Calendar" not in text
        assert "has not been done" not in text
    assert "No live run of the extension against Google has been reported yet; its tests mock the requests." in flat(read("actions-and-utility.md"))
    assert "at commit eff4268, before the λ-preset and table changes" in flat(read("actions-and-utility.md"))
    live_section = flat(section(read("limitations.md"), "Live Google Calendar run"))
    assert "No live run of the extension against Google has been reported yet; its tests mock the requests." in live_section
    assert "at commit eff4268, before the λ-preset and table changes" in live_section
    assert "never sent a request" not in live_section
    assert "needs the project owner's Google OAuth client" not in read("limitations.md")


def test_dec2_kept_as_built_answers_replace_pending_for_q4_q5_q13_q26_and_instructor_q3_and_q9():
    pending = re.compile(r"(?:pending|Pending)[^.\n]*Q(?:4|5|13|26)\b|Q(?:4|5|13|26)\b[^.\n]*pending")
    for path in (*(REPORT / n for n in FILES), REPORT / "inference.md", DESIGN):
        assert not pending.search(path.read_text()), path.name
    design = flat(DESIGN.read_text())
    for answer in ("issue #218, Q4, Dec 2", "issue #218, Q5, Dec 2", "issue #218, Q13, Dec 2"):
        assert answer in design, answer
    assert "issue #218, Q26, Dec 2" in read("limitations.md")
    assert "Pending questions" not in design
    assert "Decided by Brenden (issue #218, instructor question 3, Dec 2):** six hour-level actions per course are acceptable" in design
    assert "Brenden decided that six hour-level actions per course are acceptable" in flat(read("actions-and-utility.md"))
    assert "questions put to the instructor (issue #218, instructor question 3)" not in flat(read("actions-and-utility.md"))
    assert "Brenden decided to delete the parked code after the video" in design and "issue #267" in design
    assert "pending decision for the project owner" not in design


def test_design_far_below_student_and_study_so_far_code_pointer_match_the_repo():
    design = flat(DESIGN.read_text())
    assert "who rests from λ = 1" not in design
    assert "plans 5 h at λ = 0.5 and λ = 1, 3 h at λ = 2, and rests from λ = 5 on the committed tables" in design
    personas = (REPO / "eval/results/personas_v3.md").read_text()
    assert re.search(r"^\| far-below-grades \| lambda = 0.5 \| grades \(0.5\) \| 6 \| MATH 100 5 \(5 h\)", personas, re.MULTILINE)
    assert re.search(r"^\| far-below-balanced \| lambda = 1.0 \| balanced \(1\) \| 6 \| MATH 100 5 \(5 h\)", personas, re.MULTILINE)
    assert re.search(r"^\| far-below-wellbeing \| lambda = 2.0 \| wellbeing \(2\) \| 6 \| MATH 100 3 \(3 h\)", personas, re.MULTILINE)
    assert "| far-below | 5 h (5) | 5 h (5) | 5 h (5) | 5 h (5) | 3 h (3) | 0 h (0) |" in personas  # rests from lambda 5
    assert "today's code (`encodeStudy`)" not in design
    assert "extension/src/planner/studySoFar.ts" in design and (REPO / "extension/src/planner/studySoFar.ts").exists()


def test_limitations_no_longer_lists_a_days_left_advanced_rest_day_and_eval_readme_has_no_v1_notebook_line():
    """At Balanced = 1 (#286) the advanced student's single course 5 days out gets 1 h, so it is not a rest day."""
    text = flat(read("limitations.md"))
    assert "`days-left-advanced-d3_7` scenario, MATH 101 at 0 h" not in text
    personas = (REPO / "eval/results/personas_v3.md").read_text()
    assert re.search(r"^\| days-left-advanced-d3_7 \| .* \| balanced \(1\) \| 6 \| MATH 101 1 \(1 h\)", personas, re.MULTILINE)
    readme = (REPO / "eval/README.md").read_text()
    assert "quiz validation" not in readme and "LOO comparison" not in readme
    assert "bsp_eval/network_v3.py" in readme.splitlines()[0]


def test_q7_is_decided_in_design_v3_and_instructor_question_3_is_not_listed_as_open():
    design = flat(DESIGN.read_text())
    assert "kept as built, issue #218 Q7, Dec 2" in design and "weeks elapsed fractional" in design
    for m in re.finditer(r"Q7", design):
        near = design[max(0, m.start() - 120): m.end() + 120].lower()
        assert "pending" not in near, near
    overview_open = section(OVERVIEW.read_text(), "Open questions")
    assert "six hour-level actions" not in overview_open.split("Decided by Brenden")[0]
    assert "six hour-level actions per course are acceptable" in overview_open
    design_open = next(ln for ln in DESIGN.read_text().splitlines() if ln.startswith("- **Open questions for the instructor.**"))
    block = DESIGN.read_text().split(design_open)[1].split("\n- **Apple Calendar")[0]
    assert "  3. " not in block and "Decided by Brenden (issue #218, instructor question 3, Dec 2)" in block


def test_limitations_second_difficulty_pointer_names_the_class_means_bullet():
    assert "the limitation \"Difficulty labels use the whole presentation's class means\" above applies" in flat(read("limitations.md"))
