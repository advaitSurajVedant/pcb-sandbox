"""bundle core step 1 (pcb-bcvs): grid obstacles, corridor capacity, lane spacing >= width + clearance. Pure python."""
import math

from router.bundle_core import corridor, draw, model, ribbons
from router.fr_keepout.lanes import seg_seg


def board(n=4, wall=None):
    conns, obst = [], []
    for k in range(n):
        y = 8 + 0.8 * k
        conns.append({"id": f"c{k}", "net": f"N{k}", "a": (5.0, y), "b": (35.0, y)})
        for x in (5.0, 35.0):
            obst.append(((x - 0.3, y - 0.3, x + 0.3, y + 0.3), ["F.Cu", "B.Cu"]))
    return {"conns": conns, "bbox": (0.0, 0.0, 40.0, 20.0), "width": 0.2, "clearance": 0.2, "netcls": {},
            "obstacles": obst + (wall or []), "segments": [], "edges": [], "keepouts": []}


def test_pitch_is_width_plus_clearance():
    assert abs(model.rule_pitch(board()) - 0.4) < 1e-9


def test_obstacle_lowers_capacity():
    d = board()
    g = model.build_grid(d)
    c0 = g.capacity("h", "F.Cu", 10, 3)
    g.add_obstacle((g.x0 + 11 * g.cell - 0.1, g.y0 + 3 * g.cell + 0.2, g.x0 + 11 * g.cell + 0.1, g.y0 + 3 * g.cell + 0.6),
                   ["F.Cu"])
    assert g.capacity("h", "F.Cu", 10, 3) < c0
    assert g.capacity("h", "B.Cu", 10, 3) == c0  # other layer untouched


def test_corridor_respects_capacity():
    d = board()
    g = model.build_grid(d)
    rb = ribbons.find_ribbons(d, model.rule_pitch(d))
    assert rb and len(rb[0]["conns"]) >= 3
    r = corridor.search(rb, g, d["conns"], model.rule_pitch(d))
    assert r["placed"]
    for key, used in r["used"].items():
        assert used <= g.capacity(*key)


def test_wall_blocks_corridor():
    wall = [((19.0, -1.0, 21.0, 21.0), ["F.Cu", "B.Cu"])]
    d = board(wall=wall)
    g = model.build_grid(d)
    rb = ribbons.find_ribbons(d, model.rule_pitch(d))
    r = corridor.search(rb, g, d["conns"], model.rule_pitch(d))
    assert r["left"] and not r["placed"]


def test_lane_spacing_at_least_width_plus_clearance():
    d = board()
    g = model.build_grid(d)
    p = model.rule_pitch(d)
    rb = ribbons.find_ribbons(d, p)
    r = corridor.search(rb, g, d["conns"], p)
    lanes, st = draw.draw(d, rb, g, r["placed"], d["conns"])
    assert st["overlaps"] == 0
    assert len(lanes) >= 2
    for i, a in enumerate(lanes):
        for b in lanes[i + 1:]:
            if a["layer"] != b["layer"]:
                continue
            m = min(seg_seg(p1, p2, q1, q2) for p1, p2 in zip(a["poly"], a["poly"][1:])
                    for q1, q2 in zip(b["poly"], b["poly"][1:]))
            assert m >= d["width"] + d["clearance"] - 1e-6, m
    assert all(not math.isnan(v) for ln in lanes for pt in ln["poly"] for v in pt)
