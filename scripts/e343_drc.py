"""E343: kicad-cli DRC clearance counts on laid boards. python3 scripts/e343_drc.py -> runs/builder/e343/drc.txt"""
import subprocess, json, os, sys, collections
W = "runs/builder/e343/work/"
boards = ["kitspace_Control_20Board", "srambo_1_srambo_1", "Aleste-520EX_aleste"]
import glob
boards += [os.path.basename(p) for p in glob.glob(W + "*karabas*")]
out = []
for b in boards:
    res = {}
    for arm in ("input", "R0", "R", "S0", "S"):
        d = W + b + "/" + ("R" if arm == "input" else arm)
        f = d + ("/input.kicad_pcb" if arm == "input" else "/lay.kicad_pcb")
        js = os.environ["TMPDIR"] + "/drc.json"
        subprocess.run(["tools/kicad-cli", "pcb", "drc", "--format", "json", "--severity-error", "-o", js, f], capture_output=True, timeout=300)
        try:
            v = json.load(open(js))["violations"]
            c = collections.Counter(x["type"] for x in v)
            res[arm] = dict(clearance=c.get("clearance", 0), shorting=c.get("shorting_items", 0), total=len(v))
        except Exception as e:
            res[arm] = str(e)[:40]
    out.append(b + " " + json.dumps(res))
open("runs/builder/e343/drc.txt", "w").write("\n".join(out) + "\n")
print("\n".join(out))
