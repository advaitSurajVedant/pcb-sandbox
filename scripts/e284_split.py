"""E284 step 7: per-bundle split of kept side-by-side mm (off vs all/gated) and run-to-run noise of v40.
Writes runs/builder/e284/split.json (no routing)."""
import sys, json, importlib.util
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sp = importlib.util.spec_from_file_location("ap", ROOT / "tools/autopsy.py")
assert sp and sp.loader
ap = importlib.util.module_from_spec(sp)
sys.modules["ap"] = ap
sp.loader.exec_module(ap)
E = ROOT / "runs/builder/e284"
BOARDS = {"karabas": "pcbench__karabas-nano_karabas-nano-revB", "srambo": "pcbench__srambo_1_srambo_1"}


def rows(pre, routed):
    alone = ROOT / "runs/builder/e279/d" / pre / "on/alone_in.kicad_pcb"
    r = ap.bundles_only(str(alone), str(routed))
    b = ap.parse_board(Path(routed))
    opn = {b["nets"][o[4]] for o in ap.ratsnest(b, max_pads=5000)}
    out = {}
    for i, x in enumerate(r["list"]):
        out[(i,) + tuple(sorted(x["nets"]))] = (x["a"] + ">" + x["b"], x["ours_mm"], len([n for n in x["nets"] if n in opn]))
    return out, r.get("kept_mm"), len(opn)


res = {}
for pre in BOARDS:
    off, _, off_open = rows(pre, E / "full" / pre / "off/routed.kicad_pcb")
    res[pre] = {"off_open": off_open, "arms": {}}
    for arm in ("all", "gated"):
        lanes = json.load(open(E / "full" / pre / arm / "fr-work/lanes.json"))
        laned = {l["net"] for l in lanes}
        cur, _, nopen = rows(pre, E / "full" / pre / arm / "routed.kicad_pcb")
        t = {"laned": [0.0, 0.0, 0], "unlaned": [0.0, 0.0, 0]}
        det = []
        for k, (nm, mm, op) in cur.items():
            om = off[k][1]
            key = "laned" if laned & set(k[1:]) else "unlaned"
            t[key][0] += om
            t[key][1] += mm
            t[key][2] += op - off[k][2]
            det.append([nm, len(k), key, om, mm, round(mm - om, 1), op - off[k][2]])
        res[pre]["arms"][arm] = {"open": nopen, "lanes": len(lanes), "off_mm_vs_arm_mm_open_delta": {k: [round(v[0], 1), round(v[1], 1), v[2]] for k, v in t.items()}, "bundles": det}
# noise
noise = {}
for pre, dn in BOARDS.items():
    vals = []
    for run in ("fr-keepout@v40-e14-c1", "fr-keepout@v40-e14-c2", "fr-keepout@v40-e13-c3"):
        p = ROOT / "runs/eval" / run / "dev-v2-rs2" / dn / "s0/routed.kicad_pcb"
        if p.exists():
            try:
                r2 = ap.bundles_only(str(ROOT / "runs/builder/e279/d" / pre / "on/alone_in.kicad_pcb"), str(p))
                vals.append([run, round(sum(x["ours_mm"] for x in r2["list"]), 1)])
            except Exception as e:
                vals.append([run, str(e)[:40]])
    noise[pre] = vals
res["noise"] = noise
(E / "split.json").write_text(json.dumps(res))
for pre in BOARDS:
    for arm, a in res[pre]["arms"].items():
        print(pre, arm, "open", a["open"], "off", res[pre]["off_open"], a["off_mm_vs_arm_mm_open_delta"])
print(json.dumps(noise))
