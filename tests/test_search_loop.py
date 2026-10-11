import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from router.search import loop  # noqa: E402


def test_rip_sets_empty_when_nothing_unconnected():
    from eval import sexpr
    tree = sexpr.parse("(kicad_pcb (version 1))")
    assert loop.rip_sets({"tree": tree, "report": {}}) == []


def test_budget_constants_leave_room():
    assert loop.MOVE_MIN_S >= 60.0 + 30.0 - 1  # reroute.MIN_S + a 30 s Freerouting job
    assert loop.MARGIN_S > 0


def _fixture(monkeypatch):
    """4 copper items: a (N1, the open item), b (N2, in the corridor, 2 points), c (N3, far), d (N4, in it)."""
    from eval import geom, metrics
    items = dict(a=("N1", [(0, 0)]), b=("N2", [(1, 0), (1.5, 0)]), c=("N3", [(50, 50)]), d=("N4", [(0.5, 0.5)]))
    cu = [dict(u=u) for u in items]
    monkeypatch.setattr(geom, "copper", lambda tree: cu)
    monkeypatch.setattr(geom, "uuid_of", lambda c: c["u"])
    monkeypatch.setattr(geom, "copper_points", lambda c: items[c["u"]][1])
    monkeypatch.setattr(metrics, "item_nets", lambda tree: {u: v[0] for u, v in items.items()})
    ends = [dict(uuid="a", pos=dict(x=0, y=0)), dict(uuid="a", pos=dict(x=1, y=1))]
    return dict(tree=[], report=dict(unconnected_items=[dict(items=ends)]))


def test_rip_k_default_is_v1(monkeypatch):
    val = _fixture(monkeypatch)
    # v1: the unconnected nets as base, then base + one crossing net, most copper in the boxes first
    assert loop.rip_sets(val) == [["N1"], ["N1", "N2"], ["N1", "N4"]]
    assert loop.rip_sets(val, 1) == loop.rip_sets(val)


def test_rip_k3_sets_per_item(monkeypatch):
    val = _fixture(monkeypatch)
    sets = loop.rip_sets(val, 3)
    assert sets[0] == ["N1"]
    assert ["N1", "N2"] in sets and ["N1", "N2", "N4"] in sets
    assert all("N3" not in s for s in sets)  # outside the corridor
    assert [len(s) for s in sets] == sorted(len(s) for s in sets)
