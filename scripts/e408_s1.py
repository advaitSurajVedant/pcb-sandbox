"""E408 s1: bare-board path for each wires-cause open of v63 run 3 on P8000 and PSLab (maze finisher, input board = pads only).
usage: /usr/bin/python3 scripts/e408_s1.py -> runs/builder/e408/s1.md, s1.json"""
import json, sys, time, math
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from router.learn.viaspot import maze_finisher as MF  # noqa: E402
import pcbnew  # noqa: E402

MF.MARGINS = (8.0, 20.0, 1000.0)
AUT = ROOT / "runs/autopsy/fr-keepout@v63-e14-c3/dev-v2-rs2"
OUT = ROOT / "runs/builder/e408"
OUT.mkdir(parents=True, exist_ok=True)


def dcopper(path):
    out = {}
    try:
        b = pcbnew.LoadBoard(str(path))
    except Exception:
        return None
    for t in b.GetTracks():
        d = out.setdefault(t.GetNetname(), [0.0, 0])
        if t.GetClass() == "PCB_VIA":
            d[1] += 1
        else:
            d[0] += pcbnew.ToMM(t.GetLength())
    return out


rows = []
for name, short in (("pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator", "P8000"), ("pcbench__kitspace_PSLab", "PSLab")):
    j = json.load(open(AUT / (name + ".json")))
    inp = Path(j["input"])
    inp = inp if inp.is_absolute() else ROOT / inp
    dz = dcopper(j["designer"])
    F = MF.Finisher(str(inp), str(inp))
    for o in j["list"]:
        t = time.time()
        r = F.lay(dict(o, width=max(o["width"], 0.2032)))
        row = {"board": short, "net": o["net"], "class": o["class"],
               "manh_mm": round(abs(o["a"][0] - o["b"][0]) + abs(o["a"][1] - o["b"][1]), 1),
               "found": bool(r), "s": round(time.time() - t, 1)}
        if r:
            row["len"] = round(sum(math.hypot(s[3] - s[1], s[4] - s[2]) for s in r["segs"]), 1)
            row["vias"] = len(r["vias"])
            row["layers"] = sorted({s[0] for s in r["segs"]})
        if dz is not None and o["net"] in dz:
            row["dlen"], row["dvias"] = round(dz[o["net"]][0], 1), dz[o["net"]][1]
        rows.append(row)
        print(short, o["net"], row["found"], row["s"], file=sys.stderr, flush=True)
json.dump(rows, open(OUT / "s1.json", "w"), indent=0)
n = sum(r["found"] for r in rows)
L = ["# E408 s1 (informational): bare-board paths, maze finisher on the input board (pads only)", "",
     "| board | net | manh mm | found | len mm | vias | layers | designer whole-net len mm / vias |", "|-|-|-|-|-|-|-|-|"]
for r in rows:
    d = "%s/%s" % (r["dlen"], r["dvias"]) if "dlen" in r else "n/a"
    L.append("| %s | %s | %s | %s | %s | %s | %s | %s |" % (r["board"], r["net"], r["manh_mm"], r["found"],
                                                          r.get("len", "-"), r.get("vias", "-"), r.get("layers", "-"), d))
L += ["", "Total: %d of %d have a bare-board path." % (n, len(rows))]
(OUT / "s1.md").write_text("\n".join(L) + "\n")
print("found %d of %d" % (n, len(rows)))
