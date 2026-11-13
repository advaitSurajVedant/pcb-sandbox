import json, importlib.util
from pathlib import Path
R = Path("runs/builder/e520/job")
sp = importlib.util.spec_from_file_location("au", "tools/autopsy.py")
au = importlib.util.module_from_spec(sp)
sp.loader.exec_module(au)
out = []
for arm in ("plain", "dfr"):
    for s in (0, 1, 2):
        wd = R / "work" / ("s%d-%s" % (s, arm))
        j = {}
        for ln in (wd / "log.txt").read_text().splitlines():
            if ln.startswith('{"router"'):
                j = json.loads(ln)
        r = au.autopsy(str(wd / "routed.kicad_pcb"), str(wd / "bare.kicad_pcb"), None)
        out.append(dict(arm=arm, seed=s, opens=r["opens"],
                        leg=j.get("legalize", {}).get("deleted"),
                        fb=j.get("fallback", {}).get("cleanup", {}).get("deleted"),
                        dang=j.get("dangling", {}).get("deleted"),
                        keys=sorted(r.keys()), j=sorted(j.keys())))
json.dump(out, open(R / "reader.json", "w"))
for o in out:
    print({k: v for k, v in o.items() if k not in ("keys", "j")})
print(out[0]["keys"], out[0]["j"])
