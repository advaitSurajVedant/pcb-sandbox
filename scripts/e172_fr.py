import glob, os, json, subprocess, sys, importlib.util
spec = importlib.util.spec_from_file_location("autopsy", "tools/autopsy.py")
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
keys = {"Balthazar": "bal", "NunchukRF": "nun", "ponchoedu": "pon", "pwm-2420": "pwm"}
out = {}
runs = ["e13-c1", "e13-c2", "e13-c3", "e11-r1", "e11-r2", "e11-r3"]
for k in keys:
    for r in runs:
        g = glob.glob(f"runs/eval/fr-keepout@v40-{r}/dev-v2-rs2/*{k}*/s0")
        if not g: continue
        s = g[0]
        row = {}
        for name, f in [("final", "routed.kicad_pcb"), ("fr_board", "fr-work/board.kicad_pcb")]:
            fp = os.path.join(s, f)
            if not os.path.exists(fp): row[name] = "missing"; continue
            try:
                a = m.autopsy(fp, os.path.join(s, "input.kicad_pcb"))
                row[name] = {"conn": a.get("connections"), "done": a.get("done"), "live": a.get("live")}
            except Exception as e:
                row[name] = "err " + str(e)[:80]
        out[f"{k}/{r}"] = row
        print(k, r, row, flush=True)
json.dump(out, open("runs/builder/e172_fr.json", "w"), indent=1)
