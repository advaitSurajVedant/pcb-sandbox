import os, sys, time, shutil
sys.path.insert(0, os.getcwd())
from eval import metrics
A = "runs/eval/fr-keepout@v54-e14-c1/dev-v2-rs2/pcbench__Aleste-520EX_aleste/s0/e182_arms"
tmp = os.environ.get("TMPDIR", "/tmp") + "/e189t"
os.makedirs(tmp, exist_ok=True)
for arm in ("v40", "plan"):
    d = f"{A}/{arm}"
    for f in os.listdir(d):
        if f.startswith("input.") and os.path.isfile(f"{d}/{f}"):
            shutil.copyfile(f"{d}/{f}", f"{tmp}/{f}")
            if not f.endswith(".kicad_pcb"):
                shutil.copyfile(f"{d}/{f}", f"{tmp}/routed." + f.split("input.", 1)[1])
    shutil.copyfile(f"{d}/routed.kicad_pcb", f"{tmp}/routed.kicad_pcb")
    t = time.time()
    o = metrics.tiers(f"{tmp}/input.kicad_pcb", f"{tmp}/routed.kicad_pcb", runtime_s=None)
    print(arm, round(time.time() - t, 1), o.get("T1_shorts"), o.get("T2_legal_completion"), o.get("T3_drc_errors"), flush=True)
