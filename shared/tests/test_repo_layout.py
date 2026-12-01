from pathlib import Path

REPO = Path(__file__).parents[2]

# Mirrors the repo tree in the v1 docs/design.md, Tech stack section (removed in #243; git show 6119437:docs/design.md).
EXPECTED = [
    *(f"extension/src/{d}" for d in ("canvas", "timer", "quiz", "model", "planner", "storage", "ui")),
    *(f"priors/bsp_priors/{m}.py" for m in ("ingest_ubcgrades", "ingest_oulad", "fit", "publish")),
    "eval",
    "shared/fixtures/README.md",
]


def test_criterion_4_layout_matches_design_doc_repo_tree():
    missing = [p for p in EXPECTED if not (REPO / p).exists()]
    assert not missing
