"""Placement pin move to router v40 (pcb-d90n step 1, cycle 20261022-185927-c1; eval/PROTOCOL.md section 11 'Pin move'):
the pin file runs/referee/pcb-d90n/pin_v40.json is what eval.place_suite.load_pin_spec reads, and it differs from the
pin37 file only in name, router commit, evaluator commit and the two added switches --power-pour-after and --retry-left.
The file is written by runs/referee/pcb-d90n/make_pin_spec.py (--check rebuilds it from champions.json and v40's
registered command). eval/RELEASES names the commit that wrote v40 into champions.json (b893c4f6)."""
from pathlib import Path

import pytest

from eval import e2e, place_suite

ROOT = Path(__file__).resolve().parents[2]
PIN40 = ROOT / "runs/referee/pcb-d90n/pin_v40.json"
PIN37 = ROOT / "runs/referee/pcb-l0hq/pin_v37.json"


@pytest.fixture
def pins():
    if not PIN40.exists() or not PIN37.exists():
        pytest.skip("no pin_v40.json / pin_v37.json in this tree (runs/ is not in git)")
    return place_suite.load_pin_spec(PIN40), place_suite.load_pin_spec(PIN37)


def test_pin40_is_router_v40_with_e11_imports_and_the_placement_budget(pins):
    p40, _ = pins
    assert p40["name"] == "fr-keepout v40" and p40["commit"] == "da9944fc" and p40["eval_commit"] == "88a24b80"
    assert p40["budget_s"] == 300.0 and p40["seed"] == 0
    assert p40["command"][:9] == ["uv", "run", "python", "-m", "router.fr_keepout", "{input}", "{output}",
                                  "{budget_s}", "{seed}"]


def test_pin40_differs_from_pin37_only_in_name_commits_and_two_switches(pins):
    p40, p37 = pins
    assert {k for k in e2e.PIN_KEYS if p40[k] != p37[k]} == {"name", "commit", "eval_commit", "command"}
    assert p40["command"] == p37["command"] + ["--power-pour-after", "--retry-left"]
    assert p40 != e2e.INNER_ROUTER  # the default pin (v21) is untouched


def test_releases_records_pin40_after_pin37_and_e11_stays_the_newest_evaluator():
    lines = [ln.split() for ln in (ROOT / "eval/RELEASES").read_text().splitlines() if ln and not ln.startswith("#")]
    names = [ln[0] for ln in lines]
    assert names.index("pin40") == names.index("pin37") + 1
    pin40 = lines[names.index("pin40")]
    assert pin40[1] == pin40[2] == "b893c4f6c5e29a09e5c914574ad19bef6087dc11"
    evals = [n for n in names if n[0] == "e" and n[1:].isdigit()]
    assert evals[-1] in ("e11", "e12")  # a pin line is not an evaluator release
