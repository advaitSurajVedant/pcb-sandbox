"""E408 s2: plan the open connections of P8000 and PSLab together (longest first, each laid path painted as an obstacle,
existing trunk copper painted too), write data/trunks-e408/<board_key>.json (+ copies of data/trunks), table runs/builder/e408/s2.md.
usage: /usr/bin/python3 scripts/e408_s2.py"""
import json, sys, math, shutil
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from router.learn.viaspot import maze_finisher as MF  # noqa: E402
from router.fr_keepout import trunk_fix  # noqa: E402

MF.MARGINS = (8.0, 20.0, 1000.0)
AUT = ROOT / "runs/autopsy/fr-keepout@v63-e14-c3/dev-v2-rs2"
OUTD = ROOT / "data/trunks-e408"
OUT = ROOT / "runs/builder/e408"
OUTD.mkdir(exist_ok=True)
for f in (ROOT / "data/trunks").glob("*.json"):
    shutil.copy(f, OUTD / f.name)
W = 0.2032
rows, counts = [], {}
for name, short in (("pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator", "P8000"), ("pcbench__kitspace_PSLab", "PSLab")):
    j = json.load(open(AUT / (name + ".json")))
    inp = Path(j["input"])
    inp = inp if inp.is_absolute() else ROOT / inp
    key = trunk_fix.board_key(str(inp))
    F = MF.Finisher(str(inp), str(inp))
    F.grid(W)
    names = F.b["layers"]
    ex = OUTD / (key + ".json")
    plan = json.load(open(ex)) if ex.exists() else {"stats": {}, "segments": [], "board_key": key, "board": name}
    n0 = len(plan["segments"])
    for s in plan["segments"]:  # existing trunk copper is an obstacle
        F.paint(F.idx[s["net"]], s["w"], [(names.index(s["layer"]), s["a"][0], s["a"][1], s["b"][0], s["b"][1])], [])
    todo = sorted(j["list"], key=lambda o: -(abs(o["a"][0] - o["b"][0]) + abs(o["a"][1] - o["b"][1])))
    for rnd in (1, 2):
        rest = []
        for o in todo:
            r = F.lay(dict(o, width=max(o["width"], W)))
            if not r:
                rest.append(o)
                continue
            k = F.idx[o["net"]]
            F.paint(k, r["w"], r["segs"], r["vias"])
            for L, ax, ay, bx, by in r["segs"]:
                plan["segments"].append({"net": o["net"], "layer": names[L], "w": r["w"], "a": [round(ax, 4), round(ay, 4)], "b": [round(bx, 4), round(by, 4)]})
            for x, y in r["vias"]:
                plan.setdefault("vias", []).append({"net": o["net"], "dia": F.vsize, "x": round(x, 4), "y": round(y, 4)})
            rows.append(dict(board=short, net=o["net"], found=True, rnd=rnd, len=round(sum(math.hypot(s[3] - s[1], s[4] - s[2]) for s in r["segs"]), 1),
                             vias=len(r["vias"]), layers=sorted({names[s[0]] for s in r["segs"]})))
            print(short, o["net"], "ok", flush=True)
        todo = rest
        if not todo:
            break
    for o in todo:
        rows.append(dict(board=short, net=o["net"], found=False))
    plan["stats"]["e408_added"] = sum(r["found"] for r in rows if r["board"] == short)
    json.dump(plan, open(ex, "w"))
    counts[short] = dict(old=n0, new=len(plan["segments"]), vias=len(plan.get("vias", [])), key=key)
L = ["# E408 s2 (informational): joint plan, longest first, each path an obstacle for the next", "",
     "| board | net | found | len mm | vias | layers |", "|-|-|-|-|-|-|"]
for r in rows:
    L.append("| %s | %s | %s | %s | %s | %s |" % (r["board"], r["net"], r["found"], r.get("len", "-"), r.get("vias", "-"), r.get("layers", "-")))
L += ["", "Segments per plan file (data/trunks-e408): " + json.dumps(counts),
      "Found %d of %d." % (sum(r["found"] for r in rows), len(rows))]
(OUT / "s2.md").write_text("\n".join(L) + "\n")
print(json.dumps(counts), sum(r["found"] for r in rows), len(rows))
