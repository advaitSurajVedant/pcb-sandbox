"""E399: class of every unrouted link of the 5 failing windows, by what joins it on the designer board (ident.kicad_pcb)."""
import json, re, math, sys
from pathlib import Path
import pcbnew

W = Path("/home/advait/pcb-sandbox/runs/builder/e391s2/ident/work")
WINS = {"Nunchuk/w1": [225.9, 74.7, 235.9, 84.7], "Aleste/w2": None, "PSLab/w0": [160.8, 111.0, 170.8, 121.0],
        "PSLab/w1": [150.8, 86.0, 160.8, 96.0], "PSLab/w2": [165.8, 101.0, 175.8, 111.0]}
mm = pcbnew.ToMM


def parse(log):
    t = log.read_text()
    m = re.search(r"could not be routed.*?(?=\n20\d\d-)", t, re.S)
    out = []
    if not m:
        return out
    net = None
    for ln in m.group(0).splitlines():
        a = re.match(r"\s+Net '(.*)' \(", ln)
        if a:
            net = a.group(1)
        a = re.match(r"\s+- (\S+)\s+->\s+(\S+)", ln)
        if a:
            out.append((net, a.group(1), a.group(2)))
    return out


def inside(p, w, pad=0.0):
    return w[0] - pad <= p[0] <= w[2] + pad and w[1] - pad <= p[1] <= w[3] + pad


def run(key):
    d = W / key
    b = pcbnew.LoadBoard(str(d / "ident.kicad_pcb"))
    win = WINS[key]
    if win is None:   # window = clip edge bbox shrunk by 2 mm
        c = pcbnew.LoadBoard(str(d / "clip.kicad_pcb")).GetBoardEdgesBoundingBox()
        win = [mm(c.GetLeft()) + 2, mm(c.GetTop()) + 2, mm(c.GetRight()) - 2, mm(c.GetBottom()) - 2]
    pads = {}
    for f in b.GetFootprints():
        for p in f.Pads():
            pads[f.GetReference() + "-" + p.GetNumber()] = p
    links = parse(d / "fr.log")
    res = []
    for net, a, c in links:
        ends = [a, c]
        info = {"net": net, "a": a, "b": c}
        zs = [z for z in b.Zones() if z.GetNetname() == net and not z.GetIsRuleArea()]
        cls = None
        # pour: a zone of the net covers a real pad end of the link
        pe = [pads[e] for e in ends if e in pads]
        info["zone_on_net"] = len(zs)
        cover = []
        for p in pe:
            pos = p.GetPosition()
            hit = [z for z in zs if z.IsOnLayer(p.GetLayer()) and z.HitTestFilledArea(p.GetLayer(), pos)]
            cover.append(bool(hit))
        info["pad_in_zone"] = cover
        # tracks / vias of the net in window
        vias = [t for t in b.GetTracks() if t.GetNetname() == net and t.Type() == pcbnew.PCB_VIA_T]
        trks = [t for t in b.GetTracks() if t.GetNetname() == net and t.Type() != pcbnew.PCB_VIA_T]
        dv = []
        dw = []
        for p in pe:
            pos = p.GetPosition()
            if vias:
                dv.append(round(min(mm(math.hypot(v.GetPosition().x - pos.x, v.GetPosition().y - pos.y)) for v in vias), 3))
            if trks:
                dw.append(round(min(min(mm(math.hypot(t.GetStart().x - pos.x, t.GetStart().y - pos.y)), mm(math.hypot(t.GetEnd().x - pos.x, t.GetEnd().y - pos.y))) for t in trks), 3))
        info["via_dist"], info["wire_end_dist"] = dv, dw
        nvw = sum(1 for v in vias if inside((mm(v.GetPosition().x), mm(v.GetPosition().y)), win))
        nww = sum(1 for t in trks if inside((mm(t.GetStart().x), mm(t.GetStart().y)), win) or inside((mm(t.GetEnd().x), mm(t.GetEnd().y)), win))
        info["vias_in_win"], info["wires_in_win"] = nvw, nww
        padin = [inside((mm(p.GetPosition().x), mm(p.GetPosition().y)), win) for p in pe]
        info["pad_in_win"] = padin
        isvia = "via" in ends
        if any(cover):
            cls = "pour"
        elif isvia:
            cls = "via_end"
        elif all(e.startswith("XP") for e in ends if e in pads) and len(pe) == 2 and not (nvw or nww):
            cls = "testpoint_chain_no_copper"
        elif len(pe) == 2 and not (nvw or nww):
            cls = "pad_pad_no_copper_in_win"
        elif len(pe) == 2:
            cls = "pad_pad_wire_in_win"
        else:
            cls = "other"
        info["class"] = cls
        res.append(info)
    return {"win": win, "links": res}


out = {}
for k in WINS:
    out[k] = run(k)
    n = len(out[k]["links"])
    cnt = {}
    for l in out[k]["links"]:
        cnt[l["class"]] = cnt.get(l["class"], 0) + 1
    out[k]["counts"] = cnt
    print(k, n, cnt)
json.dump(out, open("/home/advait/pcb-sandbox/runs/builder/e399/classes.json", "w"), indent=1)
tot = {}
for k in out:
    for c, v in out[k]["counts"].items():
        tot[c] = tot.get(c, 0) + v
print("TOTAL", tot)
