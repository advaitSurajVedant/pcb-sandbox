"""E326 read (run with /usr/bin/python3): one row per board -> runs/builder/e326/read.md"""
import json, importlib.util, math, sys, re
sys.path.insert(0, "/home/advait/pcb-sandbox")
import pcbnew
from pathlib import Path
R = Path("/home/advait/pcb-sandbox")
sp = importlib.util.spec_from_file_location("autopsy", R / "tools/autopsy.py"); ap = importlib.util.module_from_spec(sp); sp.loader.exec_module(ap)
boards = [("pslab", "kitspace_PSLab"), ("ch120", "kitspace_120-channel-test-board"), ("karabas", "karabas-nano_karabas-nano-revB"),
          ("p8000", "P8000_WDC_Emulator_P8000_WDC_Emulator"), ("exg", "OpenHardwareExG_Shield_OpenHardwareExG_Shield")]
rows = []
for short, bn in boards:
    O = R / "runs/builder/e326" / short
    inp = O / "input.kicad_pcb"
    r = ap.bundles_only(str(inp))
    bw = r["wires"]
    pb = pcbnew.LoadBoard(str(inp)); pads = list(pb.GetPads())
    def net_at(x, y):
        best = None
        for p in pads:
            q = p.GetPosition(); d = math.hypot(q.x / 1e6 - x, q.y / 1e6 - y)
            if d < 0.3 and p.GetNetCode() and (best is None or d < best[0]): best = (d, p.GetNetname())
        return best[1] if best else None
    bnets = set()
    for b in r["list"]:
        for e in b["ends_a"]:
            n = net_at(*e)
            if n: bnets.add(n)
    lay = json.load(open(O / "lanes.json")); sm = json.load(open(O / "summary.json")) if (O / "summary.json").exists() else {}
    tot = sm.get("totals", {})
    trunk_laid = sum(v for k, v in tot.items() if k.startswith("laid_")); trunk_w = sum(v for k, v in tot.items() if k.startswith("wires_"))
    laid = lay.get("wires", 0) + trunk_laid
    drc = json.load(open(O / "drc_sum.txt"))
    a = json.load(open(str(R / "runs/autopsy/fr-keepout@v40-e14-c2/dev-v2-rs2") + "/pcbench__%s.json" % bn))
    vw = [o for o in a["list"] if o["class"] in ("via", "wires")]
    on = [o for o in vw if o["net"] in bnets]
    t = (O / "time.txt").read_text().split("\n")
    rows.append(dict(board=short, bundles=r["bundles"], bundle_wires=bw, lay_wires=lay.get("wires", 0), trunk_laid=trunk_laid, trunk_wires=trunk_w, laid=laid,
                     pct=round(100 * laid / bw, 1) if bw else None, drc=drc, mins=t[:2], opens=a["opens"], vw_opens=len(vw), vw_on_bundle=len(on),
                     all_on_bundle=sum(1 for o in a["list"] if o["net"] in bnets), bundle_nets=len(bnets)))
json.dump(rows, open(R / "runs/builder/e326/rows.json", "w"), indent=1)
for x in rows: print(json.dumps(x))
