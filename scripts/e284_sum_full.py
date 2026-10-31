"""E284 step 6: full-board arms. usage: python3 scripts/e284_sum_full.py <srambo|karabas>
For off/all/gated reads runs/builder/e284/full/<b>/<arm>; writes full_<b>_<arm>_sum.json; prints one line per arm."""
import sys, json, subprocess, re
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
pre = sys.argv[1]
ROOT = HERE.parent
E79 = ROOT / "runs/builder/e279/d" / pre
alone = E79 / "on/alone_in.kicad_pcb"
import e284_gate as G
g, ap, S, NM = G.g, G.ap, G.S, G.NM
only, _ = g["same_side"](G.NAMES[pre])
lanes = json.load(open(ROOT / "runs/builder/e284/full" / pre / "all/fr-work/lanes.json"))
segs = [(l["pts"][i], l["pts"][i + 1]) for l in lanes for i in range(len(l["pts"]) - 1)]
bi = ap.parse_board(alone)
bundles = ap.find_bundles(bi, str(alone), ap.ratsnest(bi, max_pads=5000))
for arm in ("off", "all", "gated"):
    rdir = ROOT / "runs/builder/e284/full" / pre / arm
    routed = rdir / "routed.kicad_pcb"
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
    out["arm"] = arm
    (ROOT / "runs/builder/e284" / ("full_%s_%s_sum.json" % (pre, arm))).write_text(json.dumps(out))
    print(pre, out, flush=True)
