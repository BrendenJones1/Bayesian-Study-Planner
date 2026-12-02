"""Issue #260: README wording that must stay true. Each test pins one acceptance criterion."""

import re
from pathlib import Path

from bsp_eval.scenarios import FAR_BELOW, PERSONAS

REPO = Path(__file__).resolve().parents[2]
EVAL_README = (REPO / "eval" / "README.md").read_text()
ROOT_README = (REPO / "README.md").read_text()


def _section(text: str, heading: str) -> str:
    m = re.search(rf"^## {re.escape(heading)}\n(.*?)(?=^## |\Z)", text, re.DOTALL | re.MULTILINE)
    assert m, heading
    return m.group(1)


def test_criterion_far_below_is_described_as_a_constructed_scenario_not_a_persona():
    course = FAR_BELOW.courses[0]
    assert "far-below" not in PERSONAS  # it really is not a persona
    assert (len(FAR_BELOW.courses), course.target, course.coursework_score) == (1, 0.70, 0.50)
    video = _section(EVAL_README, "Video sequence: every action on a calendar")
    assert "constructed scenario, not one of the personas: one course (MATH 100), target 70%, coursework\nat 50%" in video
    flag_line = next(line for line in EVAL_README.splitlines() if "--scenario far-below-grades              #" in line)
    assert "a constructed scenario, not a persona" in flag_line


def test_criterion_readme_does_not_claim_cpts_json_is_published_to_github_pages():
    assert "published to GitHub Pages" not in ROOT_README
    step = next(line for line in ROOT_README.splitlines() if line.startswith("4. **Publish**"))
    assert "committed and bundled with the extension" in step and "`cpts-v3.json`" in step
    assert "No workflow publishes either file to GitHub Pages" in step
    # What makes that sentence true: no workflow builds a cpts file into the Pages `site/` directory.
    for wf in (REPO / ".github" / "workflows").glob("*.yml"):
        assert "site/cpts" not in wf.read_text(), wf.name
