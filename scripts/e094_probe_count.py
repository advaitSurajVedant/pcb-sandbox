"""E094 step 1: autopsy both imported boards; open connections split power (GND/VCC/+-12V/AGND/AVCC) vs signal."""
import json, os, subprocess, sys
D = "runs/builder/e094"
INP = "runs/eval/fr-keepout@v48-e12-r1/dev-v2-rs2/pcbench__Aleste-520EX_aleste/s0/input.kicad_pcb"
power = set(json.load(open(f"{D}/pw.json")))
power |= {p.strip('"') for p in power}
for n in ("full", "sigr"):
    r = subprocess.run(["uv", "run", "python", "tools/autopsy.py", "board", f"{D}/{n}.kicad_pcb", "--input", INP,
                        "--json", f"{D}/{n}.json"], capture_output=True, text=True)
    d = json.load(open(f"{D}/{n}.json"))
    print(n, "keys", list(d)[:12])
    items = None
    for k, v in d.items():
        if isinstance(v, list) and v and isinstance(v[0], dict):
            items = (k, v)
            break
    if items:
        k, v = items
        print(" list", k, len(v), "fields", list(v[0])[:10])
        nm = [x.get("net") or x.get("net_name") or "" for x in v]
        pw = sum(1 for x in nm if x.strip('"') in power)
        print(" open", len(v), "power", pw, "signal", len(v) - pw)
    else:
        print(r.stdout[-400:])
