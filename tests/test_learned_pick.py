import json
from pathlib import Path

from router.search import learned_pick as lp


def test_weights_file():
    w = json.loads(lp.WEIGHTS.read_text())
    assert len(w["w"]) == len(w["features"]) == 12


def test_rank_prefers_short_wire_and_ties_lowest_index():
    base = [10.0] * 12
    a = [20.0] * 12
    b = [5.0] * 12
    order = lp.rank([a, base, b], w=[1.0] + [0.0] * 11)   # positive weight on hpwl = better predicted
    assert order[0] == 0
    assert lp.rank([base, base, base]) == [0, 1, 2]


def test_pick_best():
    assert lp.pick_best({"1": (0, 2, 0), "2": (0, 1, 5), "3": None}) == "2"
    assert lp.pick_best({"1": None}) is None


def test_search_toy(tmp_path, monkeypatch):
    inp = tmp_path / "in.kicad_pcb"
    inp.write_text("x")
    fixed = tmp_path / "fixed.json"
    fixed.write_text("{}")

    def place(i, f, d, name, flags, limit):
        d.mkdir(parents=True)
        p = d / "placed.kicad_pcb"
        p.write_text("placed " + name)
        return p
    vals = {}

    def route(p, r, b):
        r.write_text("routed " + Path(p).read_text())
        return "ok"

    def value(r, p, dl):
        n = len(r.read_text())
        return (0, n % 7, 0)
    log = lp.search(inp, fixed, tmp_path / "out.kicad_pcb", 200, 3, tmp_path / "w", place_fn=place, route_fn=route,
                    value_fn=value, p0_fn=lambda p: True, feat_fn=lambda p: [len(p.read_text())] * 12)
    assert sum(1 for e in log["pool"] if e.get("picked")) == 3
    assert (tmp_path / "out.kicad_pcb").read_text().startswith("routed")
