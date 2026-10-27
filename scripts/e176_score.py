"""E176: score each routed board of the job with the scorer tiers + autopsy; one line per board."""
import glob, json, shutil, sys, os
sys.path.insert(0, "."); sys.path.insert(0, "tools")
from eval import metrics
import autopsy as A
root = "runs/e143/e176-e161"
S = "runs/structure-freeze/dev-v2-rs2"
out = {}
for b in sorted(os.listdir(root)):
    if not b.startswith("pcbench__"): continue
    d = f"runs/builder/e176/{b}"
    os.makedirs(d, exist_ok=True)
    for x in glob.glob(f"{S}/{b}/input.*"):
        if not x.endswith(".kicad_pcb"):
            ext = x.split("input.", 1)[1]
            shutil.copy(x, f"{d}/input.{ext}"); shutil.copy(x, f"{d}/routed.{ext}")
    shutil.copy(f"{S}/{b}/input.kicad_pcb", f"{d}/input.kicad_pcb")
    shutil.copy(f"{root}/{b}/routed.kicad_pcb", f"{d}/routed.kicad_pcb")
    o = metrics.tiers(f"{d}/input.kicad_pcb", f"{d}/routed.kicad_pcb", runtime_s=None)
    dt = o.get("detail", {})
    r = A.autopsy(f"{d}/routed.kicad_pcb", f"{d}/input.kicad_pcb", crossings_budget=0.1)
    out[b[9:]] = dict(T1=o["T1_shorts"], T2=o["T2_legal_completion"], T3=o["T3_drc_errors"], clean=o["clean_pass"],
                      errs=dt.get("error_types"), opens=r["opens"], classes=r["classes"])
    print(b[9:30], json.dumps(out[b[9:]], default=str)[:400])
json.dump(out, open("runs/builder/e176/score.json", "w"), indent=1, default=str)
