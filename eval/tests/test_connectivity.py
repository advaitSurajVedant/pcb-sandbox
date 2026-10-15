"""e9 required connections (eval/connectivity.py, pcb-h325): T2 over the designer's groups, keying and the frozen
lists. pcbnew is not needed here; the 91-board control (designer copper on each suite board reads T2 = 1) is
runs/referee/pcb-h325/control.py."""
import json
from pathlib import Path

import pytest

from eval import connectivity as C
from eval import rs_cases

ROOT = Path(__file__).resolve().parents[2]


def K(fp, ref, num, x=0, y=0):
    return f"{fp}|{ref}|{num}|{x},{y}"


A, B, D, E = K("u1", "R1", "1"), K("u1", "R1", "2", 2540), K("u2", "R2", "1"), K("u2", "R2", "2", 2540)


def routed(groups, nets=None):
    """A clusters() result: groups = {net: [[key, ...], ...]}."""
    pads, out = [], {}
    for net, gs in groups.items():
        out[net] = []
        for g in gs:
            out[net].append([])
            for k in g:
                out[net][-1].append(len(pads))
                pads.append({"key": k, "ref": k.split("|")[1], "num": k.split("|")[2], "net": net})
    return {"pads": pads, "nets": out, "ok": True}


def req(groups, open_=0):
    return {"groups": groups, "counts": {"required_suite_nets": sum(len(g) - 1 for g in groups),
                                         "required_all": sum(len(g) - 1 for g in groups), "designer_open": open_}}


def test_all_joined_is_one():
    s = C.score(req([[A, B, D]]), routed({"GND": [[A, B, D]]}))
    assert s["T2"] == 1.0 and s["made"] == 2


def test_split_counts_groups():
    s = C.score(req([[A, B, D, E]]), routed({"GND": [[A, B], [D], [E]]}))
    assert s["made"] == 1 and s["T2"] == pytest.approx(1 / 3)


def test_designer_open_counts_neither_way():
    # the designer left {A,B} and {D,E} apart on one net: a router that joins them gains nothing, one that leaves
    # them apart loses nothing
    r = req([[A, B], [D, E]], open_=1)
    joined = C.score(r, routed({"GND": [[A, B, D, E]]}))
    apart = C.score(r, routed({"GND": [[A, B], [D, E]]}))
    assert joined["T2"] == apart["T2"] == 1.0 and joined["made"] == apart["made"] == 2


def test_missing_pad_is_its_own_group():
    s = C.score(req([[A, B]]), routed({"GND": [[A]]}))
    assert s["made"] == 0 and s["pads_not_found"] == 1 and s["T2"] == 0.0


def test_key_tolerance_and_turned_part():
    # the same pad a few um away in its part's frame (rotation rounding) is the same pad; 6 um is not
    near = K("u1", "R1", "2", 2540 + C.TOL_UM, -C.TOL_UM)
    assert C.score(req([[A, B]]), routed({"GND": [[A, near]]}))["T2"] == 1.0
    far = K("u1", "R1", "2", 2540 + C.TOL_UM + 1)
    assert C.score(req([[A, B]]), routed({"GND": [[A, far]]}))["pads_not_found"] == 1


def test_renamed_reference_matches_by_footprint_uuid():
    find = C.matcher({K("u9", "CB1_25", "1")})
    assert find(K("u9", "CB1", "1")) == K("u9", "CB1_25", "1")
    assert C.matcher({K("u9", "C1", "1"), K("u8", "C1", "1")})(K("u7", "C1", "1")) is None  # two by reference


def test_empty_list_is_complete():
    assert C.score(req([]), routed({}))["T2"] == 1.0


def test_counts_must_match_groups():
    r = req([[A, B]])
    r["counts"]["required_suite_nets"] = 5
    with pytest.raises(C.ConnError):
        C.score(r, routed({"GND": [[A, B]]}))


@pytest.mark.parametrize("suite", ["dev-v2", "place-v2"])
def test_frozen_lists(suite):
    """Every rs board lists its required list by sha256; groups are disjoint, at least 2 pads, and add up to the
    board's and the manifest's counts."""
    assert "input.required.json" in rs_cases.OVERLAY
    d = ROOT / "eval/suites/rs" / f"{suite}-rs"
    man = json.loads((d / f"{suite}-rs.json").read_text())
    tot = 0
    for b in man["boards"]:
        assert "input.required.json" in b["sha256"]
        lst = C.required_of(d / b["id"] / "input.kicad_pcb")
        keys = [k for g in lst["groups"] for k in g]
        assert len(keys) == len(set(keys)) and all(len(g) > 1 for g in lst["groups"])
        n = sum(len(g) - 1 for g in lst["groups"])
        assert n == lst["counts"]["required_suite_nets"] == b["required"]["required_suite_nets"]
        assert lst["check"]["kicad_unconnected"] == lst["check"]["groups_minus_one"]
        tot += n
    assert tot == man["required"]["required_suite_nets"]
    assert man["required_generator"]["path"] == "eval/connectivity.py"
