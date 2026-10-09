"""e5 (pcb-60c): footprints that share a uuid (KiCad 4 boards: all-zero or repeated uuids).

Integrity: items with the same kind, reference and uuid compare as a multiset (file order is free, any edit fails).
Adapter: eval.kicad_py import-ses restores footprints by list position; the e4 uuid-keyed restore moved every
footprint of a shared uuid onto the last one's place (18 of 18 builder c6x T0 failures).
"""
from __future__ import annotations

import shutil
from pathlib import Path

import pytest

from eval import integrity, metrics, sexpr
from eval.sexpr import Q

from .conftest import BOARD

ZERO = "00000000-0000-0000-0000-000000000000"


def share_key(tree, refs=("C1", "C2"), same_ref=True):
    """Give the footprints `refs` the all-zero uuid and (same_ref) the first one's reference; return them."""
    fps = []
    for fp in sexpr.children(tree, "footprint"):
        for p in sexpr.children(fp, "property"):
            if p[1] == "Reference" and str(p[2]) in refs:
                fps.append(fp)
    assert len(fps) == len(refs)
    for fp in fps:
        sexpr.find(fp, "uuid")[1] = Q(ZERO)
        if same_ref:
            next(p for p in sexpr.children(fp, "property") if p[1] == "Reference")[2] = Q(refs[0])
    return fps


def swap(tree, a, b):
    ia, ib = (next(i for i, c in enumerate(tree) if c is x) for x in (a, b))
    tree[ia], tree[ib] = b, a


@pytest.fixture
def dup_pair(variant):
    """(input path, variant maker) for a board whose C1 and C2 share reference and uuid."""
    inp = variant("dup_input", share_key)

    def make(name, edit):
        def mutate(t):
            a, b = share_key(t)
            edit(t, a, b)
        return variant(name, mutate)
    return inp, make


def test_shared_key_reordered_passes(dup_pair):
    inp, make = dup_pair
    r = integrity.compare(inp, make("reorder", lambda t, a, b: swap(t, a, b)))
    assert r["ok"], r["diffs"][:3]
    assert any("paired by content" in s for s in r["info"])


def test_shared_key_unchanged_order_passes(dup_pair):
    inp, make = dup_pair
    r = integrity.compare(inp, make("same", lambda t, a, b: None))
    assert r["ok"] and not r["info"], (r["diffs"][:3], r["info"])


def test_shared_key_moved_fails(dup_pair):
    def move(t, a, b):
        swap(t, a, b)
        at = sexpr.find(b, "at")
        at[1] = f"{float(at[1]) + 0.5:g}"
    inp, make = dup_pair
    r = integrity.compare(inp, make("move", move))
    assert not r["ok"] and [d["path"] for d in r["diffs"]] == ["footprint/at/1"], r["diffs"][:3]


def test_shared_key_swapped_positions_fails(dup_pair):
    """Exchanging the two places changes both footprints (their pads and nets stay with them)."""
    def exchange(t, a, b):
        pa, pb = sexpr.find(a, "at"), sexpr.find(b, "at")
        pa[1:], pb[1:] = pb[1:], pa[1:]
    inp, make = dup_pair
    assert not integrity.compare(inp, make("exchange", exchange))["ok"]


def test_shared_key_deleted_or_added_fails(dup_pair):
    import copy
    inp, make = dup_pair
    r = integrity.compare(inp, make("delete", lambda t, a, b: t.remove(a)))
    assert not r["ok"] and r["diffs"][0]["what"] == "missing in routed", r["diffs"][:3]
    r = integrity.compare(inp, make("add", lambda t, a, b: t.insert(t.index(b) + 1, copy.deepcopy(b))))
    assert not r["ok"] and r["diffs"][0]["what"] == "added in routed", r["diffs"][:3]


# ------------------------------------------------------------------ the Freerouting adapter (needs Freerouting)

@pytest.mark.skipif(not Path.home().joinpath("opt", "freerouting").exists() and not shutil.which("java"),
                    reason="Freerouting not installed")
def test_session_import_keeps_footprints_that_share_a_uuid(tmp_path):
    from eval.baselines import freerouting
    from eval.suites import build

    tree = sexpr.parse_file(BOARD)
    share_key(tree, refs=("C1", "C2"), same_ref=False)  # different references, one uuid (youtubeplaybutton C6/C12)
    src = tmp_path / "src" / "dupuuid.kicad_pcb"
    src.parent.mkdir()
    src.write_text(sexpr.dump(tree) + "\n")
    shutil.copyfile(BOARD.with_suffix(".kicad_pro"), src.with_suffix(".kicad_pro"))
    build.make_case(src, tmp_path / "c")
    inp, out = tmp_path / "c" / "input.kicad_pcb", tmp_path / "o" / "routed.kicad_pcb"
    zero = [fp for fp in sexpr.children(sexpr.parse_file(inp), "footprint") if integrity._uuid_of(fp) == ZERO]
    assert len(zero) == 2  # KiCad kept the shared uuid, so the case tests the restore
    out.parent.mkdir()
    info = freerouting.route(inp, out, budget_s=120)
    assert info["output"] == "routed" and info["import"]["footprints_flipped"] == 0
    t = metrics.tiers(inp, out)
    assert t["T0_integrity_ok"], t["detail"].get("integrity")
