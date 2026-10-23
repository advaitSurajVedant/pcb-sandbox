"""Draw ribbons lane by lane at the minimum pitch (concentric corners via bisector offsets), one layer per ribbon.
Every lane is checked against pads, edge, keep-outs and the lanes already kept; illegal lanes are dropped, never
written. Pad stubs are added so a lane is a full pad-to-pad connection."""
from router.fr_keepout import lanes as L
from .model import side_mid


def draw(d, ribbons, grid, placed, conns):
    by_id = {c["id"]: c for c in conns}
    lanes, st = L.draw_lanes(d, ribbons, grid, placed, by_id, side_mid)
    st["ribbons_found"] = len(ribbons)
    return lanes, st
