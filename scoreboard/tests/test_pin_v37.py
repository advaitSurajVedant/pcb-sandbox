"""Placement pin move to router v37 (pcb-l0hq step 2a, PLAN c20261022-040123; eval/PROTOCOL.md section 11 'Pin move'):
the pin file runs/referee/pcb-l0hq/pin_v37.json is what eval.place_suite.load_pin_spec reads, and it differs from the
pin34 file only in name, router commit, evaluator commit and the one added switch --dangling-clean. The file is written
by runs/referee/pcb-l0hq/make_pin_spec.py (--check rebuilds it from champions.json and v37's registered command)."""
import json
from pathlib import Path

import pytest

from eval import e2e, place_suite

ROOT = Path(__file__).resolve().parents[2]
PIN37 = ROOT / "runs/referee/pcb-l0hq/pin_v37.json"
PIN34 = ROOT / "runs/referee/pcb-it1r/pin_v34.json"


@pytest.fixture
def pins():
    if not PIN37.exists():
        pytest.skip("no pin_v37.json in this tree")
    return place_suite.load_pin_spec(PIN37), place_suite.load_pin_spec(PIN34)


def test_pin37_is_router_v37_with_e10_imports_and_the_placement_budget(pins):
    p37, _ = pins
    assert p37["name"] == "fr-keepout v37" and p37["commit"] == "cf3c429b" and p37["eval_commit"] == "6be720d"
    assert p37["budget_s"] == 300.0 and p37["seed"] == 0
    assert p37["command"][:9] == ["uv", "run", "python", "-m", "router.fr_keepout", "{input}", "{output}",
                                  "{budget_s}", "{seed}"]


def test_pin37_differs_from_pin34_only_in_name_commits_and_one_switch(pins):
    p37, p34 = pins
    assert {k for k in e2e.PIN_KEYS if p37[k] != p34[k]} == {"name", "commit", "eval_commit", "command"}
    assert p37["command"] == p34["command"] + ["--dangling-clean"]
    assert p37 != e2e.INNER_ROUTER  # the default pin (v21) is untouched


def test_the_live_placement_pin_in_champions_is_still_pin34():
    """The champions file moves its placement pin only with the pin37 bar (step 3), not with the spec file."""
    if not PIN34.exists():
        pytest.skip("no pin_v34.json in this tree (runs/ is not in git)")
    ch = json.loads((ROOT / "scoreboard/champions.json").read_text())
    assert ch["suites"]["place-v2-rs"]["inner_router"] == json.loads(PIN34.read_text())
