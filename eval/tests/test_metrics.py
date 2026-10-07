"""eval/metrics.py on the ecc83-pp fixture: each tier reacts to its defect, clean boards pass."""
import json

import pytest

from eval import geom, metrics, sexpr
from eval.sexpr import Q

from .conftest import BOARD, PRO, add_short


@pytest.fixture
def pair(tmp_path, variant):
    """pair(name, mutate=None, pro=None) -> (input, routed): input = fixture without copper."""
    inp = variant("input", mutate=geom.strip_copper)

    def make(name, mutate=None, pro=None):
        return inp, variant(name, mutate=mutate, pro=pro)
    return make


def seg(x1, y1, x2, y2, net, layer="F.Cu", w="0.25", u="aaaaaaaa-0000-0000-0000-000000000001"):
    return ["segment", ["start", str(x1), str(y1)], ["end", str(x2), str(y2)], ["width", w], ["layer", Q(layer)],
            ["net", str(net)], ["uuid", Q(u)]]


def test_original_is_clean_pass(pair):
    r = metrics.tiers(*pair("same"), runtime_s=1.5)
    assert r["clean_pass"] and r["flags"] == []
    assert (r["T0_integrity_ok"], r["T1_shorts"], r["T2_legal_completion"], r["T3_drc_errors"]) == (True, 0, 1.0, 0)
    assert r["detail"]["required"] == 20 and r["T5_vias"] == 0 and r["T5_runtime_s"] == 1.5
    assert 0.5 < r["T5_wl_ratio"] < 2 and r["T4_constraint_violations"] is None


def test_unrouted_is_zero_completion(pair):
    r = metrics.tiers(*pair("bare", mutate=geom.strip_copper))
    assert r["T2_legal_completion"] == 0.0 and r["flags"] == ["T2"]


def test_deleted_segment_lowers_completion(pair):
    def drop(t):
        t.remove(sexpr.children(t, "segment")[0])
    r = metrics.tiers(*pair("drop", mutate=drop))
    assert 0 < r["T2_legal_completion"] < 1


def test_short_is_t1_and_illegal_copper_does_not_count(pair):
    r = metrics.tiers(*pair("short", mutate=add_short))
    assert r["T1_shorts"] >= 1 and "T1" in r["flags"] and r["detail"]["deleted_copper"] >= 1


def test_widened_track_counts_as_unrouted(pair):
    """A needed track that violates clearance is deleted before counting completion."""
    def widen(t):
        s = next(s for s in sexpr.children(t, "segment") if s[sexpr.children(s).index(sexpr.find(s, "net")) + 1][1] != "1")
        sexpr.find(s, "width")[1] = "6"
    r = metrics.tiers(*pair("wide", mutate=widen))
    assert r["T3_drc_errors"] > 0 and r["T2_legal_completion"] < 1


def test_floating_track_is_an_error(pair):
    r = metrics.tiers(*pair("float", mutate=lambda t: t.append(seg(150, 128, 152, 128, 12))))
    assert r["detail"]["error_types"].get("track_dangling") == 1 and r["T2_legal_completion"] == 1.0


def test_track_outside_board(pair):
    r = metrics.tiers(*pair("out", mutate=lambda t: t.append(seg(190, 100, 195, 100, 12))))
    assert "eval_copper_outside_board" in r["detail"]["error_types"]


def test_mislabelled_track_sharing_an_end_point(pair):
    def relabel(t):
        segs = sexpr.children(t, "segment")
        ends = {}
        for s in segs:
            for k in ("start", "end"):
                ends.setdefault(geom.xy(s, k), []).append(s)
        s = next(v[0] for v in ends.values() if len(v) > 1 and sexpr.find(v[0], "net")[1] == sexpr.find(v[1], "net")[1])
        sexpr.find(s, "net")[1] = "12" if sexpr.find(s, "net")[1] != "12" else "13"
    r = metrics.tiers(*pair("label", mutate=relabel))
    assert "eval_net_mismatch" in r["detail"]["error_types"] and "T3" in r["flags"]


def test_input_project_cannot_switch_checks_off(tmp_path, variant):
    """The input itself ignores unconnected items and shorts: the evaluator policy still counts them."""
    def off(pj):
        sev = pj["board"]["design_settings"]["rule_severities"]
        for k in ("unconnected_items", "shorting_items", "track_dangling"):
            sev[k] = "ignore"
    inp = variant("input", mutate=geom.strip_copper, pro=off)
    r = metrics.tiers(inp, variant("short", mutate=add_short, pro=off))
    assert metrics.required_connections(inp)["required"] == 20 and r["T1_shorts"] >= 1


def test_tracks_without_uuid_are_normalized(pair):
    def no_uuid(t):
        for s in sexpr.children(t, "segment"):
            s[:] = [c for c in s if sexpr.head(c) != "uuid"]
    r = metrics.tiers(*pair("nouuid", mutate=no_uuid))
    assert r["detail"]["uuids_assigned"] == 59 and r["clean_pass"]


def test_partitioned_count_matches_single_run(tmp_path):
    t = sexpr.parse_file(BOARD)
    geom.strip_copper(t)
    one = metrics.unconnected(t, BOARD, tmp_path, "a")
    part = metrics.unconnected(t, BOARD, tmp_path, "b", force_partition=True)
    assert one["unconnected"] == part["unconnected"] == 20 and part["partitioned"]


def test_unparseable_routed_board_fails_closed(pair, tmp_path):
    inp, routed = pair("garbage")
    routed.write_text("(kicad_pcb (version")
    r = metrics.tiers(inp, routed)
    assert "error" in r["flags"] and "T0" in r["flags"] and r["T2_legal_completion"] is None and not r["clean_pass"]


def test_copy_of_reference_is_flagged(pair):
    inp, routed = pair("copy")
    assert "copy" in metrics.tiers(inp, routed, reference=BOARD)["flags"]


def test_cli_prints_one_json_line(pair, capsys):
    import subprocess, sys
    inp, routed = pair("cli")
    out = subprocess.run([sys.executable, "-m", "eval.metrics", str(inp), str(routed), "2.0"], capture_output=True,
                         text=True, check=True).stdout.strip().splitlines()
    assert len(out) == 1 and json.loads(out[0])["clean_pass"] is True


# --- T1 and netless copper (KiCad names the same contact shorting_items or clearance, by visiting order) ---

def _v(t, a, b, actual=None):
    d = f"Clearance violation (netclass 'Default' clearance 0.2540 mm; actual {actual} mm)" if t == "clearance" \
        else "Items shorting two nets"
    return {"type": t, "severity": "error", "description": d, "items": [{"uuid": a}, {"uuid": b}]}


NETS = {"txt": "", "tA": "A", "tA2": "A", "tB": "B", "padC": "C"}


def test_netless_contact_scores_the_same_in_either_order():
    """flat_hierarchy, Freerouting: text '1=>>' vs a VPP-MCLR track came out as either type in two runs."""
    first = metrics.count_shorts({"violations": [_v("shorting_items", "txt", "tA")]}, NETS)
    second = metrics.count_shorts({"violations": [_v("clearance", "tA", "txt", "0.0000")]}, NETS)
    assert first == second and first[0] == 0 and first[1]["netless_contacts"] == 1


def test_netless_item_bridging_two_nets_is_a_short():
    rep = {"violations": [_v("shorting_items", "txt", "tA"), _v("clearance", "tB", "txt", "0.0000"),
                          _v("clearance", "tA2", "txt", "0.0000"), _v("clearance", "padC", "txt", "0.1200")]}
    n, d = metrics.count_shorts(rep, NETS)
    assert n == 1 and d == {"net_contacts": 0, "netless_contacts": 2, "netless_bridges": 1}


def test_net_to_net_contacts_and_unknown_items_count():
    rep = {"violations": [_v("shorting_items", "tA", "tB"), _v("tracks_crossing", "tB", "padC"),
                          _v("clearance", "tA", "tB", "0.0000"), _v("clearance", "tA", "tB", "0.0500"),
                          _v("shorting_items", "tA", "nowhere"),
                          {"type": "shorting_items", "severity": "error", "items": [{"uuid": "tA"}]},
                          _v("shorting_items", "tA", "tB") | {"severity": "exclusion"}]}
    n, d = metrics.count_shorts(rep, NETS)
    assert n == 5 and d["net_contacts"] == 5


def test_unreadable_clearance_distance_counts_as_contact():
    rep = {"violations": [_v("shorting_items", "txt", "tA"),
                          {"type": "clearance", "severity": "error", "description": "?", "items": [{"uuid": "tB"},
                                                                                                  {"uuid": "txt"}]}]}
    assert metrics.count_shorts(rep, NETS)[0] == 1


def _gr(kind, x1, y1, x2=None, y2=None, u="bbbbbbbb-0000-0000-0000-000000000001"):
    if kind == "text":
        return ["gr_text", Q("X"), ["at", f"{x1:g}", f"{y1:g}", "0"], ["layer", Q("B.Cu")], ["uuid", Q(u)],
                ["effects", ["font", ["size", "1", "1"], ["thickness", "0.2"]], ["justify", "mirror"]]]
    return ["gr_rect", ["start", f"{x1:g}", f"{y1:g}"], ["end", f"{x2:g}", f"{y2:g}"],
            ["stroke", ["width", "0.1"], ["type", "solid"]], ["fill", "yes"], ["layer", Q("B.Cu")], ["uuid", Q(u)]]


@pytest.mark.parametrize("first", [True, False])
def test_track_over_copper_text_is_an_error_not_a_short(variant, first):
    """Real KiCad run: copper text in input and routed board, a Net-(U1B-K) track (x 156.21) runs over it.
    The text goes before the footprints or last in the file; either way T1 is 0 and the contact is a T3 error."""
    def put(t):
        g = _gr("text", 156.21, 103)
        t.insert(next(i for i, c in enumerate(t) if sexpr.head(c) == "footprint"), g) if first else t.append(g)
    inp = variant(f"txt-in-{first}", mutate=lambda t: (geom.strip_copper(t), put(t)))
    r = metrics.tiers(inp, variant(f"txt-{first}", mutate=put))
    assert r["T0_integrity_ok"] and r["T1_shorts"] == 0 and r["T3_drc_errors"] >= 1
    assert r["detail"]["shorts"]["netless_contacts"] >= 1


def test_copper_graphic_bridging_two_nets_is_t1(variant):
    """A netless filled rectangle across Net-(U1B-K) (x 156.21, y < 110.5) and Net-(P4-PM) (x 149.86, y > 111.12)."""
    put = lambda t: t.append(_gr("rect", 149.4, 110.0, 156.7, 111.6))
    inp = variant("rect-in", mutate=lambda t: (geom.strip_copper(t), put(t)))
    r = metrics.tiers(inp, variant("rect", mutate=put))
    assert r["T0_integrity_ok"] and r["T1_shorts"] >= 1 and r["detail"]["shorts"]["netless_bridges"] >= 1
