"""Core step 1: plan and draw ribbons on a board. plan(board_path) -> (lanes, stats) (needs pcbnew)."""
import time

import pcbnew

from router.fr_keepout import plan_input
from . import model, ribbons, corridor, draw

NM = 1e6


def pad_nets(path):
    """(x_um, y_um) -> set of net names of pads centred there."""
    b = pcbnew.LoadBoard(str(path))
    out = {}
    for fp in b.GetFootprints():
        for pd in fp.Pads():
            p = pd.GetPosition()
            out.setdefault((int(round(p.x / 1e3)), int(round(p.y / 1e3))), set()).add(pd.GetNetname())
    return out


def same_net_conns(conns, pn):
    """Drop connections whose end pads are not both on the connection's net in the board file (a lane there
    would short two nets)."""
    keep, dropped = [], 0
    for c in conns:
        ok = True
        for q in (c["a"], c["b"]):
            # stacked footprints (two nets on one centre) are left to Freerouting too
            if pn.get((int(round(q[0] * 1e3)), int(round(q[1] * 1e3))), ()) != {c["net"]}:
                ok = False
        if ok:
            keep.append(c)
        else:
            dropped += 1
    return keep, dropped


def plan(path, required=None):
    t0 = time.monotonic()
    d = plan_input.load(path, required)
    d["conns"], skipped = same_net_conns(d["conns"], pad_nets(path))
    pitch = model.rule_pitch(d)
    grid = model.build_grid(d)
    rb = ribbons.find_ribbons(d, pitch)
    r = corridor.search(rb, grid, d["conns"], pitch)
    lanes, st = draw.draw(d, rb, grid, r["placed"], d["conns"])
    st.update(corridors_placed=len(r["placed"]), corridors_left=len(r["left"]), conns=len(d["conns"]),
              skipped_conns=skipped, core_conns=len({ln["conn"] for ln in lanes}),
              runtime_s=int(round(time.monotonic() - t0)))
    return lanes, st
