"""E096: KiCad DRC on stored core / import snapshots, errors by rule type. usage: e096_drc.py [boards...]"""
import json, os, subprocess, sys, collections
ROOT = "/home/advait/pcb-sandbox"
R = ROOT + "/runs/builder/e077/e092run"
O = ROOT + "/runs/builder/e096"
os.makedirs(O, exist_ok=True)
out = {}
for b in sys.argv[1:] or ["kitspace_120-channel-test-board", "bobc_matrix_clock"]:
    for tag, rel in [("core", "arm3/core.kicad_pcb"), ("import", "arm3/stages/01-import.kicad_pcb"), ("input", "arm3/input.kicad_pcb")]:
        f = f"{R}/{b}/{rel}"
        if not os.path.exists(f):
            continue
        o = f"{O}/{b}-{tag}.json"
        subprocess.run([ROOT + "/tools/kicad-cli", "pcb", "drc", "--format", "json", "--severity-error", "--output", o, f],
                       capture_output=True, text=True, timeout=500)
        d = json.load(open(o))
        out[f"{b}:{tag}"] = dict(collections.Counter(v["type"] for v in d["violations"]))
print(json.dumps(out)[:1800])
json.dump(out, open(O + "/drc_by_rule.json", "w"), indent=1)
