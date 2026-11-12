import json, importlib.util
from pathlib import Path
R = Path("runs/builder/e517/s2")
sp = importlib.util.spec_from_file_location("au", "tools/autopsy.py")
au = importlib.util.module_from_spec(sp)
sp.loader.exec_module(au)
out = []
for arm in ("plain", "rings", "dfr"):
    for s in (0, 1, 2):
        wd = R / "work" / ("s%d-%s" % (s, arm))
        j = None
        for ln in (wd / "log.txt").read_text().splitlines():
            if ln.startswith('{"router"'):
                j = json.loads(ln)
        r = au.autopsy(str(wd / "routed.kicad_pcb"), str(wd / "bare.kicad_pcb"), None)
        row = dict(arm=arm, seed=s, opens=r["opens"], classes=r["classes"], vias=r["vias"]["ours"],
                   leg=j["legalize"]["deleted"], starved=j["starved"]["deleted"],
                   fb_clean=j.get("fallback", {}).get("cleanup", {}).get("deleted"),
                   dangling=j["dangling"]["deleted"], keys=sorted(r.keys()))
        out.append(row)
        print(json.dumps({k: v for k, v in row.items() if k != "keys"}))
json.dump(out, open(R.parent / "reader.json", "w"))
print(out[0]["keys"])
