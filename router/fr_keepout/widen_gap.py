"""E169: gap-aware widening of Freerouting's necked wires.

Freerouting thins some wires below their net's class width to squeeze between pins; its gaps are legal at that width.
Widening them back to the class width (v25 widen_ses_to_class) eats the gap. widen_necked() widens a thin wire only as
far as the board clearance to every other net's wires, vias and pads allows (never narrower than it was, never wider
than the class width). Geometry is conservative: pads are bounding circles, so a wire may stay narrower than needed,
never wider. Units: SES units (resolution um 10 -> 0.1 um); the DSN is in um (x10 here)."""
import math
import re
from collections import defaultdict

TOK = r"\"[^\"]*\"|[^\s()]+"
PATH = re.compile(r"\(path\s+(" + TOK + r")\s+([\d.]+)((?:\s+-?[\d.]+)+)\s*\)")
VIA = re.compile(r"\(via\s+(" + TOK + r")\s+(-?[\d.]+)\s+(-?[\d.]+)")
CELL = 20000.0


def _unq(s):
    return s.strip('"')


def _mirror_layer(n):
    return {"F.Cu": "B.Cu", "B.Cu": "F.Cu"}.get(n, n)


def _balanced(text, start):
    """index just past the paren group that opens at text[start]."""
    d = 0
    for i in range(start, len(text)):
        c = text[i]
        if c == "(":
            d += 1
        elif c == ")":
            d -= 1
            if d == 0:
                return i + 1
    return len(text)


def _shape_radius(body):
    """(bounding radius um, set of layers) of a padstack body."""
    r, layers = 0.0, set()
    for m in re.finditer(r"\(shape\s+\((circle|rect|path|polygon)\s+(" + TOK + r")([^)]*)\)", body):
        kind, layer = m.group(1), _unq(m.group(2))
        nums = [float(v) for v in m.group(3).split()]
        layers.add(layer)
        if kind == "circle" and nums:
            r = max(r, nums[0] / 2 + math.hypot(*(nums[1:3] if len(nums) >= 3 else (0, 0))))
        elif kind == "rect" and len(nums) >= 4:
            r = max(r, max(math.hypot(nums[0], nums[1]), math.hypot(nums[2], nums[3])))
        elif kind in ("path", "polygon") and len(nums) >= 3:
            w = nums[0]
            pts = list(zip(nums[1::2], nums[2::2]))
            r = max([r] + [math.hypot(a, b) + w / 2 for a, b in pts])
    return r, layers


def parse_dsn_obstacles(dsn: str, mirror=1, rot_sign=1):
    """-> (pads, via_radius um {name: r}, clearance um). pads: [(x um, y um, r um, layers, net|None)]."""
    pads_r = {}
    for m in re.finditer(r"\(padstack\s+(" + TOK + r")", dsn):
        pads_r[_unq(m.group(1))] = _shape_radius(dsn[m.start():_balanced(dsn, m.start())])
    images = {}
    for m in re.finditer(r"\(image\s+(" + TOK + r")", dsn):
        body = dsn[m.start():_balanced(dsn, m.start())]
        pins = []
        for p in re.finditer(r"\(pin\s+(" + TOK + r")(?:\s+\(rotate\s+[-\d.]+\))?\s+(" + TOK + r")\s+(-?[\d.]+)\s+(-?[\d.]+)\s*\)", body):
            pins.append((_unq(p.group(1)), _unq(p.group(2)), float(p.group(3)), float(p.group(4))))
        images[_unq(m.group(1))] = pins
    pin_net = {}
    for m in re.finditer(r"\(net\s+(" + TOK + r")\s*\(pins\s+([^)]*)\)", dsn):
        for pin in re.findall(TOK, m.group(2)):
            pin_net[_unq(pin)] = _unq(m.group(1))
    pads = []
    pl = dsn.find("(placement")
    if pl >= 0:
        body = dsn[pl:_balanced(dsn, pl)]
        for c in re.finditer(r"\(component\s+(" + TOK + r")", body):
            img = _unq(c.group(1))
            cb = body[c.start():_balanced(body, c.start())]
            for pm in re.finditer(r"\(place\s+(" + TOK + r")\s+(-?[\d.]+)\s+(-?[\d.]+)\s+(front|back)\s+(-?[\d.]+)", cb):
                ref, x, y, side, rot = _unq(pm.group(1)), float(pm.group(2)), float(pm.group(3)), pm.group(4), float(pm.group(5))
                a = math.radians(rot) * rot_sign
                ca, sa = math.cos(a), math.sin(a)
                for ps, pid, px, py in images.get(img, []):
                    r, layers = pads_r.get(ps, (0.0, set()))
                    if side == "back":
                        px *= mirror
                        layers = {_mirror_layer(l) for l in layers}
                    pads.append((x + px * ca - py * sa, y + px * sa + py * ca, r, layers, pin_net.get(f"{ref}-{pid}")))
    via_r = {}
    for m in re.finditer(r"\(padstack\s+(\"?Via[^\s()]*)", dsn):
        n = _unq(m.group(1))
        via_r[n] = pads_r.get(n, (0.0, set()))[0]
    clr = [float(v) for v in re.findall(r"\(clearance\s+([\d.]+)\s*\)", dsn)]
    return pads, via_r, (max(clr) if clr else 0.0)


def _seg_dist(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    L = dx * dx + dy * dy
    t = 0.0 if L == 0 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / L))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def _seg_seg(a, b):
    ax, ay, bx, by = a
    cx, cy, dx, dy = b

    def cross(ox, oy, px, py, qx, qy):
        return (px - ox) * (qy - oy) - (py - oy) * (qx - ox)
    d1, d2 = cross(ax, ay, bx, by, cx, cy), cross(ax, ay, bx, by, dx, dy)
    d3, d4 = cross(cx, cy, dx, dy, ax, ay), cross(cx, cy, dx, dy, bx, by)
    if d1 * d2 < 0 and d3 * d4 < 0:
        return 0.0
    return min(_seg_dist(ax, ay, cx, cy, dx, dy), _seg_dist(bx, by, cx, cy, dx, dy),
               _seg_dist(cx, cy, ax, ay, bx, by), _seg_dist(dx, dy, ax, ay, bx, by))


def widen_necked(ses_text: str, dsn_text: str, class_w: dict, tol_um: float = 10.0, geom=None):
    """Widen wires of nets in class_w ({net: mm}). Returns (text, stats) with stats {"full", "partial", "kept"}.
    Wires within tol_um of the class width go to it (as v25); thinner ones as far as the gaps allow."""
    m = re.search(r"\(resolution\s+um\s+(\d+)\)", ses_text)
    stats = {"full": 0, "partial": 0, "kept": 0}
    if not class_w or not m:
        return ses_text, stats
    k = int(m.group(1))  # SES units per um
    pads, via_r, clr_um = geom or parse_dsn_obstacles(dsn_text)
    clr = clr_um * k
    parts = re.split(r"(?=\(net\s)", ses_text)
    # collect wires (mutable widths) and obstacles
    wires = []  # dict(net, layer, w, pts, part, span)
    vias = []
    for pi, p in enumerate(parts):
        h = re.match(r"\(net\s+(" + TOK + r")", p)
        if not h:
            continue
        net = _unq(h.group(1))
        for pm in PATH.finditer(p):
            nums = [float(v) for v in pm.group(3).split()]
            pts = list(zip(nums[0::2], nums[1::2]))
            wires.append({"net": net, "layer": _unq(pm.group(1)), "w": float(pm.group(2)), "pts": pts, "part": pi,
                          "span": pm.span(2)})
        for vm in VIA.finditer(p):
            vias.append((float(vm.group(2)), float(vm.group(3)), via_r.get(_unq(vm.group(1)), 0.0) * k, net))
    grid = defaultdict(list)  # cell -> list of ("w", wire, seg_i) | ("p", x, y, r, layers, net)

    def cells(x0, y0, x1, y1):
        for cx in range(int(x0 // CELL), int(x1 // CELL) + 1):
            for cy in range(int(y0 // CELL), int(y1 // CELL) + 1):
                yield (cx, cy)
    for w in wires:
        for i in range(len(w["pts"]) - 1):
            (ax, ay), (bx, by) = w["pts"][i], w["pts"][i + 1]
            for c in cells(min(ax, bx) - 1, min(ay, by) - 1, max(ax, bx) + 1, max(ay, by) + 1):
                grid[c].append(("w", w, i))
    obs_pts = [("p", x, y, r, None, net) for x, y, r, net in vias]
    obs_pts += [("p", x * k, y * k, r * k, layers, net) for x, y, r, layers, net in pads]
    for o in obs_pts:
        grid[(int(o[1] // CELL), int(o[2] // CELL))].append(o)
    maxr = max([o[3] for o in obs_pts] + [0.0])

    def max_half(w):
        """largest half width (SES units) wire w can take, from its current half width up to the class half width."""
        lo = w["w"] / 2
        hi = class_w[w["net"]] * 1000 * k / 2
        best = hi
        for i in range(len(w["pts"]) - 1):
            ax, ay = w["pts"][i]
            bx, by = w["pts"][i + 1]
            reach = hi + clr + max(maxr, 5000.0 * k)
            seen = set()
            for c in cells(min(ax, bx) - reach, min(ay, by) - reach, max(ax, bx) + reach, max(ay, by) + reach):
                for o in grid.get(c, ()):
                    if id(o) in seen:
                        continue
                    seen.add(id(o))
                    if o[0] == "w":
                        _, ow, j = o
                        if ow["net"] == w["net"] or ow["layer"] != w["layer"]:
                            continue
                        (cx, cy), (dx, dy) = ow["pts"][j], ow["pts"][j + 1]
                        d = _seg_seg((ax, ay, bx, by), (cx, cy, dx, dy)) - ow["w"] / 2
                    else:
                        _, ox, oy, orad, olayers, onet = o
                        if onet == w["net"] or (olayers is not None and olayers and w["layer"] not in olayers):
                            continue
                        d = _seg_dist(ox, oy, ax, ay, bx, by) - orad
                    best = min(best, d - clr)
        return max(lo, best)
    n_new = {}
    for w in wires:
        cw = class_w.get(w["net"])
        if cw is None:
            continue
        target = cw * 1000 * k
        if w["w"] >= target - 1e-6:
            continue
        if w["w"] >= target - tol_um * k:
            new = target
            stats["full"] += 1
        else:
            new = 2 * max_half(w)
            new = math.floor(new)
            if new >= target - 1e-6:
                new = target
                stats["full"] += 1
            elif new > w["w"] + 1:
                stats["partial"] += 1
            else:
                new = w["w"]
                stats["kept"] += 1
        w["w"] = new  # later wires see this width
        n_new[(w["part"], w["span"])] = new
    out = []
    for pi, p in enumerate(parts):
        edits = sorted((s, e, v) for (part, (s, e)), v in n_new.items() if part == pi)
        if edits:
            buf, last = [], 0
            for s, e, v in edits:
                buf.append(p[last:s])
                buf.append(f"{v:g}")
                last = e
            buf.append(p[last:])
            p = "".join(buf)
        out.append(p)
    return "".join(out), stats
