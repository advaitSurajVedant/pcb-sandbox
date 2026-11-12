"""E511 arm V seed: v63's own final KK0-2 copper (wires+vias) from a scored Aleste board, as a movable seed plan.
usage: e511_armv.py [board]  -> runs/builder/e511/seedV/<key>.json + runs/builder/e511/armV.md"""
import json, sys, math, importlib.util
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
KEY = "1efb10c525127ea8"
KK = ["/Clocks & CRTC/KK0", "/Clocks & CRTC/KK1", "/Clocks & CRTC/KK2"]
src = sys.argv[1] if len(sys.argv) > 1 else "runs/eval/fr-keepout@v63-e14-c1/dev-v2-rs2/pcbench__Aleste-520EX_aleste/s0/routed.kicad_pcb"
sp = importlib.util.spec_from_file_location("autopsy", ROOT / "tools/autopsy.py")
ap = importlib.util.module_from_spec(sp)
sys.modules["autopsy"] = ap
sp.loader.exec_module(ap)


def extract(board):
    bb = ap.parse_board(Path(board))
    nets = bb["nets"]
    ln = lambda i: "F.Cu" if i == 0 else "B.Cu"
    segs = [dict(net=nets[t[6]], layer=ln(t[5]), w=t[4], a=[t[0], t[1]], b=[t[2], t[3]], type="normal")
            for t in bb["tracks"] if nets[t[6]] in KK]
    vias = [dict(net=nets[v[4]], x=v[0], y=v[1], dia=v[2], drill=v[3], type="normal", hop=None)
            for v in bb["vias"] if nets[v[4]] in KK]
    return segs, vias


def pieces(segs):
    par = list(range(len(segs)))

    def f(i):
        while par[i] != i:
            par[i] = par[par[i]]
            i = par[i]
        return i
    pts = {}
    for i, s in enumerate(segs):
        for p in (s["a"], s["b"]):
            k = (s["net"], s["layer"], round(p[0], 3), round(p[1], 3))
            if k in pts:
                par[f(i)] = f(pts[k])
            else:
                pts[k] = i
    return len({f(i) for i in range(len(segs))})


def row(name, segs, vias):
    mm = sum(math.hypot(s["b"][0] - s["a"][0], s["b"][1] - s["a"][1]) for s in segs)
    return f"| {name} | {len(segs)} | {len(vias)} | {mm:.0f} | {pieces(segs)} |"


segs, vias = extract(src)
d = ROOT / "runs/builder/e511/seedV"
d.mkdir(parents=True, exist_ok=True)
(d / (KEY + ".json")).write_text(json.dumps(dict(stats={}, segments=segs, vias=vias, board_key=KEY, board="Aleste", source=src)))
rows = [row("V (v63 final, " + src.split("/")[2] + ")", segs, vias)]
for nm, p in (("designer P", "data/trunks-e484"), ("STAGED S", "runs/builder/e511/seed")):
    j = json.load(open(ROOT / p / (KEY + ".json")))
    rows.append(row(nm, [s for s in j["segments"] if s["net"] in KK], [v for v in j.get("vias", []) if v["net"] in KK]))
md = "# E511 arm V seed (informational)\n\n| seed | segs | vias | mm | pieces |\n|---|---|---|---|---|\n" + "\n".join(rows) + "\n"
(ROOT / "runs/builder/e511/armV.md").write_text(md)
print(md)
