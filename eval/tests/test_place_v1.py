"""Release material of place-v1 (eval/make_place_v1.py): the frozen copy of the input conversion, the suite file
eval/suites/place-v1.json, and the runner's hash check. Nothing here routes a board."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import shutil
import subprocess

import pytest

from eval import e2e, make_place_v1 as mk, place_suite
from eval import place_v1_make_input as frozen

# The 3 boards of the conversion test: the 3 kept boards with the fewest footprints. One of them
# (Phased-Array-Microphone...) has input_t3 above 0, two have none.
CONVERT_BOARDS = ("PWRmeter_PWMeter", "Phased-Array-Microphone-using-FPGA_SateliteMicrophone", "rgb-led_rgb-led-v2")
CONVERTED = ("input.kicad_pcb", "fixed.json", "reference.kicad_pcb")
needs_boards = pytest.mark.skipif(not (mk.BOARDS / CONVERT_BOARDS[0]).is_dir(), reason="data/boards/placement missing")


def _sha(path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _suite() -> dict:
    return json.loads(mk.SUITE.read_text())


# ---------------------------------------------------------------- the frozen copy

def test_copy_is_the_source_at_its_commit_below_a_comment_header():
    data = mk.COPY.read_bytes()
    head, body = data.split(mk.MARK.encode(), 1)
    assert hashlib.sha256(body).hexdigest() == mk.SOURCE_SHA256
    lines = head.decode().splitlines()
    assert all(ln.startswith("#") for ln in lines)
    assert f"# Source: {mk.SOURCE} at commit {mk.SOURCE_COMMIT}" in lines
    assert f"# Source sha256: {mk.SOURCE_SHA256}" in lines
    assert data == mk.copy_bytes()  # git show SOURCE_COMMIT:SOURCE under the header: nothing edited by hand
    assert _suite()["conversion"] == {
        "frozen_copy": "eval/place_v1_make_input.py", "frozen_copy_sha256": hashlib.sha256(data).hexdigest(),
        "source": mk.SOURCE, "source_commit": mk.SOURCE_COMMIT, "source_sha256": mk.SOURCE_SHA256}
    assert frozen.__doc__ and frozen.KICAD_VERSION == "9.0.8"


@pytest.fixture(scope="module")
def converted(tmp_path_factory):
    """Each of the 3 boards' stored reference converted by the frozen copy and by the source at SOURCE_COMMIT."""
    tmp = tmp_path_factory.mktemp("place_v1_convert")
    src_py = tmp / "source_make_input.py"
    src_py.write_bytes(subprocess.run(["git", "-C", str(mk.ROOT), "show", f"{mk.SOURCE_COMMIT}:{mk.SOURCE}"],
                                      capture_output=True, check=True).stdout)
    spec = importlib.util.spec_from_file_location("source_make_input", src_py)
    assert spec is not None and spec.loader is not None
    source = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(source)
    out = {}
    for bid in CONVERT_BOARDS:
        ref = mk.BOARDS / bid / "reference.kicad_pcb"
        a = frozen.convert(ref, tmp / bid / "copy")
        b = source.convert(ref, tmp / bid / "source")
        out[bid] = {"copy": tmp / bid / "copy", "source": tmp / bid / "source", "summaries": (a, b)}
    return out


@needs_boards
@pytest.mark.parametrize("bid", CONVERT_BOARDS)
def test_copy_and_source_give_byte_equal_files(converted, bid):
    c = converted[bid]
    assert c["summaries"][0] == c["summaries"][1] and c["summaries"][0]["free"] >= 3
    for name in CONVERTED:
        assert (c["copy"] / name).read_bytes() == (c["source"] / name).read_bytes(), name


@needs_boards
@pytest.mark.parametrize("bid", CONVERT_BOARDS)
def test_copy_gives_the_suite_s_files_again(converted, bid):
    """The stored reference through the frozen copy: the stored input, fixed.json and reference, byte for byte."""
    want = {b["id"]: b["sha256"] for b in _suite()["boards"]}[bid]
    got = {name: _sha(converted[bid]["copy"] / name) for name in CONVERTED}
    assert got == {name: want[name] for name in CONVERTED}


# ---------------------------------------------------------------- the suite file

def test_suite_file_names_34_kept_boards_the_dropped_one_and_the_pin():
    s = _suite()
    assert s["name"] == "place-v1" and len(s["ids"]) == 34 == len(set(s["ids"])) and s["one_of_two"] == []
    assert [b["id"] for b in s["boards"]] == s["ids"]
    assert [d["id"] for d in s["dropped"]] == ["anima_MotorDrive"] and "anima_MotorDrive" not in s["ids"]
    d = s["dropped"][0]
    assert d["tier"] == "T2" and "2 of 2 runs" in d["reason"] and (mk.ROOT / d["report"]).is_file()
    assert len(d["runs"]) == 2 and all(r["T2"] < 1.0 for r in d["runs"])
    assert s["inner_router"] == mk.PIN == {k: e2e.INNER_ROUTER[k] for k in mk.PIN}
    assert place_suite.MANIFEST == mk.SUITE  # the runner's default is this file


def test_suite_file_carries_the_builder_s_hashes_and_input_t3_per_board():
    s = _suite()
    sums = mk.read_sums()
    assert s["hashes"]["sha256"] == _sha(mk.SUMS) and s["source_manifest"]["sha256"] == _sha(mk.MANIFEST)
    assert sorted(sums) == sorted(s["ids"] + [d["id"] for d in s["dropped"]])
    for b in s["boards"] + s["dropped"]:
        assert b["sha256"] == sums[b["id"]] and list(b["sha256"]) == list(mk.FILES) == s["files"]
        t = b["input_t3"]
        assert t["n"] == sum(t["kinds"].values()) == sum(t["parts"].values()) and list(t["parts"]) == list(
            mk.PART_CLASSES)
        assert b["free"] >= 3
    above = [b["id"] for b in s["boards"] if b["input_t3"]["n"] > 0]
    assert len(above) == 11 and "Teensy-3.5-Breakout-Boaard_Teensy_35_Breakout_v2" in above
    # every such item is inside one footprint or between fixed parts: no placement clears it
    assert all(b["input_t3"]["parts"]["with_free"] == 0 == b["input_t3"]["parts"]["other"] for b in s["boards"])


def test_input_t3_counts_error_items_by_kind_and_by_parts():
    items = {"refs": {"A": "U1", "B": "J1", "C": "J2"},
             "kinds": {"a1": ("pad", "A"), "a2": ("pad", "A"), "b1": ("pad", "B"), "c1": ("pad", "C"),
                       "A": ("footprint", "A"), "t1": ("track", None)}}
    rep = {"violations": [
        {"type": "solder_mask_bridge", "severity": "error", "items": [{"uuid": "a1"}, {"uuid": "a2"}]},
        {"type": "solder_mask_bridge", "severity": "error", "items": [{"uuid": "a1"}, {"uuid": "b1"}]},
        {"type": "courtyards_overlap", "severity": "error", "items": [{"uuid": "b1"}, {"uuid": "c1"}]},
        {"type": "malformed_courtyard", "severity": "error", "items": [{"uuid": "A"}]},
        {"type": "clearance", "severity": "error", "items": [{"uuid": "a1"}, {"uuid": "unknown"}]},
        {"type": "clearance", "severity": "error", "items": [{"uuid": "a1"}, {"uuid": "t1"}]},
        {"type": "silk_overlap", "severity": "warning", "items": [{"uuid": "a1"}]},
        {"type": "clearance", "severity": "error", "excluded": True, "items": [{"uuid": "a1"}, {"uuid": "a2"}]},
    ], "unconnected_items": [{"type": "unconnected_items", "severity": "error", "items": []}]}
    assert mk.input_t3(rep, items, free={"A"}) == {
        "n": 6, "kinds": {"clearance": 2, "courtyards_overlap": 1, "malformed_courtyard": 1, "solder_mask_bridge": 2},
        "parts": {"one_part": 2, "fixed_parts": 1, "with_free": 1, "other": 2}}
    assert mk.input_t3({}, items, set())["n"] == 0


def test_rebuild_from_the_reference_run_changes_nothing():
    if not (mk.ROOT / "runs" / "eval" / mk.REFERENCE_RUN / mk.NAME / "rows.jsonl").is_file():
        pytest.skip("the reference run under runs/ is not here (runs/ is not in git)")
    assert mk.main(["--check"]) == 0


# ---------------------------------------------------------------- the runner's hash check

@needs_boards
def test_board_files_on_disk_have_the_suite_file_s_hashes():
    s = _suite()
    assert place_suite.changed_files(s, mk.BOARDS, s["ids"]) == []
    assert place_suite.changed_files({"boards": [{"id": "x"}]}, mk.BOARDS, ["x"]) == []  # no hashes named: no check


@needs_boards
def test_runner_stops_before_scoring_when_a_board_file_is_not_the_suite_s(tmp_path):
    s = _suite()
    bid = s["ids"][0]
    root = tmp_path / "boards"
    shutil.copytree(mk.BOARDS / bid, root / bid)
    man = tmp_path / "place-v1.json"
    man.write_text(json.dumps({**s, "ids": [bid], "boards": [b for b in s["boards"] if b["id"] == bid]}))
    calls = []

    def score(*a, **k):
        calls.append(a)
        raise AssertionError("no board may be scored")

    assert place_suite.changed_files(json.loads(man.read_text()), root, [bid]) == []
    with open(root / bid / "fixed.json", "a") as f:
        f.write("\n")
    (root / bid / "input.kicad_pro").unlink()
    assert place_suite.changed_files(json.loads(man.read_text()), root, [bid]) == [
        f"{bid}/fixed.json", f"{bid}/input.kicad_pro"]
    with pytest.raises(ValueError, match="2 board files differ from the suite file"):
        place_suite.run("x", "reference", manifest=man, boards_root=root, out_root=tmp_path / "out", score_fn=score)
    assert calls == [] and not (tmp_path / "out").exists()
