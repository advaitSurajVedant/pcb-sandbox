"""E181: score each saved board of the 4 under the boards' own rules (scorer tiers + autopsy causes)."""
import glob, json, shutil, sys, os
sys.path.insert(0, "."); sys.path.insert(0, "tools")
from eval import metrics
import autopsy as A
R = "runs/e143/e176-e161"; S = "runs/structure-freeze/dev-v2-rs2"
E = "runs/eval/fr-keepout@v40-e13-c1/dev-v2-rs2"
out = {}
for b in sorted(os.listdir(R)):
    if not b.startswith("pcbench__"): continue
    arms = {"rerun": R + "/" + b + "/routed.kicad_pcb", "plan_old": R + "/" + b + "/e161-plan/routed.kicad_pcb",
            "v40_ref": E + "/" + b + "/s0/routed.kicad_pcb"}
    for a, p in arms.items():
        if not os.path.exists(p): continue
        d = "runs/builder/e181/" + b + "/" + a; os.makedirs(d, exist_ok=True)
        for x in glob.glob(S + "/" + b + "/input.*"):
            if x.endswith(".kicad_pcb"): shutil.copy(x, d + "/input.kicad_pcb"); continue
            ext = x.split("input.", 1)[1]
            shutil.copy(x, d + "/input." + ext); shutil.copy(x, d + "/routed." + ext)
        shutil.copy(p, d + "/routed.kicad_pcb")
        try:
            o = metrics.tiers(d + "/input.kicad_pcb", d + "/routed.kicad_pcb", runtime_s=None)
            dt = o.get("detail", {})
            r = A.autopsy(d + "/routed.kicad_pcb", d + "/input.kicad_pcb", crossings_budget=0.1)
            v = dict(T1=o["T1_shorts"], T3=o["T3_drc_errors"], errs=dt.get("error_types"), opens=r["opens"], classes=r["classes"], T2=o["T2_legal_completion"])
        except Exception as e:
            v = dict(error=str(e)[:150])
        out[b[9:25] + "/" + a] = v
        print(b[9:25], a, json.dumps(v, default=str)[:260], flush=True)
json.dump(out, open("runs/builder/e181/arms.json", "w"), indent=1, default=str)
