"""Issue #216: the v2 offset, the v2 publish path and the v2 network are parked, not deleted.

The v3 Python (publish_v3, network_v3, decision, the demo, simulate, scenarios, sensitivity_v3 ...) must not import
them. Checked with an AST import walk: every import in a v3 module (including ones inside functions), and the
module-level imports of everything they import in turn (what runs at import time).
"""

import ast
import importlib
from pathlib import Path

import bsp_eval
import bsp_priors
import pytest

PRIORS = Path(bsp_priors.__file__).parent
EVAL = Path(bsp_eval.__file__).parent
ROOTS = {"bsp_priors": PRIORS.parent, "bsp_eval": EVAL.parent}

# Parked, v2-only: file under the repo, and the module name a v3 module must not import.
PARKED = {
    "bsp_priors.offset": PRIORS / "offset.py",
    "bsp_priors.publish": PRIORS / "publish.py",
    "bsp_priors.hand_built": PRIORS / "hand_built.py",
    "bsp_eval.network": EVAL / "network.py",
}
SCRIPT_PARKED = EVAL.parent / "make_fixtures.py"  # a script, not a package module: run as `python eval/make_fixtures.py`

V3_MODULES = [
    # priors
    "bsp_priors.constants_v3",
    "bsp_priors.hand_built_v3",
    "bsp_priors.linking_v3",
    "bsp_priors.oulad_v3",
    "bsp_priors.studentlife_v3",
    "bsp_priors.publish_v3",
    "bsp_priors.counts_report",
    "bsp_priors.cpt_appendix",
    # eval
    "bsp_eval.network_v3",
    "bsp_eval.decision",
    "bsp_eval.personas",
    "bsp_eval.simulate",
    "bsp_eval.scenarios",
    "bsp_eval.sensitivity_v3",
    "bsp_eval.greedy_report",
    "bsp_eval.heldout_v3",
    "bsp_eval.grade_map_stability",
    "bsp_eval.monotonicity_v3",
    "bsp_eval.demo",
    "bsp_eval.demo.calendar",
    "bsp_eval.demo.ics",
    "bsp_eval.demo.pipeline",
    "bsp_eval.demo.google_client",
    "bsp_eval.demo.__main__",
]
SHARED = {"bsp_priors.fit", "bsp_priors.ingest_oulad", "bsp_priors.ingest_studentlife", "bsp_priors.ingest_ubcgrades"}
HEADER = "# Parked (v2). Not on the active path since "


def _modules_on_disk() -> set[str]:
    """Every dotted module under bsp_priors and bsp_eval, __init__ files named for their package."""
    out: set[str] = set()
    for pkg, root in ROOTS.items():
        for f in (root / pkg).rglob("*.py"):
            parts = f.relative_to(root).with_suffix("").parts
            out.add(".".join(parts[:-1] if parts[-1] == "__init__" else parts))
    return out


def _file(module: str) -> Path | None:
    root = ROOTS.get(module.split(".")[0])
    if root is None:
        return None
    base = root.joinpath(*module.split("."))
    for cand in (base.with_suffix(".py"), base / "__init__.py"):
        if cand.exists():
            return cand
    return None


def _imports(path: Path, *, deep: bool) -> set[str]:
    """Dotted names this file imports, from our two packages. deep: also imports inside functions and classes."""
    tree = ast.parse(path.read_text())
    nodes = ast.walk(tree) if deep else _module_level(tree)
    names: set[str] = set()
    for n in nodes:
        if isinstance(n, ast.Import):
            names.update(a.name for a in n.names)
        elif isinstance(n, ast.ImportFrom) and n.module and n.level == 0:
            names.add(n.module)
            names.update(f"{n.module}.{a.name}" for a in n.names)  # `from bsp_priors import offset`
    return {x for x in names if x.split(".")[0] in ROOTS}


def _module_level(tree: ast.Module):
    """Statements that run at import time: the body, and the bodies of top-level if/try blocks."""
    stack = list(tree.body)
    while stack:
        n = stack.pop()
        yield n
        if isinstance(n, ast.If | ast.Try):
            stack.extend(n.body + n.orelse + getattr(n, "finalbody", []))
            for h in getattr(n, "handlers", []):
                stack.extend(h.body)


def _reached(module: str) -> set[str]:
    """Every module of ours that importing `module` loads: its own imports, then module-level imports of those."""
    seen: set[str] = set()
    todo = [module]
    first = True
    while todo:
        m = todo.pop()
        f = _file(m)
        if f is None:
            continue
        for imp in _imports(f, deep=first):
            if imp not in seen:
                seen.add(imp)
                todo.append(imp)
        first = False
    return seen


def test_criterion_every_v3_module_on_main_is_in_v3_modules():
    """Every module is parked, shared with v3, or listed in V3_MODULES; a new module must be placed in one of them."""
    unplaced = _modules_on_disk() - set(PARKED) - SHARED - set(V3_MODULES) - {"bsp_priors", "bsp_eval"}
    assert unplaced == set(), f"add to V3_MODULES (or PARKED / SHARED): {sorted(unplaced)}"
    assert {"bsp_eval.greedy_report", "bsp_eval.heldout_v3", "bsp_eval.grade_map_stability"} <= set(V3_MODULES)


@pytest.mark.parametrize("module", V3_MODULES)
def test_criterion_publish_v3_and_the_rest_of_v3_do_not_import_offset_the_v2_publish_or_the_v2_network(module):
    assert _file(module) is not None, module
    # Its own imports (anywhere in the file) and the import-time imports of everything it loads, transitively.
    assert _reached(module) & set(PARKED) == set(), module


def test_criterion_the_walk_can_see_a_parked_import():
    """fit.build imports the offset and the v2 tables inside the function: the walk sees that, and the module level does not."""
    assert "bsp_priors.offset" in _imports(PRIORS / "fit.py", deep=True)
    assert "bsp_priors.offset" not in _imports(PRIORS / "fit.py", deep=False)
    assert "bsp_priors.hand_built" not in _imports(PRIORS / "fit.py", deep=False)
    assert "bsp_priors.hand_built" in _imports(PRIORS / "fit.py", deep=True)
    assert "bsp_priors.fit" in _imports(PRIORS / "publish.py", deep=True)  # the v2 publish path goes through fit.build
    assert "bsp_priors.fit" in _imports(PRIORS / "publish_v3.py", deep=True)  # shared module: allowed


@pytest.mark.parametrize("name", sorted(PARKED))
def test_criterion_parked_python_stays_importable_and_marked(name):
    importlib.import_module(name)
    assert PARKED[name].read_text().startswith(HEADER)


def test_criterion_make_fixtures_is_marked_parked_and_still_present():
    assert SCRIPT_PARKED.read_text().startswith(HEADER)


@pytest.mark.parametrize("module", sorted(SHARED))
def test_criterion_modules_shared_with_v3_are_not_marked_parked(module):
    f = _file(module)
    assert f is not None and not f.read_text().startswith(HEADER)
