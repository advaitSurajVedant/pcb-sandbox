import glob, os, json, importlib.util
spec = importlib.util.spec_from_file_location("autopsy", "tools/autopsy.py")
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
for k in ["Balthazar", "NunchukRF", "ponchoedu", "pwm-2420"]:
    s = glob.glob(f"runs/eval/fr-keepout@v40-e13-c3/dev-v2-rs2/*{k}*/s0")[0]
    for f in sorted(glob.glob(s + "/fr-work/p2-out-*.kicad_pcb")):
        a = m.autopsy(f, s + "/input.kicad_pcb")["live"]
        print(k, os.path.basename(f), a["done"], a["live"], a["dead"], a["connections"], flush=True)
