"""Release material of place-v2 (eval/make_place_v2.py): rule B, the suite file eval/suites/place-v2.json and its
hashes. Nothing here routes a board or runs a placer; two tests run KiCad's DRC and pcbnew on two boards."""
from __future__ import annotations

import hashlib
import json
from collections import Counter

import pytest

from eval import e2e, make_place_v1, make_place_v2 as mk, place_suite, sexpr

DROPPED = "bikedar_bikedar"  # the one pool board with a DRC item that every placement keeps
SMALL = "rgb-strip-controller__autosave-rgb-strip"  # the kept board with the fewest footprints
needs_boards = pytest.mark.skipif(not (mk.BOARDS / DROPPED).is_dir(), reason="data/boards/placement missing")
needs_runs = pytest.mark.skipif(not mk.MEASURE.is_file() or not (mk.BUILDER_PLACED / DROPPED).is_dir(),
                                reason="the measure file or the builder's placed boards are not here (runs/ is not in git)")
N = mk.NULL_UUID


def _sha(path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _suite() -> dict:
    return json.loads(mk.SUITE.read_text())


# ---------------------------------------------------------------- the suite file

def test_suite_file_names_35_kept_boards_the_dropped_one_and_p1_s_pin():
    s = _suite()
    assert s["name"] == "place-v2" and s["scorer"] == "p1" == e2e.SCORER
    assert len(s["ids"]) == 35 == len(set(s["ids"])) and len(s["ids"]) >= mk.MIN_KEPT
    assert [b["id"] for b in s["boards"]] == s["ids"] and s["pool"] == 36 == len(s["ids"]) + len(s["dropped"])
    assert [d["id"] for d in s["dropped"]] == [DROPPED] and DROPPED not in s["ids"]
    d = s["dropped"][0]
    assert d["reason"].startswith("clause 3: 1 DRC items that every placement keeps") and "invalid_outline" in d["reason"]
    assert d["input_split"]["keeps_kinds"] == {"invalid_outline": 1} and d["input_split"]["parts"]["board"] == 1
    assert s["rule"] == mk.RULE and s["input_split"] == mk.SPLIT and s["files_note"] == mk.FILES_NOTE
    # one pin for both placement suites: place-v1's, which is the scorer's
    assert s["inner_router"] == mk.PIN == make_place_v1.PIN == {k: e2e.INNER_ROUTER[k] for k in mk.PIN}


def test_ids_and_repositories_are_disjoint_from_place_v1_s():
    s, v1 = _suite(), json.loads(mk.V1_SUITE.read_text())
    mine, theirs = s["boards"] + s["dropped"], v1["boards"] + v1["dropped"]
    assert not {b["id"] for b in mine} & {b["id"] for b in theirs}
    repos = [b["repository"] for b in mine]
    assert all(repos) and len(set(repos)) == len(repos) == 36  # one board per repository
    assert not set(repos) & {b["repository"] for b in theirs}


def test_suite_file_carries_the_builder_s_hashes():
    s = _suite()
    sums = mk.read_sums()
    assert s["hashes"]["sha256"] == _sha(mk.SUMS) and s["source_manifest"]["sha256"] == _sha(mk.MANIFEST)
    assert sorted(sums) == sorted(s["ids"] + [d["id"] for d in s["dropped"]])
    for b in s["boards"] + s["dropped"]:
        assert b["sha256"] == sums[b["id"]] and list(b["sha256"]) == list(mk.FILES) == s["files"]


def test_every_kept_board_holds_the_four_clauses_by_its_record():
    s = _suite()
    for b in s["boards"]:
        t = b["input_split"]
        assert b["outline_closes"] is True and b["free"] >= mk.MIN_FREE and b["free"] + b["fixed"] == b["footprints"]
        assert t["keeps"] == 0 == sum(t["parts"][k] for k in mk.KEPT_BY_EVERY_PLACEMENT) and t["keeps_kinds"] == {}
        assert t["n"] == sum(t["kinds"].values()) == sum(t["parts"].values()) == t["parts"]["with_free"]
        assert list(t["parts"]) == list(mk.PART_CLASSES)
        w = b["witness"]
        assert w["kind"] in s["witness_kinds"] and len(w["sha256"]) == 64
        assert (w["kind"] == "reference") == (w["sha256"] == b["sha256"]["reference.kicad_pcb"])
        # the two checks of the split: the witness placement has no kept item either, and no item that the split
        # calls movable is found again on it
        assert b["witness_keeps"] == 0 == b["with_free_also_on_witness"]
    assert Counter(b["witness"]["kind"] for b in s["boards"]) == {"reference": 9, "builder-placed": 26}
    # a type at the cap with warnings only is a flag, not a reason
    assert sum(bool(b["input_split"]["capped_types"]) for b in s["boards"]) == 6


def test_protocol_names_the_suite_file_s_sha256():
    text = (mk.ROOT / "eval" / "PROTOCOL.md").read_text()
    assert f"place-v2 = eval/suites/place-v2.json (sha256\n  {_sha(mk.SUITE)})" in text


# ---------------------------------------------------------------- the rule's parts

def test_owners_maps_every_uuid_inside_a_footprint_to_it(tmp_path):
    p = tmp_path / "b.kicad_pcb"
    p.write_text('(kicad_pcb (version 20241229)\n'
                 ' (gr_line (start 0 0) (end 1 0) (layer "Edge.Cuts") (uuid "g1"))\n'
                 ' (footprint "x" (layer "F.Cu") (uuid "A") (at 1 1)\n'
                 '  (property "Reference" "U1" (at 0 0) (layer "F.SilkS") (uuid "p1"))\n'
                 '  (fp_line (start 0 0) (end 1 1) (layer "Edge.Cuts") (uuid "l1"))\n'
                 '  (pad "1" smd rect (at 0 0) (size 1 1) (layers "F.Cu") (uuid "a1")))\n'
                 ' (segment (start 0 0) (end 1 1) (width 0.2) (layer "F.Cu") (net 0) (uuid "t1")))\n')
    own, refs = mk.owners(sexpr.parse_file(p))
    assert own == {"g1": None, "A": "A", "p1": "A", "l1": "A", "a1": "A", "t1": None} and refs == {"A": "U1"}


def _rep(*items, severity="error", kind="clearance", **more) -> dict:
    return {"type": kind, "severity": severity, "items": [{"uuid": u} for u in items], **more}


def test_split_counts_error_items_by_the_footprints_they_touch():
    own = {"A": "A", "a1": "A", "a2": "A", "b1": "B", "c1": "C", "g1": None, N: "A"}  # A is free, B and C are fixed
    rep = {"violations": [
        _rep("a1", "a2", kind="solder_mask_bridge"),  # inside one footprint: every placement keeps it
        _rep("a1", "b1"),                             # a free part against another part
        _rep("a1", "g1", kind="copper_edge_clearance"),  # a free part against the board
        _rep("b1", "c1"),                             # between fixed parts
        _rep("b1", "g1", kind="copper_edge_clearance"),  # a fixed part against the board
        _rep("g1", kind="invalid_outline"),           # the board alone
        _rep("g1", N, kind="invalid_outline"),        # bikedar's item: the null uuid is no object, even as A's uuid
        _rep("a1", N, kind="annular_width"),          # one footprint and "no item"
        _rep("a1", "zz"),                             # an unknown uuid counts as an object outside footprints
        _rep("a1", "a2", severity="warning"),
        _rep("a1", "a2", excluded=True),
    ], "unconnected_items": [_rep("a1", "b1", kind="unconnected_items")]}
    assert mk.split(rep, own, free={"A"}) == {
        "n": 9, "kinds": {"annular_width": 1, "clearance": 3, "copper_edge_clearance": 2, "invalid_outline": 2,
                          "solder_mask_bridge": 1},
        "parts": {"with_free": 3, "one_part": 2, "fixed_parts": 2, "board": 2}, "keeps": 6,
        "keeps_kinds": {"annular_width": 1, "clearance": 1, "copper_edge_clearance": 1, "invalid_outline": 2,
                        "solder_mask_bridge": 1},
        "unmapped_uuids": 1, "null_uuids": 2, "capped_types": [], "capped_error_types": []}
    assert mk.split({}, own, set())["n"] == 0
    # with every part fixed nothing is movable
    assert mk.split(rep, own, free=set())["parts"]["with_free"] == 0


def test_a_type_at_the_cap_fails_closed_only_when_it_has_error_items():
    own = {"a1": "A", "b1": "B"}
    silk = {"violations": [_rep("a1", "b1", severity="warning", kind="silk_overlap")] * mk.CAP}
    s = mk.split(silk, own, free={"A"})
    assert s["capped_types"] == ["silk_overlap"] and s["capped_error_types"] == [] and s["n"] == 0
    hard = {"violations": [_rep("a1", "b1")] * mk.CAP + [_rep("a1", "b1", kind="hole_clearance")] * (mk.CAP - 1)}
    s = mk.split(hard, own, free={"A"})
    assert s["capped_types"] == ["clearance"] == s["capped_error_types"] and s["keeps"] == 0
    rec = {"outline": {"area_ok": True}, "free": 3, "input_split": s, "witness": {"kind": "reference"}, "tried": []}
    assert mk.reasons(rec) == ["clause 3: the input's DRC report is at the cap for ['clearance'], a type with error "
                               "items (cannot be decided)"]
    assert mk.reasons({**rec, "input_split": mk.split(silk, own, free={"A"})}) == []


def test_reasons_names_each_failing_clause():
    ok = {"outline": {"area_ok": True}, "free": 3, "witness": {"kind": "reference"}, "tried": [],
          "input_split": {"keeps": 0, "keeps_kinds": {}, "capped_types": [], "capped_error_types": []}}
    assert mk.reasons(ok) == []
    assert mk.reasons({**ok, "outline": {"area_ok": False}})[0].startswith("clause 1")
    assert mk.reasons({**ok, "free": 2}) == ["clause 2: 2 free parts (under 3)"]
    kept = {**ok["input_split"], "keeps": 2, "keeps_kinds": {"clearance": 2}}
    assert mk.reasons({**ok, "input_split": kept}) == ['clause 3: 2 DRC items that every placement keeps {"clearance": 2}']
    none = {**ok, "witness": None, "tried": [{"kind": "reference"}, {"kind": "builder-placed"}]}
    assert mk.reasons(none) == ["clause 4: P0 fails on reference and on builder-placed"]
    assert len(mk.reasons({**none, "free": 0, "outline": {"area_ok": False}, "input_split": kept})) == 4


# ---------------------------------------------------------------- rebuild and measure again

@needs_boards
@needs_runs
def test_rebuild_from_the_measure_file_changes_nothing():
    assert mk.main(["--check"]) == 0
    assert _suite()["measure"]["sha256"] == _sha(mk.MEASURE)


@needs_boards
@needs_runs
def test_build_fails_closed(monkeypatch):
    sums = mk.read_sums()
    wrong = {**sums, SMALL: {**sums[SMALL], "fixed.json": "0" * 64}}
    monkeypatch.setattr(mk, "read_sums", lambda: wrong)
    with pytest.raises(ValueError, match="are not SHA256SUMS'"):
        mk.build()
    monkeypatch.undo()
    monkeypatch.setattr(mk, "MIN_KEPT", 36)
    with pytest.raises(ValueError, match="35 boards kept, under 36: the Referee stops and asks again"):
        mk.build()
    monkeypatch.undo()
    monkeypatch.setattr(mk, "V1_SUITE", mk.SUITE)  # a pool that shares its ids with the other suite
    with pytest.raises(ValueError, match="boards of place-v1 in the pool"):
        mk.build()


@needs_boards
@needs_runs
@pytest.mark.parametrize("bid", [DROPPED, SMALL])
def test_measuring_a_board_again_gives_the_stored_record(tmp_path, bid):
    """KiCad's DRC and pcbnew once more on one dropped and one kept board: the facts the clauses read are the measure
    file's. On the dropped board the outline item is in the input and on the witness placement."""
    stored = {r["id"]: r for r in json.loads(mk.MEASURE.read_text())["boards"]}[bid]
    rec = mk.measure_board(bid, tmp_path)
    keys = ("sha256", "footprints", "free", "fixed", "outline", "input_split", "witness", "witness_keeps")
    assert {k: rec[k] for k in keys} == {k: stored[k] for k in keys}
    assert [(t["kind"], t["P0_ok"]) for t in rec["tried"]] == [("reference", False), ("builder-placed", True)]
    assert (tmp_path / "drc" / bid / "input_drc.json").is_file()  # KiCad's DRC JSON is kept
    if bid == DROPPED:
        assert rec["input_split"]["keeps_kinds"] == {"invalid_outline": 1} == rec["witness_keeps"]["keeps_kinds"]
        assert rec["input_split"]["null_uuids"] == 1 and mk.reasons(rec)[0].startswith("clause 3")
    else:
        assert mk.reasons(rec) == []


@needs_boards
def test_board_files_on_disk_have_the_suite_file_s_hashes():
    s = _suite()
    assert place_suite.changed_files(s, mk.BOARDS, s["ids"]) == []
    assert len(s["ids"]) * len(s["files"]) == 175
