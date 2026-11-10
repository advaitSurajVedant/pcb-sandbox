import subprocess, json
out = {}
for a in "APO":
    d = f"runs/builder/e492/{a}"
    for s in ["03-reroute", "05-stitch", "06-fallback", "09-retry", "11-last_pass"]:
        r = subprocess.run(["uv","run","python","tools/autopsy.py","partial",f"{d}/stages/{s}.kicad_pcb","--input",f"{d}/input.kicad_pcb"],capture_output=True,text=True)
        try:
            j = json.loads(r.stdout.strip().splitlines()[-1]); out[f"{a}/{s}"] = [j["connections"]-j["done"], j["live"], j["dead"]]
        except Exception as e: out[f"{a}/{s}"] = "err"
json.dump(out, open("runs/builder/e492/snap.json","w"))
for k,v in out.items(): print(k,v)
