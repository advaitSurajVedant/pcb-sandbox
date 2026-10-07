#!/usr/bin/env python3
"""board_summary: describe a KiCad board in ~6 lines instead of reading the file.

usage: python3 tools/board_summary.py <board.kicad_pcb> [--json]

Reports outline size (Edge.Cuts bounding box), copper layers, footprints, pads, nets, routable nets
(>= 2 pads), connections to route (sum of pads - 1), existing copper (segments, arcs, vias, zones)
and which routable nets already have copper. Reads KiCad <= 9 net syntax (net 3 "GND") / (net 3)
and KiCad 10 syntax (net "GND"). Standard library only.
"""
import json
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

TOKEN = re.compile(r'\(|\)|"(?:[^"\\]|\\.)*"|[^\s()"]+')


class Q(str):
    """A quoted string token (names), as opposed to a bare atom (keywords, numbers)."""


def parse(text):
    stack = [[]]
    for m in TOKEN.finditer(text):
        t = m.group(0)
        if t == "(":
            stack.append([])
        elif t == ")":
            if len(stack) == 1:
                raise ValueError("unbalanced ')'")
            node = stack.pop()
            stack[-1].append(node)
        elif t[0] == '"':
            stack[-1].append(Q(t[1:-1].replace('\\"', '"').replace("\\\\", "\\")))
        else:
            stack[-1].append(t)
    if len(stack) != 1 or not stack[0]:
        raise ValueError("unbalanced '(' or empty file")
    return stack[0][0]


def kids(node, name):
    return [c for c in node[1:] if isinstance(c, list) and c and c[0] == name]


def kid(node, name):
    for c in node[1:]:
        if isinstance(c, list) and c and c[0] == name:
            return c
    return None


def xy(node, name):
    c = kid(node, name)
    if c is None or len(c) < 3:
        return None
    try:
        return float(c[1]), float(c[2])
    except ValueError:
        return None


def layer_of(node):
    c = kid(node, "layer")
    return str(c[1]) if c and len(c) > 1 else None


def arc_len(s, m, e):
    (ax, ay), (bx, by), (cx, cy) = s, m, e
    d = 2 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
    if abs(d) < 1e-12:
        return math.dist(s, e)
    ux = ((ax * ax + ay * ay) * (by - cy) + (bx * bx + by * by) * (cy - ay) + (cx * cx + cy * cy) * (ay - by)) / d
    uy = ((ax * ax + ay * ay) * (cx - bx) + (bx * bx + by * by) * (ax - cx) + (cx * cx + cy * cy) * (bx - ax)) / d
    r = math.dist((ux, uy), s)
    a1, a2, a3 = (math.atan2(p[1] - uy, p[0] - ux) for p in (s, m, e))
    ccw = (a3 - a1) % (2 * math.pi)
    sweep = ccw if (a2 - a1) % (2 * math.pi) <= ccw else 2 * math.pi - ccw
    return r * sweep


def summarize(path):
    root = parse(Path(path).read_text(encoding="utf-8", errors="replace"))
    if root[0] != "kicad_pcb":
        raise ValueError(f"not a kicad_pcb file (root is {root[0]!r})")

    net_names = {}
    for n in kids(root, "net"):  # top-level net table (KiCad <= 9)
        if len(n) >= 3:
            net_names[str(n[1])] = str(n[2])

    def net_of(node):
        n = kid(node, "net")
        if n is None or len(n) < 2:
            c = kid(node, "net_name")
            return str(c[1]) if c and len(c) > 1 and c[1] else None
        if len(n) >= 3:
            name = str(n[2])
        elif isinstance(n[1], Q):
            name = str(n[1])
        else:
            name = net_names.get(str(n[1]), f"#{n[1]}")
        return name or None

    version = kid(root, "version")
    gen = kid(root, "generator")
    gen_ver = kid(root, "generator_version")
    layers = kid(root, "layers") or []
    copper = [str(e[1]) for e in layers[1:] if isinstance(e, list) and len(e) > 1 and str(e[1]).endswith(".Cu")]

    pads_by_type = Counter()
    pads_per_net = Counter()
    footprints = kids(root, "footprint") + kids(root, "module")
    for fp in footprints:
        for pad in kids(fp, "pad"):
            ptype = str(pad[2]) if len(pad) > 2 else "?"
            pads_by_type[ptype] += 1
            net = net_of(pad)
            if net and ptype != "np_thru_hole":
                pads_per_net[net] += 1
    routable = {n: c for n, c in pads_per_net.items() if c >= 2}
    connections = sum(c - 1 for c in routable.values())

    seg_len = defaultdict(float)
    nets_with_copper = set()
    segments = kids(root, "segment")
    for s in segments:
        a, b = xy(s, "start"), xy(s, "end")
        if a and b:
            seg_len[layer_of(s) or "?"] += math.dist(a, b)
        if net_of(s):
            nets_with_copper.add(net_of(s))
    arcs = kids(root, "arc")
    for s in arcs:
        a, m, b = xy(s, "start"), xy(s, "mid"), xy(s, "end")
        if a and m and b:
            seg_len[layer_of(s) or "?"] += arc_len(a, m, b)
        if net_of(s):
            nets_with_copper.add(net_of(s))
    vias = kids(root, "via")
    for v in vias:
        if net_of(v):
            nets_with_copper.add(net_of(v))
    zones = []
    for z in kids(root, "zone"):
        lay = layer_of(z)
        if lay is None:
            ls = kid(z, "layers")
            lay = ",".join(str(x) for x in ls[1:]) if ls else "?"
        zones.append(f"{net_of(z) or 'no-net'}@{lay}")

    pts = []
    for kind in ("gr_line", "gr_rect", "gr_arc", "gr_circle", "gr_poly"):
        for g in kids(root, kind):
            if layer_of(g) != "Edge.Cuts":
                continue
            if kind == "gr_circle":
                c, e = xy(g, "center"), xy(g, "end")
                if c and e:
                    r = math.dist(c, e)
                    pts += [(c[0] - r, c[1] - r), (c[0] + r, c[1] + r)]
            elif kind == "gr_poly":
                p = kid(g, "pts")
                for q in (kids(p, "xy") if p else []):
                    pts.append((float(q[1]), float(q[2])))
            else:
                pts += [p for p in (xy(g, "start"), xy(g, "mid"), xy(g, "end")) if p]
    outline = None
    if pts:
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        outline = {"w_mm": round(max(xs) - min(xs), 3), "h_mm": round(max(ys) - min(ys), 3)}

    missing = sorted(n for n in routable if n not in nets_with_copper)
    return {
        "file": Path(path).name,
        "kicad_version": str(version[1]) if version else None,
        "generator": " ".join(str(x) for x in (gen[1:2] if gen else []) + (gen_ver[1:2] if gen_ver else [])) or None,
        "outline": outline,
        "copper_layers": copper,
        "footprints": len(footprints),
        "pads": dict(pads_by_type),
        "nets": len(pads_per_net),
        "routable_nets": len(routable),
        "connections_to_route": connections,
        "biggest_nets": routable and sorted(routable.items(), key=lambda kv: -kv[1])[:5] or [],
        "segments": len(segments),
        "arcs": len(arcs),
        "track_length_mm": {k: round(v, 2) for k, v in sorted(seg_len.items())},
        "vias": len(vias),
        "zones": zones,
        "routable_nets_with_copper": len(routable) - len(missing),
        "routable_nets_without_copper": missing,
    }


def lines(s):
    o = s["outline"]
    total = sum(s["track_length_mm"].values())
    per_layer = ", ".join(f"{k} {v:.1f}" for k, v in s["track_length_mm"].items())
    pads = ", ".join(f"{k} {v}" for k, v in sorted(s["pads"].items()))
    big = ", ".join(f"{n} {c}" for n, c in s["biggest_nets"])
    miss = s["routable_nets_without_copper"]
    return [
        f"board: {s['file']} · KiCad file {s['kicad_version']} ({s['generator'] or 'unknown generator'})",
        f"outline: {o['w_mm']:.2f} x {o['h_mm']:.2f} mm (Edge.Cuts bbox)" if o else "outline: no Edge.Cuts graphics found",
        f"copper layers: {len(s['copper_layers'])} ({', '.join(s['copper_layers'])})",
        f"footprints: {s['footprints']} · pads: {sum(s['pads'].values())} ({pads}) · nets: {s['nets']}, "
        f"routable (>=2 pads): {s['routable_nets']}",
        f"to route: {s['connections_to_route']} connections (sum of pads-1) · biggest nets: {big or '-'}",
        f"copper now: {s['segments']} segments + {s['arcs']} arcs = {total:.1f} mm ({per_layer or '-'}) · "
        f"vias {s['vias']} · zones {len(s['zones'])} ({', '.join(s['zones'][:4]) or '-'})",
        f"routable nets with copper: {s['routable_nets_with_copper']}/{s['routable_nets']}"
        + (f" (none on: {', '.join(miss[:8])}{' ...' if len(miss) > 8 else ''})" if miss else ""),
    ]


def main(argv):
    if len(argv) < 2 or argv[1] in ("-h", "--help"):
        print(__doc__.strip())
        return 64
    try:
        s = summarize(argv[1])
    except (OSError, ValueError, IndexError) as exc:
        print(f"board_summary: cannot read {argv[1]}: {exc}", file=sys.stderr)
        return 1
    if "--json" in argv:
        print(json.dumps(s, indent=1))
    else:
        print("\n".join(lines(s)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
