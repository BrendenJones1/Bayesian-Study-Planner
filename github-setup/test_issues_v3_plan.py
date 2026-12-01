"""Checks on github-setup/issues-v3.yaml that need no network."""
import re
from pathlib import Path

import create_issues as ci
import pytest

yaml = pytest.importorskip("yaml")

ROOT = Path(__file__).parent.parent
PLAN = yaml.safe_load((Path(__file__).parent / "issues-v3.yaml").read_text())
STORIES = PLAN["stories"]
TASKS = [(s, t) for s in STORIES for t in s["tasks"]]
TITLES = {t["title"] for _, t in TASKS}


def test_the_plan_passes_the_scripts_own_validation():
    assert ci.validate(PLAN) == []


def test_every_depends_on_names_a_task_in_this_plan():
    unknown = [(t["title"], d) for _, t in TASKS for d in t.get("depends_on", []) if d not in TITLES]
    assert unknown == []


def test_every_design_section_is_a_heading_of_design_v3():
    headings = set(re.findall(r"^## (.+)$", (ROOT / "docs" / "design-v3.md").read_text(), flags=re.MULTILINE))
    used = {s["design_section"] for s in STORIES} | {t["design_section"] for _, t in TASKS if "design_section" in t}
    assert used <= headings, used - headings


def test_no_task_is_both_pm_active_and_claude_ready():
    both = [t["title"] for _, t in TASKS if {"pm-active", "claude-ready"} <= set(t["labels"])]
    assert both == []


def test_the_nine_stories_are_in_priority_order():
    assert [s["key"] for s in STORIES] == ["L", "N", "D", "C", "I", "S", "E", "R", "P"]


def test_no_criterion_narrows_the_action_set_to_three():
    text = " ".join(c for _, t in TASKS for c in t["criteria"]).lower()
    assert "three actions" not in text.replace("never describes the action set as three actions", "")


def test_spec_critical_stories_are_in_week_13():
    by_key = {s["key"]: s["milestone"] for s in STORIES}
    assert all(by_key[k] == "w13" for k in "LNDCISE") and by_key["R"] == "w14"
