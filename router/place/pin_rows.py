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


# ---------------------------------------------------------------- the row pass (pcb-qfkv, opt-in)
GAP = 0.3        # mm between the chip's box and the row
SEP = 0.2        # mm between neighbouring row parts
SLIDES = (0.0, -1.5, 1.5, -3.0, 3.0)   # mm along the side tried for each offset
OFFSETS = (0.0, 0.7, 1.5, 2.5, 4.0)   # extra mm out from the chip tried in turn when the nearest row is taken


def _load(b):
    out = {}
    for fp in b.GetFootprints():
        pads = [(p.GetNumber(), p.GetNetname(), p.GetPosition().x / 1e6, p.GetPosition().y / 1e6) for p in fp.Pads()]
        bb = fp.GetBoundingBox(False)
        c = fp.GetPosition()
        out[fp.GetReference()] = {"pads": pads, "x": c.x / 1e6, "y": c.y / 1e6, "rot": fp.GetOrientationDegrees(),
                                  "size": max(bb.GetWidth(), bb.GetHeight()) / 1e6}
    return out


def _bb(fp):
    """Courtyard box of the part (pads' box if it has none), mm."""
    import pcbnew
    try:
        cy = fp.GetCourtyard(fp.GetLayer())
        if cy.OutlineCount() > 0:
            r = cy.BBox()
            return (r.GetX() / 1e6, r.GetY() / 1e6, (r.GetX() + r.GetWidth()) / 1e6, (r.GetY() + r.GetHeight()) / 1e6)
    except Exception:
        pass
    r = pcbnew.BOX2I()
    for p in fp.Pads():
        r.Merge(p.GetBoundingBox())
    if r.GetWidth() == 0:
        r = fp.GetBoundingBox(False)
    return (r.GetX() / 1e6, r.GetY() / 1e6, (r.GetX() + r.GetWidth()) / 1e6, (r.GetY() + r.GetHeight()) / 1e6)


def _hit(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def apply_rows(placed_path, out_path, fixed=None) -> dict:
    """Move each group's parts into a row parallel to the chip side, in pin order, at the pins' positions along the
    side, one offset out from the chip's box, pad on the chip-pin net facing the chip. A group is skipped (left as
    placed) if a part would leave the outline, overlap another part, or is fixed (fixed = fixed.json path/dict/uuids)."""
    import time
    import pcbnew
    t0 = time.monotonic()
    fx = set()
    if fixed is not None:
        from eval.placement import load_fixed
        fx = load_fixed(fixed)
    b = pcbnew.LoadBoard(str(placed_path))
    fps = {fp.GetReference(): fp for fp in b.GetFootprints()}
    edge = b.GetBoardEdgesBoundingBox()
    outline = (edge.GetX() / 1e6, edge.GetY() / 1e6, (edge.GetX() + edge.GetWidth()) / 1e6,
               (edge.GetY() + edge.GetHeight()) / 1e6) if edge.GetWidth() > 0 else None
    groups = find_groups(_load(b))
    n_row = n_skip = 0
    moved = set()
    why = []
    for g in groups:
        board = _load(b)
        chip = board[g["chip"]]
        parts = g["parts"]
        if any(r in moved or fps[r].m_Uuid.AsString() in fx for r in parts):
            n_skip += 1
            continue
        ax, nv = _unit(g, board)
        pin_xy = {q[0]: (q[2], q[3]) for q in chip["pads"]}
        pin_net = {q[0]: q[1] for q in chip["pads"]}
        gnets = {pin_net[n] for n in g["pins"] if pin_net[n]}
        cb = _bb(fps[g["chip"]])
        corners = [(cb[0], cb[1]), (cb[2], cb[1]), (cb[0], cb[3]), (cb[2], cb[3])]
        face = max(c[0] * nv[0] + c[1] * nv[1] for c in corners) + GAP
        saved = {r: (fps[r].GetPosition(), fps[r].GetOrientationDegrees()) for r in parts}
        want, ok = [], True
        for r in parts:
            tp = [n for n in g["pins"] if pin_net[n] and any(q[1] == pin_net[n] for q in board[r]["pads"])]
            if not tp:
                ok = False
                break
            want.append(sum(pin_xy[n][0] * ax[0] + pin_xy[n][1] * ax[1] for n in tp) / len(tp))
        if not ok:
            n_skip += 1
            continue
        # turn each part so its pad on a group net lies on the chip side of the part centre
        for r in parts:
            fp = fps[r]
            cp = next(p for p in fp.Pads() if p.GetNetname() in gnets)
            vx = (cp.GetPosition().x - fp.GetPosition().x) / 1e6
            vy = (cp.GetPosition().y - fp.GetPosition().y) / 1e6
            if math.hypot(vx, vy) > 0.05:
                delta = math.degrees(math.atan2(-nv[1], -nv[0]) - math.atan2(vy, vx))
                if abs(delta / 90.0 - round(delta / 90.0)) < 0.1:
                    delta = round(delta / 90.0) * 90.0
                # y grows downward: KiCad angles are counter-clockwise on screen, so the sign flips
                fp.SetOrientationDegrees((fp.GetOrientationDegrees() - delta) % 360.0)
        info = []
        for r in parts:
            bx = _bb(fps[r])
            xs = [(bx[0], bx[1]), (bx[2], bx[1]), (bx[0], bx[3]), (bx[2], bx[3])]
            c = fps[r].GetPosition()
            c = (c.x / 1e6, c.y / 1e6)
            al = [(p[0] - c[0]) * ax[0] + (p[1] - c[1]) * ax[1] for p in xs]
            nl = [(p[0] - c[0]) * nv[0] + (p[1] - c[1]) * nv[1] for p in xs]
            info.append((min(al), max(al), min(nl), max(nl)))
        pos = []
        for i, (a0, a1, n0, n1) in enumerate(info):
            x = want[i]
            if pos:
                x = max(x, pos[-1] + info[i - 1][1] - a0 + SEP)
            pos.append(x)
        shift = sum(w - x for w, x in zip(want, pos)) / len(pos)
        pos = [x + shift for x in pos]
        bad = True
        others = {r2: _bb(f2) for r2, f2 in fps.items() if r2 not in parts}
        for extra in OFFSETS:   # nearest row that is free
            for sh in SLIDES:   # then slid along the side
                for r, x, (a0, a1, n0, _n1) in zip(parts, pos, info):
                    ca = x + sh - (a0 + a1) / 2.0
                    cn = face + extra - n0
                    fps[r].SetPosition(pcbnew.VECTOR2I(int(round((ca * ax[0] + cn * nv[0]) * 1e6)),
                                                       int(round((ca * ax[1] + cn * nv[1]) * 1e6))))
                boxes = {r: _bb(fps[r]) for r in parts}
                bad = False
                for r, bx in boxes.items():
                    if outline and not (bx[0] >= outline[0] and bx[1] >= outline[1] and bx[2] <= outline[2]
                                        and bx[3] <= outline[3]):
                        bad = "outline " + r
                        break
                    for r2, bx2 in others.items():
                        if _hit(bx, bx2):
                            bad = "%s x %s" % (r, r2)
                            break
                    if bad:
                        break
                    if any(_hit(bx, boxes[q]) for q in boxes if q < r):
                        bad = "%s x row" % r
                        break
                if not bad:
                    break
            if not bad:
                break
        if bad:
            why.append([g["chip"], g["side"], bad])
            for r, (p, a) in saved.items():
                fps[r].SetPosition(p)
                fps[r].SetOrientationDegrees(a)
            n_skip += 1
        else:
            n_row += 1
            moved.update(parts)
    b.Save(str(out_path))
    return {"groups": len(groups), "rowed": n_row, "skipped": n_skip, "seconds": round(time.monotonic() - t0, 2),
            "why": why[:6]}


def apply_rows_sub(placed_path, out_path, fixed=None, timeout=60.0) -> dict:
    """apply_rows in the KiCad python (the search runs without pcbnew). On any failure out_path is not written."""
    import json
    import subprocess
    from pathlib import Path
    root = Path(__file__).resolve().parents[2]
    cmd = ["/usr/bin/python3", "-m", "router.place.pin_rows", str(placed_path), str(out_path)] + ([str(fixed)] if fixed else [])
    try:
        p = subprocess.run(cmd, cwd=root, capture_output=True, text=True, timeout=timeout)
        lines = [x for x in p.stdout.splitlines() if x.startswith("{")]
        return json.loads(lines[-1]) if lines else {"error": (p.stderr or "no output")[-200:]}
    except Exception as ex:
        return {"error": repr(ex)[:200]}


if __name__ == "__main__":
    import json
    import sys
    print(json.dumps(apply_rows(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)))
