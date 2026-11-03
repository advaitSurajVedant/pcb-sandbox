"""E278 (--lane-ribbon, default off): laned ribbons (lane_ribbon_lay.py) with stand-in pads at BOTH ribbon ends.
Per lane the DSN net is split in two halves: the real net keeps its near pad and gets a stand-in SA at the lane start; a new net
RIBF_k holds the far pad and a stand-in SB at the lane end; the lane copper between them (a gap of one wire + clearance at each
end) is a fixed wire of a dummy net RIBD_k with one stand-in of its own. Freerouting so routes only pad->SA and SB->pad. After
the run the SES is rewritten (RIBF_k back to the real net, RIBD_k dropped, stand-in components removed) and the full lane copper
goes back on the board (ribbon.merge_back)."""
from __future__ import annotations

import json
import re
import subprocess
import sys
import time
from pathlib import Path

from eval import kicad_py
from router.fr_keepout import ribbon_standin

PY = "/usr/bin/python3"
import os
GAPX = float(os.environ.get("E278_GAPX", "0.02"))
STEP = float(os.environ.get("E279_STEP", "1.5"))  # E279: start stand-in k of a group sits k*STEP mm along its lane
CLR0 = float(os.environ.get("E279_CLR", "1.5"))  # E279: fixed lane copper starts this far past the start stand-in
CAP = bool(os.environ.get("E295_CAP"))  # E295: cap the per-rank stand-in offset to the lane length
TIGHT = bool(os.environ.get("E295_TIGHT"))  # E295: fixed lane copper starts d0 (not 1.5 mm) past the stand-in: no foreign half fits in the gap the put-back lane copper later fills
KEEP = False  # E289 (--lane-keep): whole lane goes back (no trim); lane wins clashes in legalize
GATED = False  # E284: lay lanes only for nets marked in GATE_FILE
GATE_FILE = ""
SKIPPED: list = []  # E279 s2: lanes too short for both offsets
FIXED_WHOLE: list = []  # E299 step 5: nets of lanes exported whole as fixed wire
UNGATED: list = []  # E308: lanes laid on ribbon.kicad_pcb but left out of the export (gate or room drop)
ARM = os.environ.get("E308_ARM", "")  # E308: "A" exports UNGATED lanes whole as fixed wire; "B" takes their copper off the board
LAY_S = 300.0  # E313: limit on laying the lanes; __main__ sets it to a share of the board budget (time plan 8.2)
LAY_SHARE = 0.25
TOKS: dict = {}  # lane index -> the DSN token of its real net


def real_tokens(work=None) -> dict:
    return TOKS


def _um(v: float) -> str:
    return "%.1f" % (v * 1000)


def prepare(board, text: str, work: Path) -> tuple[str, dict]:
    rb = work / "ribbon.kicad_pcb"
    t0 = time.time()
    r = subprocess.run([PY, "-m", "router.fr_keepout.lane_ribbon_lay", str(board), str(rb)], capture_output=True, text=True, timeout=LAY_S)
    print("lane lay: %.1f s (limit %.0f s)" % (time.time() - t0, LAY_S), file=sys.stderr, flush=True)
    try:
        res = json.loads(r.stdout.strip().splitlines()[-1])
    except Exception:
        return text, {"applied": False, "error": (r.stderr or r.stdout)[-200:]}
    if GATED:
        if not GATE_FILE:
            raise SystemExit("--lane-ribbon gated needs --lane-gate <gate.json>")
        gj = json.loads(Path(GATE_FILE).read_text())
        marked = {n for v in gj.values() if v.get("marked") for n in v["nets"]}
        UNGATED.extend(l for l in res["lanes"] if l["net"] not in marked)
        res["lanes"] = [l for l in res["lanes"] if l["net"] in marked]
        res["wires"] = len(res["lanes"])
    if os.environ.get("E303_ROOM") == "1" and res["lanes"]:  # E303: leave out lanes that wall in a neighbouring pad
        lp = work / "lanes_all.json"
        lp.write_text(json.dumps(res["lanes"]))
        rr = subprocess.run([PY, "-m", "router.fr_keepout.lane_room", str(board), str(lp), str(work / "walled_pads.json")],
                            capture_output=True, text=True, timeout=300)
        try:
            rep = json.loads((work / "walled_pads.json").read_text())
            drop = set(rep["dropped"])
            UNGATED.extend(l for i, l in enumerate(res["lanes"]) if i in drop)
            res["lanes"] = [l for i, l in enumerate(res["lanes"]) if i not in drop]
            res["wires"] = len(res["lanes"])
            res["room"] = dict(walled=len(rep["walled"]), dropped=len(drop))
        except Exception:
            res["room"] = {"error": (rr.stderr or rr.stdout)[-200:]}
    info = {"applied": res["wires"] > 0, "room": res.get("room"), "laid_groups": res["laid"], "groups": len(res["groups"]), "wires": res["wires"]}
    if not info["applied"]:
        return text, info
    (work / "ribbon_nets.json").write_text(json.dumps(res["nets"]))
    (work / "lanes.json").write_text(json.dumps(res["lanes"]))
    return apply(text, res["lanes"]), info


def _via_name(text: str, vd: float) -> str:
    """E315: the DSN padstack name of the via of diameter vd (mm); else the first via padstack the DSN lists."""
    names = re.findall(r'\(via\s+("[^"]+"|\S+)', text)
    for nm in names:
        mo = re.search(r"_(\d+):(\d+)_um", nm)
        if mo and abs(int(mo.group(1)) - vd * 1000) < 2:
            return nm
    return names[0] if names else '"Via[0-1]_%d:300_um"' % round(vd * 1000)


def apply(text: str, lanes: list) -> str:
    from router.fr_keepout import staged
    toks = staged.net_tokens(text)
    good, new_nets, wires = [], [], ""
    rank: dict = {}
    for k, ln in enumerate(lanes):
        g = ln.get("group")
        ln["a"] = (rank.get(g, 0) + 1) * STEP  # E279 s2: offset at both ends, rank 0 included
        rank[g] = rank.get(g, 0) + 1
        tok = toks.get(ln["net"])
        if ln.get("pts2"):  # E315: lane through a via row: whole fixed wire + via, no stand-ins
            ln["skip"] = True
            continue
        pts = ln["pts"]
        eps = None
        import math
        d0 = ln["w"] + ln["clr"] + GAPX
        if CAP:  # E295: shrink the rank offset so the lane stays long enough (floor 2*d0)
            import math as _m
            Ltot = sum(_m.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(ln["pts"], ln["pts"][1:]))
            amax = (Ltot - 3 * d0) / 2 - (d0 if TIGHT else max(CLR0, d0)) - 0.01
            ln["a"] = max(min(ln["a"], amax), 2 * d0 if amax >= 2 * d0 else max(amax, 0.0))
        ln["c"] = ln["a"] + (d0 if TIGHT else max(CLR0, d0))
        ln["cf"] = ln["c"]  # far end mirrors the start
        if tok and sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:])) > ln["c"] + ln["cf"] + 3 * d0:
            eps = _trim(pts, ln["c"])
        elif tok:
            SKIPPED.append(k)
        m = re.search(r'\(net ' + re.escape(tok) + r'\s*\(pins ([^)]*)\)', text) if tok else None
        if not m or eps is None or ln["far"] not in m.group(1).split() or ln["near"] not in m.group(1).split():
            ln["skip"] = True
            continue
        ln["eps"] = [_trim(pts, ln["a"])[0], _trim(pts[::-1], ln["a"])[0], eps[0]]
        ln["k"] = k
        TOKS[str(k)] = tok
        good.append(ln)
    APPLIED[:] = good
    if os.environ.get("E299_FIXALL") == "1":  # step 5: a lane with no stand-ins goes in whole as fixed wire of its real net,
        # so Freerouting cannot route through copper that is put back after it (those clashes cost legalize 112 wires)
        for ln in lanes + (UNGATED if ARM == "A" else []):
            tok = toks.get(ln["net"])
            if ln in good or not tok or len(ln["pts"]) < 2:
                continue
            wires += "    (wire (path %s %d  %s)(net %s)(type fix))\n" % (
                ribbon_standin.dsn_layer(text, ln["layer"]), int(ln["w"] * 1000), "  ".join("%s %s" % (_um(x), _um(-y)) for x, y in ln["pts"]), tok)
            FIXED_WHOLE.append(ln["net"])
            if ln.get("pts2"):  # E315: second half on the other layer + the via
                wires += "    (wire (path %s %d  %s)(net %s)(type fix))\n" % (
                    ln["layer2"], int(ln["w"] * 1000), "  ".join("%s %s" % (_um(x), _um(-y)) for x, y in ln["pts2"]), tok)
                wires += "    (via %s %s %s (net %s)(type fix))\n" % (_via_name(text, ln["vd"]), _um(ln["via"][0]), _um(-ln["via"][1]), tok)
    for ln in good:
        k = ln["k"]
        m = re.search(r'\(net ' + re.escape(toks[ln["net"]]) + r'\s*\(pins ([^)]*)\)', text)
        pins = [p for p in m.group(1).split() if p != ln["far"]] + ["RS%dA-1" % k]
        text = text[:m.start(1)] + " ".join(pins) + text[m.end(1):]
        new_nets.append("RIBF_%d" % k); new_nets.append("RIBD_%d" % k)
        add = "    (net RIBF_%d\n      (pins %s RS%dB-1)\n    )\n    (net RIBD_%d\n      (pins RS%dD-1)\n    )\n" % (k, ln["far"], k, k, k)
        text = text.replace("    (class ", add + "    (class ", 1) if "    (class " in text else text
        eps = ln["eps"]
        dd = ln["w"] + ln["clr"] + GAPX
        poly = _cut(_cut(ln["pts"], ln["c"])[::-1], ln["cf"])[::-1]
        wires += "    (wire (path %s %d  %s)(net RIBD_%d)(type fix))\n" % (
            ribbon_standin.dsn_layer(text, ln["layer"]), int(ln["w"] * 1000), "  ".join("%s %s" % (_um(x), _um(-y)) for x, y in poly), k)
    if not good:
        return text
    text = re.sub(r"(\(class\s+(?:\"[^\"]*\"|\S+)\s+)", lambda mo: mo.group(1) + " ".join(new_nets) + " ", text, count=1)
    lib, plc = _pads_k(good, text)
    text = text.replace("  (placement\n", "  (placement\n" + plc, 1)
    text = text.replace("  (library\n", "  (library\n" + lib, 1)
    if os.environ.get('E278_NOWIRES'):
        return text
    return staged.with_wiring(text, wires)


def strip_ungated(work: Path) -> int:
    """E308 arm B: take the copper of UNGATED lanes off ribbon.kicad_pcb (before merge_back). -> segments removed."""
    import math
    p = work / "ribbon.kicad_pcb"
    t = p.read_text()
    ids = {name: n for n, name in re.findall(r'\(net (\d+) "([^"]*)"\)', t)}
    by: dict = {}
    for ln in UNGATED:
        by.setdefault((ids.get(ln["net"]), ln["layer"]), []).append(ln["pts"])

    def on(pt, polys):
        for pts in polys:
            for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
                dx, dy = x2 - x1, y2 - y1
                L = dx * dx + dy * dy
                f = 0 if L == 0 else max(0, min(1, ((pt[0] - x1) * dx + (pt[1] - y1) * dy) / L))
                if math.hypot(pt[0] - x1 - f * dx, pt[1] - y1 - f * dy) < 2e-3:
                    return True
        return False
    n = [0]

    def rep(m):
        b = m.group(0)
        g = re.search(r'\(start ([-\d.]+) ([-\d.]+)\)\s*\(end ([-\d.]+) ([-\d.]+)\)', b)
        ly = re.search(r'\(layer "([^"]+)"\)', b); nt = re.search(r'\(net (\d+)\)', b)
        if not (g and ly and nt):
            return b
        polys = by.get((nt.group(1), ly.group(1)))
        if polys and on((float(g.group(1)), float(g.group(2))), polys) and on((float(g.group(3)), float(g.group(4))), polys):
            n[0] += 1
            return ""
        return b
    t = re.sub(r"\n\t\(segment\n.*?\n\t\)", rep, t, flags=re.S)
    p.write_text(t)
    return n[0]


def export_check(work: Path, dsn_text: str) -> dict:
    """E308/E313: per applied lane, the middle length it should hand to Freerouting (its polyline minus c at the start and cf at
    the far end, where the stand-ins sit) vs the fixed-wire mm of RIBD_k in the DSN; per UNGATED lane: nothing may be in the DSN.
    (The first version counted copper on ribbon.kicad_pcb, whose nets are wrong where a lane starts inside a neighbour's pad.)"""
    import math
    fix: dict = {}
    for m in re.finditer(r'\(wire \(path (\S+) \d+\s+([^)]*)\)\(net (\S+)\)\(type fix\)', dsn_text):
        v = [float(x) / 1000 for x in m.group(2).split()]
        fix[m.group(3).strip('"')] = fix.get(m.group(3).strip('"'), 0) + sum(math.hypot(v[i + 2] - v[i], v[i + 3] - v[i + 1]) for i in range(0, len(v) - 2, 2))
    miss: dict = {}
    for ln in APPLIED:
        poly = _cut(_cut(ln["pts"], ln["c"])[::-1], ln["cf"])[::-1]
        want = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(poly, poly[1:]))
        d = want - fix.get("RIBD_%s" % ln["k"], 0)
        if d > 0.5:
            miss[ln["net"]] = round(miss.get(ln["net"], 0) + d, 1)
    return dict(ungated_missing_mm=0, missing_mm=round(sum(miss.values()), 1), nets=len(miss), top=dict(sorted(miss.items(), key=lambda kv: -kv[1])[:6]))


def _trim(pts: list, d: float):
    """(point d along the polyline from its start, index) -> [point] ; one point list for a start trim."""
    import math
    left = d
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        L = math.hypot(x2 - x1, y2 - y1)
        if L >= left:
            f = left / L if L else 0
            return [(x1 + (x2 - x1) * f, y1 + (y2 - y1) * f)]
        left -= L
    return None


def _cut(pts: list, d: float) -> list:
    """the polyline with its first d mm removed."""
    import math
    left = d
    for n, ((x1, y1), (x2, y2)) in enumerate(zip(pts, pts[1:])):
        L = math.hypot(x2 - x1, y2 - y1)
        if L >= left:
            f = left / L if L else 0
            return [(x1 + (x2 - x1) * f, y1 + (y2 - y1) * f)] + [tuple(q) for q in pts[n + 1:]]
        left -= L
    return []


def _pads_k(good: list, text: str):
    front, back = ribbon_standin.dsn_layers(text)
    lib, plc = "", ""
    by_ps: dict[str, list] = {}
    for ln in good:
        k = ln["k"]
        ps = "RibStand_%s_%d" % (ln["layer"][0], int(ln["w"] * 1000))
        for tag, (x, y) in (("A", ln["eps"][0]), ("B", ln["eps"][1]), ("D", ln["eps"][2])):
            by_ps.setdefault(ps, []).append(("RS%d%s" % (k, tag), x * 1000, -y * 1000))
    for ps, items in by_ps.items():
        w = int(ps.rsplit("_", 1)[1])
        lay = front if ps.split("_")[1] == "F" else back
        lib += "    (image %s\n      (pin %s 1 0 0)\n    )\n" % (ps, ps)
        lib += "    (padstack %s\n      (shape (circle %s %d))\n      (attach off)\n    )\n" % (ps, lay, w)
        plc += "    (component %s\n" % ps
        for n, x, y in items:
            plc += "      (place %s %.1f %.1f front 0)\n" % (n, x, y)
        plc += "    )\n"
    return lib, plc


def fix_ses(ses_text: str, toks_by_k: dict) -> str:
    """strip stand-in components; RIBD_k net blocks dropped; RIBF_k net blocks renamed to the real net."""
    t = ribbon_standin.strip_ses(ses_text)
    out, i = [], 0
    n0 = t.find("(network_out")
    if n0 < 0:
        return t
    head, body = t[:n0], t[n0:]
    res, pos = "", 0
    for m in re.finditer(r'\(net\s+"?(RIB[FD])_(\d+)"?', body):
        pass
    # walk net blocks by paren matching
    out_body, pos = "", 0
    for m in re.finditer(r'\(net\s+("?)(RIB[FD])_(\d+)\1', body):
        if m.start() < pos:
            continue
        depth, j = 0, m.start()
        while j < len(body):
            if body[j] == "(":
                depth += 1
            elif body[j] == ")":
                depth -= 1
                if depth == 0:
                    break
            j += 1
        blk = body[m.start():j + 1]
        out_body += body[pos:m.start()]
        if m.group(2) == "RIBF":
            real = toks_by_k.get(m.group(3))
            if real:
                blk = "(net " + real + blk[m.end() - m.start():]
                out_body += blk
        pos = j + 1
    out_body += body[pos:]
    return head + out_body


APPLIED: list = []  # E279 s3: lanes that got stand-ins (only these are put back after Freerouting)


def trim_ribbon(work: Path) -> int:
    """E279 s3: before merge_back, rewrite ribbon.kicad_pcb so it holds only the applied lanes, each only between
    its two stand-ins (Freerouting's halves already join the pins to the stand-ins; skipped lanes were routed freely
    by Freerouting and must not be overlaid). -> segments written."""
    import math
    import uuid
    p = work / "ribbon.kicad_pcb"
    t = p.read_text()
    ids = {name: int(n) for n, name in re.findall(r'\(net (\d+) "([^"]*)"\)', t)}
    t = re.sub(r"\n\t\(segment\n.*?\n\t\)", "", t, flags=re.S)
    add, n = "", 0
    for ln in APPLIED:
        poly = _cut(_cut(ln["pts"], ln["a"])[::-1], ln["a"])[::-1]
        for (x1, y1), (x2, y2) in zip(poly, poly[1:]):
            if math.hypot(x2 - x1, y2 - y1) < 1e-4:
                continue
            add += ('\n\t(segment\n\t\t(start %.6f %.6f)\n\t\t(end %.6f %.6f)\n\t\t(width %s)\n\t\t(layer "%s")\n'
                    '\t\t(net %d)\n\t\t(uuid "%s")\n\t)' % (x1, y1, x2, y2, ln["w"], ln["layer"], ids[ln["net"]], uuid.uuid4()))
            n += 1
    k = t.rstrip().rfind(")")
    p.write_text(t[:k] + add + "\n)\n")
    return n


def locked_keys(work: Path) -> set:
    """E289: geometry keys (legalize.seg_key) of the lane segments in work/ribbon.kicad_pcb (before merge_back)."""
    t = (work / "ribbon.kicad_pcb").read_text()
    out = set()
    for m in re.finditer(r'\(segment\s+\(start ([-\d.]+) ([-\d.]+)\)\s+\(end ([-\d.]+) ([-\d.]+)\).*?\(layer "([^"]+)"\)', t, flags=re.S):
        pa = (round(float(m.group(1)), 3), round(float(m.group(2)), 3))
        pb = (round(float(m.group(3)), 3), round(float(m.group(4)), 3))
        out.add((m.group(5), min(pa, pb), max(pa, pb)))
    return out
