"""E143: per routed board under runs/e143/<arm>/<board>/: vias, wire mm per stack position (top, inner1, inner2,
bottom), open connections (autopsy partial), settings from log.json. usage: e143_measure.py <board id> [out.json]"""
import json, math, subprocess, sys
from pathlib import Path
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
from eval import sexpr
bid = sys.argv[1]
res = {}
for d in sorted((root / "runs/e143").glob("*/" + bid)):
    arm = d.parent.name
    pcb = d / "routed.kicad_pcb"
    if not pcb.exists():
        res[arm] = {"error": "no routed board"}
        continue
    tree = sexpr.parse(pcb.read_text())
    if tree and isinstance(tree[0], list):
        tree = tree[0]
    lay = sexpr.find(tree, "layers")
    names = [str(c[1]) for c in lay[1:] if isinstance(c, list) and str(c[1]).endswith(".Cu")]
    pos = ["top"] + ["inner" + str(i) for i in range(1, len(names) - 1)] + ["bottom"]
    mm = {}
    for s in sexpr.children(tree, "segment"):
        a, b, l = sexpr.find(s, "start"), sexpr.find(s, "end"), str(sexpr.find(s, "layer")[1])
        k = pos[names.index(l)] if l in names else l
        mm[k] = mm.get(k, 0) + math.hypot(float(b[1]) - float(a[1]), float(b[2]) - float(a[2]))
    vias = len(sexpr.children(tree, "via"))
    p = subprocess.run(["uv", "run", "python", "tools/autopsy.py", "partial", str(pcb), "--input", str(d / "input.kicad_pcb")],
                       cwd=root, capture_output=True, text=True)
    try:
        part = json.loads(p.stdout.strip().splitlines()[-1])
    except Exception:
        part = {"error": p.stderr[-200:]}
    lg = json.loads((d / "log.json").read_text()) if (d / "log.json").exists() else {}
    res[arm] = {"vias": vias, "mm": {k: round(v) for k, v in mm.items()}, "stack": names,
                "open": part.get("connections", 0) - part.get("done", 0), "e143": lg.get("e143")}
    print(arm, "vias", vias, "mm", res[arm]["mm"], "open", res[arm]["open"])
if len(sys.argv) > 2:
    Path(sys.argv[2]).write_text(json.dumps(res, indent=1))
