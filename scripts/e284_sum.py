"""E284 s1: per board and arm (off/all/gated): KiCad unconnected + DRC, a3 weave span/legs, kept mm, time.
usage: python3 scripts/e284_sum.py <srambo|karabas> <arm>  (off/all arms read runs/builder/e279/d/<b>/{off,on})
Writes runs/builder/e284/<b>_<arm>_sum.json, prints it."""
import sys, json, math, subprocess, re
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
pre, arm = sys.argv[1], sys.argv[2]
ROOT = HERE.parent
E79 = ROOT / "runs/builder/e279/d" / pre
alone = E79 / "on/alone_in.kicad_pcb"
rdir = {"off": E79 / "off", "all": E79 / "on", "gated": ROOT / "runs/builder/e284/d" / pre / "gated"}[arm]
routed = rdir / "routed.kicad_pcb"
import e284_gate as G
g, ap, S, NM = G.g, G.ap, G.S, G.NM
only, _ = g["same_side"](G.NAMES[pre])
lanes = json.load(open(E79 / "on/fr-work/lanes.json"))
segs = [(l["pts"][i], l["pts"][i + 1]) for l in lanes for i in range(len(l["pts"]) - 1)]
bi = ap.parse_board(alone)
bundles = ap.find_bundles(bi, str(alone), ap.ratsnest(bi, max_pads=5000))
b = ap.parse_board(routed)
NM.clear(); NM.update(dict(enumerate(b["nets"])))
opn = {b["nets"][o[4]] for o in ap.ratsnest(b, max_pads=5000)}
nid = {x: i for i, x in enumerate(b["nets"])}
sm = g["samples"](bundles, S.build_grid(b), ap._segs_by_net(b), opn, nid, only, len(b["layers"]))
r = {"span": 0.0, "legs": 0.0}
for cls, w, px, py, i in sm:
    if cls == "a3":
        r["span" if any(G.dseg(px, py, p, q) < 1.2 for p, q in segs) else "legs"] += w
out = {k: round(v) for k, v in r.items()}
bt = subprocess.run(["uv", "run", "python", "tools/autopsy.py", "bundles", str(alone), "--routed", str(routed)],
                    capture_output=True, text=True, cwd=ROOT).stdout
m = re.search(r"ours ([\d.]+) mm", bt.splitlines()[0]) if bt.strip() else None
out["kept_mm"] = float(m.group(1)) if m else None
dj = rdir / "drc.json"
subprocess.run([str(ROOT / "tools/kicad-cli"), "pcb", "drc", "--severity-error", "--format", "json", "-o", str(dj), str(routed)], capture_output=True)
d = json.load(open(dj))
out["drc"] = len(d["violations"])
out["unconnected"] = len(d.get("unconnected_items", []))
try:
    out["time_s"] = json.loads(open(rdir / "run.log").readline()).get("total_s")
except Exception:
    out["time_s"] = None
(ROOT / "runs/builder/e284" / ("%s_%s_sum.json" % (pre, arm))).write_text(json.dumps(out))
print(pre, arm, out)
