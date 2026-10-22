"""e11 pour rule (pcb-nc4l part 4; the owner's answer (A) of 2026-10-21 20:18, comms/rfc/2026-10-21-pour-zone-integrity.md).

A zone in the routed board that the input lacks (an "added zone", a router's own copper pour) passes T0 integrity only
if all of these hold (check(); integrity.compare calls it and turns every failure into one T0 diff):

  (a) its net is a net of the input board (declared, or used by a pad or zone of the input), and not the empty net;
  (b) it is copper only: every layer it names is a copper layer of the board, it is not a keep-out or rule area, and
      it has a uuid of its own (one the input does not use) and a straight-sided outline (xy points only);
  (c) its outline lies inside the board outline (KiCad's own board polygon, pcbnew GetBoardPolygonOutlines, the call
      P0 makes; the outline must be closed) and outside every keep-out / rule area of the INPUT board (board-level
      and inside footprints) on any layer the zone is on, whatever the keep-out forbids. Slack: AREA_TOL mm2.

The geometry of (c) is KiCad's: one /usr/bin/python3 pcbnew process (the KiCad 9.0.8 the DRC runs) reads both boards
and reports the board polygon, the input's keep-outs and the added zones' outlines (first polygon the outline, the
rest its holes, as KiCad reads them); shapely measures the areas. If that process fails, every added zone fails (a
T0 diff that names the failure): never pass a zone that was not checked.

The scorer then drops the candidate's own fill of every added zone and fills it itself before connectivity and DRC
(metrics.tiers: a rule-set board refills all its zones as under e9; any other board refills the added zones only,
eval/refill.refill_tree(only=...)), so the copper scored is KiCad's fill of the zone, never the candidate's polygons.
The designer's zones are scored exactly as before. A board without an added zone never reaches this module.
"""
from __future__ import annotations

import json
import subprocess

from . import sexpr
from .sexpr import Q

KICAD_PYTHON = "/usr/bin/python3"
KICAD_VERSION = "9.0.8"
TIMEOUT_S = 300.0
AREA_TOL = 1e-4  # mm2: a zone may stick out of the board, or into a keep-out, by at most this much area

_SCRIPT = r'''
import json, sys
import pcbnew
if pcbnew.Version().split("+")[0] != sys.argv[1]:
    print(json.dumps({"ok": False, "error": "pcbnew version " + pcbnew.Version()})); sys.exit(2)
def ring(ch):
    return [[ch.CPoint(j).x / 1e6, ch.CPoint(j).y / 1e6] for j in range(ch.PointCount())]
def polys(ps):
    return [{"outer": ring(ps.Outline(i)), "holes": [ring(ps.Hole(i, h)) for h in range(ps.HoleCount(i))]}
            for i in range(ps.OutlineCount())]
def names(b, z):
    return [b.GetLayerName(l) for l in z.GetLayerSet().Seq()]
a = pcbnew.LoadBoard(sys.argv[2])
area = pcbnew.SHAPE_POLY_SET()
closed = bool(a.GetBoardPolygonOutlines(area))
zs = list(a.Zones())
for fp in a.GetFootprints():
    zs += list(fp.Zones())
keeps = [{"layers": names(a, z), "polys": polys(z.Outline())} for z in zs if z.GetIsRuleArea()]
b = pcbnew.LoadBoard(sys.argv[3])
want = set(sys.argv[4:])
zones = {}
for z in b.Zones():
    u = z.m_Uuid.AsString()
    if u in want:
        zones[u] = {"layers": names(b, z), "rule_area": bool(z.GetIsRuleArea()), "net": z.GetNetname(),
                    "polys": polys(z.Outline())}
print(json.dumps({"ok": True, "closed": closed, "board": polys(area), "keepouts": keeps, "zones": zones}))
'''


def _uuid(node) -> str | None:
    for k in ("uuid", "tstamp"):
        c = sexpr.find(node, k)
        if c is not None and len(c) > 1:
            return str(c[1])
    return None


def _layers(node) -> list[str]:
    out = []
    for k in ("layer", "layers"):
        c = sexpr.find(node, k)
        if c is not None:
            out += [str(a) for a in c[1:] if not isinstance(a, list)]
    return out


def copper_layers(tree) -> list[str]:
    """The board's copper layer names, from its (layers ...) table."""
    ls = sexpr.find(tree, "layers")
    out = []
    for e in (ls[1:] if ls is not None else []):
        if isinstance(e, list) and len(e) > 1 and str(e[1]).endswith(".Cu"):
            out.append(str(e[1]))
    return out


def _match(spec: str, layer: str) -> bool:
    if spec == layer:
        return True
    pre, dot, suf = spec.partition(".")
    if dot and pre == "*":
        return layer.endswith("." + suf)
    if dot and "&" in pre:
        return layer in {f"{p}.{suf}" for p in pre.split("&")}
    return False


def zone_net(z, netmap) -> str:
    """The zone's net name ("" for none), in KiCad 9 ((net 3) (net_name "GND")) or KiCad 10 ((net "GND")) syntax."""
    n = sexpr.find(z, "net")
    if n is not None and len(n) > 1:
        a = n[1]
        if isinstance(a, Q):
            return str(a)
        try:
            name = netmap.get(int(float(a)))
            if name is not None:
                return name
        except (TypeError, ValueError):
            pass
    nn = sexpr.find(z, "net_name")
    return str(nn[1]) if nn is not None and len(nn) > 1 else ""


def _straight(z) -> bool:
    for poly in sexpr.children(z, "polygon"):
        pts = sexpr.find(poly, "pts")
        if pts is None or any(not isinstance(c, list) or sexpr.head(c) != "xy" for c in pts[1:]):
            return False
    return bool(sexpr.children(z, "polygon"))


def _first_checks(z, netmap, input_uuids: set, nets: set, cu: list[str]) -> tuple[dict, str | None]:
    u, net, lays = _uuid(z), zone_net(z, netmap), _layers(z)
    rec = {"uuid": u, "net": net, "layers": lays}
    if sexpr.find(z, "keepout") is not None:
        return rec, "a keep-out or rule area"
    if not u or u in input_uuids:
        return rec, "no uuid of its own"
    if not net or net not in nets:
        return rec, f"net {net!r} is not a net of the input board"
    if not lays or not all(any(_match(s, c) for c in cu) and (s.endswith(".Cu")) for s in lays):
        return rec, f"layers {lays} are not all copper layers of the board"
    if not _straight(z):
        return rec, "outline is not straight-sided xy points"
    return rec, None


def _area(polys):
    from shapely.geometry import Polygon
    from shapely.ops import unary_union

    ps = [Polygon(q["outer"], [h for h in q["holes"] if len(h) >= 3]).buffer(0) for q in polys if len(q["outer"]) >= 3]
    return unary_union(ps) if ps else Polygon()


def kicad_view(input_board, routed_board, uuids) -> dict:
    p = subprocess.run([KICAD_PYTHON, "-c", _SCRIPT, KICAD_VERSION, str(input_board), str(routed_board), *uuids],
                       capture_output=True, text=True, timeout=TIMEOUT_S)
    lines = [ln for ln in p.stdout.splitlines() if ln.startswith("{")]
    if not lines:
        raise RuntimeError(f"pcbnew exit {p.returncode}: {(p.stderr or p.stdout)[-300:]}")
    r = json.loads(lines[-1])
    if not r.get("ok"):
        raise RuntimeError(str(r.get("error")))
    return r


def geometry_problem(view: dict, u: str, layers: list[str]) -> str | None:
    """(c) for one zone from kicad_view's answer; None when it holds."""
    if not view.get("closed"):
        return "the board outline is not closed (KiCad's board polygon), so inside it cannot be checked"
    z = view["zones"].get(u)
    if z is None:
        return "KiCad did not read the zone"
    if z.get("rule_area"):
        return "a keep-out or rule area (KiCad)"
    region = _area(z["polys"])
    if region.is_empty or region.area <= AREA_TOL:
        return "outline has no area"
    out = region.difference(_area(view["board"])).area
    if out > AREA_TOL:
        return f"outline lies {out:.4f} mm2 outside the board outline"
    zl = set(z["layers"]) | set(layers)
    for i, k in enumerate(view["keepouts"]):
        on = sorted(zl & set(k["layers"]))
        if on:
            inter = region.intersection(_area(k["polys"])).area
            if inter > AREA_TOL:
                return f"outline overlaps keep-out {i} of the input by {inter:.4f} mm2 on {on[0]}"
    return None


def check(A, B, input_board, routed_board, added: dict, view_fn=kicad_view) -> list[dict]:
    """added = {routed key: raw zone}. Returns one record a zone: key, uuid, net, layers, ok, why (None when ok)."""
    input_uuids = {u for u in (_uuid(c) for c in A.items.values()) if u}
    nets = ((A.nets_declared or set()) | A.nets_used) - {"", None}
    cu = copper_layers(A.tree)
    recs, todo = [], []
    for k in sorted(added):
        rec, why = _first_checks(added[k], B.netmap, input_uuids, nets, cu)
        rec = {"key": k, **rec, "ok": why is None, "why": why}
        recs.append(rec)
        if why is None:
            todo.append(rec)
    if todo:
        err = None
        try:
            view = view_fn(input_board, routed_board, [r["uuid"] for r in todo])
        except (OSError, RuntimeError, ValueError, subprocess.TimeoutExpired) as e:
            view, err = None, f"pour check could not run: {str(e)[:200]}"
        for r in todo:
            why = err if view is None else geometry_problem(view, r["uuid"], r["layers"])
            r["ok"], r["why"] = why is None, why
    return recs
