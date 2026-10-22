"""e11 pour rule (eval/pours.py): the three conditions, fail-closed geometry, and no change for boards without an
added zone. The canaries (eval/canaries: pour_*, control_legal_pour) cover the whole path on a real board."""
from __future__ import annotations

import copy

from eval import integrity, pours, sexpr
from eval.sexpr import Q

SQ = [[0, 0], [10, 0], [10, 10], [0, 10]]


def _view(zone_polys, board=SQ, keeps=(), closed=True, layers=("F.Cu",)):
    return {"closed": closed, "board": [{"outer": board, "holes": []}],
            "keepouts": [{"layers": list(kl), "polys": [{"outer": kp, "holes": []}]} for kl, kp in keeps],
            "zones": {"u1": {"layers": list(layers), "rule_area": False, "net": "GND",
                             "polys": [{"outer": zone_polys, "holes": []}]}}}


def test_a_zone_inside_the_board_and_clear_of_keepouts_passes():
    v = _view([[1, 1], [9, 1], [9, 9], [1, 9]], keeps=[(("F.Cu",), [[20, 20], [21, 20], [21, 21]])])
    assert pours.geometry_problem(v, "u1", ["F.Cu"]) is None


def test_a_zone_past_the_board_edge_fails_and_says_how_much():
    why = pours.geometry_problem(_view([[5, 5], [12, 5], [12, 9], [5, 9]]), "u1", ["F.Cu"])
    assert why.startswith("outline lies 8.0000 mm2 outside")


def test_a_keepout_counts_only_on_the_zone_s_layers():
    keep = [[2, 2], [3, 2], [3, 3], [2, 3]]
    inner = [[1, 1], [9, 1], [9, 9], [1, 9]]
    assert pours.geometry_problem(_view(inner, keeps=[(("B.Cu",), keep)]), "u1", ["F.Cu"]) is None
    assert "keep-out 0" in pours.geometry_problem(_view(inner, keeps=[(("F.Cu", "B.Cu"), keep)]), "u1", ["F.Cu"])


def test_an_open_board_outline_fails_closed():
    assert "not closed" in pours.geometry_problem(_view(SQ, closed=False), "u1", ["F.Cu"])


def _zone(uuid="u1", net=("1", "GND"), layer="F.Cu", keepout=False):
    z = ["zone", ["net", net[0]], ["net_name", Q(net[1])], ["layer", Q(layer)], ["uuid", Q(uuid)],
         ["polygon", ["pts", ["xy", "1", "1"], ["xy", "9", "1"], ["xy", "9", "9"]]]]
    if keepout:
        z.insert(4, ["keepout", ["tracks", "not_allowed"]])
    return z


def test_first_checks_name_each_reason():
    cu = ["F.Cu", "B.Cu"]
    nm = {1: "GND", 2: "VCC"}
    f = pours._first_checks
    assert f(_zone(), nm, set(), {"GND"}, cu)[1] is None
    assert "not a net" in f(_zone(net=("7", "X")), nm, set(), {"GND"}, cu)[1]
    assert "not a net" in f(_zone(net=("0", "")), {0: ""}, set(), {"GND"}, cu)[1]
    assert "copper layers" in f(_zone(layer="F.SilkS"), nm, set(), {"GND"}, cu)[1]
    assert "keep-out" in f(_zone(keepout=True), nm, set(), {"GND"}, cu)[1]
    assert "uuid" in f(_zone(), nm, {"u1"}, {"GND"}, cu)[1]


def test_a_failed_kicad_view_fails_every_zone_that_reached_it(tmp_path):
    from eval.tests.conftest import BOARD

    t = sexpr.parse_file(BOARD)
    A = integrity.Board(BOARD)
    net = next(iter(sorted(A.nets_used - {""})))
    code = next(k for k, v in A.netmap.items() if v == net) if A.netmap else Q(net)
    z = _zone(uuid="11111111-2222-3333-4444-555555555555", net=(str(code), net), layer=pours.copper_layers(t)[0])
    t2 = copy.deepcopy(t)
    t2.append(z)
    rtd = tmp_path / "r.kicad_pcb"
    rtd.write_text(sexpr.dump(t2) + "\n")
    B = integrity.Board(rtd)

    def boom(*a, **k):
        raise RuntimeError("no pcbnew")

    recs = pours.check(A, B, BOARD, rtd, {"zone x": z}, view_fn=boom)
    assert [(r["ok"], r["why"]) for r in recs] == [(False, "pour check could not run: no pcbnew")]


def test_a_board_without_an_added_zone_reads_as_before():
    from eval.tests.conftest import BOARD

    r = integrity.compare(BOARD, BOARD)
    assert r["ok"] and "added_zones" not in r and not any("pour" in s for s in r["info"])
