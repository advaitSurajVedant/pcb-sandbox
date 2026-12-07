"""E591: candidate poses for bobc's 15 big parts (DS1..DS10 displays, U1..U5 driver chips), no designer data.
A "unit" k = display DS(2k-1), chip Uk, display DS(2k) in a line (the chain order of the nets: chip k drives the two
displays of its row). Five units are stacked: axis "H" = each unit runs along x, units stacked along y; axis "V" = each
unit runs along y, units side by side along x. Params: axis, disp_rot (0/90/180/270, the displays' turn), chip_rot
(90/270), order (fwd/rev units), swap (which display is first), sep (display-to-chip clearance, mm), gap (between
units, mm). The array is centred on the board centre, every pose snapped to GRID mm.
Boxes (half-extents at rot 0) come from the board's own courtyards (pcb_ops.dump)."""
from itertools import product

GRID = 0.5
GAP = 2.5
CENTRE = (100.8, 78.0)   # board centre (area 50.8..150.8 x 29..127)


def snap(v, g=GRID):
    return round(v / g) * g


def dims(box, rot):
    w, h = box[2] - box[0], box[3] - box[1]
    return (h, w) if int(rot) % 180 else (w, h)


def unit_poses(boxes, p, centre=CENTRE, snap_grid=GRID):
    """boxes {'DS': box, 'U': box}; p dict(axis, disp_rot, chip_rot, order, swap, sep, gap). Returns {ref: (x, y, rot)}."""
    dw, dh = dims(boxes["DS"], p["disp_rot"])
    cw, ch = dims(boxes["U"], p["chip_rot"])
    H = p["axis"] == "H"
    d_len, c_len = (dw, cw) if H else (dh, ch)          # extent along the unit's axis
    d_wid, c_wid = (dh, ch) if H else (dw, cw)          # extent across it
    off = c_len / 2 + p["sep"] + d_len / 2
    pitch = max(d_wid, c_wid) + p["gap"]
    units = list(range(5))
    if p["order"] == "rev":
        units.reverse()
    out = {}
    for i, k in enumerate(units):
        t = (i - 2) * pitch
        a, b = ("DS%d" % (2 * k + 1), "DS%d" % (2 * k + 2))
        if p["swap"]:
            a, b = b, a
        if H:
            pts = {a: (centre[0] - off, centre[1] + t), b: (centre[0] + off, centre[1] + t),
                   "U%d" % (k + 1): (centre[0], centre[1] + t)}
        else:
            pts = {a: (centre[0] + t, centre[1] - off), b: (centre[0] + t, centre[1] + off),
                   "U%d" % (k + 1): (centre[0] + t, centre[1])}
        for r, (x, y) in pts.items():
            rot = p["chip_rot"] if r[0] == "U" else p["disp_rot"]
            out[r] = (snap(x, snap_grid), snap(y, snap_grid), float(rot))
    return out


def candidates(boxes, seps=(4.0, 8.0)):
    """all parameter sets of the generator (64 x len(seps))."""
    res = []
    for axis, dr, cr, order, swap, sep in product("HV", (0, 90, 180, 270), (90, 270), ("fwd", "rev"), (0, 1), seps):
        res.append({"axis": axis, "disp_rot": dr, "chip_rot": cr, "order": order, "swap": swap, "sep": sep, "gap": GAP})
    return res


def falsifier_params(designer_box_dims):
    """Generator parameters that reproduce the designer's array shape before snapping: units along x stacked along y,
    displays at rot 0, chips at 270, units top to bottom, DS(odd) left. sep/gap are read from the designer's spacing
    (centre-to-centre display-chip distance and unit pitch) - used for the falsifier only, never for candidates."""
    sep, gap = designer_box_dims
    return {"axis": "H", "disp_rot": 0, "chip_rot": 270, "order": "fwd", "swap": 0, "sep": sep, "gap": gap}
