import re
from pathlib import Path

REPO = Path(__file__).parents[2]
README = (REPO / "README.md").read_text()


def section(title):
    return re.search(rf"^## {title}\n(.*?)(?=^## |\Z)", README, re.MULTILINE | re.DOTALL).group(1)


def test_criterion_1_install_steps_match_the_real_commands():
    s = section("Install")
    assert "npm ci" in s and "npm run build" in s and "Load unpacked" in s
    assert (REPO / "extension/package-lock.json").exists()
    assert "scripts/ci-local.sh" in s and (REPO / "scripts/ci-local.sh").exists()


def test_criterion_2_privacy_states_calendar_exception_and_title_content():
    s = section("Privacy model")
    assert "Google Calendar exception" in s
    assert "course code and hours" in s


def test_criterion_3_architecture_lists_the_six_steps():
    s = section("Architecture")
    assert re.findall(r"^\d\. \*\*(.+?)\*\*", s, re.MULTILINE)[:6] == [
        "Build CSVs", "Learn CPTs", "Graded notebook", "Publish", "Extension", "Nightly, on the device"]


def test_criterion_4_explains_rebuilding_csvs_and_cpts_json():
    s = section("Rebuild the CSVs and `cpts.json`")
    assert "python -m bsp_priors.publish --out site/cpts.json" in s
    for m in ("ingest_ubcgrades", "ingest_oulad", "ingest_studentlife", "publish"):
        assert f"bsp_priors.{m}" in s and (REPO / f"priors/bsp_priors/{m}.py").exists()


def test_criterion_5_no_sentence_says_you_will():
    assert not re.search(r"\byou will\b", README, re.IGNORECASE)


# --- Issue 213: the v3 Bayesian network diagram -------------------------------------------------

NODES = {
    1: "Course difficulty", 2: "Study so far", 3: "Days left", 4: "Study hours",
    5: "Difficulty D_i", 6: "Mastery M_i", 7: "Preparation", 8: "Exam difficulty",
    9: "Overall mastery", 10: "Exam standing", 11: "Exam %", 12: "Final %",
    13: "Coursework %", 14: "Load now", 15: "Base load tomorrow", 16: "Stress now",
    17: "Load tomorrow", 18: "Stress next",
}

# From the "Parents" columns of the Grade network and Stress network tables in docs/design-v3.md.
# #8 and #9 have parents D_1..D_K and M_1..M_K, drawn once through the plate as #5 and #6.
EXPECTED_EDGES = {
    (1, 5), (2, 6), (5, 6), (2, 7), (4, 7), (3, 7), (5, 8), (6, 9), (9, 10), (7, 10), (8, 10),
    (10, 11), (13, 12), (11, 12), (14, 16), (15, 17), (4, 17), (3, 17), (16, 18), (17, 18),
}

MERMAID = re.compile(r"```mermaid\n(.*?)```", re.DOTALL)


def readme_diagram():
    return MERMAID.search(section("The Bayesian network")).group(1)


def labels(diagram):
    return {int(n): text for n, text in re.findall(r'^\s*n(\d+)\["(.*?)"\]', diagram, re.MULTILINE)}


def edges(diagram):
    """Edges as (parent number, child number), checked against the node labels."""
    names = labels(diagram)
    found = set()
    for a, b in re.findall(r"^\s*n(\d+) --> n(\d+)\s*$", diagram, re.MULTILINE):
        assert int(a) in names and int(b) in names, f"edge n{a} --> n{b} uses an undeclared node"
        found.add((int(a), int(b)))
    return found


def test_criterion_6_network_section_comes_before_install_and_has_a_mermaid_block():
    headings = re.findall(r"^## (.+)$", README, re.MULTILINE)
    assert "The Bayesian network" in headings
    assert headings.index("The Bayesian network") < headings.index("Install")
    assert MERMAID.search(section("The Bayesian network"))


def test_criterion_7_diagram_names_all_18_nodes_plate_and_both_query_variables():
    d = readme_diagram()
    names = labels(d)
    assert sorted(names) == list(range(1, 19))
    for number, name in NODES.items():
        assert names[number].startswith(f"{number} {name}"), (number, names[number])
    plate = re.search(r'subgraph PLATE\["(.*?)"\]', d)
    assert plate and "K" in plate.group(1) and "3 to 8" in plate.group(1)
    plate_body = d.split('subgraph PLATE')[1].split("    end")[0]
    assert re.findall(r"^\s*n(\d+)\[", plate_body, re.MULTILINE) == ["5", "6"]
    queries = sorted(n for n, text in names.items() if "(query)" in text)
    assert queries == [12, 18]
    assert re.findall(r"^\s*n(\d+)\[.*\]:::(\w+Query)\s*$", d, re.MULTILINE) == [
        ("12", "detQuery"), ("18", "learnedQuery")]
    assert "thick red border = query variable (Final %, Stress next)" in section("The Bayesian network")


def test_criterion_8_every_edge_is_a_design_parent_relation_and_none_is_missing():
    found = edges(readme_diagram())
    assert len(EXPECTED_EDGES) == 20
    assert found - EXPECTED_EDGES == set(), "edges in the diagram that are not in the design"
    assert EXPECTED_EDGES - found == set(), "design parent relations missing from the diagram"


def test_criterion_9_text_says_action_is_not_a_node_and_decision_layer_sets_study_hours_0_to_5():
    text = section("The Bayesian network").split("```\n", 2)[-1]
    assert "The action is not a node." in text
    assert "decision layer outside the networks sets Study hours to each of 0, 1, 2, 3, 4 and 5 h" in text


def test_criterion_10_design_architecture_has_the_same_diagram_as_the_readme():
    design = (REPO / "docs/design-v3.md").read_text()
    arch = re.search(r"^## Architecture\n(.*?)(?=^## |\Z)", design, re.MULTILINE | re.DOTALL).group(1)
    block = MERMAID.search(arch)
    assert block, "docs/design-v3.md Architecture has no mermaid block"
    assert edges(block.group(1)) == edges(readme_diagram()) == EXPECTED_EDGES
    assert block.group(1) == readme_diagram()
