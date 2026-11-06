import json,subprocess,sys,collections
b="karabas-nano_karabas-nano-revB"
d=f"runs/builder/e394/s2/work/{b}"
for f in ("bundles-"+b,):
    j=json.load(open(f"runs/builder/e394/s2/{f}.json"))
    print({k:v for k,v in j.items() if not isinstance(v,(list,dict))} if isinstance(j,dict) else len(j))
    if isinstance(j,dict): print([k for k in j][:15]); print({k:v for k,v in j.items() if isinstance(v,dict)} .__repr__()[:400])
out=subprocess.run(["uv","run","python","tools/autopsy.py","board",f"{d}/routed.kicad_pcb","--input",f"{d}/input.kicad_pcb","--json","runs/builder/e394/s2/autopsy-karabas.json"],capture_output=True,text=True)
print(out.stdout[-600:],out.stderr[-300:])
