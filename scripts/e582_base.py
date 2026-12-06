"""E582 step 2: base rate. Of the stm32 nets we routed, how many did the designer run at 0.25-0.3 mm?"""
import json, re, collections
from pathlib import Path
R = Path("runs/e580/out/r1/newer-motor-controllers_stm32f407riser/routed.kicad_pcb").read_text()
D = Path("runs/fixtures/newer-motor-controllers_stm32f407riser/raw.kicad_pcb").read_text()
walled = {w["net"] for w in json.load(open("runs/e582/walls.json"))}

def nets(txt):
    return {int(m[0]): m[1] for m in re.findall(r"\(net (\d+) \"?([^\")]*)\"?\)", txt)}

def widths(txt):
    nm = nets(txt)
    out = collections.defaultdict(collections.Counter)
    for m in re.finditer(r"\(segment\b[^()]*(?:\([^()]*\)[^()]*)*\)", txt):
        s = m.group(0)
        w = re.search(r"\(width ([\d.]+)\)", s)
        n = re.search(r"\(net (\d+)\)", s)
        if w and n:
            out[nm.get(int(n.group(1)), "?")][round(float(w.group(1)), 3)] += 1
    return out

wo, wd = widths(R), widths(D)
rows = []
for n in set(wo) | set(wd):
    if not n:
        continue
    dm = max(wd[n], key=wd[n].get) if wd[n] else None
    om = max(wo[n], key=wo[n].get) if wo[n] else None
    rows.append((n, n in walled, om, dm))
routed = [r for r in rows if not r[1] and r[3] is not None]
thin = [r for r in routed if r[3] <= 0.3]
print(json.dumps({"nets_with_our_copper_or_designer": len(rows), "walled_nets": len(walled),
                  "routed_nonwalled_with_designer_copper": len(routed), "of_them_designer_<=0.3": len(thin),
                  "our_modal_width_on_thin": dict(collections.Counter(r[2] for r in thin)),
                  "our_modal_width_all_routed": dict(collections.Counter(r[2] for r in routed))}))
Path("runs/e582/base_rate.json").write_text(json.dumps(rows, indent=1))
