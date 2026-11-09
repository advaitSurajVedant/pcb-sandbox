"""E478 s4: DRC on 01-import / 02-legalize of A and B with input.kicad_pro/.dru; for B split violations by touching plan
wires/vias. -> runs/builder/e478/s4/drc.json"""
import json, shutil, subprocess, math, os
from pathlib import Path
R = Path(__file__).resolve().parent.parent
T = Path(os.environ.get("TMPDIR", "/tmp"))
plan = json.load(open(R / "data/trunks-e478/1efb10c525127ea8.json"))
PS = [s for s in plan["segments"] if s.get("type") == "fix"]
PV = plan["vias"]


def pds(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = dx * dx + dy * dy
    t = 0 if L == 0 else max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L))
    return math.dist(p, (a[0] + t * dx, a[1] + t * dy))


res = {}
for arm in ("A", "B"):
    W = R / ("runs/builder/e478/s3/work/%s-aleste" % arm)
    for st in ("01-import", "02-legalize"):
        d = T / ("drc-%s-%s" % (arm, st))
        d.mkdir(exist_ok=True)
        for e in ("kicad_pro", "kicad_dru"):
            if (W / ("input." + e)).exists():
                shutil.copy(W / ("input." + e), d / ("b." + e))
        shutil.copy(W / "stages" / (st + ".kicad_pcb"), d / "b.kicad_pcb")
        subprocess.run([str(R / "tools/kicad-cli"), "pcb", "drc", "--format", "json", "--severity-all", "--units", "mm",
                        "-o", str(d / "o.json"), str(d / "b.kicad_pcb")], capture_output=True, cwd=R)
        v = json.load(open(d / "o.json")).get("violations", [])
        types = {}
        touch = {"elsewhere": {}, "bus_wire": {}, "bus_via": {}, "busnet": {}}
        for x in v:
            t = x["type"]
            types[t] = types.get(t, 0) + 1
            if arm != "B":
                continue
            hit = set()
            for it in x.get("items", []):
                p = (it["pos"]["x"], it["pos"]["y"])
                ds = it.get("description", "")
                if any(abs(p[0] - q["x"]) < .6 and abs(p[1] - q["y"]) < .6 for q in PV):
                    hit.add("bus_via")
                if any(pds(p, tuple(s["a"]), tuple(s["b"])) < .3 for s in PS):
                    hit.add("bus_wire")
                if any(k in ds for k in ("KK0", "KK1", "KK2")):
                    hit.add("busnet")
            for h in (hit or {"elsewhere"}):
                touch[h][t] = touch[h].get(t, 0) + 1
        res["%s/%s" % (arm, st)] = {"total": len(v), "types": types}
        if arm == "B":
            res["%s/%s" % (arm, st)]["touching"] = touch
json.dump(res, open(R / "runs/builder/e478/s4/drc.json", "w"), indent=1)
for k, v in res.items():
    print(k, v["total"], v["types"], v.get("touching", ""))
