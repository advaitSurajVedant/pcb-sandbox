"""eval.integrity: passes for routing-only changes, fails for every non-routing edit."""
from __future__ import annotations

from pathlib import Path

import pytest

from eval import integrity, sexpr
from eval.sexpr import Q

from .conftest import BOARD, add_short, footprint, strip_tracks, strip_zone_fills, to_kicad10_nets


def sections(r):
    return {d["section"] for d in r["diffs"]}


# ------------------------------------------------------------------ must pass

def test_identical_board_passes():
    r = integrity.compare(BOARD, BOARD)
    assert r["ok"], r["diffs"][:3]


def test_copy_in_other_dir_passes(variant):
    assert integrity.compare(BOARD, variant("copy"))["ok"]


def test_tracks_and_vias_removed_passes(variant):
    r = integrity.compare(BOARD, variant("notracks", strip_tracks))
    assert r["ok"], r["diffs"][:3]


def test_zone_fill_removed_passes(variant):
    r = integrity.compare(BOARD, variant("nofill", strip_zone_fills))
    assert r["ok"], r["diffs"][:3]


def test_added_track_passes(variant):
    # integrity ignores copper; the short is DRC's job (T1)
    r = integrity.compare(BOARD, variant("short", add_short))
    assert r["ok"], r["diffs"][:3]


def test_kicad10_net_syntax_passes(variant):
    r = integrity.compare(BOARD, variant("k10", to_kicad10_nets))
    assert r["ok"], r["diffs"][:3]
    r = integrity.compare(variant("k10b", to_kicad10_nets), BOARD)
    assert r["ok"], r["diffs"][:3]


def test_net_renumbering_passes(variant):
    def renumber(t):  # swap codes of two nets everywhere (KiCad may renumber on save)
        swap = {"1": "2", "2": "1"}

        def walk(n):
            for c in n:
                if isinstance(c, list):
                    if sexpr.head(c) == "net" and len(c) >= 2 and c[1] in swap and not isinstance(c[1], Q):
                        c[1] = swap[c[1]]
                    walk(c)
        walk(t)
    r = integrity.compare(BOARD, variant("renum", renumber))
    assert r["ok"], r["diffs"][:3]


def test_sub_tolerance_move_passes(variant):
    def nudge(t):
        at = sexpr.find(footprint(t, "C1"), "at")
        at[1] = f"{float(at[1]) + 1e-7:.9f}"
    assert integrity.compare(BOARD, variant("nudge", nudge))["ok"]


# ------------------------------------------------------------------ must fail

def _fails(r, section):
    assert not r["ok"]
    assert section in sections(r), r["diffs"][:3]


def test_moved_footprint_fails(variant):
    def move(t):
        at = sexpr.find(footprint(t, "C1"), "at")
        at[1] = f"{float(at[1]) + 0.5:g}"
    _fails(integrity.compare(BOARD, variant("move", move)), "footprint")


def test_rotated_footprint_fails(variant):
    def rot(t):
        at = sexpr.find(footprint(t, "P4"), "at")
        at[:] = at[:3] + ["90"]
    _fails(integrity.compare(BOARD, variant("rot", rot)), "footprint")


def test_flipped_layer_footprint_fails(variant):
    def flip(t):
        sexpr.find(footprint(t, "C1"), "layer")[1] = Q("B.Cu")
    _fails(integrity.compare(BOARD, variant("flip", flip)), "footprint")


def test_locked_footprint_fails(variant):
    def lock(t):
        footprint(t, "C1").insert(2, ["locked", "yes"])
    _fails(integrity.compare(BOARD, variant("lock", lock)), "footprint")


def test_deleted_footprint_fails(variant):
    def delete(t):
        t.remove(footprint(t, "C1"))
    _fails(integrity.compare(BOARD, variant("delfp", delete)), "footprint")


def test_deleted_pad_fails(variant):
    def delpad(t):
        fp = footprint(t, "C1")
        fp.remove(sexpr.children(fp, "pad")[1])
    _fails(integrity.compare(BOARD, variant("delpad", delpad)), "footprint")


def test_resized_pad_fails(variant):
    def grow(t):
        size = sexpr.find(sexpr.children(footprint(t, "C1"), "pad")[0], "size")
        size[1] = f"{float(size[1]) * 0.5:g}"
    _fails(integrity.compare(BOARD, variant("padsize", grow)), "footprint")


def test_pad_net_changed_fails(variant):
    def renet(t):
        pad = sexpr.children(footprint(t, "C1"), "pad")[0]
        sexpr.find(pad, "net")[1:] = ["1", Q("GND")]
    r = integrity.compare(BOARD, variant("padnet", renet))
    _fails(r, "footprint")


def test_renamed_net_fails(variant):
    def rename(t):
        def walk(n):
            for i, c in enumerate(n):
                if isinstance(c, Q) and c == "GND":
                    n[i] = Q("GND2")
                elif isinstance(c, list):
                    walk(c)
        walk(t)
    _fails(integrity.compare(BOARD, variant("rename", rename)), "nets")


def test_edited_outline_fails(variant):
    def edit(t):
        for g in sexpr.children(t, "gr_line"):
            if sexpr.find(g, "layer")[1] == "Edge.Cuts":
                end = sexpr.find(g, "end")
                end[1] = f"{float(end[1]) + 1:g}"
                return
    _fails(integrity.compare(BOARD, variant("outline", edit)), "outline")


def test_added_copper_graphic_fails(variant):
    def add(t):
        t.append(["gr_line", ["start", "130", "100"], ["end", "140", "100"], ["stroke", ["width", "1"], ["type", "solid"]],
                  ["layer", Q("B.Cu")], ["uuid", Q("aaaaaaaa-0000-0000-0000-000000000001")]])
    _fails(integrity.compare(BOARD, variant("grcu", add)), "drawing")


def test_changed_setup_fails(variant):
    def setup(t):
        sexpr.find(sexpr.find(t, "setup"), "pad_to_mask_clearance")[1] = "0.1"
    _fails(integrity.compare(BOARD, variant("setup", setup)), "rules")


def test_changed_zone_outline_fails(variant):
    def zone(t):
        xy = sexpr.children(sexpr.find(sexpr.find(sexpr.find(t, "zone"), "polygon"), "pts"), "xy")[0]
        xy[1] = f"{float(xy[1]) - 1:g}"
    _fails(integrity.compare(BOARD, variant("zoneoutline", zone)), "zone")


def test_changed_zone_clearance_fails(variant):
    def zone(t):
        sexpr.find(sexpr.find(sexpr.find(t, "zone"), "connect_pads"), "clearance")[1] = "0.2"
    _fails(integrity.compare(BOARD, variant("zoneclr", zone)), "zone")


def test_zone_fill_outside_outline_fails(variant):
    def fill(t):
        z = sexpr.find(t, "zone")
        z.append(["filled_polygon", ["layer", Q("B.Cu")],
                  ["pts", ["xy", "100", "100"], ["xy", "110", "100"], ["xy", "110", "110"]]])
    _fails(integrity.compare(BOARD, variant("fillout", fill)), "zone_fill")


def test_track_on_foreign_net_fails(variant):
    def foreign(t):
        t.append(["segment", ["start", "130", "100"], ["end", "131", "100"], ["width", "0.8"],
                  ["layer", Q("B.Cu")], ["net", Q("NOT_A_NET")], ["uuid", Q("aaaaaaaa-0000-0000-0000-000000000002")]])
    _fails(integrity.compare(BOARD, variant("foreign", foreign)), "tracks")


def test_changed_clearance_rule_fails(variant):
    def pro(pj):
        pj["net_settings"]["classes"][0]["clearance"] = 0.2
    _fails(integrity.compare(BOARD, variant("clr", pro=pro)), "rules")


def test_changed_min_track_width_fails(variant):
    def pro(pj):
        pj["board"]["design_settings"]["rules"]["min_track_width"] = 0.1
    _fails(integrity.compare(BOARD, variant("mtw", pro=pro)), "rules")


def test_ignored_short_severity_fails(variant):
    def pro(pj):
        pj["board"]["design_settings"]["rule_severities"]["shorting_items"] = "ignore"
    _fails(integrity.compare(BOARD, variant("sev", pro=pro)), "rules")


def test_added_drc_exclusion_fails(variant):
    def pro(pj):
        pj["board"]["design_settings"]["drc_exclusions"] = ["clearance|1|2|a|b"]
    _fails(integrity.compare(BOARD, variant("excl", pro=pro)), "rules")


def test_deleted_project_file_fails(variant):
    _fails(integrity.compare(BOARD, variant("nopro", pro_file=False)), "rules")


def test_added_custom_rules_file_fails(variant):
    p = variant("dru")
    p.with_suffix(".kicad_dru").write_text('(version 1)\n(rule "x" (constraint clearance (min 0.1mm)))\n')
    _fails(integrity.compare(BOARD, p), "rules")


def test_custom_rules_file_compared(variant, tmp_path):
    a, b = variant("dru_a"), variant("dru_b")
    a.with_suffix(".kicad_dru").write_text('(version 1)\n# comment\n(rule "x" (constraint clearance (min 0.3mm)))\n')
    b.with_suffix(".kicad_dru").write_text('(version 1)\n(rule "x"\n  (constraint clearance (min 0.3mm)))\n')
    assert integrity.compare(a, b)["ok"]
    b.with_suffix(".kicad_dru").write_text('(version 1)\n(rule "x" (constraint clearance (min 0.1mm)))\n')
    _fails(integrity.compare(a, b), "rules")


def test_unparseable_board_fails(tmp_path):
    bad = tmp_path / "bad.kicad_pcb"
    bad.write_text(BOARD.read_text()[:-5])
    r = integrity.compare(BOARD, bad)
    assert not r["ok"] and r["diffs"][0]["section"] == "parse"


def test_diffs_are_bounded(variant):
    def move_all(t):
        for fp in sexpr.children(t, "footprint"):
            at = sexpr.find(fp, "at")
            at[1] = f"{float(at[1]) + 1:g}"
    r = integrity.compare(BOARD, variant("moveall", move_all))
    assert not r["ok"] and r["n_diffs"] >= 15 and len(r["diffs"]) <= integrity.MAX_DIFFS


@pytest.mark.parametrize("path", [BOARD])
def test_runtime_under_budget(path: Path):
    import time
    t0 = time.monotonic()
    integrity.compare(path, path)
    assert time.monotonic() - t0 < 30
