import json, re, importlib.util
from pathlib import Path
R = Path("runs/builder/e517/s2")
sp = importlib.util.spec_from_file_location("au", "tools/autopsy.py")
au = importlib.util.module_from_spec(sp)
sp.loader.exec_module(au)
# fixed nets = nets carrying tracks in the dfr input
txt = (R / "work/s0-dfr/input.kicad_pcb").read_text()
nets = {m.group(1): m.group(2) for m in re.finditer(r'^\t\(net (\d+) "([^"]*)"\)', txt, re.M)}
fixed = set()
for m in re.finditer(r'^\t\((?:segment|via)\n(?:\t\t[^\n]*\n)*?\t\t\(net (\d+)\)', txt, re.M):
    fixed.add(nets.get(m.group(1)))
fixed.discard(None)
res = []
for arm in ("plain", "rings", "dfr"):
    for s in (0, 1, 2):
        wd = R / "work" / ("s%d-%s" % (s, arm))
        r = au.autopsy(str(wd / "routed.kicad_pcb"), str(wd / "bare.kicad_pcb"), None)
        L = r["list"]
        if s == 0 and arm == "plain":
            print(json.dumps(L[0])[:300])
        def nm(o):
            return o.get("net") or o.get("net_name") or ""
        inf = [nm(o) for o in L if nm(o) in fixed]
        oth = [nm(o) for o in L if nm(o) not in fixed]
        res.append(dict(arm=arm, seed=s, opens=len(L), fixed=len(inf), other=len(oth), fixed_nets=inf, other_nets=oth))
        print(arm, s, len(L), "fixed", len(inf), "other", len(oth), sorted(set(inf)))
json.dump(res, open(R.parent / "split.json", "w"))
print(len(fixed), "fixed nets")
