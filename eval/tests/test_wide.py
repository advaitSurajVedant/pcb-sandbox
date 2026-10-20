"""e10 (task pcb-u6kj): the designers' wide widths in the rule sets (eval/wide.py) and the routing suite's own budget
(eval/run_suite.budget_of)."""
import json
from pathlib import Path

import pytest

from eval import rs_cases, rulesets, run_suite, wide, widths
from eval.suites import build

ROOT = Path(__file__).resolve().parents[2]
E9_DRU = ['(version 1)', '# e9 rule set (eval/rulesets.py): class widths, then part exceptions (a later rule wins)',
          '(rule "e9 width 0.4mm (Power)" (condition "A.NetName == \'VCC\'") (constraint track_width (min 0.4mm)))',
          '(rule "e9 fine pitch U1" (condition "x") (constraint clearance (min 0.1mm)))',
          '(rule "e9 neck U1" (condition "A.intersectsCourtyard(\'U1\')") (constraint track_width (min 0.15mm)))']


def _case(tmp_path):
    d = tmp_path / "case"
    d.mkdir()
    pro = {"board": {"design_settings": {"rules": {"min_track_width": 0.15}}},
           "net_settings": {"classes": [{"name": "Default", "priority": 2147483647, "track_width": 0.25,
                                         "clearance": 0.2},
                                        {"name": "Power", "priority": 0, "track_width": 0.4, "clearance": 0.3}],
                            "netclass_patterns": [{"netclass": "Power", "pattern": "VCC"}]}}
    (d / rulesets.PRO).write_text(json.dumps(pro, indent=2) + "\n")
    (d / rulesets.DRU).write_text("\n".join(E9_DRU) + "\n")
    (d / rulesets.REC).write_text(json.dumps({"board_rules": {"min_track_width": {"value": 0.15}}}) + "\n")
    return d


def test_floor2_rounds_down_to_a_hundredth():
    assert [wide.floor2(v) for v in (0.254, 0.6096, 1.0, 0.5, 0.29999)] == [0.25, 0.6, 1.0, 0.5, 0.29]


def test_kicad_eq_reads_a_literal_with_star_or_question_mark_as_a_case_insensitive_pattern():
    assert wide.kicad_eq("/Periphery/DSR*", "/Periphery/DSR") and wide.kicad_eq("/Periphery/DSR*", "/periphery/dsrx")
    assert wide.kicad_eq("A?", "AB") and not wide.kicad_eq("A?", "A") and not wide.kicad_eq("A?", "ABC")
    assert wide.kicad_eq("GND", "gnd") and not wide.kicad_eq("GND", "GND1")
    assert wide.kicad_eq("/3(**)", "/3(**)") and not wide.kicad_eq("/3(**)", "/3")  # no escape; brackets are plain
    assert wide.kicad_eq("[ab]", "[AB]") and not wide.kicad_eq("[ab]", "a")


def test_spill_names_the_other_nets_a_wide_rule_would_catch():
    names = {"/Periphery/DSR*", "/Periphery/DSR", "/Periphery/DTR*", "/3(**)", "GND", "gnd", "VCC"}
    assert wide.spill("/Periphery/DSR*", names) == ["/Periphery/DSR"]
    assert wide.spill("/Periphery/DTR*", names) == []
    assert wide.spill("/3(**)", names) == []
    assert wide.spill("GND", names) == ["gnd"] and wide.spill("VCC", names) == []


def test_write_puts_the_wide_rules_between_class_widths_and_part_rules(tmp_path):
    d = _case(tmp_path)
    w = {"rule": wide.RULE, "nets": [{"net": "GND", "width": 0.5}, {"net": "VCC", "width": 1.0},
                                     {"net": "+5V", "width": 0.5}], "skipped": [], "frame": {}}
    assert wide.write(d, tmp_path / "out", w) == list(wide.REWRITTEN)
    lines = (tmp_path / "out" / rulesets.DRU).read_text().splitlines()
    assert lines[:3] == E9_DRU[:3] and lines[-2:] == E9_DRU[-2:]  # the e9 text kept, the part rules last
    assert lines[4] == ('(rule "e10 wide 0.5mm" (condition "A.NetName == \'+5V\' || A.NetName == \'GND\'") '
                        '(constraint track_width (min 0.5mm)))')
    assert lines[5].startswith('(rule "e10 wide 1mm" (condition "A.NetName == \'VCC\'")')
    pro = json.loads((tmp_path / "out" / rulesets.PRO).read_text())
    assert {n: widths.effective_width(pro, n) for n in ("GND", "VCC", "+5V", "SIG")} == {
        "GND": 0.5, "VCC": 1.0, "+5V": 0.5, "SIG": 0.25}  # what the router's DSN export reads
    added = [c for c in pro["net_settings"]["classes"] if c["name"].startswith(widths.CLASS_PREFIX)]
    assert all(set(c) == {"name", "pcb_color", "priority", "schematic_color", "track_width"} for c in added)
    assert pro["board"]["design_settings"]["rules"]["min_track_width"] == 0.15
    assert json.loads((tmp_path / "out" / rulesets.REC).read_text())["wide"] == w


def test_a_board_without_a_wide_net_keeps_its_files_byte_for_byte(tmp_path):
    d = _case(tmp_path)
    assert wide.write(d, tmp_path / "out", {"nets": [], "skipped": [], "frame": {}}) == []
    assert all((d / n).read_bytes() == (tmp_path / "out" / n).read_bytes() for n in wide.REWRITTEN)


@pytest.mark.parametrize("suite", ["dev-v2", "place-v2"])
def test_the_rs2_suite_is_the_e9_suite_but_for_the_wide_boards(suite):
    p = Path(rs_cases.resolve(f"{suite}-rs2"))
    rs, _old, rs_dir = rs_cases.load(p)
    base_p = ROOT / rs["base"]["manifest"]
    assert build.sha256(base_p) == rs["base"]["sha256"] and rs["evaluator"] == "e10"
    assert rs["wide_generator"]["sha256"] == build.sha256(ROOT / "eval/wide.py")
    base = {b["id"]: b for b in json.loads(base_p.read_text())["boards"]}
    n_wide = 0
    for b in rs["boards"]:
        e9 = base[b["id"]]["sha256"]
        same = sorted(n for n in rs_cases.OVERLAY if b["sha256"][n] == e9[n])
        dru = (rs_dir / b["id"] / rulesets.DRU).read_text()
        if b["wide_nets"]:
            n_wide += b["wide_nets"]
            assert same == sorted(set(rs_cases.OVERLAY) - set(wide.REWRITTEN)) and "\n(rule \"e10 wide " in dru
            rec = json.loads((rs_dir / b["id"] / rulesets.REC).read_text())["wide"]
            assert len(rec["nets"]) == b["wide_nets"] and all(
                r["width"] >= max(wide.MIN_MM, wide.RATIO * r["class_width"]) - 1e-9 for r in rec["nets"])
        else:
            assert same == sorted(rs_cases.OVERLAY) and "e10" not in dru
        assert {k: v for k, v in b["sha256"].items() if k not in rs_cases.OVERLAY} == {
            k: v for k, v in e9.items() if k not in rs_cases.OVERLAY}
    assert n_wide == rs["wide"]["nets"] > 0


def test_the_routing_suite_has_600_s_and_the_placement_suite_no_budget_of_its_own():
    def b(name):
        p = rs_cases.resolve(name)
        return run_suite.budget_of(p, build.load(p))["wall_s_per_board"]

    assert (b("dev-v2-rs2"), b("dev-v2-rs")) == (600, 300)  # eval.place_suite keeps its pin's budget
    assert "budget" not in json.loads(Path(rs_cases.resolve("place-v2-rs2")).read_text())
