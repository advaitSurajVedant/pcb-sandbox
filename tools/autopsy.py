#!/usr/bin/env python3
"""tools/autopsy.py (pcb 8.1): why each connection of a routed board is still open, and how good a half-finished
board is. Plain code, no model: run it with the project's Python (it needs numpy).

    uv run python tools/autopsy.py run runs/eval/<run>/<suite>      every unclean board of a scorer run, with its
                                                                    step snapshots if the router kept them
    uv run python tools/autopsy.py board <routed.kicad_pcb> --input <input.kicad_pcb> [--designer <raw.kicad_pcb>]
    uv run python tools/autopsy.py partial <half-routed.kicad_pcb> --input <input.kicad_pcb>   the partial score
    uv run python tools/autopsy.py summary [<run id>]                the newest autopsy in a few lines
    uv run python tools/autopsy.py bundles <input.kicad_pcb> [--routed <board>] [--designer <raw.kicad_pcb>]
                                      the board's bundles (pcb 8.5: adjacent pins to adjacent pins, in the same or
                                      mirrored order) and how a routed board keeps them side by side: the bundle score

Each open connection gets one cause: free (a path existed on one layer: the router stopped before it), via (only
through a layer change, and a via fits: layer assignment), wires (blocked by other nets' wires and vias: order or
rip-up), walled (pads, keep-outs or the board edge wall it in at its width: placement, pours or necking). Results go to
runs/autopsy/<run>/<suite>/<board>.json and summary.json; the dashboard's Diagnosis tab draws them.
An open that KiCad's own check (the scorer's DRC call) does not list as unconnected is joined by a copper fill: it is
dropped and counted per board as zone_joined, printed beside the total.
"""
import argparse
import json
import math
import os
import re
import sys
import time
from pathlib import Path


def read(path, limit=None):
    try:
        with open(path, "rb") as fh:
            data = fh.read(limit) if limit else fh.read()
        return data.decode("utf-8", "replace")
    except (OSError, ValueError):
        return ""

TOK = re.compile(r'\(|\)|"(?:[^"\\]|\\.)*"|[^\s()"]+')


def sexpr(text):
    stack = [[]]
    for m in TOK.finditer(text):
        t = m.group(0)
        if t == "(":
            stack.append([])
        elif t == ")":
            if len(stack) > 1:
                lst = stack.pop()
                stack[-1].append(lst)
        elif t[0] == '"':
            stack[-1].append(t[1:-1].replace('\\"', '"').replace("\\\\", "\\"))
        else:
            stack[-1].append(t)
    while len(stack) > 1:
        lst = stack.pop()
        stack[-1].append(lst)
    return stack[0][0] if stack[0] else []


def child(node, key):
    for c in node:
        if isinstance(c, list) and c and c[0] == key:
            return c
    return None


def children(node, key):
    return [c for c in node if isinstance(c, list) and c and c[0] == key]


def f(x, default=0.0):
    try:
        return float(x)
    except (TypeError, ValueError):
        return default


def xy(node):
    return (f(node[1]), f(node[2])) if node and len(node) >= 3 else (0.0, 0.0)


def arc_points(s, mid, e, seg_len=0.4):
    (x1, y1), (x2, y2), (x3, y3) = s, mid, e
    d = 2 * (x1 * (y2 - y3) + x2 * (y3 - y1) + x3 * (y1 - y2))
    if abs(d) < 1e-9:
        return [s, e]
    ux = ((x1 * x1 + y1 * y1) * (y2 - y3) + (x2 * x2 + y2 * y2) * (y3 - y1) + (x3 * x3 + y3 * y3) * (y1 - y2)) / d
    uy = ((x1 * x1 + y1 * y1) * (x3 - x2) + (x2 * x2 + y2 * y2) * (x1 - x3) + (x3 * x3 + y3 * y3) * (x2 - x1)) / d
    r = math.hypot(x1 - ux, y1 - uy)
    a1, a2, a3 = (math.atan2(y - uy, x - ux) for x, y in (s, mid, e))
    def norm(a):
        return a % (2 * math.pi)
    ccw = norm(a2 - a1) < norm(a3 - a1)  # going a1 -> a3 counterclockwise passes a2
    sweep = norm(a3 - a1) if ccw else -norm(a1 - a3)
    n = max(2, min(64, int(abs(sweep) * r / seg_len) + 1))
    return [(ux + r * math.cos(a1 + sweep * i / n), uy + r * math.sin(a1 + sweep * i / n)) for i in range(n + 1)]


def chain(polys, tol=0.01):
    """Join Edge.Cuts pieces that share end points into longer polylines (closed loops where the outline closes)."""
    polys = [list(p) for p in polys if len(p) >= 4]
    out = []
    while polys:
        cur = polys.pop()
        grown = True
        while grown:
            grown = False
            for i, q in enumerate(polys):
                if math.hypot(cur[-2] - q[0], cur[-1] - q[1]) < tol:
                    cur += q[2:]
                elif math.hypot(cur[-2] - q[-2], cur[-1] - q[-1]) < tol:
                    rq = [v for k in range(len(q) - 2, -1, -2) for v in q[k:k + 2]]
                    cur += rq[2:]
                elif math.hypot(cur[0] - q[-2], cur[1] - q[-1]) < tol:
                    cur = q[:-2] + cur
                elif math.hypot(cur[0] - q[0], cur[1] - q[1]) < tol:
                    rq = [v for k in range(len(q) - 2, -1, -2) for v in q[k:k + 2]]
                    cur = rq[:-2] + cur
                else:
                    continue
                polys.pop(i)
                grown = True
                break
        out.append([round(v, 4) for v in cur])
    return out


def rot(px, py, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return px * c + py * s, -px * s + py * c  # KiCad: positive angles turn counterclockwise on screen (y down)


def parse_board(path, text=None):
    tree = sexpr(read(path) if text is None else text)
    if not tree or tree[0] != "kicad_pcb":
        raise ValueError("not a KiCad board file")
    copper, alias = [], {}
    lnode = child(tree, "layers")
    for L in (lnode or [])[1:]:
        if isinstance(L, list) and len(L) >= 2 and str(L[1]).endswith(".Cu"):
            copper.append(str(L[1]))
        elif isinstance(L, list) and len(L) >= 3 and str(L[2]) in ("signal", "power", "mixed", "jumper") \
                and str(L[0]).isdigit():   # a KiCad 4/5 board may rename its copper ("Front", "Top", "GND"): by number
            i = int(L[0])
            alias[str(L[1])] = "F.Cu" if i == 0 else "B.Cu" if i == 31 else f"In{i}.Cu"
            copper.append(alias[str(L[1])])
    def lorder(name):
        if name == "F.Cu":
            return -1
        if name == "B.Cu":
            return 10 ** 6
        m = re.match(r"In(\d+)\.Cu", name)
        return int(m.group(1)) if m else 5000
    copper = sorted(dict.fromkeys(copper), key=lorder) or ["F.Cu", "B.Cu"]
    li = {n: i for i, n in enumerate(copper)}
    allmask = (1 << len(copper)) - 1

    def lname(x):
        return alias.get(str(x), str(x))
    netnames = {}
    for n in children(tree, "net"):
        if len(n) >= 3:
            netnames[str(n[1])] = str(n[2])
    nets, netidx = [""], {"": 0}

    def net_of(node):
        nn = child(node, "net")
        if not nn or len(nn) < 2:
            return 0
        name = str(nn[2]) if len(nn) >= 3 else netnames.get(str(nn[1]), str(nn[1]))
        if len(nn) == 2 and str(nn[1]) in netnames:
            name = netnames[str(nn[1])]
        if name in ("", "0") and str(nn[1]) == "0":
            name = ""
        if name not in netidx:
            netidx[name] = len(nets)
            nets.append(name)
        return netidx[name]

    def mask(names):
        m = 0
        for n in names:
            n = lname(n)
            if n in ("*.Cu", "F&B.Cu"):
                m |= allmask if n == "*.Cu" else (1 << li.get("F.Cu", 0)) | (1 << li.get("B.Cu", len(copper) - 1))
            elif n in li:
                m |= 1 << li[n]
        return m

    tracks, arcs, vias, pads, edges, zones, refs = [], [], [], [], [], [], []
    for node in tree[1:]:
        if not isinstance(node, list) or not node:
            continue
        k = node[0]
        if k == "segment":
            L = child(node, "layer")
            if not L or lname(L[1]) not in li:
                continue
            (x1, y1), (x2, y2) = xy(child(node, "start")), xy(child(node, "end"))
            tracks.append([round(x1, 4), round(y1, 4), round(x2, 4), round(y2, 4),
                           f((child(node, "width") or [0, 0.2])[1]), li[lname(L[1])], net_of(node)])
        elif k == "arc":
            L = child(node, "layer")
            if not L or lname(L[1]) not in li:
                continue
            pts = arc_points(xy(child(node, "start")), xy(child(node, "mid")), xy(child(node, "end")))
            arcs.append([li[lname(L[1])], f((child(node, "width") or [0, 0.2])[1]), net_of(node),
                         [round(v, 4) for p in pts for v in p]])
        elif k == "via":
            x, y = xy(child(node, "at"))
            ls = child(node, "layers")
            m = mask(ls[1:]) if ls else allmask
            if ls and len(ls) == 3 and lname(ls[1]) in li and lname(ls[2]) in li:  # blind/buried: the span
                a, b = sorted((li[lname(ls[1])], li[lname(ls[2])]))
                m = sum(1 << i for i in range(a, b + 1))
            vias.append([round(x, 4), round(y, 4), f((child(node, "size") or [0, 0.6])[1]),
                         f((child(node, "drill") or [0, 0.3])[1]), net_of(node), m])
        elif k in ("footprint", "module"):
            at = child(node, "at") or ["at", 0, 0]
            fx, fy, fa = f(at[1]), f(at[2]), f(at[3]) if len(at) > 3 else 0.0
            ref = ""
            for p in children(node, "property"):
                if len(p) >= 3 and p[1] == "Reference":
                    ref = str(p[2])
            for t in children(node, "fp_text"):
                if len(t) >= 3 and t[1] == "reference":
                    ref = str(t[2])
            if ref:
                refs.append([ref, round(fx, 3), round(fy, 3)])
            for pad in children(node, "pad"):
                if len(pad) < 4:
                    continue
                pat = child(pad, "at") or ["at", 0, 0]
                px, py = f(pat[1]), f(pat[2])
                pa = f(pat[3]) if len(pat) > 3 else 0.0
                dx, dy = rot(px, py, fa)
                size = child(pad, "size") or ["size", 0.5, 0.5]
                w, h = f(size[1]), f(size[2]) if len(size) > 2 else f(size[1])
                ls = child(pad, "layers")
                m = mask(ls[1:]) if ls else 0
                if not m:
                    continue
                shape = {"circle": 1, "oval": 2, "roundrect": 3, "rect": 0, "trapezoid": 0, "custom": 0}.get(str(pad[3]), 0)
                drill = child(pad, "drill")
                dsz = 0.0
                if drill:
                    nums = [f(v) for v in drill[1:] if not isinstance(v, list) and str(v) != "oval"]
                    dsz = min(nums) if nums else 0.0
                pads.append([round(fx + dx, 4), round(fy + dy, 4), round(w, 4), round(h, 4), pa, shape, m,
                             net_of(pad), round(dsz, 3)])
        elif k in ("gr_line", "gr_arc", "gr_circle", "gr_rect", "gr_poly"):
            L = child(node, "layer")
            if not L or str(L[1]) != "Edge.Cuts":
                continue
            if k == "gr_line":
                edges.append([v for p in (xy(child(node, "start")), xy(child(node, "end"))) for v in p])
            elif k == "gr_arc":
                if child(node, "mid"):
                    pts = arc_points(xy(child(node, "start")), xy(child(node, "mid")), xy(child(node, "end")))
                else:  # KiCad 5: start = centre, end = start point, angle
                    cx, cy = xy(child(node, "start"))
                    sx, sy = xy(child(node, "end"))
                    ang = math.radians(f((child(node, "angle") or [0, 90])[1]))
                    r, a0 = math.hypot(sx - cx, sy - cy), math.atan2(sy - cy, sx - cx)
                    pts = [(cx + r * math.cos(a0 + ang * i / 24), cy + r * math.sin(a0 + ang * i / 24)) for i in range(25)]
                edges.append([v for p in pts for v in p])
            elif k == "gr_circle":
                cx, cy = xy(child(node, "center"))
                ex, ey = xy(child(node, "end"))
                r = math.hypot(ex - cx, ey - cy)
                edges.append([v for i in range(49) for v in (cx + r * math.cos(i * math.pi / 24),
                                                             cy + r * math.sin(i * math.pi / 24))])
            elif k == "gr_rect":
                (x1, y1), (x2, y2) = xy(child(node, "start")), xy(child(node, "end"))
                edges.append([x1, y1, x2, y1, x2, y2, x1, y2, x1, y1])
            else:
                pts = [xy(p) for p in (child(node, "pts") or [])[1:] if isinstance(p, list) and p[0] == "xy"]
                if pts:
                    pts.append(pts[0])
                    edges.append([v for p in pts for v in p])
        elif k == "zone":
            n = net_of(node)
            for fp in children(node, "filled_polygon"):
                L = child(fp, "layer") or child(node, "layer")   # a KiCad 5 fill names no layer: its zone's
                if not L or lname(L[1]) not in li:
                    continue
                pts = []
                for p in (child(fp, "pts") or [])[1:]:
                    if isinstance(p, list) and p and p[0] == "xy":
                        pts.append(xy(p))
                    elif isinstance(p, list) and p and p[0] == "arc":
                        pts.extend(arc_points(xy(child(p, "start")), xy(child(p, "mid")), xy(child(p, "end"))))
                kept = []
                for x, y in pts:  # drop points closer than 0.05 mm to the last kept one: same shape, fewer bytes
                    if not kept or abs(x - kept[-1][0]) + abs(y - kept[-1][1]) >= 0.05:
                        kept.append((x, y))
                pts = kept
                if 3 <= len(pts) <= 200000:
                    zones.append([li[lname(L[1])], n,[round(v, 3) for p in pts for v in p]])
    edges = chain(edges)
    xs = [v for e in edges for v in e[0::2]] or [t[0] for t in tracks] + [p[0] for p in pads] or [0, 100]
    ys = [v for e in edges for v in e[1::2]] or [t[1] for t in tracks] + [p[1] for p in pads] or [0, 100]
    length = sum(math.hypot(t[2] - t[0], t[3] - t[1]) for t in tracks)
    for a in arcs:
        pts = a[3]
        length += sum(math.hypot(pts[i + 2] - pts[i], pts[i + 3] - pts[i + 1]) for i in range(0, len(pts) - 2, 2))
    return {"layers": copper, "nets": nets, "tracks": tracks, "arcs": arcs, "vias": vias, "pads": pads,
            "edges": edges, "zones": zones, "refs": refs,
            "bbox": [min(xs), min(ys), max(xs), max(ys)],
            "stats": {"tracks": len(tracks) + len(arcs), "vias": len(vias), "pads": len(pads),
                      "nets": len([n for n in nets if n]), "length_mm": round(length, 1),
                      "layers": len(copper)}}


def ratsnest(b, max_pads=1500):
    by_net = {}
    for i, p in enumerate(b["pads"]):
        if p[7]:
            by_net.setdefault(p[7], {"pads": [], "pts": []})["pads"].append(i)
    if not by_net:
        return []
    parent = {}

    def find(a):
        while parent.setdefault(a, a) != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    def union(a, b_):
        ra, rb = find(a), find(b_)
        if ra != rb:
            parent[ra] = rb

    cell = 1.0
    grid = {}

    def add(key, x, y, layers_mask, radius):
        for gx in range(int(math.floor((x - radius) / cell)), int(math.floor((x + radius) / cell)) + 1):
            for gy in range(int(math.floor((y - radius) / cell)), int(math.floor((y + radius) / cell)) + 1):
                grid.setdefault((gx, gy), []).append((key, x, y, layers_mask, radius))

    def pad_hit(p, x, y, tol):
        px, py, w, h, ang = p[0], p[1], p[2], p[3], p[4]
        dx, dy = x - px, y - py
        lx, ly = rot(dx, dy, -ang)
        if p[5] == 1:
            return math.hypot(lx, ly) <= max(w, h) / 2 + tol
        return abs(lx) <= w / 2 + tol and abs(ly) <= h / 2 + tol

    for i, p in enumerate(b["pads"]):
        if p[7]:
            add(("p", i), p[0], p[1], p[6], max(p[2], p[3]) / 2)
    for i, v in enumerate(b["vias"]):
        if v[4]:
            add(("v", i), v[0], v[1], v[5], v[2] / 2)
    segs = [(t[0], t[1], t[2], t[3], t[4], 1 << t[5], t[6]) for t in b["tracks"] if t[6]]
    for a in b["arcs"]:
        pts = a[3]
        if a[2]:
            for j in range(0, len(pts) - 2, 2):
                segs.append((pts[j], pts[j + 1], pts[j + 2], pts[j + 3], a[1], 1 << a[0], a[2]))
    for i, s in enumerate(segs):
        add(("s", i), s[0], s[1], s[5], s[4] / 2)
        add(("s", i), s[2], s[3], s[5], s[4] / 2)

    def net_of_key(key):
        kind, i = key
        return b["pads"][i][7] if kind == "p" else b["vias"][i][4] if kind == "v" else segs[i][6]

    def seg_dist(px, py, s):
        x1, y1, x2, y2 = s[0], s[1], s[2], s[3]
        dx, dy = x2 - x1, y2 - y1
        L2 = dx * dx + dy * dy
        t = 0 if L2 == 0 else max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / L2))
        return math.hypot(px - (x1 + t * dx), py - (y1 + t * dy))

    for i, s in enumerate(segs):  # endpoints touching pads, vias, other track ends or the middle of a track
        for (ex, ey) in ((s[0], s[1]), (s[2], s[3])):
            cands = grid.get((int(math.floor(ex / cell)), int(math.floor(ey / cell))), [])
            for key, x, y, m, r in cands:
                if key == ("s", i) or not (m & s[5]) or net_of_key(key) != s[6]:
                    continue
                kind, j = key
                if kind == "p":
                    if pad_hit(b["pads"][j], ex, ey, s[4] / 2):
                        union(("s", i), key)
                elif kind == "v":
                    if math.hypot(ex - x, ey - y) <= r + s[4] / 2:
                        union(("s", i), key)
                else:
                    if seg_dist(ex, ey, segs[j]) <= (s[4] + segs[j][4]) / 2 + 1e-3:
                        union(("s", i), key)
    for i, v in enumerate(b["vias"]):  # via in pad
        for key, x, y, m, r in grid.get((int(math.floor(v[0] / cell)), int(math.floor(v[1] / cell))), []):
            if key[0] == "p" and (m & v[5]) and b["pads"][key[1]][7] == v[4] and pad_hit(b["pads"][key[1]], v[0], v[1], 0):
                union(("v", i), key)
    # zone fills: everything of the net inside one filled polygon is connected through it
    for zi, z in enumerate(b["zones"]):
        layer, net, pts = z
        if not net or net not in by_net:
            continue
        poly = list(zip(pts[0::2], pts[1::2]))
        xs, ys = [p[0] for p in poly], [p[1] for p in poly]
        bx = (min(xs), min(ys), max(xs), max(ys))

        def inside_poly(x, y):
            if not (bx[0] <= x <= bx[2] and bx[1] <= y <= bx[3]):
                return False
            c = False
            j = len(poly) - 1
            for i in range(len(poly)):
                xi, yi = poly[i]
                xj, yj = poly[j]
                if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / ((yj - yi) or 1e-12) + xi:
                    c = not c
                j = i
            return c
        def touches(x, y, w, h, ang):
            """The pad centre, or points just outside its edge (thermal-relief spokes cross there), in the fill."""
            if inside_poly(x, y):
                return True
            for r_extra in (0.05, 0.25):
                for k in range(16):
                    a = k * math.pi / 8
                    lx, ly = (w / 2 + r_extra) * math.cos(a), (h / 2 + r_extra) * math.sin(a)
                    dx, dy = rot(lx, ly, ang)
                    if inside_poly(x + dx, y + dy):
                        return True
            return False
        for pi in by_net[net]["pads"]:
            p = b["pads"][pi]
            if p[6] & (1 << layer) and touches(p[0], p[1], p[2], p[3], p[4]):
                union(("z", zi), ("p", pi))
        for vi, v in enumerate(b["vias"]):
            if v[4] == net and v[5] & (1 << layer) and touches(v[0], v[1], v[2], v[2], 0):
                union(("z", zi), ("v", vi))
        for si, s in enumerate(segs):
            if s[6] == net and s[5] & (1 << layer) and (inside_poly(s[0], s[1]) or inside_poly(s[2], s[3])):
                union(("z", zi), ("s", si))
    lines = []
    for net, d in by_net.items():
        pis = d["pads"]
        if len(pis) < 2 or len(pis) > max_pads:
            continue
        comp = {}
        for pi in pis:
            comp.setdefault(find(("p", pi)), []).append(pi)
        if len(comp) < 2:
            continue
        # Prim over pads: zero cost inside a component, so the tree only adds the missing links
        pts = [(b["pads"][pi][0], b["pads"][pi][1], find(("p", pi))) for pi in pis]
        n = len(pts)
        INF = float("inf")
        best = [INF] * n
        frm = [-1] * n
        used = [False] * n
        best[0] = 0
        for _ in range(n):
            u = -1
            bu = INF
            for i in range(n):
                if not used[i] and best[i] < bu:
                    bu, u = best[i], i
            if u < 0:
                break
            used[u] = True
            if frm[u] >= 0 and pts[frm[u]][2] != pts[u][2]:
                lines.append([round(pts[frm[u]][0], 3), round(pts[frm[u]][1], 3), round(pts[u][0], 3), round(pts[u][1], 3),
                              net])
            ux, uy, uc = pts[u]
            for i in range(n):
                if not used[i]:
                    dcost = 0.0 if pts[i][2] == uc else math.hypot(pts[i][0] - ux, pts[i][1] - uy)
                    if dcost < best[i]:
                        best[i], frm[i] = dcost, u
    return lines


# ------------------------------------------------------------------ the autopsy (pcb 8.1)
# Every open connection of a routed board gets one cause, decided on the finished copper at the net's width and the
# board's clearance:
#   free    a path existed on one layer without a new via: the router stopped before it (time, its own order)
#   via     a path existed only through a layer change, and a via fits on the way: layer assignment
#   wires   no path even with vias, but there is one if other nets' wires and vias are taken away: order or rip-up
#   walled  no path even then: pads, keep-outs or the board edge wall it in at that width (placement, pours, necking)
# Paths are found on a grid (pitch about 0.05 to 0.15 mm) with 8 directions; a cell is free for a net when no copper
# of another net, nor the board edge, is within clearance plus half the wire's width (a via: half the via's size).
# The same test on a half-finished board is the partial score: of the connections not routed yet, how many can
# still be routed as the board stands (free or via: live) and how many can't without moving copper (dead).
import numpy as np

CLASSES = ("free", "via", "wires", "walled")
POWER_RX = re.compile(r"gnd|ground|vcc|vdd|vee|vss|vbat|vbus|vin|vout|pwr|power|^\+|^-\d|\d+v\d*|v\d+v|3v3|5v|12v", re.I)


def _rules_from_text(text):
    """KiCad 5 boards keep their net classes in the board: clearance, track width, via size per class and its nets."""
    rules = {"clearance": None, "widths": {}, "via": None, "source": ""}
    tree = sexpr(text)
    if not tree:
        return rules
    for nc in children(tree, "net_class"):
        cl, tw, vd = child(nc, "clearance"), child(nc, "trace_width"), child(nc, "via_dia")
        name = str(nc[1]) if len(nc) > 1 else ""
        if name == "Default":
            if cl:
                rules["clearance"] = f(cl[1])
            if vd:
                rules["via"] = f(vd[1])
            if tw:
                rules["default_width"] = f(tw[1])
        for an in children(nc, "add_net"):
            if len(an) > 1 and tw:
                rules["widths"][str(an[1])] = f(tw[1])
    if rules["clearance"] or rules["widths"]:
        rules["source"] = "the board's net classes"
    setup = child(tree, "setup")
    if setup and not rules["clearance"]:
        for k in ("clearance", "trace_clearance"):
            c = child(setup, k)
            if c:
                rules["clearance"] = f(c[1])
                rules["source"] = "the board's setup"
    return rules


def board_rules(input_path, rules_path=None, routed=None):
    """Clearance and each net's width: a rules file if given (JSON: clearance, widths {net: mm}, default_width, via,
    edge_clearance), else the board's own net classes, else the routed board's own wires, else 0.15 mm and 0.2 mm."""
    rules = {}
    if rules_path:
        try:
            rules = json.loads(Path(rules_path).read_text())
            rules.setdefault("source", str(rules_path))
        except (OSError, ValueError):
            rules = {}
    if not rules and input_path:
        try:
            rules = _rules_from_text(Path(input_path).read_text(errors="replace"))
        except OSError:
            rules = {}
    rules = {k: v for k, v in rules.items() if v not in (None, "", {})}
    if routed is not None:
        own = {}
        for t in routed["tracks"]:
            if t[6]:
                own.setdefault(routed["nets"][t[6]], []).append(t[4])
        med = lambda a: sorted(a)[len(a) // 2]  # noqa: E731
        allw = [w for ws in own.values() for w in ws]
        widths = dict(rules.get("widths") or {})
        for net, ws in own.items():
            widths.setdefault(net, med(ws))
        rules["widths"] = widths
        if "default_width" not in rules and allw:
            rules["default_width"] = med(allw)
        if "via" not in rules and routed["vias"]:
            rules["via"] = med([v[2] for v in routed["vias"]])
        rules.setdefault("source", "the routed board's own wires")
    rules.setdefault("clearance", float(os.environ.get("PCB_AUTOPSY_CLEARANCE") or 0.15))
    rules.setdefault("default_width", 0.2)
    rules.setdefault("via", 0.6)
    rules.setdefault("edge_clearance", max(rules["clearance"], 0.3))
    rules.setdefault("source", "defaults (0.15 mm gap)")
    return rules


class Grid:
    """Owner grids of one board for one wire width: per copper layer, which net's copper (with its clearance) covers
    each cell: 0 free, k the net k only, -1 several nets or netless copper or the edge. Two sets: everything, and pads
    and edge only (what is left when every routed wire and via is taken away); and one grid for via centres."""

    def __init__(self, b, clearance, width, via, edge_clearance, pitch=None, zones=True):
        self.b = b
        self.nl = len(b["layers"])
        xs, ys = [], []
        for e in b["edges"]:
            xs += e[0::2]
            ys += e[1::2]
        for p in b["pads"]:
            xs.append(p[0])
            ys.append(p[1])
        if not xs:
            raise ValueError("an empty board")
        self.x0, self.y0 = min(xs) - 1.0, min(ys) - 1.0
        x1, y1 = max(xs) + 1.0, max(ys) + 1.0
        area = (x1 - self.x0) * (y1 - self.y0)
        self.g = pitch or max(0.05, min(0.2, math.sqrt(area / 1.6e6)))
        self.W = int(math.ceil((x1 - self.x0) / self.g)) + 1
        self.H = int(math.ceil((y1 - self.y0) / self.g)) + 1
        self.clr, self.w, self.via, self.edge = clearance, width, via, edge_clearance
        shape = (self.H, self.W)
        self.full = [np.zeros(shape, np.int32) for _ in range(self.nl)]
        self.pads = [np.zeros(shape, np.int32) for _ in range(self.nl)]
        self.vfull = np.zeros(shape, np.int32)
        self.vpads = np.zeros(shape, np.int32)
        rt, rv = clearance + width / 2, clearance + via / 2
        for t in b["tracks"]:
            k = t[6] or -1
            self._capsule([self.full[t[5]]], k, t[0], t[1], t[2], t[3], t[4] / 2 + rt)
            self._capsule([self.vfull], k, t[0], t[1], t[2], t[3], t[4] / 2 + rv)
        for a in b.get("arcs") or []:
            pts = a[3]
            for j in range(0, len(pts) - 2, 2):
                self._capsule([self.full[a[0]]], a[2] or -1, pts[j], pts[j + 1], pts[j + 2], pts[j + 3], a[1] / 2 + rt)
                self._capsule([self.vfull], a[2] or -1, pts[j], pts[j + 1], pts[j + 2], pts[j + 3], a[1] / 2 + rv)
        for v in b["vias"]:
            k = v[4] or -1
            self._disk([self.full[L] for L in range(self.nl) if v[5] & (1 << L)], k, v[0], v[1], v[2] / 2 + rt)
            self._disk([self.vfull], k, v[0], v[1], v[2] / 2 + rv)
        for p in b["pads"]:
            k = p[7] or -1
            ls = [L for L in range(self.nl) if p[6] & (1 << L)]
            self._pad([self.full[L] for L in ls] + [self.pads[L] for L in ls], k, p, rt)
            self._pad([self.vfull, self.vpads], k, p, rv)
            if p[8]:   # a drilled hole goes through every layer, whatever copper the pad has
                others = [L for L in range(self.nl) if L not in ls]
                self._disk([self.full[L] for L in others] + [self.pads[L] for L in others], k, p[0], p[1], p[8] / 2 + rt)
        if zones:
            for z in b.get("zones") or []:
                self._zone(self.full[z[0]], z[1] or -1, z[2], rt)
        er, ev = edge_clearance + width / 2, edge_clearance + via / 2
        for e in b["edges"]:
            for j in range(0, len(e) - 2, 2):
                self._capsule(self.full + self.pads, -1, e[j], e[j + 1], e[j + 2], e[j + 3], er)
                self._capsule([self.vfull, self.vpads], -1, e[j], e[j + 1], e[j + 2], e[j + 3], ev)
        self._outside()

    # -- painting
    def _window(self, cx0, cy0, cx1, cy1):
        gx0 = max(0, int(math.floor((cx0 - self.x0) / self.g)))
        gx1 = min(self.W - 1, int(math.ceil((cx1 - self.x0) / self.g)))
        gy0 = max(0, int(math.floor((cy0 - self.y0) / self.g)))
        gy1 = min(self.H - 1, int(math.ceil((cy1 - self.y0) / self.g)))
        if gx1 < gx0 or gy1 < gy0:
            return None
        X = self.x0 + np.arange(gx0, gx1 + 1) * self.g
        Y = self.y0 + np.arange(gy0, gy1 + 1) * self.g
        return gx0, gx1, gy0, gy1, X[None, :], Y[:, None]

    @staticmethod
    def _put(grids, sl, m, k):
        for G in grids:
            sub = G[sl]
            cur = sub[m]
            sub[m] = np.where(cur == 0, k, np.where(cur == k, k, -1))

    def _disk(self, grids, k, cx, cy, r):
        win = self._window(cx - r, cy - r, cx + r, cy + r)
        if not win or not grids:
            return
        gx0, gx1, gy0, gy1, X, Y = win
        m = (X - cx) ** 2 + (Y - cy) ** 2 <= r * r
        self._put(grids, (slice(gy0, gy1 + 1), slice(gx0, gx1 + 1)), m, k)

    def _capsule(self, grids, k, xa, ya, xb, yb, r):
        L = math.hypot(xb - xa, yb - ya)
        n = max(1, int(math.ceil(L / 2.0)))   # pieces of at most 2 mm keep each window small
        for i in range(n):
            ax, ay = xa + (xb - xa) * i / n, ya + (yb - ya) * i / n
            bx, by = xa + (xb - xa) * (i + 1) / n, ya + (yb - ya) * (i + 1) / n
            win = self._window(min(ax, bx) - r, min(ay, by) - r, max(ax, bx) + r, max(ay, by) + r)
            if not win:
                continue
            gx0, gx1, gy0, gy1, X, Y = win
            dx, dy = bx - ax, by - ay
            L2 = dx * dx + dy * dy
            t = np.clip(((X - ax) * dx + (Y - ay) * dy) / L2, 0.0, 1.0) if L2 > 0 else np.zeros_like(X + Y)
            m = (X - (ax + t * dx)) ** 2 + (Y - (ay + t * dy)) ** 2 <= r * r
            self._put(grids, (slice(gy0, gy1 + 1), slice(gx0, gx1 + 1)), m, k)

    def _pad(self, grids, k, p, r):
        px, py, w, h, ang, shape = p[0], p[1], p[2], p[3], p[4], p[5]
        R = math.hypot(w, h) / 2 + r
        win = self._window(px - R, py - R, px + R, py + R)
        if not win or not grids:
            return
        gx0, gx1, gy0, gy1, X, Y = win
        dx, dy = X - px, Y - py
        a = math.radians(-ang)
        c, s = math.cos(a), math.sin(a)
        lx, ly = dx * c + dy * s, -dx * s + dy * c   # rot(dx, dy, -ang), as the board parser turns pads
        if shape == 1:
            m = lx ** 2 + ly ** 2 <= (max(w, h) / 2 + r) ** 2
        elif shape == 2:   # oval: a stadium along its long side
            if w >= h:
                hl = (w - h) / 2
                m = (np.maximum(np.abs(lx) - hl, 0) ** 2 + ly ** 2) <= (h / 2 + r) ** 2
            else:
                hl = (h - w) / 2
                m = (lx ** 2 + np.maximum(np.abs(ly) - hl, 0) ** 2) <= (w / 2 + r) ** 2
        else:
            ox = np.maximum(np.abs(lx) - w / 2, 0)
            oy = np.maximum(np.abs(ly) - h / 2, 0)
            m = ox ** 2 + oy ** 2 <= r * r
        self._put(grids, (slice(gy0, gy1 + 1), slice(gx0, gx1 + 1)), m, k)

    def _zone(self, G, k, pts, r):
        xs, ys = np.array(pts[0::2]), np.array(pts[1::2])
        if len(xs) < 3:
            return
        win = self._window(xs.min() - r, ys.min() - r, xs.max() + r, ys.max() + r)
        if not win:
            return
        gx0, gx1, gy0, gy1, X, Y = win
        m = np.zeros((gy1 - gy0 + 1, gx1 - gx0 + 1), bool)
        x2, y2 = np.roll(xs, -1), np.roll(ys, -1)
        for row, yy in enumerate(Y[:, 0]):   # scan lines: even-odd fill between edge crossings
            c = ((ys <= yy) & (y2 > yy)) | ((y2 <= yy) & (ys > yy))
            if not c.any():
                continue
            xc = np.sort(xs[c] + (yy - ys[c]) * (x2[c] - xs[c]) / (y2[c] - ys[c]))
            for a, bb in zip(xc[0::2], xc[1::2]):
                m[row] |= (X[0] >= a) & (X[0] <= bb)
        n = int(round(r / self.g))   # grow by the clearance
        for _ in range(max(0, n)):
            g2 = m.copy()
            g2[1:] |= m[:-1]
            g2[:-1] |= m[1:]
            g2[:, 1:] |= m[:, :-1]
            g2[:, :-1] |= m[:, 1:]
            m = g2
        self._put([G], (slice(gy0, gy1 + 1), slice(gx0, gx1 + 1)), m, k)

    def _outside(self):
        """Cells outside the board outline are walls (flood from the grid's border through cells the edge leaves)."""
        if not self.b["edges"]:
            return
        wall = self.vpads == -1
        out = np.zeros_like(wall)
        out[0, :] = ~wall[0, :]
        out[-1, :] |= ~wall[-1, :]
        out[:, 0] |= ~wall[:, 0]
        out[:, -1] |= ~wall[:, -1]
        lab = label(~wall)
        outside = np.unique(lab[out & (lab > 0)])
        if len(outside) and (lab > 0).sum() > 0:
            # the largest free region must be the board's inside; never wall it off by mistake
            inside_ids, counts = np.unique(lab[lab > 0], return_counts=True)
            biggest = inside_ids[np.argmax(counts)]
            outside = outside[outside != biggest]
        m = np.isin(lab, outside)
        for G in self.full + self.pads + [self.vfull, self.vpads]:
            G[m] = -1

    def cell(self, x, y):
        gx = min(self.W - 1, max(0, int(round((x - self.x0) / self.g))))
        gy = min(self.H - 1, max(0, int(round((y - self.y0) / self.g))))
        return gy, gx


def label(mask, values=None):
    """Connected regions of a 2-D mask, 8 directions: an int32 array of region ids (0 outside the mask). With values,
    neighbouring cells join only when their values are equal (each net's copper separately)."""
    H, W = mask.shape
    m = mask.astype(np.int8)
    pad = np.zeros((H, W + 2), np.int8)
    pad[:, 1:-1] = m
    if values is not None:
        v = np.where(mask, values, 0).astype(np.int64)
        vp = np.full((H, W + 2), -(2 ** 40), np.int64)
        vp[:, 1:-1] = np.where(mask, v, -(2 ** 40))
        change = (vp[:, 1:] != vp[:, :-1])
        starts = change[:, :-1] & (pad[:, 1:-1] == 1)
        ends = change[:, 1:] & (pad[:, 1:-1] == 1)
        rs, cs = np.nonzero(starts)
        re_, ce = np.nonzero(ends)
        ce = ce + 1
        rv = v[rs, cs]
    else:
        d = np.diff(pad, axis=1)
        rs, cs = np.nonzero(d == 1)
        re_, ce = np.nonzero(d == -1)
        rv = None
    n = len(rs)
    lab = np.zeros((H, W), np.int32)
    if not n:
        return lab
    parent = list(range(n))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    rstart = np.searchsorted(rs, np.arange(H + 1))
    csl, cel = cs.tolist(), ce.tolist()
    rvl = rv.tolist() if rv is not None else None
    rst = rstart.tolist()
    for y in range(1, H):
        i, i1, j, j1 = rst[y - 1], rst[y], rst[y], rst[y + 1]
        while i < i1 and j < j1:
            if csl[i] <= cel[j] and csl[j] <= cel[i] and (rvl is None or rvl[i] == rvl[j]):
                a, b2 = find(i), find(j)
                if a != b2:
                    parent[a] = b2
            if cel[i] < cel[j]:
                i += 1
            else:
                j += 1
    roots = np.array([find(i) for i in range(n)], np.int64)
    _, ids = np.unique(roots, return_inverse=True)
    ids = (ids + 1).astype(np.int32)
    lengths = ce - cs
    flat = np.repeat(rs * W + cs, lengths) + (np.arange(lengths.sum()) - np.repeat(np.cumsum(lengths) - lengths, lengths))
    lab.reshape(-1)[flat] = np.repeat(ids, lengths)
    return lab


class Reach:
    """Which pads of a net can still reach each other on one set of owner grids: free regions per layer, each net's
    own copper as regions of its own, joined where they touch; with vias, free regions on different layers are
    joined where a via fits, and the net's own copper is joined across layers by its own vias and drilled pads."""

    def __init__(self, grid, owners, vowner):
        self.gr, self.nl = grid, len(owners)
        self.free, self.own = [], []
        n = 0
        for G in owners:
            f = label(G == 0)
            f[f > 0] += n
            n = max(n, int(f.max()))
            self.free.append(f)
        m = n
        for G in owners:
            o = label(G > 0, G)
            o[o > 0] += m
            m = max(m, int(o.max()))
            self.own.append(o)
        self.net_of = np.zeros(m + 1, np.int64)
        for G, o in zip(owners, self.own):
            sel = o > 0
            self.net_of[o[sel]] = G[sel]
        K = np.int64(m + 1)   # a pair (own region, free region) as one number: unique on 1-D is fast
        codes = []
        for o, f in zip(self.own, self.free):
            for dy, dx in ((0, 1), (1, 0), (1, 1), (1, -1)):
                for a, b in (_shift_pair(o, f, dy, dx), _shift_pair(f, o, dy, dx)[::-1]):
                    s = (a > 0) & (b > 0)
                    if s.any():
                        codes.append(np.unique(a[s].astype(np.int64) * K + b[s]))
        codes = np.unique(np.concatenate(codes)) if codes else np.zeros(0, np.int64)
        own_ids, free_ids = (codes // K).tolist(), (codes % K).tolist()
        nets = self.net_of[codes // K].tolist() if len(codes) else []
        self.touch = {}
        for net, own_id, free_id in zip(nets, own_ids, free_ids):
            self.touch.setdefault(int(net), []).append((own_id, free_id))
        # free regions joined across layers where a via fits for any net: one root per free region
        root = list(range(n + 1))

        def find(a):
            while root[a] != a:
                root[a] = root[root[a]]
                a = root[a]
            return a
        ok = vowner == 0
        for L in range(1, self.nl):
            a, b = self.free[0][ok], self.free[L][ok]
            s = (a > 0) & (b > 0)
            if s.any():
                KK = np.int64(n + 1)
                cc = np.unique(a[s].astype(np.int64) * KK + b[s])
                for x, y in zip((cc // KK).tolist(), (cc % KK).tolist()):
                    rx, ry = find(x), find(y)
                    if rx != ry:
                        root[rx] = ry
        self.froot = np.array([find(i) for i in range(n + 1)], np.int64)
        self.vowner = vowner
        self._uf = {}

    def _net_uf(self, n, vias, own_links, via_cells):
        key = (n, vias)
        if key in self._uf:
            return self._uf[key]
        parent = {}

        def find(a):
            parent.setdefault(a, a)
            while parent[a] != a:
                parent[a] = parent[parent[a]]
                a = parent[a]
            return a

        def union(a, b):
            ra, rb = find(a), find(b)
            if ra != rb:
                parent[ra] = rb
        fr = self.froot if vias else None
        for own_id, free_id in self.touch.get(n, ()):
            union(own_id, int(fr[free_id]) if vias else free_id)
        gr = self.gr
        for x, y, mask in own_links:
            gy, gx = gr.cell(x, y)
            ids = [int(self.own[L][gy, gx]) for L in range(self.nl) if mask & (1 << L) and self.own[L][gy, gx] > 0
                   and self.net_of[self.own[L][gy, gx]] == n]
            for a in ids[1:]:
                union(ids[0], a)
        if vias:
            for gy, gx in via_cells:
                ids = []
                for L in range(self.nl):
                    v = int(self.free[L][gy, gx])
                    v = int(fr[v]) if v else (int(self.own[L][gy, gx]) if self.net_of[self.own[L][gy, gx]] == n else 0)
                    if v:
                        ids.append(v)
                for a in ids[1:]:
                    union(ids[0], a)
        self._uf[key] = (find, fr)
        return self._uf[key]

    def connected(self, n, pa, pb, vias, own_links, via_cells=()):
        """Can pad A reach pad B (both of net n)?"""
        find, fr = self._net_uf(n, vias, own_links, via_cells)
        A, B = self._ends(n, pa), self._ends(n, pb)
        if not A or not B:
            return False
        norm = (lambda r: int(fr[r[1]]) if r[0] == "f" else r[1]) if vias else (lambda r: r[1])
        roots = {find(norm(a)) for a in A}
        return any(find(norm(b)) in roots for b in B)

    def _ends(self, n, p):
        """The regions a pad starts from on each of its layers: its own copper there, else the free region there."""
        gr = self.gr
        gy, gx = gr.cell(p[0], p[1])
        out = []
        for L in range(self.nl):
            if not p[6] & (1 << L):
                continue
            hit = None
            for r in range(0, 3):
                for dy in range(-r, r + 1):
                    for dx in range(-r, r + 1):
                        if max(abs(dy), abs(dx)) != r:
                            continue
                        y, x = gy + dy, gx + dx
                        if not (0 <= y < gr.H and 0 <= x < gr.W):
                            continue
                        o = int(self.own[L][y, x])
                        if o and self.net_of[o] == n:
                            hit = ("o", o)
                            break
                        if hit is None and self.free[L][y, x]:
                            hit = ("f", int(self.free[L][y, x]))
                    if hit and hit[0] == "o":
                        break
                if hit:
                    break
            if hit:
                out.append(hit)
        return out


def _shift_pair(a, b, dy, dx):
    """a[y, x] beside b[y + dy, x + dx], cropped to where both exist."""
    H, W = a.shape
    ya0, ya1 = max(0, -dy), H - max(0, dy)
    xa0, xa1 = max(0, -dx), W - max(0, dx)
    return a[ya0:ya1, xa0:xa1], b[ya0 + dy:ya1 + dy, xa0 + dx:xa1 + dx]


def _seg_cross(a, b):
    def d(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    p1, p2, q1, q2 = (a[0], a[1]), (a[2], a[3]), (b[0], b[1]), (b[2], b[3])
    d1, d2, d3, d4 = d(q1, q2, p1), d(q1, q2, p2), d(p1, p2, q1), d(p1, p2, q2)
    return ((d1 > 1e-9 > d2) or (d1 < -1e-9 < d2)) and ((d3 > 1e-9 > d4) or (d3 < -1e-9 < d4))


def _cross_adj(segs, budget_s=20.0):
    """Which straight connections cross another net's: (adjacency sets, crossing pairs, cut short by the budget)."""
    t_end = time.time() + budget_s
    n = len(segs)
    cell = 5.0
    grid = {}
    for i, s in enumerate(segs):
        for gx in range(int(min(s[0], s[2]) // cell), int(max(s[0], s[2]) // cell) + 1):
            for gy in range(int(min(s[1], s[3]) // cell), int(max(s[1], s[3]) // cell) + 1):
                grid.setdefault((gx, gy), []).append(i)
    adj = [set() for _ in range(n)]
    X = 0
    for ids in grid.values():
        if time.time() > t_end:
            return adj, X, True
        for a in range(len(ids)):
            for b2 in range(a + 1, len(ids)):
                i, j = ids[a], ids[b2]
                if segs[i][4] == segs[j][4] or j in adj[i]:
                    continue
                if _seg_cross(segs[i], segs[j]):
                    adj[i].add(j)
                    adj[j].add(i)
                    X += 1
    return adj, X, False


def crossings(segs, budget_s=20.0, cross=None):
    """The straight connections that cross another net's, and how many crossings stay on one layer after the best
    split of the connections into two layers we find (a local search): the layer changes a router cannot avoid."""
    n = len(segs)
    adj, X, partial = cross if cross is not None else _cross_adj(segs, budget_s)
    if partial:
        return {"connections": n, "partial": True}
    col = [-1] * n
    for s in range(n):
        if col[s] >= 0:
            continue
        col[s] = 0
        q = [s]
        while q:
            u = q.pop()
            for v in adj[u]:
                if col[v] < 0:
                    col[v] = 1 - col[u]
                    q.append(v)
    for _ in range(30):
        moved = 0
        for u in range(n):
            same = sum(1 for v in adj[u] if col[v] == col[u])
            if same * 2 > len(adj[u]):
                col[u] = 1 - col[u]
                moved += 1
        if not moved:
            break
    left = sum(1 for u in range(n) for v in adj[u] if v > u and col[u] == col[v])
    return {"connections": n, "crossing_pairs": X, "with_crossing": sum(1 for a in adj if a), "left_after_split": left}


# ------------------------------------------------------------------ the via plan (pcb 8.4)
# Where a via is needed, and where one isn't. A designer sees it before routing: wires that leave one part in the same
# order as they arrive at the other run side by side on one layer and need no via; only the ones out of order change
# layer. The order test: for every pair of parts joined by 3 or more connections (a bundle), sort its ends across the
# bundle on both parts; the longest run in the same order (the longest increasing subsequence) can go on one layer.
# A net whose every connection passes the order test (or crosses nothing at all), with its pads on a shared layer, can
# be routed with no via: each via on it is a needless one. With them: the designer's vias on the same nets, and the
# layers the designer kept as planes (filled with a zone) against the signal wire we lay on them.
def _pad_owners(path):
    """Every pad's centre -> its part's reference, bucketed by 0.1 mm (the same placement maths as parse_board)."""
    tree = sexpr(read(path))
    own = {}
    for node in (tree[1:] if tree else []):
        if not isinstance(node, list) or not node or node[0] not in ("footprint", "module"):
            continue
        at = child(node, "at") or ["at", 0, 0]
        fx, fy = f(at[1]), f(at[2])
        fa = f(at[3]) if len(at) > 3 else 0.0
        ref = ""
        for p in children(node, "property"):
            if len(p) >= 3 and p[1] == "Reference":
                ref = str(p[2])
        for tx in children(node, "fp_text"):
            if len(tx) >= 3 and tx[1] == "reference":
                ref = str(tx[2])
        ref = ref or f"@{fx:.1f},{fy:.1f}"
        for pad in children(node, "pad"):
            pat = child(pad, "at") or ["at", 0, 0]
            dx, dy = rot(f(pat[1]), f(pat[2]), fa)
            x, y = fx + dx, fy + dy
            own.setdefault((round(x, 1), round(y, 1)), []).append((x, y, ref))
    return own


def _near(index, x, y, tol=0.06):
    best, bd = None, tol
    kx, ky = round(x, 1), round(y, 1)
    for ox in (-0.1, 0.0, 0.1):
        for oy in (-0.1, 0.0, 0.1):
            for item in index.get((round(kx + ox, 1), round(ky + oy, 1)), ()):
                d = abs(item[0] - x) + abs(item[1] - y)
                if d <= bd:
                    best, bd = item, d
    return best


def _lis(seq):
    """Indices of a longest strictly increasing subsequence of seq."""
    import bisect
    tails, tails_i, prev = [], [], [-1] * len(seq)
    for i, v in enumerate(seq):
        k = bisect.bisect_left(tails, v)
        if k == len(tails):
            tails.append(v)
            tails_i.append(i)
        else:
            tails[k] = v
            tails_i[k] = i
        prev[i] = tails_i[k - 1] if k else -1
    out, i = [], tails_i[-1] if tails_i else -1
    while i >= 0:
        out.append(i)
        i = prev[i]
    return set(out)


def _poly_area(pts):
    a = 0.0
    for i in range(0, len(pts) - 2, 2):
        a += pts[i] * pts[i + 3] - pts[i + 2] * pts[i + 1]
    if len(pts) >= 4:
        a += pts[-2] * pts[1] - pts[0] * pts[-1]
    return abs(a) / 2


def _planes(d):
    """The inner copper layers the designer's board fills with a zone over a third of its area (its planes): layer
    name -> zone nets. An outer layer's pour isn't a plane: signals share it."""
    if not d:
        return {}
    x0, y0, x1, y1 = d["bbox"]
    area = max(1e-6, (x1 - x0) * (y1 - y0))
    per = {}
    for z in d["zones"]:
        name = d["layers"][z[0]] if 0 <= z[0] < len(d["layers"]) else ""
        a = per.setdefault(name, [0.0, set()])
        a[0] += _poly_area(z[2])
        if z[1]:
            a[1].add(d["nets"][z[1]])
    return {k: sorted(v[1]) for k, v in per.items() if k and k not in ("F.Cu", "B.Cu") and v[0] / area > 0.33}


def _signal_mm(b, planes):
    tot = 0.0
    for t in b["tracks"]:
        name = b["layers"][t[5]] if 0 <= t[5] < len(b["layers"]) else ""
        if name in planes and b["nets"][t[6]] not in planes[name]:
            tot += math.hypot(t[2] - t[0], t[3] - t[1])
    return round(tot, 1)


def _one_layer_nets(bb):
    """Net names a board routes on one layer with no via (a bundle member done the designer's way)."""
    if not bb:
        return None
    layers, vias = {}, {}
    for tr in bb["tracks"]:
        layers.setdefault(bb["nets"][tr[6]], set()).add(tr[5])
    for ar in bb["arcs"]:
        layers.setdefault(bb["nets"][ar[2]], set()).add(ar[0])
    for v in bb["vias"]:
        vias[bb["nets"][v[4]]] = vias.get(bb["nets"][v[4]], 0) + 1
    return {nm for nm, ls in layers.items() if nm and len(ls) == 1 and not vias.get(nm)}


def via_plan(b, bi, d, input_path, seg_in, cross):
    """The order test, the nets one layer can carry, our vias on them against the designer's, and the planes."""
    adj = cross[0]
    owners = _pad_owners(input_path)
    pidx = {}
    for p in bi["pads"]:
        pidx.setdefault((round(p[0], 1), round(p[1], 1)), []).append((p[0], p[1], p))
    ok = [False] * len(seg_in)
    bundles = {}
    for i, s in enumerate(seg_in):
        pa, pb = _near(pidx, s[0], s[1]), _near(pidx, s[2], s[3])
        if not pa or not pb or not (pa[2][6] & pb[2][6]):   # no copper layer in common: a via is needed anyway
            continue
        if not adj[i]:
            ok[i] = True   # it crosses no other connection
        oa, ob = _near(owners, s[0], s[1]), _near(owners, s[2], s[3])
        if oa and ob and oa[2] != ob[2]:
            key = tuple(sorted((oa[2], ob[2])))
            ends = ((s[0], s[1]), (s[2], s[3])) if oa[2] == key[0] else ((s[2], s[3]), (s[0], s[1]))
            bundles.setdefault(key, []).append((i,) + ends)
    rows = []
    for key, items in bundles.items():
        if len(items) < 3:
            continue
        ax = sum(e[1][0] for e in items) / len(items)
        ay = sum(e[1][1] for e in items) / len(items)
        bx = sum(e[2][0] for e in items) / len(items)
        by = sum(e[2][1] for e in items) / len(items)
        dx, dy = bx - ax, by - ay
        L = math.hypot(dx, dy)
        if L < 1e-6:
            continue
        px, py = -dy / L, dx / L
        order_a = sorted(range(len(items)), key=lambda k: items[k][1][0] * px + items[k][1][1] * py)
        order_b = sorted(range(len(items)), key=lambda k: items[k][2][0] * px + items[k][2][1] * py)
        rank_b = {k: r for r, k in enumerate(order_b)}
        seq = [rank_b[k] for k in order_a]
        keep = _lis(seq)
        for pos in keep:
            ok[items[order_a[pos]][0]] = True
        rows.append({"a": key[0], "b": key[1], "n": len(items), "one_layer": len(keep), "crossers": len(items) - len(keep),
                     "nets": sorted({bi["nets"][seg_in[items[order_a[pos]][0]][4]] for pos in keep})})
    rows.sort(key=lambda r: -r["n"])
    ours_1, des_1 = _one_layer_nets(b), _one_layer_nets(d)
    for r in rows:   # the bundle's one-layer set: how many each board kept on one layer with no via
        r["ours_one_layer"] = sum(1 for nm in r["nets"] if nm in ours_1)
        r["designer_one_layer"] = sum(1 for nm in r["nets"] if nm in des_1) if des_1 is not None else None
        r["nets"] = r["nets"][:40]
    by_net = {}
    for i, s in enumerate(seg_in):
        by_net.setdefault(bi["nets"][s[4]], []).append(ok[i])
    planar = {nm for nm, v in by_net.items() if nm and all(v)}
    ours = [v for v in b["vias"] if v[4] and b["nets"][v[4]] in planar]
    res = {"bundles": len(rows), "bundle_connections": sum(r["n"] for r in rows), "one_layer": sum(r["one_layer"] for r in rows),
           "crossers": sum(r["crossers"] for r in rows), "top_bundles": rows[:8], "planar_nets": len(planar),
           "nets": len([k for k in by_net if k]), "needless_vias": len(ours), "vias": len(b["vias"]),
           "bundle_one_layer": {"order_test": sum(r["one_layer"] for r in rows), "ours": sum(r["ours_one_layer"] for r in rows),
                                "designer": sum(r["designer_one_layer"] for r in rows) if des_1 is not None else None},
           "needless_xy": [[round(v[0], 2), round(v[1], 2)] for v in ours[:3000]]}
    try:
        res["bundle_report"] = bundle_report(b, d, bi, input_path, seg_in)
    except Exception as e:  # noqa: BLE001 - the via plan stands without it
        res["bundle_report_error"] = f"{type(e).__name__}: {str(e)[:200]}"
    if d:
        res["designer_needless_vias"] = sum(1 for v in d["vias"] if v[4] and d["nets"][v[4]] in planar)
        planes = _planes(d)
        res["plane_layers"] = sorted(planes)
        res["signal_mm_on_planes"] = {"ours": _signal_mm(b, planes), "designer": _signal_mm(d, planes)} if planes else None
    return res



# ------------------------------------------------------------------ bundles (pcb 8.5)
# A bundle, the owner's way: wires that start next to each other and end next to each other. A run of connections
# between two parts in which each one's pins are adjacent (within about two pin pitches, one skipped pin allowed) to the
# next one's on BOTH parts; same order or mirrored. Wires from different places that only meet later are never a bundle.
# For each bundle, on our board and on the designer's: how far its neighbouring wires run side by side (same layer,
# parallel, within a few track pitches), its vias, and how many of them change layer together (a via row).
def _parts(input_path):
    """part reference -> its pad centres (from the same placement maths as parse_board)."""
    parts = {}
    for items in _pad_owners(input_path).values():
        for x, y, ref in items:
            parts.setdefault(ref, []).append((x, y))
    return parts


def _pitch(pts):
    best = 1e9
    for i in range(len(pts)):
        for j in range(i + 1, min(len(pts), i + 400)):
            d = math.hypot(pts[i][0] - pts[j][0], pts[i][1] - pts[j][1])
            if 0.2 < d < best:
                best = d
    return best if best < 1e9 else 2.54


def _axis(pts):
    """The principal direction of a set of points (unit vector)."""
    n = len(pts)
    mx = sum(p[0] for p in pts) / n
    my = sum(p[1] for p in pts) / n
    sxx = sum((p[0] - mx) ** 2 for p in pts)
    syy = sum((p[1] - my) ** 2 for p in pts)
    sxy = sum((p[0] - mx) * (p[1] - my) for p in pts)
    ang = 0.5 * math.atan2(2 * sxy, sxx - syy)
    return math.cos(ang), math.sin(ang)


def find_bundles(bi, input_path, seg_in, gap=2.2, min_size=3):
    """The bundles of a board: [{a, b, nets (in order along part a), order: same|mirrored|mixed, pitch_a, pitch_b}]."""
    owners = _pad_owners(input_path)
    parts = _parts(input_path)
    pitch = {}
    pairs = {}
    for s in seg_in:
        oa, ob = _near(owners, s[0], s[1]), _near(owners, s[2], s[3])
        if not oa or not ob or oa[2] == ob[2] or _is_power(bi["nets"][s[4]]):   # signals only: a ground net isn't a bundle
            continue
        key = tuple(sorted((oa[2], ob[2])))
        ea, eb = ((s[0], s[1]), (s[2], s[3])) if oa[2] == key[0] else ((s[2], s[3]), (s[0], s[1]))
        pairs.setdefault(key, []).append((ea, eb, bi["nets"][s[4]]))
    out = []
    for (ra, rb), items in pairs.items():
        if len(items) < min_size:
            continue
        for r in (ra, rb):
            if r not in pitch:
                pitch[r] = _pitch(parts.get(r) or [])
        pa, pb = pitch[ra] * gap, pitch[rb] * gap
        parent = list(range(len(items)))

        def find(i):
            while parent[i] != i:
                parent[i] = parent[parent[i]]
                i = parent[i]
            return i
        for i in range(len(items)):
            for j in range(i + 1, len(items)):
                (a1, b1, _n1), (a2, b2, _n2) = items[i], items[j]
                if math.hypot(a1[0] - a2[0], a1[1] - a2[1]) <= pa and math.hypot(b1[0] - b2[0], b1[1] - b2[1]) <= pb:
                    parent[find(i)] = find(j)
        groups = {}
        for i in range(len(items)):
            groups.setdefault(find(i), []).append(items[i])
        for g in groups.values():
            nets = []
            for it in g:
                if it[2] and it[2] not in nets:
                    nets.append(it[2])
            if len(nets) < min_size:
                continue
            ux, uy = _axis([it[0] for it in g])
            vx, vy = _axis([it[1] for it in g])
            g = sorted(g, key=lambda it: it[0][0] * ux + it[0][1] * uy)
            pos_b = [it[1][0] * vx + it[1][1] * vy for it in g]
            inc = sum(1 for i in range(len(pos_b) - 1) if pos_b[i + 1] > pos_b[i])
            dec = len(pos_b) - 1 - inc
            order = "same" if dec == 0 else "mirrored" if inc == 0 else "mixed"
            seq = []
            for it in g:
                if it[2] and it[2] not in seq:
                    seq.append(it[2])
            out.append({"a": ra, "b": rb, "nets": seq, "wires": len(g), "order": order,
                        "pitch_a": round(pitch[ra], 3), "pitch_b": round(pitch[rb], 3),
                        "ends_a": [[round(it[0][0], 2), round(it[0][1], 2)] for it in g],
                        "ends_b": [[round(it[1][0], 2), round(it[1][1], 2)] for it in g]})
    out.sort(key=lambda r: -r["wires"])
    return out


def _segs_by_net(bb):
    by = {}
    for tr in bb["tracks"]:
        nm = bb["nets"][tr[6]]
        if nm:
            by.setdefault(nm, []).append((tr[0], tr[1], tr[2], tr[3], tr[4], tr[5]))
    return by


def _pt_seg(px, py, s):
    dx, dy = s[2] - s[0], s[3] - s[1]
    L2 = dx * dx + dy * dy
    t = 0.0 if L2 < 1e-12 else max(0.0, min(1.0, ((px - s[0]) * dx + (py - s[1]) * dy) / L2))
    return math.hypot(px - (s[0] + t * dx), py - (s[1] + t * dy))


def _side_by_side(segs1, segs2, clearance=0.15, step=0.25, pitch=0.0):
    """mm of net 1's wire that runs beside net 2's: same layer, parallel within 20 degrees, within 2.5 track pitches
    (or 1.2 pin pitches: wires that run on at the pitch they left the pins with are together too)."""
    if not segs1 or not segs2:
        return 0.0
    cell = 2.0
    grid = {}
    for s in segs2:
        for gx in range(int(min(s[0], s[2]) // cell) - 1, int(max(s[0], s[2]) // cell) + 2):
            for gy in range(int(min(s[1], s[3]) // cell) - 1, int(max(s[1], s[3]) // cell) + 2):
                grid.setdefault((gx, gy, s[5]), []).append(s)
    tot = 0.0
    for s in segs1:
        L = math.hypot(s[2] - s[0], s[3] - s[1])
        if L < 1e-6:
            continue
        ux, uy = (s[2] - s[0]) / L, (s[3] - s[1]) / L
        dmax = max(0.6, 2.5 * (s[4] + clearance), 1.2 * pitch)
        n = max(1, int(L / step))
        for k in range(n):
            px, py = s[0] + ux * (k + 0.5) * L / n, s[1] + uy * (k + 0.5) * L / n
            for o in grid.get((int(px // cell), int(py // cell), s[5]), ()):
                Lo = math.hypot(o[2] - o[0], o[3] - o[1])
                if Lo < 1e-6 or abs(ux * (o[2] - o[0]) / Lo + uy * (o[3] - o[1]) / Lo) < 0.94:
                    continue
                if _pt_seg(px, py, o) <= dmax:
                    tot += L / n
                    break
    return tot


def _via_groups(vias, radius=2.0):
    """How many of these vias change layer together: a via with another of the bundle's within radius mm."""
    n = 0
    for i, v in enumerate(vias):
        if any(j != i and math.hypot(v[0] - w[0], v[1] - w[1]) <= radius for j, w in enumerate(vias)):
            n += 1
    return n


def bundle_report(b, d, bi, input_path, seg_in, limit=60):
    """Each bundle on our board and on the designer's: side by side mm, vias, vias in rows; the board's bundle score
    (the share of the designer's side-by-side length we keep, bundle by bundle, capped at the designer's).
    Each wire counts once (decision 2026-11-03): a net in several bundles (a bus past many chips) counts only in the
    bundle where the designer keeps the most of it beside its neighbour (ours, with no designer's board). The
    per-bundle sums the old way (every bundle a net is in) stay beside it as *_all."""
    bundles = find_bundles(bi, input_path, seg_in)
    ours_by, des_by = _segs_by_net(b), (_segs_by_net(d) if d else None)
    ours_v, des_v = {}, {}
    for v in b["vias"]:
        ours_v.setdefault(b["nets"][v[4]], []).append(v)
    for v in (d["vias"] if d else []):
        des_v.setdefault(d["nets"][v[4]], []).append(v)
    rows, per_net = [], []   # per_net[k]: {net: (ours mm, designer mm or None)} of bundle k (net i beside net i+1)
    for bd in bundles[:limit]:
        nets = bd["nets"]
        pp = min(bd["pitch_a"], bd["pitch_b"])
        pn = {}
        for i in range(len(nets) - 1):
            o = _side_by_side(ours_by.get(nets[i]), ours_by.get(nets[i + 1]), pitch=pp)
            dd = _side_by_side(des_by.get(nets[i]), des_by.get(nets[i + 1]), pitch=pp) if des_by is not None else None
            pn[nets[i]] = (o, dd)
        per_net.append(pn)
        r = {k: bd[k] for k in ("a", "b", "wires", "order", "pitch_a", "pitch_b")}
        r["nets"] = nets[:40]
        r["ours_mm_all"] = round(sum(o for o, _ in pn.values()), 1)
        ov = [v for nm in nets for v in ours_v.get(nm, [])]
        r["ours_vias"], r["ours_vias_grouped"] = len(ov), _via_groups(ov)
        if des_by is not None:
            dv = [v for nm in nets for v in des_v.get(nm, [])]
            r["designer_mm_all"] = round(sum(dd for _, dd in pn.values()), 1)
            r["designer_vias"], r["designer_vias_grouped"] = len(dv), _via_groups(dv)
        rows.append(r)
    home = {}   # net -> the bundle that counts it: the designer's largest side-by-side length (ours with no designer)
    for k, pn in enumerate(per_net):
        for nm, (o, dd) in pn.items():
            w = dd if des_by is not None else o
            if nm not in home or w > home[nm][1]:
                home[nm] = (k, w)
    keep_sum, des_sum, ours_sum, keep_all, des_all = 0.0, 0.0, 0.0, 0.0, 0.0
    for k, (r, pn) in enumerate(zip(rows, per_net)):
        mine = [nm for nm in pn if home[nm][0] == k]
        o_sbs = sum(pn[nm][0] for nm in mine)
        r["ours_mm"], r["counted_nets"] = round(o_sbs, 1), len(mine)
        ours_sum += o_sbs
        if des_by is not None:
            d_sbs = sum(pn[nm][1] for nm in mine)
            r["designer_mm"] = round(d_sbs, 1)
            keep_sum += min(o_sbs, d_sbs)
            des_sum += d_sbs
            keep_all += min(r["ours_mm_all"], r["designer_mm_all"])
            des_all += r["designer_mm_all"]
    res = {"bundles": len(bundles), "wires": sum(x["wires"] for x in bundles),
           "mirrored": sum(1 for x in bundles if x["order"] == "mirrored"), "ours_mm": round(ours_sum, 1),
           "ours_mm_all": round(sum(r["ours_mm_all"] for r in rows), 1),
           "ours_vias": sum(r["ours_vias"] for r in rows), "ours_vias_grouped": sum(r["ours_vias_grouped"] for r in rows),
           "list": rows}
    if des_by is not None:
        res["designer_mm"] = round(des_sum, 1)
        res["kept_mm"] = round(keep_sum, 1)
        res["score"] = round(keep_sum / des_sum, 3) if des_sum > 0 else None
        res["designer_mm_all"] = round(des_all, 1)
        res["kept_mm_all"] = round(keep_all, 1)
        res["score_all"] = round(keep_all / des_all, 3) if des_all > 0 else None
        res["designer_vias"] = sum(r.get("designer_vias", 0) for r in rows)
        res["designer_vias_grouped"] = sum(r.get("designer_vias_grouped", 0) for r in rows)
    return res


def bundles_only(input_path, routed_path=None, designer_path=None):
    """8.5: a board's bundles (adjacent pins to adjacent pins, in the same or mirrored order); given a routed board (or
    only the designer's), how each bundle is kept side by side, its vias, and the bundle score."""
    bi = parse_board(Path(input_path))
    seg_in = ratsnest(bi, max_pads=5000)
    found = find_bundles(bi, input_path, seg_in)
    if not routed_path and not designer_path:
        return {"bundles": len(found), "wires": sum(x["wires"] for x in found), "list": found}
    b = parse_board(Path(routed_path or designer_path))
    d = parse_board(Path(designer_path)) if designer_path and Path(designer_path).exists() else None
    res = bundle_report(b, d, bi, input_path, seg_in, limit=500)
    for r, f in zip(res["list"], found):
        r["ends_a"], r["ends_b"] = f["ends_a"], f["ends_b"]
    return res


def via_plan_only(routed_path, input_path, designer_path=None):
    """The via plan of a board on its own (a clean board gets no autopsy, but its vias count too)."""
    b = parse_board(Path(routed_path))
    bi = parse_board(Path(input_path))
    seg_in = ratsnest(bi, max_pads=5000)
    d = None
    if designer_path and Path(designer_path).exists():
        try:
            d = parse_board(Path(designer_path))
        except (OSError, ValueError):
            d = None
    return via_plan(b, bi, d, input_path, seg_in, _cross_adj(seg_in, 20.0))


def _is_power(name):
    return bool(POWER_RX.search(str(name or "")))


# KiCad's DRC treats a filled zone as joining what it reaches; our ratsnest can miss that (thermal spokes, fills
# KiCad sees differently). An open KiCad does not list as unconnected is joined by a fill: dropped, counted zone_joined.
def kicad_unconnected(routed_path, input_path=None):
    """KiCad's unconnected items of a board under the input's rules, as the scorer runs DRC: net name -> one list of
    item positions per missing connection. Raises when KiCad's list is cut short at its cap or an item names no net."""
    root = Path(__file__).resolve().parents[1]
    if str(root) not in sys.path:
        sys.path.insert(0, str(root))
    from eval import drc, metrics
    rules_from = input_path if input_path and Path(input_path).exists() else None
    r = drc.run(routed_path, rules_from=rules_from, severity_overrides=metrics.POLICY, return_report=True)
    items = r["report"].get("unconnected_items") or []
    if len(items) >= metrics.UNCONNECTED_CAP:
        raise ValueError(f"KiCad's unconnected list is at its cap ({len(items)}): cut short")
    out = {}
    for u in items:
        its = u.get("items") or []
        m = next((m for m in (re.search(r"\[(.*)\]", i.get("description") or "") for i in its) if m), None)
        if not m:
            raise ValueError(f"an unconnected item names no net: {str(its)[:120]}")
        out.setdefault(m.group(1), []).append([(f(i["pos"].get("x")), f(i["pos"].get("y"))) for i in its
                                               if isinstance(i.get("pos"), dict)])
    return out


def zone_joined(opens, b, kic, tol=0.1):
    """Our opens KiCad does not list (kic: kicad_unconnected). Per net KiCad's count stands: a net it lists fewer times
    than we do keeps the opens whose pads it names and drops the rest. Returns (kept, dropped), in the opens' order."""
    by_net = {}
    for o in opens:
        by_net.setdefault(o[4], []).append(o)
    gone = []
    for n, os_ in by_net.items():
        lst = kic.get(b["nets"][n]) or []
        if len(lst) >= len(os_):
            continue
        pts = [p for pair in lst for p in pair]

        def named(o):
            return sum(any(abs(o[k] - x) <= tol and abs(o[k + 1] - y) <= tol for x, y in pts) for k in (0, 2))
        gone += sorted(os_, key=named, reverse=True)[len(lst):]
    ids = {id(o) for o in gone}
    return [o for o in opens if id(o) not in ids], [o for o in opens if id(o) in ids]


def autopsy(routed_path, input_path=None, designer_path=None, rules_path=None, row=None, crossings_budget=20.0,
            max_opens=None, kicad=False):
    """The autopsy of one routed (or half-routed) board: its open connections, each with its cause. kicad: drop the
    opens KiCad's own check does not list (joined by a copper fill); the command line always does."""
    t0 = time.time()
    b = parse_board(Path(routed_path))
    rules = board_rules(input_path, rules_path, routed=b)
    opens = ratsnest(b, max_pads=5000)
    zj = None
    if kicad:
        try:
            kic = kicad_unconnected(routed_path, input_path)
            opens, gone = zone_joined(opens, b, kic)
            zj = {"zone_joined": len(gone), "zone_joined_nets": sorted({b["nets"][o[4]] for o in gone})[:20],
                  "kicad_unconnected": sum(len(v) for v in kic.values())}
        except Exception as e:  # noqa: BLE001 - without KiCad's list the opens stand as found
            zj = {"zone_joined": None, "kicad_error": f"{type(e).__name__}: {str(e)[:200]}"}
    total = None
    seg_in = None
    bi = None
    if input_path and Path(input_path).exists():
        try:
            bi = parse_board(Path(input_path))
            seg_in = ratsnest(bi, max_pads=5000)
            total = len(seg_in)
        except (OSError, ValueError):
            seg_in = None
    widths = rules.get("widths") or {}
    by_w = {}
    for o in opens:
        name = b["nets"][o[4]]
        w = round(float(widths.get(name) or rules["default_width"]), 3)
        by_w.setdefault(w, []).append(o)
    pads_of = {}
    for p in b["pads"]:
        if p[7]:
            pads_of.setdefault(p[7], []).append(p)
    links_of = {}
    for v in b["vias"]:
        if v[4]:
            links_of.setdefault(v[4], []).append((v[0], v[1], v[5]))
    for p in b["pads"]:
        if p[7] and p[8]:
            links_of.setdefault(p[7], []).append((p[0], p[1], (1 << len(b["layers"])) - 1))
    out = []
    grid_mm = None
    todo = sorted(by_w.items())
    for w, os_ in todo:
        if max_opens is not None and len(out) >= max_opens:
            break
        gr = Grid(b, rules["clearance"], w, rules["via"], rules["edge_clearance"])
        grid_mm = gr.g
        R2 = Reach(gr, gr.full, gr.vfull)
        R3 = Reach(gr, gr.pads, gr.vpads)
        vcells_full, vcells_pads = {}, {}
        for o in os_:
            n = o[4]
            pa = _pad_at(pads_of.get(n, ()), o[0], o[1])
            pb = _pad_at(pads_of.get(n, ()), o[2], o[3])
            if pa is None or pb is None:
                continue
            if n not in vcells_full:
                vcells_full[n] = list(zip(*np.nonzero(gr.vfull == n)))[:20000]
                vcells_pads[n] = list(zip(*np.nonzero(gr.vpads == n)))[:20000]
            links = links_of.get(n, [])
            plinks = [(p[0], p[1], (1 << gr.nl) - 1) for p in pads_of.get(n, ()) if p[8]]
            if R2.connected(n, pa, pb, False, links):
                cls = "free"
            elif R2.connected(n, pa, pb, True, links, vcells_full[n]):
                cls = "via"
            elif R3.connected(n, pa, pb, True, plinks, vcells_pads[n]):
                cls = "wires"
            else:
                cls = "walled"
            blockers = []
            if cls == "wires":
                seg = (o[0], o[1], o[2], o[3])
                cnt = {}
                for t in b["tracks"]:
                    if t[6] and t[6] != n and _seg_cross(seg + (0,), (t[0], t[1], t[2], t[3], 1)):
                        nm = b["nets"][t[6]]
                        cnt[nm] = cnt.get(nm, 0) + 1
                blockers = [k for k, _ in sorted(cnt.items(), key=lambda kv: -kv[1])[:6]]
            name = b["nets"][n]
            out.append({"net": name, "a": [round(o[0], 3), round(o[1], 3)], "b": [round(o[2], 3), round(o[3], 3)],
                        "class": cls, "width": w, "length": round(math.hypot(o[2] - o[0], o[3] - o[1]), 2),
                        "power": _is_power(name), "blockers": blockers})
    classes = {c: sum(1 for x in out if x["class"] == c) for c in CLASSES}
    res = {"routed": str(routed_path), "input": str(input_path or ""), "designer": str(designer_path or ""),
           "layers": b["layers"], "rules": {k: rules[k] for k in ("clearance", "default_width", "via", "edge_clearance", "source")},
           "grid_mm": round(grid_mm, 3) if grid_mm else None, "opens": len(opens), "connections": total,
           "classes": classes, "power_opens": sum(1 for x in out if x["power"]), "list": out,
           "vias": {"ours": len(b["vias"])}, "tracks_mm": round(sum(math.hypot(t[2] - t[0], t[3] - t[1]) for t in b["tracks"]), 1)}
    if zj:
        res.update(zj)
    if total:
        live = classes["free"] + classes["via"]
        res["live"] = {"connections": total, "done": total - len(opens), "live": live, "dead": classes["wires"] + classes["walled"],
                       "score": round((total - len(opens) + live) / total, 4)}
    d = None
    if designer_path and Path(designer_path).exists():
        try:
            d = parse_board(Path(designer_path))
        except (OSError, ValueError):
            d = None
    if seg_in:
        cross = _cross_adj(seg_in, crossings_budget) if crossings_budget else None
        res["crossings"] = crossings(seg_in, crossings_budget, cross) if cross else None
        if cross and not cross[2]:
            try:
                res["via_plan"] = via_plan(b, bi, d, input_path, seg_in, cross)
            except Exception as e:  # noqa: BLE001 - the rest of the autopsy stands without it
                res["via_plan_error"] = f"{type(e).__name__}: {str(e)[:200]}"
    if d:
        try:
            zn = sorted({d["nets"][z[1]] for z in d["zones"] if z[1]})
            res["designer_board"] = {"vias": len(d["vias"]), "tracks_mm": round(sum(math.hypot(t[2] - t[0], t[3] - t[1]) for t in d["tracks"]), 1),
                                     "zone_nets": zn[:30], "layers": len(d["layers"])}
            res["vias"]["designer"] = len(d["vias"])
        except (OSError, ValueError):
            pass
    if row:
        tiers = row.get("tiers") if isinstance(row.get("tiers"), dict) else {}
        res["runtime_s"] = row.get("runtime_s") if row.get("runtime_s") is not None else tiers.get("T5_runtime_s")
    res["seconds"] = round(time.time() - t0, 1)
    return res


def _pad_at(pads, x, y):
    best, bd = None, 1e9
    for p in pads:
        dd = abs(p[0] - x) + abs(p[1] - y)
        if dd < bd:
            best, bd = p, dd
    return best if bd < 0.05 else None


# ------------------------------------------------------------------ runs, summaries, the command line
def _rows(run_dir):
    for name in ("results.jsonl", "rows.jsonl"):
        p = run_dir / name
        if p.exists():
            out = []
            for line in p.read_text(errors="replace").splitlines():
                try:
                    r = json.loads(line)
                except ValueError:
                    continue
                if isinstance(r, dict) and r.get("board"):
                    out.append(r)
            return out
    return []


def _clean(r):
    t = r.get("tiers") if isinstance(r.get("tiers"), dict) else {}
    return bool(t.get("clean_pass")) and r.get("P0_ok", True) is not False


def _designer(root, board):
    name = re.sub(r"^(pcbench__|fixture__)", "", board)
    for p in (root / "runs/fixtures" / name / "raw.kicad_pcb", root / "runs/suites/dev-v2" / board / "reference.kicad_pcb"):
        if p.exists():
            return p
    return None


def _stages(bdir, input_path, designer, rules, kicad=False):
    sd = bdir / "stages"
    snaps = sorted(sd.glob("*.kicad_pcb")) if sd.is_dir() else []
    if not snaps:
        return None
    trace = {}
    for line in (sd / "trace.jsonl").read_text(errors="replace").splitlines() if (sd / "trace.jsonl").exists() else []:
        try:
            r = json.loads(line)
            trace[str(r.get("file") or r.get("stage"))] = r
        except ValueError:
            pass
    out = []
    for p in snaps:
        try:
            a = autopsy(p, input_path, None, rules, crossings_budget=0, kicad=kicad)
        except Exception as e:  # noqa: BLE001 - one bad snapshot is reported, the rest go on
            out.append({"file": p.name, "error": str(e)[:200]})
            continue
        t = trace.get(p.name) or trace.get(p.stem) or trace.get(re.sub(r"^\d+[-_]", "", p.stem)) or {}
        out.append({"file": p.name, "stage": t.get("stage") or re.sub(r"^\d+[-_]", "", p.stem), "t_s": t.get("t_s"),
                    "opens": a["opens"], "zone_joined": a.get("zone_joined"), "classes": a["classes"],
                    "vias": a["vias"]["ours"], "live": a.get("live")})
    return out


def _vp_short(v):
    if not isinstance(v, dict):
        return None
    out = {k: v.get(k) for k in ("needless_vias", "designer_needless_vias", "vias", "planar_nets", "nets", "bundles",
                                 "bundle_connections", "one_layer", "crossers", "bundle_one_layer", "plane_layers",
                                 "signal_mm_on_planes")}
    out["top_bundles"] = [{k: r.get(k) for k in ("a", "b", "n", "one_layer", "crossers", "ours_one_layer", "designer_one_layer")}
                          for r in (v.get("top_bundles") or [])[:5]]
    br = v.get("bundle_report")
    if isinstance(br, dict):   # 8.5: bundles the owner's way (adjacent pins to adjacent pins)
        out["bundle_report"] = {k: br.get(k) for k in ("bundles", "wires", "mirrored", "ours_mm", "designer_mm", "kept_mm", "score",
                                                       "ours_mm_all", "designer_mm_all", "kept_mm_all", "score_all",
                                                       "ours_vias", "ours_vias_grouped", "designer_vias", "designer_vias_grouped")}
        out["bundle_report"]["list"] = [{k: r.get(k) for k in ("a", "b", "wires", "order", "ours_mm", "designer_mm", "counted_nets",
                                                               "ours_mm_all", "designer_mm_all", "ours_vias",
                                                               "ours_vias_grouped", "designer_vias", "designer_vias_grouped")}
                                        for r in (br.get("list") or [])[:8]]
    return out


def run_dir_autopsy(root, run_dir, out_root, everything=False, only=None, rules=None, kicad=True):
    run_dir = Path(run_dir)
    suite, run = run_dir.name, run_dir.parent.name
    dest = Path(out_root) / run / suite
    dest.mkdir(parents=True, exist_ok=True)
    rows = _rows(run_dir)
    boards = []
    for r in rows:
        b = r["board"]
        if only and b not in only and re.sub(r"^pcbench__", "", b) not in only:
            continue
        clean = _clean(r)
        bdirs = sorted((run_dir / b).glob("s*")) if (run_dir / b).is_dir() else []
        bdir = next((d for d in bdirs if (d / "routed.kicad_pcb").exists()), None)
        if bdir is None:
            continue
        has_stages = (bdir / "stages").is_dir()
        inp = bdir / "input.kicad_pcb"
        if not inp.exists():
            inp = bdir / "placed.kicad_pcb"
        des = _designer(root, b)
        if clean and not everything and not has_stages:   # 8.4: a clean board's bundles and vias count too
            row = {"board": b, "clean": True}
            if inp.exists():
                try:
                    row["via_plan"] = _vp_short(via_plan_only(bdir / "routed.kicad_pcb", inp, des))
                except Exception as e:  # noqa: BLE001
                    row["via_plan_error"] = f"{type(e).__name__}: {str(e)[:160]}"
            boards.append(row)
            continue
        t0 = time.time()
        try:
            a = autopsy(bdir / "routed.kicad_pcb", inp if inp.exists() else None, des, rules, row=r, kicad=kicad)
            a["board"], a["run"], a["suite"], a["clean"] = b, run, suite, clean
            st = _stages(bdir, inp if inp.exists() else None, des, rules, kicad=kicad)
            if st:
                a["stages"] = st
            (dest / f"{b}.json").write_text(json.dumps(a, separators=(",", ":")))
            boards.append({"board": b, "clean": clean, "opens": a["opens"], "zone_joined": a.get("zone_joined"),
                           "kicad_error": a.get("kicad_error"), "classes": a["classes"],
                           "power_opens": a["power_opens"], "vias": a["vias"], "crossings": a.get("crossings"),
                           "live": a.get("live"), "runtime_s": a.get("runtime_s"), "rules": a["rules"]["source"],
                           "stages": [{k: s.get(k) for k in ("stage", "opens", "zone_joined", "classes", "vias", "t_s")} for s in st] if st else None,
                           "via_plan": _vp_short(a.get("via_plan")),
                           "seconds": round(time.time() - t0, 1)})
        except Exception as e:  # noqa: BLE001
            boards.append({"board": b, "clean": clean, "error": f"{type(e).__name__}: {str(e)[:200]}"})
        x = boards[-1]
        print(f"  {b}: " + (f"{x.get('opens')} open" + (f" (+{x['zone_joined']} joined by a fill)" if x.get("zone_joined") else "")
                             + " " + json.dumps(x.get('classes')) if "opens" in x else x.get("error", "clean")), flush=True)
    vp = [x["via_plan"] for x in boards if x.get("via_plan")]
    vtot = {"boards": len(vp), "needless_vias": sum(v.get("needless_vias") or 0 for v in vp),
            "designer_needless_vias": sum(v.get("designer_needless_vias") or 0 for v in vp),
            "order_test": sum((v.get("bundle_one_layer") or {}).get("order_test") or 0 for v in vp),
            "ours_one_layer": sum((v.get("bundle_one_layer") or {}).get("ours") or 0 for v in vp),
            "designer_one_layer": sum((v.get("bundle_one_layer") or {}).get("designer") or 0 for v in vp)}
    brs = [v["bundle_report"] for v in vp if isinstance(v.get("bundle_report"), dict)]
    if brs:   # 8.5: the run's bundle score: the designers' side-by-side length we keep, over all boards
        des = sum(b.get("designer_mm") or 0 for b in brs)
        des_all = sum(b.get("designer_mm_all") or 0 for b in brs)   # the old way (a net in every bundle it is in), beside it
        vtot["bundles"] = {"boards": len(brs), "bundles": sum(b.get("bundles") or 0 for b in brs),
                           "designer_mm_all": round(des_all, 1),
                           "kept_mm_all": round(sum(b.get("kept_mm_all") or 0 for b in brs), 1),
                           "score_all": round(sum(b.get("kept_mm_all") or 0 for b in brs) / des_all, 3) if des_all else None,
                           "wires": sum(b.get("wires") or 0 for b in brs), "designer_mm": round(des, 1),
                           "ours_mm": round(sum(b.get("ours_mm") or 0 for b in brs), 1),
                           "kept_mm": round(sum(b.get("kept_mm") or 0 for b in brs), 1),
                           "score": round(sum(b.get("kept_mm") or 0 for b in brs) / des, 3) if des else None,
                           "ours_vias": sum(b.get("ours_vias") or 0 for b in brs), "ours_vias_grouped": sum(b.get("ours_vias_grouped") or 0 for b in brs),
                           "designer_vias": sum(b.get("designer_vias") or 0 for b in brs),
                           "designer_vias_grouped": sum(b.get("designer_vias_grouped") or 0 for b in brs)}
    bad = [x for x in boards if not x.get("clean")]   # a board the scorer calls clean counts for nothing (its "opens"
    tot = {c: sum((x.get("classes") or {}).get(c, 0) for x in bad) for c in CLASSES}   # are ones the designer left open)
    summary = {"run": run, "suite": suite, "made": time.strftime("%Y-%m-%dT%H:%M:%S"), "boards": boards, "totals": tot,
               "opens": sum(x.get("opens") or 0 for x in bad), "zone_joined": sum(x.get("zone_joined") or 0 for x in bad),
               "unclean": len(bad), "via_plan": vtot}
    (dest / "summary.json").write_text(json.dumps(summary, indent=1))
    write_index(out_root)
    return summary


def write_index(out_root):
    out_root = Path(out_root)
    idx = []
    for p in sorted(out_root.glob("*/*/summary.json")):
        try:
            s = json.loads(p.read_text())
        except ValueError:
            continue
        idx.append({"run": s.get("run"), "suite": s.get("suite"), "made": s.get("made"), "totals": s.get("totals"),
                    "opens": s.get("opens"), "zone_joined": s.get("zone_joined"), "unclean": s.get("unclean"),
                    "boards": len(s.get("boards") or []),
                    "path": str(p.relative_to(out_root))})
    (out_root / "index.json").write_text(json.dumps(idx, indent=1))


def main(argv=None):
    ap = argparse.ArgumentParser(prog="tools/autopsy.py", description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("board", help="one routed board: each open connection and its cause")
    b.add_argument("routed")
    b.add_argument("--input")
    b.add_argument("--designer")
    b.add_argument("--rules")
    b.add_argument("--json", help="write the whole result here")
    r = sub.add_parser("run", help="every unclean board of one scorer run: runs/eval/<run>/<suite>")
    r.add_argument("run_dir")
    r.add_argument("--all", action="store_true", help="clean boards too")
    r.add_argument("--boards", help="only these boards (comma-separated)")
    r.add_argument("--out", default="runs/autopsy")
    r.add_argument("--rules")
    p = sub.add_parser("partial", help="the partial score of a half-finished board: connections done, live, dead")
    p.add_argument("board")
    p.add_argument("--input", required=True, help="the unrouted board (it says how many connections there are)")
    p.add_argument("--rules")
    bu = sub.add_parser("bundles", help="a board's bundles (pcb 8.5: adjacent pins to adjacent pins, same or mirrored "
                        "order) and how a routed board keeps them side by side")
    bu.add_argument("input", help="the unrouted board")
    bu.add_argument("--routed", help="a routed board: how it keeps each bundle")
    bu.add_argument("--designer", help="the designer's board: what it keeps, and the bundle score")
    bu.add_argument("--json", help="write the whole result here")
    s = sub.add_parser("summary", help="the newest autopsy of a run (or the newest of all), in a few lines")
    s.add_argument("run", nargs="?")
    s.add_argument("--out", default="runs/autopsy")
    a = ap.parse_args(argv)
    root = Path(os.environ.get("PCB_ROOT") or Path(__file__).resolve().parents[1])
    if a.cmd == "board":
        res = autopsy(a.routed, a.input, a.designer, a.rules, kicad=True)
        if a.json:
            Path(a.json).write_text(json.dumps(res, indent=1))
        print(json.dumps({k: res.get(k) for k in ("opens", "zone_joined", "kicad_unconnected", "kicad_error", "classes", "power_opens",
                                                  "vias", "live", "crossings", "rules", "seconds") if k in res}, indent=1))
        for o in res["list"][:40]:
            print(f"  {o['class']:7} {o['net'][:28]:28} {o['length']:6.1f} mm  at {o['a']}" + (f"  crossed by {', '.join(o['blockers'][:3])}" if o["blockers"] else ""))
        return 0
    if a.cmd == "bundles":
        res = bundles_only(a.input, a.routed, a.designer)
        if a.json:
            Path(a.json).write_text(json.dumps(res, indent=1))
        head = f"{res['bundles']} bundle{'' if res['bundles'] == 1 else 's'} of {res['wires']} wires (adjacent pins to adjacent pins)"
        if res.get("score") is not None or "ours_mm" in res:
            head += (f"; side by side, each wire once: ours {res.get('ours_mm')} mm" + (f", the designer's {res['designer_mm']} mm, kept "
                     f"{res['kept_mm']} (score {res['score']}; per bundle the old way {res['kept_mm_all']} of "
                     f"{res['designer_mm_all']} mm, {res['score_all']})" if "designer_mm" in res else ""))
        print(head)
        for x in res["list"][:40]:
            line = f"  {x['a']:>6} -> {x['b']:<6} {x['wires']:3} wires  {x['order']:8} pitch {x['pitch_a']}/{x['pitch_b']} mm"
            if "ours_mm" in x:
                line += f"  ours {x['ours_mm']} mm, {x['ours_vias']} vias ({x['ours_vias_grouped']} in rows)"
            if "designer_mm" in x:
                line += f"  | designer {x['designer_mm']} mm, {x['designer_vias']} vias ({x['designer_vias_grouped']} in rows)"
            print(line)
        return 0
    if a.cmd == "partial":
        res = autopsy(a.board, a.input, None, a.rules, crossings_budget=0, kicad=True)
        print(json.dumps(res.get("live") or {"error": "no connections counted"}))
        return 0
    if a.cmd == "run":
        only = set(a.boards.split(",")) if a.boards else None
        s = run_dir_autopsy(root, a.run_dir, a.out if Path(a.out).is_absolute() else root / a.out, a.all, only, a.rules)
        print(json.dumps({"run": s["run"], "suite": s["suite"], "unclean": s["unclean"], "opens": s["opens"],
                          "zone_joined": s["zone_joined"], "totals": s["totals"]}))
        return 0
    if a.cmd == "summary":
        out = Path(a.out) if Path(a.out).is_absolute() else root / a.out
        try:
            idx = json.loads((out / "index.json").read_text())
        except (OSError, ValueError):
            print("no autopsy yet (tools/autopsy.py run runs/eval/<run>/<suite>)")
            return 1
        cand = [x for x in idx if not a.run or str(x.get("run", "")).startswith(a.run)]
        if not cand:
            print("no autopsy of that run")
            return 1
        x = max(cand, key=lambda x: x.get("made") or "")
        s = json.loads((out / x["path"]).read_text())
        print(f"autopsy of {s['run']} on {s['suite']} ({s['made'][:16]}): {s['opens']} open connections on {s['unclean']} unclean boards"
              + (f" (not counted: {s['zone_joined']} that a copper fill joins, by KiCad's check)" if s.get("zone_joined") else ""))
        print("  causes: " + ", ".join(f"{k} {v}" for k, v in s["totals"].items()))
        vt = s.get("via_plan") or {}
        if vt.get("boards"):
            print(f"  bundles (pcb 8.4): {vt['order_test']} connections can run side by side on one layer by the order test; "
                  f"we kept {vt['ours_one_layer']} so, the designers {vt['designer_one_layer']}; needless vias: ours "
                  f"{vt['needless_vias']}, the designers' on the same nets {vt['designer_needless_vias']}")
        bt = vt.get("bundles") or {}
        if bt.get("bundles"):
            print(f"  bundles (pcb 8.5, adjacent pins to adjacent pins): {bt['bundles']} bundle{'' if bt['bundles'] == 1 else 's'} of {bt['wires']} wires; the designers "
                  f"keep {bt['designer_mm']} mm side by side, we keep {bt['kept_mm']} mm of it (score {bt['score']}, each wire once"
                  + (f"; per bundle the old way {bt['kept_mm_all']} of {bt['designer_mm_all']} mm, {bt['score_all']}" if bt.get("designer_mm_all") else "")
                  + f"); vias on them: "
                  f"ours {bt['ours_vias']} ({bt['ours_vias_grouped']} in rows), the designers' {bt['designer_vias']} ({bt['designer_vias_grouped']} in rows)")
        for bb in sorted([y for y in s["boards"] if y.get("opens")], key=lambda y: -y["opens"])[:12]:
            v = bb.get("vias") or {}
            print(f"  {bb['board'][:40]:40} {bb['opens']:4} open" + (f" (+{bb['zone_joined']} fill-joined)" if bb.get("zone_joined") else "")
                  + "  " + " ".join(f"{k} {n}" for k, n in bb["classes"].items() if n)
                  + f"  | vias {v.get('ours')} (designer {v.get('designer', '?')})"
                  + (f" | crossings left after a 2-layer split {bb['crossings'].get('left_after_split')}" if bb.get("crossings") and bb["crossings"].get("left_after_split") is not None else ""))
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
