"""E143 (default off): Freerouting settings the DSN cannot carry, handed over as CLI options and a .rules file.
Switches (environment; all unset = nothing added: the .dsn and every Freerouting command stay as in v40):
  PCB_E143_VIA=<n>     via cost, --router.scoring.via_costs=n (Freerouting default 50)
  PCB_E143_DIR=<c>     cost of a track against its layer's preferred direction,
                       --router.scoring.default_undesired_direction_trace_cost=c (default 2.5). Freerouting gives
                       its signal layers alternating directions (top horizontal, next vertical, ...); a .rules
                       file's per-layer direction costs are read but have no effect in 2.4.1 (probe, s1.json), so
                       the global cost is the lever.
  PCB_E143_PLANES=1    inner layers the input board fills with a zone over a third of the board are closed to
                       signals: a .rules file with (layer_rule <name> (active off)) (checked: 0 wire, 0 vias on it).
                       Layers are matched by stack position (i-th copper layer of the input = i-th DSN layer).
args(work, dsn_text, tree) -> extra Freerouting arguments ([] when nothing is set); writes work/e143.rules.
"""
from __future__ import annotations

import os
from pathlib import Path

from eval import sexpr
from router.fr_keepout import keepout

VIA = os.environ.get("PCB_E143_VIA", "")
DIR = os.environ.get("PCB_E143_DIR", "")
PLANES = os.environ.get("PCB_E143_PLANES") == "1"


def enabled() -> bool:
    return bool(VIA or DIR or PLANES)


def _area(pts) -> float:
    return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1]))) / 2


def plane_positions(tree) -> list[int]:
    """Stack positions (0 = top) of the inner copper layers a filled (non-keepout) zone of the input covers over a
    third of the outline's bounding box."""
    from eval import geom
    names = []
    lay = sexpr.find(tree, "layers")
    for c in (lay[1:] if lay else []):
        if isinstance(c, list) and len(c) > 1 and str(c[1]).endswith(".Cu"):
            names.append(str(c[1]))
    xs, ys = [], []
    for c in tree[1:]:
        if (sexpr.head(c) or "").startswith("gr_"):
            l = sexpr.find(c, "layer")
            if l is not None and str(l[1]) == "Edge.Cuts":
                for p in geom._graphic_points(c) or []:
                    xs.append(p[0])
                    ys.append(p[1])
    if not xs or len(names) < 3:
        return []
    box = max(1e-6, (max(xs) - min(xs)) * (max(ys) - min(ys)))
    cover: dict[str, float] = {}
    for z in sexpr.children(tree, "zone"):
        if sexpr.find(z, "keepout") is not None:
            continue
        l = sexpr.find(z, "layer")
        ls = [str(l[1])] if l is not None else [str(x) for x in (sexpr.find(z, "layers") or [None])[1:]]
        poly = sexpr.find(z, "polygon")
        pts_node = sexpr.find(poly, "pts") if poly is not None else None
        pts = [(float(p[1]), float(p[2])) for p in (pts_node[1:] if pts_node else []) if sexpr.head(p) == "xy"]
        if len(pts) < 3:
            continue
        for n in ls:
            cover[n] = cover.get(n, 0.0) + _area(pts)
    inner = [i for i, n in enumerate(names) if 0 < i < len(names) - 1]
    zone_pl = [i for i in inner if cover.get(names[i], 0.0) / box > 0.33]
    if zone_pl:
        plane_positions.rule = "zones"
        return zone_pl
    types = {}
    for c in (lay[1:] if lay else []):
        if isinstance(c, list) and len(c) > 2 and str(c[1]).endswith(".Cu"):
            types[str(c[1])] = str(c[2])
    typed = [i for i in inner if types.get(names[i]) in ("power", "mixed")]
    if typed:
        plane_positions.rule = "layer_type"
        return typed
    plane_positions.rule = "none"
    return []


plane_positions.rule = ""


def rules_text(layers: list[str], closed: set[int]) -> str:
    out = ["(rules PCB board", "  (autoroute_settings", "    (fanout off)", "    (autoroute on)", "    (postroute on)",
           "    (vias on)", "    (via_costs 50)", "    (plane_via_costs 5)", "    (start_ripup_costs 100)",
           "    (start_pass_no 1)"]
    for i, name in enumerate(layers):
        out.append(f"    (layer_rule {name} (active {'off' if i in closed else 'on'}) (preferred_direction "
                   f"{'horizontal' if i % 2 == 0 else 'vertical'}) (preferred_direction_trace_costs 1.0) "
                   f"(against_preferred_direction_trace_costs 2.5))")
    return "\n".join(out + ["  )", ")"]) + "\n"


def args(work, dsn_text: str, tree) -> list[str]:
    """Extra Freerouting arguments for the switches that are set; info about them in args.info."""
    args.info = {}
    if not enabled():
        return []
    out: list[str] = []
    if VIA:
        out.append(f"--router.scoring.via_costs={int(VIA)}")
    if DIR:
        out.append(f"--router.scoring.default_undesired_direction_trace_cost={float(DIR)}")
    if PLANES:
        layers = keepout.dsn_copper_layers(dsn_text)
        pos = [i for i in plane_positions(tree) if i < len(layers)]
        args.info["planes_closed"] = [layers[i] for i in pos]
        args.info["planes_rule"] = plane_positions.rule
        if pos:
            p = Path(work) / "e143.rules"
            p.write_text(rules_text(layers, set(pos)))
            out += ["-dr", str(p)]
    args.info.update(via=VIA, dir=DIR, planes=PLANES)
    return out


args.info = {}
