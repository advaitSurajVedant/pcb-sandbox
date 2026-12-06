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


def test_the_e9_placement_record_keeps_pin34():
    """place-v2-rs is the e9 record and keeps pin34 (the lead, REVIEW c20261022-075719-c1); the pin moved in a new
    place-v2-rs2 entry (pcb-l0hq step 4)."""
    if not PIN34.exists():
        pytest.skip("no pin_v34.json in this tree (runs/ is not in git)")
    ch = json.loads((ROOT / "scoreboard/champions.json").read_text())
    assert ch["suites"]["place-v2-rs"]["inner_router"] == json.loads(PIN34.read_text())


def test_place_v2_rs2_entry_pins_v40_with_the_pin40_bar(pins):
    """The place-v2-rs2 entry moved to pin40 (pcb-d90n step 3): its inner_router is pin_v40.json exactly, its
    numbers the published pin40 bar's (one e12 run)."""
    p37, p34 = pins
    p40 = place_suite.load_pin_spec(ROOT / "runs/referee/pcb-d90n/pin_v40.json")
    top = json.loads((ROOT / "scoreboard/champions.json").read_text())["suites"]["place-v2-rs2"]
    s = top.get("previous_champion") or top  # joint-search@v10 (pin74) replaced it 2026-12-06 (pcb-1sho4)
    assert s["inner_router"] == p40 and s["champion"] == "joint-search@v5"
    rep = json.loads((ROOT / s["champion_results"]).read_text())
    assert s["champion_evaluator"] == "e12" and s["champion_runs"] == [rep["run_A"]["dir"]]
    assert (s["champion_clean_every_run"], s["champion_mean_T2"]) == (rep["tally_A"]["clean"], rep["tally_A"]["mean_T2"])
    assert top["confirmed_champion"]["name"] == "grid packing"


def test_place_v2_rs2_entry_is_v10_under_pin74_after_the_confirm():
    s = json.loads((ROOT / "scoreboard/champions.json").read_text())["suites"]["place-v2-rs2"]
    if s["champion"] != "joint-search@v10":
        return
    assert s["inner_router"] == json.loads((ROOT / "data/e575_pin_v74.json").read_text())
    assert s["champion_clean_per_run"] == [21, 21, 21] and s["previous_champion"]["champion"] == "joint-search@v5"
