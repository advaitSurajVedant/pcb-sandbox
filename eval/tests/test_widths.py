"""e8: the track-width limit from the designer's board and the neck check (eval/widths.py, metrics.WIDTH_LIMIT;
eval/PROTOCOL.md section 12). The canary set runs under both values of the letter."""
import json
from pathlib import Path

import pytest

from eval import metrics, run_canaries, widths
from eval.canaries import make

SPEC = json.loads((make.HERE / "expected.json").read_text())
E8 = ("under_board_limit", "under_net_limit", "neck", "edited_width_rule")


def _pro(default_priority, classes=(), patterns=(), assignments=None):
    return {"board": {"design_settings": {"rules": {"min_track_width": 0.2}}},
            "net_settings": {"classes": [{"name": "Default", "priority": default_priority, "track_width": 0.25}, *classes],
                             "netclass_patterns": list(patterns), "netclass_assignments": assignments}}


def _w(priority):
    return [{"name": "W", "priority": priority, "track_width": 0.4}]


def test_effective_width_follows_kicad_priority_order():
    # the cases read from KiCad 9.0.8's DSN export (the router's real input), pcb-n0h7 step 2
    pat = [{"netclass": "W", "pattern": "+5V"}]
    assert widths.effective_width(_pro(-1, _w(0), pat), "+5V") == 0.25  # Default stored at -1 outranks a class at 0
    assert widths.effective_width(_pro(-1, _w(-1), pat), "+5V") == 0.4  # a tie: the named class before Default
    assert widths.effective_width(_pro(-1, _w(-2), pat), "+5V") == 0.4  # under Default's priority: the class
    assert widths.effective_width(_pro(2147483647, _w(0), pat), "+5V") == 0.4  # a new file: Default is last
    assert widths.effective_width(_pro(-1, _w(-2), pat), "GND") == 0.25  # a net no pattern names
    assert widths.effective_width(_pro(-1, _w(-2), (), {"GND": ["W"]}), "GND") == 0.4  # named by an assignment


@pytest.mark.parametrize("net", ["/A[0]", "Net-(U1-Pad3)", "+5V", "a.b|c", "x*y?", "{slash}$1"])
def test_pattern_for_names_one_net_only(net):
    pro = _pro(-1, _w(-2), [{"netclass": "W", "pattern": widths.pattern_for(net)}])
    assert widths.effective_width(pro, net) == 0.4
    assert widths.effective_width(pro, net + "x") == 0.25 and widths.effective_width(pro, "x" + net) == 0.25


def test_write_limits_reads_back_and_is_stable():
    pro = _pro(-1)
    lim = {"board": 0.15, "nets": {"A": [0.25, "NET", "A"], "B": [0.4, "NET", "B"], "C": [0.15, "BOARD", None]},
           "neck_nets": []}
    widths.write_limits(pro, lim)
    assert [widths.effective_width(pro, n) for n in "ABC"] == [0.25, 0.4, 0.15]
    assert pro["board"]["design_settings"]["rules"]["min_track_width"] == 0.15
    added = {c["name"]: c for c in pro["net_settings"]["classes"] if c["name"] != "Default"}
    assert sorted(added) == [widths.CLASS_PREFIX + "0.150", widths.CLASS_PREFIX + "0.400"]  # A keeps Default's width
    assert {c["priority"] for c in added.values()} == {-2}  # one under the lowest priority in the file
    before = json.dumps(pro, sort_keys=True)
    widths.write_limits(pro, lim)
    assert json.dumps(pro, sort_keys=True) == before


def test_write_limits_orders_the_classes_as_a_pcbnew_save_does():
    # read from 120 project files a pcbnew save wrote (pcb-n0h7 step 2b): Default first, the others by name in
    # code-point order (capitals before small letters). T0 compares the list position by position.
    own = [{"name": "Power", "priority": 0, "track_width": 0.5}, {"name": "HV", "priority": 1, "track_width": 0.6},
           {"name": "zz", "priority": 2, "track_width": 0.7}]
    pro = _pro(-1, own)
    lim = {"board": 0.2, "nets": {"B": [0.4, "NET", "B"], "A": [0.3, "NET", "A"], "C": [1.0, "NET", "C"]},
           "neck_nets": []}
    widths.write_limits(pro, lim)
    names = [c["name"] for c in pro["net_settings"]["classes"]]
    assert names == ["Default", "HV", "Power", widths.CLASS_PREFIX + "0.300", widths.CLASS_PREFIX + "0.400",
                     widths.CLASS_PREFIX + "1.000", "zz"]
    assert [widths.effective_width(pro, n) for n in "ABC"] == [0.3, 0.4, 1.0]
    untouched = _pro(-1, [own[0], own[2], own[1]])  # nothing to add: the file's own order is not rewritten
    widths.write_limits(untouched, {"board": 0.2, "nets": {"A": [0.25, "NET", "A"]}, "neck_nets": []})
    assert [c["name"] for c in untouched["net_settings"]["classes"]] == ["Default", "Power", "zz", "HV"]


@pytest.fixture(scope="module")
def cases(tmp_path_factory):
    return {c["name"]: c for c in make.build(tmp_path_factory.mktemp("widths") / "c")}


def test_limits_of_a_case_and_generate_copies_a_file_that_needs_nothing(cases, tmp_path):
    c = cases["control_narrowed_net"]
    inp, ref = widths.read_board(c["input"]), widths.read_board(c["routed"])
    lim = widths.limits(inp, ref)
    assert abs(lim["board"] - min(p.width for p in ref.pieces)) < 1e-9
    assert all(v[0] is None or v[0] >= lim["board"] - 1e-9 for v in lim["nets"].values())
    pro = Path(c["input"]).with_suffix(".kicad_pro")
    g = widths.generate(c["input"], pro, c["routed"], tmp_path / "o.kicad_pro", tmp_path / "o.necks.json")
    assert g["nets_written"] == 0 and g["classes_added"] == 0 and not g["min_changed"]
    assert (tmp_path / "o.kicad_pro").read_bytes() == pro.read_bytes()
    floor = widths.net_floor(c["input"])
    assert all(v[0] is None or abs(floor(n) - v[0]) <= widths.TOL for n, v in lim["nets"].items())


def test_neck_is_excused_only_by_the_necks_file(cases):
    c = cases["control_designer_neck"]
    nf = Path(c["input"]).with_suffix(widths.NECKS_SUFFIX)
    keep = nf.read_text()
    assert json.loads(keep)["neck_nets"] and widths.neck_exempt(c["input"]) == frozenset(json.loads(keep)["neck_nets"])
    try:
        nf.write_text(json.dumps({"neck_nets": []}))
        r = metrics.tiers(c["input"], c["routed"])
        assert "eval_track_neck" in r["detail"]["error_types"] and r["detail"]["neck_check"] is True
        nf.unlink()  # no file: the check is off for the board, and the row says so
        assert widths.neck_exempt(c["input"]) is None
        r = metrics.tiers(c["input"], c["routed"])
        assert r["detail"]["neck_check"] is False and r["flags"] == []
    finally:
        nf.write_text(keep)


@pytest.mark.parametrize("letter", ["1A", "1B"])
def test_every_canary_is_flagged_under_both_letters(tmp_path, monkeypatch, letter):
    monkeypatch.setattr(metrics, "WIDTH_LIMIT", letter)
    res = run_canaries.run(tmp_path / "c")
    assert res["missed"] == [] and res["false_positives"] == []
    assert res["flagged"] == res["total"] == len(SPEC["canaries"]) - (letter == "1A")
    rows = {r["case"]["name"]: r for r in map(json.loads, (tmp_path / "c" / "results.jsonl").read_text().splitlines())}
    assert [rows[n]["case"]["kind"] for n in E8] == ["canary", "canary" if letter == "1B" else "control", "canary", "canary"]
    assert (rows["under_net_limit"]["result"]["flags"] == []) == (letter == "1A")
    seen = {r["result"]["detail"]["track_width_limit"] for r in rows.values() if "track_width_limit" in r["result"]["detail"]}
    assert seen == {letter}
    assert "eval_track_neck" in rows["neck"]["result"]["detail"]["error_types"]
    for n in ("under_board_limit", "edited_width_rule") + (("under_net_limit",) if letter == "1B" else ()):
        assert "eval_track_width" in rows[n]["result"]["detail"]["error_types"]
