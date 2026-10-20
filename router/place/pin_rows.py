"""Pin groups and row test for the pin-rows line (pcb-3i4h step 1). Pure geometry, no pcbnew.

A board is a dict ref -> part: {"pads": [(num, net, x, y)], "x", "y", "rot", "size"} (mm, degrees).
chip = part with >= CHIP_PADS pads. small = 2 or 3 pads. Signal nets only (<= MAX_NET_PADS pads).
"""
import math
from collections import defaultdict

CHIP_PADS = 14
MAX_NET_PADS = 4
PITCH_MAX = 2.54
MIN_PINS = 3
MIN_PARTS = 3


def _side(chip_pad, box):
    """Side of the chip's pad bounding box nearest to the pad: L R T B, or None for an interior pad."""
    x, y = chip_pad
    x0, y0, x1, y1 = box
    d = {"L": x - x0, "R": x1 - x, "T": y - y0, "B": y1 - y}
    s = min(d, key=d.get)
    w, h = x1 - x0, y1 - y0
    # interior pad of a grid array: farther than 15% of the size from every edge
    if d[s] > 0.15 * min(w, h) and min(w, h) > 0:
        return None
    return s


def find_groups(board):
    """Groups on one board: list of {chip, side, pins:[num], parts:[ref], nets:[net]}; parts sorted by pin position."""
    netpads = defaultdict(list)
    for ref, p in board.items():
        for num, net, x, y in p["pads"]:
            if net:
                netpads[net].append((ref, num))
    groups = []
    for cref, chip in board.items():
        if len(chip["pads"]) < CHIP_PADS:
            continue
        xs = [q[2] for q in chip["pads"]]
        ys = [q[3] for q in chip["pads"]]
        box = (min(xs), min(ys), max(xs), max(ys))
        pin_side = {q[0]: _side((q[2], q[3]), box) for q in chip["pads"]}
        pin_xy = {q[0]: (q[2], q[3]) for q in chip["pads"]}
        pin_net = {q[0]: q[1] for q in chip["pads"]}
        # part -> chip pins it is tied to through a signal net
        tied = defaultdict(set)
        for num, net in pin_net.items():
            if not net or len(netpads[net]) > MAX_NET_PADS or pin_side[num] is None:
                continue
            for ref, _n in netpads[net]:
                if ref != cref and len(board[ref]["pads"]) in (2, 3):
                    tied[ref].add(num)
        for side in "LRTB":
            axis = 1 if side in "LR" else 0
            pins = sorted({n for s in tied.values() for n in s if pin_side[n] == side},
                          key=lambda n: pin_xy[n][axis])
            run = []
            for n in pins:
                if run and pin_xy[n][axis] - pin_xy[run[-1]][axis] > PITCH_MAX:
                    _emit(groups, board, cref, side, run, tied, pin_xy, pin_net, axis)
                    run = []
                run.append(n)
            _emit(groups, board, cref, side, run, tied, pin_xy, pin_net, axis)
    return groups


def _emit(groups, board, cref, side, run, tied, pin_xy, pin_net, axis):
    if len(run) < MIN_PINS:
        return
    rs = set(run)
    parts = [r for r, s in tied.items() if s & rs]
    if len(parts) < MIN_PARTS:
        return
    pos = {r: sum(pin_xy[n][axis] for n in tied[r] & rs) / len(tied[r] & rs) for r in parts}
    parts.sort(key=lambda r: pos[r])
    groups.append({"chip": cref, "side": side, "pins": list(run), "parts": parts,
                   "nets": sorted({pin_net[n] for n in run})})


def _unit(group, board):
    """Axis direction along the pin run and outward normal, from the chip's own geometry on this board."""
    chip = board[group["chip"]]
    pos = {q[0]: (q[2], q[3]) for q in chip["pads"]}
    pts = [pos[n] for n in group["pins"]]
    ax = (1.0, 0.0) if group["side"] in "TB" else (0.0, 1.0)
    cx = sum(q[2] for q in chip["pads"]) / len(chip["pads"])
    cy = sum(q[3] for q in chip["pads"]) / len(chip["pads"])
    mx = sum(p[0] for p in pts) / len(pts)
    my = sum(p[1] for p in pts) / len(pts)
    if len(pts) >= 2:
        dx, dy = pts[-1][0] - pts[0][0], pts[-1][1] - pts[0][1]
        n = math.hypot(dx, dy)
        if n > 0:
            ax = (dx / n, dy / n)
    nx, ny = -ax[1], ax[0]
    if (mx - cx) * nx + (my - cy) * ny < 0:
        nx, ny = -nx, -ny
    return ax, (nx, ny)


def in_row(group, board, tol=0.25):
    """True when the group's part centres lie within one part width of a line parallel to the chip side,
    run in pin order (either direction, monotone within tol), with the same rotation mod 180."""
    ax, nv = _unit(group, board)
    chip = board[group["chip"]]
    pin_xy = {q[0]: (q[2], q[3]) for q in chip["pads"]}
    parts = group["parts"]
    off = [board[r]["x"] * nv[0] + board[r]["y"] * nv[1] for r in parts]
    along = [board[r]["x"] * ax[0] + board[r]["y"] * ax[1] for r in parts]
    width = max(board[r]["size"] for r in parts)
    med = sorted(off)[len(off) // 2]
    if any(abs(o - med) > width for o in off):
        return False
    pinpos = []
    for r in parts:
        tied = [n for n in group["pins"] if any(q[1] == pq[1] and q[1] for q in board[r]["pads"] for pq in chip["pads"] if pq[0] == n)]
        pinpos.append(sum(pin_xy[n][0] * ax[0] + pin_xy[n][1] * ax[1] for n in tied) / len(tied) if tied else 0.0)
    order = sorted(range(len(parts)), key=lambda i: (pinpos[i], i))
    seq = [along[i] for i in order]
    inc = all(b - a >= -tol for a, b in zip(seq, seq[1:]))
    dec = all(a - b >= -tol for a, b in zip(seq, seq[1:]))
    if not (inc or dec):
        return False
    rots = [board[r]["rot"] % 180 for r in parts]
    return all(min(abs(a - rots[0]), 180 - abs(a - rots[0])) < 1.0 for a in rots)


def mean_pin_length(group, board):
    """Mean straight-line distance from each chip pin of the group to the nearest same-net pad of a group part."""
    chip = board[group["chip"]]
    tot, n = 0.0, 0
    for num, net, x, y in chip["pads"]:
        if num not in group["pins"] or not net:
            continue
        ds = [math.hypot(x - q[2], y - q[3]) for r in group["parts"] for q in board[r]["pads"] if q[1] == net]
        if ds:
            tot += min(ds)
            n += 1
    return tot / n if n else None
