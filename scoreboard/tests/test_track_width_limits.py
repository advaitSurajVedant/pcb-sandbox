"""scoreboard/tools/track_width_limits.py on made-up boards: a net that joins, one that does not (BOARD fall-back),
a joined net without a reference piece, a board without a reference, RAISE / LOWER / SAME at TOL, the reference
kinds of both suite layouts, the hash gate of the inputs, control b with a case that must fail, and --check."""
import hashlib
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _load(name, rel):
    s = importlib.util.spec_from_file_location(name, ROOT / rel)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


H = _load("_twr_helpers_for_limits", "scoreboard/tests/test_track_width_readings.py")  # modern(), old(); registers M
T = _load("track_width_limits", "scoreboard/tools/track_width_limits.py")
M = T.M

FPS = H.FPS + [("J1", [("1", "D")])]                      # D's only pad is not in the reference
REF_SEGS = [("SIG", 0.4, "F.Cu", 0, 0, 5, 0), ("GND", 0.25, "F.Cu", 0, 1, 5, 1), ("GND", 0.3, "F.Cu", 5, 1, 9, 1)]
PRO = {"board": {"design_settings": {"rules": {"min_track_width": 0.3}}},
       "net_settings": {"classes": [{"name": "Default", "track_width": 0.3}, {"name": "wide", "track_width": 0.4005},
                                    {"name": "thin", "track_width": 0.2}],
                        "netclass_patterns": [{"pattern": "A", "netclass": "wide"}, {"pattern": "B", "netclass": "thin"}]}}


def boards(tmp_path, ref_segs=REF_SEGS):
    inp = M.read_board(H.modern(tmp_path, "input.kicad_pcb", FPS, []))
    ref = M.read_board(H.old(tmp_path, "raw.kicad_pcb", H.OLD_FPS, ref_segs))
    (tmp_path / "input.kicad_pro").write_text(json.dumps(PRO))
    return inp, ref, M.load_given(tmp_path / "input.kicad_pro")


def test_limit_sources_and_directions(tmp_path):
    inp, ref, given = boards(tmp_path)
    rows = {r[0]: r for r in T.limits(inp, ref, given)}
    assert sorted(rows) == ["A", "B", "C", "D"]
    # net, reference_net, limit_net, source, limit_board, given, direction, raise_1a, under_min, under_floor
    assert rows["A"][1:7] == ("SIG", 0.4, "NET", 0.25, 0.4005, "SAME")          # joins; given within TOL of the limit
    assert rows["B"][1:7] == ("GND", 0.25, "NET", 0.25, 0.2, "RAISE")           # the narrowest of two widths
    assert rows["C"][1:7] == ("+5V", 0.25, "BOARD", 0.25, 0.3, "LOWER")         # joined, no reference piece
    assert rows["D"][1:7] == ("", 0.25, "BOARD", 0.25, 0.3, "LOWER")            # does not join
    assert [rows[n][7] for n in "ABCD"] == [False, True, False, False]            # RAISE-1A: given < board limit
    assert [rows[n][8] for n in "ABCD"] == [False, True, True, True]              # UNDER-MIN against 0.3
    c = T.board_counts(list(rows.values()))
    assert (c["nets"], c["joined"], c["source_net"], c["source_board"], c["source_none"]) == (4, 3, 2, 2, 0)
    assert (c["RAISE"], c["LOWER"], c["SAME"], c["RAISE-1A"], c["UNDER-MIN"]) == (1, 2, 1, 1, 3)
    assert (c["changes"], c["changes_1a"], c["distinct_limit_widths"]) == ("BOTH", True, 2)


def test_direction_at_tol():
    assert T.direction_of(0.2495, 0.25) == "SAME" and T.direction_of(0.2505, 0.25) == "SAME"
    assert T.direction_of(0.2485, 0.25) == "RAISE" and T.direction_of(0.2515, 0.25) == "LOWER"
    assert T.direction_of(0.3, None) == "NO-LIMIT" and T.direction_of(None, 0.25) == "NO-GIVEN"


def test_no_reference_and_reference_without_pieces_give_no_limit(tmp_path):
    inp, _, given = boards(tmp_path)
    bare = M.read_board(H.old(tmp_path, "bare.kicad_pcb", H.OLD_FPS, []))
    for ref in (None, bare):
        rows = T.limits(inp, ref, given)
        assert {(r[2], r[3], r[4], r[6], r[7], r[8]) for r in rows} == {(None, "NONE", None, "NO-LIMIT", False, False)}
        c = T.board_counts(rows)
        assert (c["changes"], c["stays_why"], c["changes_1a"]) == ("STAYS", "no_limit", False)


def test_a_board_stays_only_when_every_net_reads_same(tmp_path):
    inp, ref, given = boards(tmp_path, [("SIG", 0.3, "F.Cu", 0, 0, 5, 0)])
    given["patterns"], given["classes"] = [], {"Default": 0.3}
    c = T.board_counts(T.limits(inp, ref, given))
    assert (c["SAME"], c["changes"], c["stays_why"]) == (4, "STAYS", "all_same")
    c = T.board_counts(T.limits(inp, ref, None))                                 # no project file: nothing to compare
    assert (c["NO-GIVEN"], c["changes"], c["stays_why"]) == (4, "STAYS", "mixed")
    given["classes"] = {"Default": 0.2}
    c = T.board_counts(T.limits(inp, ref, given))
    assert (c["changes"], c["net_source_change"]) == ("RAISE-ONLY", True)        # A rises to its own net's 0.3
    given["classes"], given["patterns"] = {"Default": 0.2, "wide": 0.3}, [("A", "wide")]
    c = T.board_counts(T.limits(inp, ref, given))                                # A is SAME; B, C, D rise by fall-back
    assert (c["changes"], c["RAISE"], c["net_source_change"]) == ("RAISE-ONLY", 3, False)
    given["patterns"] = []
    given["classes"] = {"Default": 0.5}
    assert T.board_counts(T.limits(inp, ref, given))["changes"] == "LOWER-ONLY"


def test_control_b_reads_zero_and_can_fail(tmp_path, monkeypatch):
    _, ref, _ = boards(tmp_path)
    assert T.self_narrower(ref) == 0
    monkeypatch.setattr(M, "join", lambda ours, r: ({"SIG": "GND", "GND": "SIG", "+5V": "+5V"}, {}))
    assert T.self_narrower(ref) == 2                                             # both GND pieces under SIG's 0.4


def _sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def _place_board(root, bid, with_ref=False):
    d = root / bid
    d.mkdir(parents=True)
    H.modern(d, "input.kicad_pcb", FPS, [])
    (d / "input.kicad_pro").write_text(json.dumps(PRO))
    hashes = {"input.kicad_pcb": _sha(d / "input.kicad_pcb"), "input.kicad_pro": _sha(d / "input.kicad_pro")}
    if with_ref:
        H.modern(d, "reference.kicad_pcb", FPS, [("A", 0.35, "F.Cu", 0, 0, 5, 0)])
        hashes["reference.kicad_pcb"] = _sha(d / "reference.kicad_pcb")
    return {"id": bid, "sha256": hashes}


def test_place_layout_kinds_hash_gate_and_check(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(M, "FIXTURES", tmp_path / "fixtures")
    root = tmp_path / "boards"
    bs = [_place_board(root, b, with_ref=b in ("b2", "b5")) for b in ("b1", "b2", "b3", "b4", "b5")]
    (tmp_path / "fixtures" / "b1").mkdir(parents=True)
    H.old(tmp_path / "fixtures" / "b1", "raw.kicad_pcb", H.OLD_FPS, REF_SEGS)
    bs[3]["sha256"]["input.kicad_pro"] = "0" * 64                                # b4: another project file
    bs[4]["sha256"]["reference.kicad_pcb"] = "0" * 64                            # b5: another reference
    (tmp_path / "m.json").write_text(json.dumps({"boards_root": "unused", "boards": bs}))
    cfg = tmp_path / "cfg.json"
    cfg.write_text(json.dumps({"suites": [{"name": "made", "manifest": str(tmp_path / "m.json"), "layout": "place",
                                           "root": str(root)}]}))
    out = tmp_path / "out"
    args = ["--cfg", str(cfg), "--out", str(out), "--workers", "1"]
    assert T.main(args) == 0
    s = json.loads((out / "summary.json").read_text())["suites"]["made"]
    # kinds count every board of the suite: b4 (not tabled) has no fixture and no reference file either
    assert s["reference_kind"] == {"DESIGNER": 1, "NO-REFERENCE": 2, "REFERENCE-HASH": 1, "SUITE-REFERENCE": 1}
    assert s["reference_kind_names"]["NO-REFERENCE"] == ["b3", "b4"]
    assert s["not_tabled"] == {"b4": "INPUT-HASH"} and (s["boards"], s["tabled"]) == (5, 4)
    # b2: A lowers to its own 0.35, the three other nets fall back to the board's 0.35 and rise
    assert s["changes"] == {"BOTH": 2, "STAYS": 2} and s["stays"] == {"b3": "no_limit", "b5": "no_limit"}
    assert s["request_line"] == "made: 4C with 1B changes the rule file of 2 of 5 boards (4 tabled)"
    assert s["control_b"] == {"boards_with_reference": 2, "reference_pieces": 4, "pieces_narrower_than_own_limit": 0,
                              "boards": []}
    lines = (out / "limits.tsv").read_text().splitlines()
    assert lines[0].split("\t") == list(T.LIMIT_COLS) and len(lines) == 1 + 4 * 4
    assert "made\tb2\tA\tA\t0.35\tNET\t0.35\t0.4005\tLOWER\t0\t0\t0" in lines
    assert T.main(args + ["--check"]) == 0
    (out / "limits.tsv").write_text((out / "limits.tsv").read_text().replace("LOWER", "SAME", 1))
    assert T.main(args + ["--check"]) == 1                                       # a stored table that was edited
    assert len(capsys.readouterr().out.splitlines()) <= 20


def test_dev_layout_planted_and_suite_reference(tmp_path, monkeypatch):
    monkeypatch.setattr(M, "FIXTURES", tmp_path / "fixtures")
    root, bs = tmp_path / "suites", []
    for bid, family, has_ref in (("synth-1", "synth-planted-v0", True), ("gh-1", "github:x/y", True),
                                 ("gh-2", "github:x/z", False)):
        d = root / bid
        d.mkdir(parents=True)
        H.modern(d, "input.kicad_pcb", FPS, [])
        (d / "input.kicad_pro").write_text(json.dumps(PRO))
        H.modern(d, "reference.kicad_pcb", FPS, [("B", 0.2, "F.Cu", 0, 0, 5, 0)])
        bs.append({"id": bid, "family": family, "reference": has_ref,
                   "input_sha256": T.build.file_hashes(d / "input.kicad_pcb"),
                   "reference_sha256": T.build.file_hashes(d / "reference.kicad_pcb")})
    (tmp_path / "dev.json").write_text(json.dumps({"suite": "made-dev", "boards": bs}))
    cfg = {"suites": [{"name": "made-dev", "manifest": str(tmp_path / "dev.json"), "layout": "dev", "root": str(root)}]}
    tasks = T.tasks_of(cfg)
    assert [(t["board"], t["kind"], t["status"]) for t in tasks] == [
        ("synth-1", "PLANTED", "ok"), ("gh-1", "SUITE-REFERENCE", "ok"), ("gh-2", "NO-REFERENCE", "ok")]
    s = T.summarize([T._one(t) for t in tasks])["made-dev"]
    assert s["by_kind"]["PLANTED"] == {"boards": 1, "changes": 1, "changes_1a": 0}
    # each of the two boards with a reference: B is SAME at 0.2, A, C and D lower to the board's 0.2
    assert s["direction"] == {"RAISE": 0, "LOWER": 6, "SAME": 2, "NO-LIMIT": 4, "NO-GIVEN": 0}
    (root / "synth-1" / "input.kicad_pro").write_text("{}")                      # the input no longer has the hash
    assert T.tasks_of(cfg)[0]["status"] == "INPUT-HASH"
