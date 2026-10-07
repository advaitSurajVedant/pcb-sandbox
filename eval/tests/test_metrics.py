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
