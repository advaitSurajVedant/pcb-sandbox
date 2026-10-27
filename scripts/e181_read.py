"""E181 read: score the routed board of every board dir under an arm dir, under the board's own rules.
usage: uv run python scripts/e181_read.py [arm_dir]   (default runs/e143/e181-e181p)
Per board: open, by cause, shorts, rule errors by type, Freerouting end time vs budget.
Out: runs/builder/e181/read_<arm>.json"""
import json, os, shutil, sys
os.chdir("/home/advait/pcb-sandbox")
sys.path.insert(0, "."); sys.path.insert(0, "tools")
from eval import metrics
import autopsy as A

arm = (sys.argv[1] if len(sys.argv) > 1 else "runs/e143/e181-e181p").rstrip("/")
name = os.path.basename(arm)
out = {}
for b in sorted(os.listdir(arm)):
    d = os.path.join(arm, b)
    r = d + "/routed.kicad_pcb"
    if not b.startswith("pcbench__") or not os.path.isdir(d):
        continue
    key = b[9:]
    if not os.path.exists(r):
        out[key] = dict(error="no routed.kicad_pcb"); continue
    w = "runs/builder/e181/read_work/%s/%s" % (name, b); os.makedirs(w, exist_ok=True)
    src = d + "/rules-in" if os.path.isdir(d + "/rules-in") else "runs/structure-freeze/dev-v2-rs2/" + b
    for f in os.listdir(src):
        if f.startswith("input."):
            shutil.copy(os.path.join(src, f), os.path.join(w, f))
            if not f.endswith(".kicad_pcb"):
                shutil.copy(os.path.join(src, f), os.path.join(w, "routed." + f.split("input.", 1)[1]))
    if os.path.exists(d + "/input.kicad_pcb"):
        shutil.copy(d + "/input.kicad_pcb", w + "/input.kicad_pcb")
    shutil.copy(r, w + "/routed.kicad_pcb")
    v = {}
    try:
        lg = json.load(open(d + "/log.json"))
        v["fr_end_s"] = lg.get("fallback_start_s"); v["budget_s"] = lg.get("budget_s"); v["total_s"] = lg.get("total_s")
    except Exception:
        pass
    try:
        o = metrics.tiers(w + "/input.kicad_pcb", w + "/routed.kicad_pcb", runtime_s=None)
        v["shorts"] = o["T1_shorts"]; v["T2"] = o["T2_legal_completion"]; v["drc"] = o["T3_drc_errors"]
        v["rule_errs"] = o.get("detail", {}).get("error_types")
        a = A.autopsy(w + "/routed.kicad_pcb", w + "/input.kicad_pcb", crossings_budget=0.1)
        v["open"] = a["opens"]; v["causes"] = a["classes"]
    except Exception as e:
        v["error"] = str(e)[:150]
    out[key] = v
    print(key[:24], json.dumps(v, default=str)[:300], flush=True)
os.makedirs("runs/builder/e181", exist_ok=True)
json.dump(out, open("runs/builder/e181/read_%s.json" % name, "w"), indent=1, default=str)
