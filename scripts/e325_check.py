import sys, json, subprocess
sys.path.insert(0, ".")
from eval import kicad_py
import pcbnew
D = "runs/builder/e325/"
inp = "runs/structure-freeze/dev-v2-rs2/pcbench__Aleste-520EX_aleste/input.kicad_pcb"
import os
if not os.path.exists(inp):
    inp = "runs/builder/e322/T/input.kicad_pcb"
kept = json.load(open("runs/builder/e322_s3/kept.json"))["segments"]
mm = lambda v: round(pcbnew.ToMM(v), 3)
def count(path, tag):
    b = pcbnew.LoadBoard(path)
    tr = [(t.GetNetname(), b.GetLayerName(t.GetLayer()), (mm(t.GetStart().x), mm(t.GetStart().y)), (mm(t.GetEnd().x), mm(t.GetEnd().y))) for t in b.GetTracks() if t.GetClass() == "PCB_TRACK"]
    once = twice = miss = 0
    for e in kept:
        a, bb = tuple(e["a"]), tuple(e["b"])
        n = 0
        for (nn, ly, s, en) in tr:
            if nn == e["net"] and ly == e["layer"]:
                for p, q in ((s, en), (en, s)):
                    if abs(p[0]-a[0]) < .0015 and abs(p[1]-a[1]) < .0015 and abs(q[0]-bb[0]) < .0015 and abs(q[1]-bb[1]) < .0015:
                        n += 1; break
        if n == 0: miss += 1
        elif n == 1: once += 1
        else: twice += 1
    r = dict(stage=tag, tracks=len(tr), once=once, multi=twice, missing=miss)
    print(json.dumps(r)); return r
res = kicad_py.run("import-ses", inp, D + "out.ses", D + "imp.kicad_pcb")
print({k: v for k, v in res.items()})
count(D + "imp.kicad_pcb", "import")
subprocess.run([sys.executable,"-m", "router.fr_keepout.trunk_fix", "merge", D + "imp.kicad_pcb", "runs/builder/e322_s3/kept.json"])
count(D + "imp.kicad_pcb", "merge")
if len(sys.argv) > 1:
    import shutil
    from router.fr_keepout import legalize
    shutil.copyfile(inp, D + "input.kicad_pcb")
    for ext in (".kicad_pro", ".kicad_dru"):
        p = inp.replace(".kicad_pcb", ext)
        if os.path.exists(p): shutil.copyfile(p, D + "input" + ext)
    r = legalize.legalize(D + "imp.kicad_pcb", D + "input.kicad_pcb")
    r.pop("spots", None); print(json.dumps(r)[:300])
    count(D + "imp.kicad_pcb", "legalize")
