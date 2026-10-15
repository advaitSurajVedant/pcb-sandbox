"""pcbnew-side ops for the placer (pcbnew runs in a subprocess of the system Python, ADR-0002; never imported here).

    dump(board, fixed_json)  -> geometry for the placer (mm): board area rings, footprint keep-outs, every footprint's
                                box (courtyard of its own side united with every pad grown by half the copper/hole clearance; th = boxes of pads with a hole) and pads, per rotation 0/90/180/270
                                for free parts (computed by pcbnew itself, so flips and odd frames are exact)
    write(board, out, plan)  -> set position (mm) and rotation (degrees) of the listed uuids and save; nothing else
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

KICAD_PYTHON = "/usr/bin/python3"
KICAD_VERSION = "9.0.8"

_SCRIPT = r'''
import json, sys
import pcbnew
want, op, args = sys.argv[1], sys.argv[2], sys.argv[3:]
if pcbnew.Version().split("+")[0] != want:
    print(json.dumps({"ok": False, "error": "pcbnew version " + pcbnew.Version()})); sys.exit(2)
MM = 1e6
b = pcbnew.LoadBoard(args[0])

def rings(sps):
    out = []
    for i in range(sps.OutlineCount()):
        for j in range(1 + sps.HoleCount(i)):
            ch = sps.Outline(i) if j == 0 else sps.Hole(i, j - 1)
            out.append([[ch.CPoint(k).x / MM, ch.CPoint(k).y / MM] for k in range(ch.PointCount())])
    return out

_d = b.GetDesignSettings()
CLR = max(_d.m_NetSettings.GetDefaultNetclass().GetClearance(), _d.m_HoleClearance) / MM
if CLR <= 0:
    CLR = 0.2
HALF = CLR / 2.0  # two parts whose boxes (courtyard or pads grown by HALF) do not overlap have pads >= CLR apart

def padrects(fp):
    """([box of every pad grown by HALF], [boxes of pads with a hole (plated or not), grown by HALF]) in mm."""
    al, th = [], []
    for p in fp.Pads():
        q = p.GetBoundingBox()
        try:  # a pad's own clearance (local override, e.g. 1.6 mm on a mounting hole) counts, minus the other's HALF
            gr = max(HALF, p.GetOwnClearance(p.GetLayer()) / MM - HALF)
        except Exception:
            gr = HALF
        t = [q.GetX() / MM - gr, q.GetY() / MM - gr, q.GetRight() / MM + gr, q.GetBottom() / MM + gr]
        al.append(t)
        if p.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH, pcbnew.PAD_ATTRIB_NPTH) or p.GetDrillSize().x > 0:
            th.append(t)
    return al, th

def box(fp):
    layer = pcbnew.B_CrtYd if fp.IsFlipped() else pcbnew.F_CrtYd
    try:
        fp.BuildCourtyardCaches()
    except Exception:
        pass
    cy = fp.GetCourtyard(layer)
    r = None
    src = "courtyard"
    if cy.OutlineCount() > 0:
        q = cy.BBox()
        r = (q.GetX(), q.GetY(), q.GetRight(), q.GetBottom())
    else:
        src = "pads"
        for p in fp.Pads():
            q = p.GetBoundingBox()
            t = (q.GetX(), q.GetY(), q.GetRight(), q.GetBottom())
            r = t if r is None else (min(r[0], t[0]), min(r[1], t[1]), max(r[2], t[2]), max(r[3], t[3]))
        if r is None:
            q = fp.GetBoundingBox(False)
            r = (q.GetX(), q.GetY(), q.GetRight(), q.GetBottom())
    r = [v / MM for v in r]
    al, th = padrects(fp)
    for t in al:
        r = [min(r[0], t[0]), min(r[1], t[1]), max(r[2], t[2]), max(r[3], t[3])]
    return r, src, th, al

def cupads(fp):
    """Copper extent of every pad (bounding box, NOT grown), mm; pads with no copper layer and no hole are skipped."""
    out = []
    for p in fp.Pads():
        try:
            cu = p.IsOnCopperLayer() or p.GetDrillSize().x > 0
        except Exception:
            cu = True
        if cu:
            q = p.GetBoundingBox()
            out.append([q.GetX() / MM, q.GetY() / MM, q.GetRight() / MM, q.GetBottom() / MM])
    return out

def pads(fp):
    return [[p.GetNetname(), p.GetPosition().x / MM, p.GetPosition().y / MM] for p in fp.Pads() if p.GetNetname()]

def pks(fp):
    """'ref|num|x|y' (footprint frame, um) of the pads that pads(fp) lists, same order (pcb-80j5)."""
    out = []
    for p in fp.Pads():
        if p.GetNetname():
            r = p.GetFPRelativePosition()
            out.append("%s|%s|%d|%d" % (fp.GetReference(), p.GetNumber(), int(round(r.x / 1e3)), int(round(r.y / 1e3))))
    return out

NL = len(args) > 2 and args[2] == "nl" and op == "dump"
PK = "pk" in args and op == "dump"
CU = (pcbnew.F_Cu, pcbnew.B_Cu)

def _grow(r, g):
    return [r[0] - g, r[1] - g, r[2] + g, r[3] + g]

def item_rects(it):
    """Absolute rects (mm, not grown) of a drawing/zone item; long straight segments are split into <= 1 mm chunks."""
    try:
        if it.GetClass() == "PCB_SHAPE" and it.GetShape() == pcbnew.SHAPE_T_SEGMENT:
            a, z = it.GetStart(), it.GetEnd()
            w = it.GetWidth() / 2.0 / MM
            ax, ay, zx, zy = a.x / MM, a.y / MM, z.x / MM, z.y / MM
            n = max(1, int(((zx - ax) ** 2 + (zy - ay) ** 2) ** 0.5))
            out = []
            for k in range(n):
                x0, y0 = ax + (zx - ax) * k / n, ay + (zy - ay) * k / n
                x1, y1 = ax + (zx - ax) * (k + 1) / n, ay + (zy - ay) * (k + 1) / n
                out.append([min(x0, x1) - w, min(y0, y1) - w, max(x0, x1) + w, max(y0, y1) + w])
            return out
    except Exception:
        pass
    q = it.GetBoundingBox()
    return [[q.GetX() / MM, q.GetY() / MM, q.GetRight() / MM, q.GetBottom() / MM]]

def netless_items(fp):
    """[[side, x0, y0, x1, y1]] (absolute, grown by HALF): netless copper-layer drawings, text and zones of a footprint."""
    out = []
    its = []
    for getter in (lambda: fp.GraphicalItems(), lambda: fp.GetFields(), lambda: fp.Zones()):
        try:
            its += list(getter())
        except Exception:
            pass
    for it in its:
        try:
            lay = it.GetLayer()
            if it.GetClass() == "ZONE" and (it.GetIsRuleArea() or it.GetNetCode() != 0):
                continue
            if lay in CU:
                for r in item_rects(it):
                    out.append([0 if lay == pcbnew.F_Cu else 1] + _grow(r, HALF))
        except Exception:
            pass
    return out

def board_netless():
    out = []
    for it in list(b.GetDrawings()) + list(b.GetTracks()) + list(b.Zones()):
        try:
            lay = it.GetLayer()
            cls = it.GetClass()
            if cls in ("PCB_TRACK", "PCB_ARC", "PCB_VIA") and it.GetNetCode() != 0:
                continue
            if cls == "ZONE" and (it.GetIsRuleArea() or it.GetNetCode() != 0):
                continue
            if lay in CU:
                for r in item_rects(it):
                    out.append([0 if lay == pcbnew.F_Cu else 1] + _grow(r, HALF))
        except Exception:
            pass
    return out

def cu2(fp):
    """[[x0, y0, x1, y1, mask]] copper extent of every pad grown by HALF; mask bit 1 = F.Cu, bit 2 = B.Cu (hole = both)."""
    out = []
    for p in fp.Pads():
        m = (1 if p.IsOnLayer(pcbnew.F_Cu) else 0) | (2 if p.IsOnLayer(pcbnew.B_Cu) else 0)
        try:
            if p.GetDrillSize().x > 0:
                m = 3
        except Exception:
            pass
        if m:
            q = p.GetBoundingBox()
            out.append(_grow([q.GetX() / MM, q.GetY() / MM, q.GetRight() / MM, q.GetBottom() / MM], HALF) + [m])
    return out

if op == "dump":
    fixed = set(f["uuid"] for f in json.load(open(args[1]))["fixed"])
    area = pcbnew.SHAPE_POLY_SET()
    ok = b.GetBoardPolygonOutlines(area)
    keeps = []
    for z in b.Zones():
        if z.GetIsRuleArea() and z.GetDoNotAllowFootprints():
            keeps.append({"F": bool(z.IsOnLayer(pcbnew.F_Cu)), "B": bool(z.IsOnLayer(pcbnew.B_Cu)),
                          "rings": rings(z.Outline())})
    parts = []
    for fp in b.GetFootprints():
        u = fp.m_Uuid.AsString()
        pos = fp.GetPosition()
        d = {"uuid": u, "ref": fp.GetReference(), "side": 1 if fp.IsFlipped() else 0, "free": u not in fixed,
             "x": pos.x / MM, "y": pos.y / MM, "rot0": fp.GetOrientationDegrees()}
        if u in fixed:
            bx, src, th, al = box(fp)
            d.update(box=bx, src=src, pads=pads(fp), th=th, cu=al)
            if NL:
                d.update(nlc=netless_items(fp), cu2=cu2(fp))
        else:
            orig = fp.GetOrientationDegrees()
            d["var"] = []
            for r in range(4):
                fp.SetOrientationDegrees(90 * r)
                bx, src, th, _ = box(fp)
                bx = [bx[0] - d["x"], bx[1] - d["y"], bx[2] - d["x"], bx[3] - d["y"]]
                th = [[t[0] - d["x"], t[1] - d["y"], t[2] - d["x"], t[3] - d["y"]] for t in th]
                pd = [[n, x - d["x"], y - d["y"]] for n, x, y in pads(fp)]
                cu = [[t[0] - d["x"], t[1] - d["y"], t[2] - d["x"], t[3] - d["y"]] for t in cupads(fp)]
                v = {"box": bx, "src": src, "pads": pd, "th": th, "cu": cu}
                if NL:
                    px_, py_ = d["x"], d["y"]
                    v["nlc"] = [[t[0], t[1] - px_, t[2] - py_, t[3] - px_, t[4] - py_] for t in netless_items(fp)]
                    v["cu2"] = [[t[0] - px_, t[1] - py_, t[2] - px_, t[3] - py_, t[4]] for t in cu2(fp)]
                d["var"].append(v)
            fp.SetOrientationDegrees(orig)
        if PK:
            d["pk"] = pks(fp)
        parts.append(d)
    res = {"ok": bool(ok), "area": rings(area), "keepouts": keeps, "parts": parts, "clr": CLR,
           "edge_clr": _d.m_CopperEdgeClearance / MM}
    if NL:
        res["nlb"] = board_netless()
    print(json.dumps(res))
elif op == "write":
    plan = json.load(open(args[2]))  # {uuid: [x_mm, y_mm, rot_deg]}
    by = dict((fp.m_Uuid.AsString(), fp) for fp in b.GetFootprints())
    for u, (x, y, r) in plan.items():
        fp = by[u]
        fp.SetOrientationDegrees(r)
        fp.SetPosition(pcbnew.VECTOR2I(int(round(x * MM)), int(round(y * MM))))
    print(json.dumps({"ok": bool(pcbnew.SaveBoard(args[1], b)), "moved": len(plan)}))
else:
    print(json.dumps({"ok": False, "error": "unknown op " + op}))
'''


class PcbOpError(RuntimeError):
    pass


def _run(op: str, *args, timeout: float = 300.0) -> dict:
    cmd = [KICAD_PYTHON, "-c", _SCRIPT, KICAD_VERSION, op, *map(str, args)]
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired as e:
        raise PcbOpError(f"{op}: timeout") from e
    lines = [ln for ln in p.stdout.splitlines() if ln.startswith("{")]
    res = json.loads(lines[-1]) if lines else {"ok": False, "error": (p.stderr or "no output")[-300:]}
    if p.returncode != 0:
        raise PcbOpError(f"{op}: {res.get('error', p.returncode)}")
    return res


def dump(board: str | Path, fixed_json: str | Path, netless: bool = False, pad_keys: bool = False) -> dict:
    """netless=True (placement-v6): parts also carry nlc (netless copper-layer items [side, x0, y0, x1, y1]) and cu2
    (pad copper [x0, y0, x1, y1, layer mask]), grown by half the clearance; dump["nlb"] = the board's own items."""
    res = _run("dump", board, fixed_json, *(["nl"] if netless else []), *(["pk"] if pad_keys else []))
    res["area_ok"] = res.pop("ok")
    return res


def write(board: str | Path, out: str | Path, plan: dict) -> dict:
    """plan: {uuid: (x_mm, y_mm, rot_deg)} -> saved board at out."""
    import tempfile

    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
        json.dump({u: list(v) for u, v in plan.items()}, f)
        pth = f.name
    try:
        res = _run("write", board, out, pth)
    finally:
        Path(pth).unlink(missing_ok=True)
    if not res.get("ok"):
        raise PcbOpError("write: save failed")
    return res
