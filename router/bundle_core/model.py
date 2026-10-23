"""Bundle core board model (pcb-bcvs step 1). Pure python on top of plan_input.load() output (mm units).

Rule set: pitch = worst-case track width + worst-case clearance over the board's net classes, so one lane
spacing is legal for any class pair. The coarse grid (cell = 4 pitches) holds per-layer side capacities in lanes;
obstacles are pads, existing copper, keep-outs and the board edge.
"""
from router.fr_keepout import coarse_grid
from router.fr_keepout.lanes import Checker

LAYERS = ["F.Cu", "B.Cu"]


def rule_pitch(d):
    ck = Checker(d)
    return ck.w + ck.c


def build_grid(d, layers=LAYERS, cell_pitches=4):
    pitch = rule_pitch(d)
    g = coarse_grid.CoarseGrid(d["bbox"], cell_pitches * pitch, pitch, layers)
    g.add_board(d, layers)
    return g


def side_mid(g, key):
    kind, _, ix, iy = key
    c = g.cell
    if kind == "h":
        return (g.x0 + (ix + 1) * c, g.y0 + (iy + 0.5) * c)
    return (g.x0 + (ix + 0.5) * c, g.y0 + (iy + 1) * c)
