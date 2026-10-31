"""E288 step 1: lane copper before the finisher, then own-finisher on E284 boards.
usage: e288_s1.py <karabas|srambo> <off|all|gated> [budget_s]   -> runs/builder/e288/<b>_<arm>.json"""
import sys, json, math, importlib.util
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "scripts"))
from router.finish import own_finisher as OF  # noqa: E402
sp = importlib.util.spec_from_file_location("ap", ROOT / "tools/autopsy.py")
ap = importlib.util.module_from_spec(sp)
sys.modules["ap"] = ap
sp.loader.exec_module(ap)

pre, arm = sys.argv[1], sys.argv[2]
budget = float(sys.argv[3]) if len(sys.argv) > 3 else 900
E = ROOT / "runs/builder/e284/full" / pre
O = ROOT / "runs/builder/e288"
O.mkdir(parents=True, exist_ok=True)
routed = E / arm / "routed.kicad_pcb"
inp = E / arm / "input.kicad_pcb"
alone = ROOT / "runs/builder/e279/d" / pre / "on/alone_in.kicad_pcb"


def dseg(px, py, s):
    dx, dy = s[2] - s[0], s[3] - s[1]
    L2 = dx * dx + dy * dy
    t = 0.0 if L2 < 1e-12 else max(0.0, min(1.0, ((px - s[0]) * dx + (py - s[1]) * dy) / L2))
    return math.hypot(px - s[0] - t * dx, py - s[1] - t * dy)


def lane_stats(board):
    """per laned net: laid mm, mm still within 0.1 of same-net copper, open?"""
    lanes = json.load(open(E / "all/fr-work/lanes.json" if arm == "off" else E / arm / "fr-work/lanes.json"))
    if arm == "gated":
        pass
    b = ap.parse_board(board)
    opn = {b["nets"][o[4]] for o in ap.ratsnest(b, max_pads=5000)}
    by = ap._segs_by_net(b)
    res = {}
    for l in lanes:
        r = res.setdefault(l["net"], {"laid": 0.0, "kept": 0.0, "open": l["net"] in opn})
        p = l["pts"]
        for i in range(len(p) - 1):
            L = math.hypot(p[i + 1][0] - p[i][0], p[i + 1][1] - p[i][1])
            n = max(1, int(L / 0.25))
            r["laid"] += L
            ok = 0
            for k in range(n):
                t = (k + .5) / n
                x = p[i][0] + t * (p[i + 1][0] - p[i][0])
                y = p[i][1] + t * (p[i + 1][1] - p[i][1])
                if any(dseg(x, y, s) < 0.1 for s in by.get(l["net"], [])):
                    ok += 1
            r["kept"] += L * ok / n
    return res, len(opn)


def kept_mm(board):
    import subprocess, re
    bt = subprocess.run(["uv", "run", "python", "tools/autopsy.py", "bundles", str(alone), "--routed", str(board)],
                        capture_output=True, text=True, cwd=ROOT).stdout
    m = re.search(r"ours ([\d.]+) mm", bt.splitlines()[0]) if bt.strip() else None
    return float(m.group(1)) if m else None


out = {"board": pre, "arm": arm}
ls, nopen = lane_stats(routed)
out["before"] = {"open": nopen, "kept_mm": kept_mm(routed),
                 "lane_open": {n: [round(v["laid"], 1), round(v["kept"], 1)] for n, v in ls.items() if v["open"]}}
info = OF.finish(routed, inp, O / ("%s_%s" % (pre, arm)), 3, budget)
out["fin"] = info
fin = info["final"]
ls2, nopen2 = lane_stats(fin)
out["after"] = {"open": nopen2, "kept_mm": kept_mm(fin),
                "lane_open": {n: [round(v["laid"], 1), round(v["kept"], 1)] for n, v in ls2.items() if v["open"]}}
(O / ("%s_%s.json" % (pre, arm))).write_text(json.dumps(out))
print(json.dumps({k: out[k] for k in ("board", "arm")}), json.dumps(info)[:300], out["before"]["open"], out["after"]["open"],
      out["before"]["kept_mm"], out["after"]["kept_mm"], len(out["before"]["lane_open"]), len(out["after"]["lane_open"]))
