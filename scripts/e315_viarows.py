"""E315 step 4: designer's Aleste via rows per bundle. Which of E314's open bus nets each bundle holds.
Run: uv run python scripts/e315_viarows.py   (writes runs/builder/e315/viarows.json, prints a summary)"""
import importlib.util, json, math
from pathlib import Path

spec = importlib.util.spec_from_file_location("autopsy", "tools/autopsy.py")
A = importlib.util.module_from_spec(spec); spec.loader.exec_module(A)

INP = "runs/eval/fr-keepout@v40-e14-c2/dev-v2-rs2/pcbench__Aleste-520EX_aleste/s0/input.kicad_pcb"
DES = "runs/fixtures/Aleste-520EX_aleste/raw.kicad_pcb"
AUT = "runs/autopsy/fr-keepout@v40-e14-c2/dev-v2-rs2/pcbench__Aleste-520EX_aleste.json"

bi = A.parse_board(Path(INP)); d = A.parse_board(Path(DES))
found = A.find_bundles(bi, INP, A.ratsnest(bi, max_pads=5000))
a = json.load(open(AUT))
bus = set(n for b in a["via_plan"]["bundle_report"]["list"] for n in b["nets"])
openbus = {o["net"] for o in a["list"] if o["net"] in bus and o["class"] in ("via", "wires")}
vias = {}
for v in d["vias"]:
    vias.setdefault(d["nets"][v[4]], []).append(v)
segs = {}
for s in d["segs"] if "segs" in d else []:
    pass
try:
    by = A._segs_by_net(d)
except Exception:
    by = {}


def rows(vs):
    """greedy: a row = >=3 vias within 2 mm of a line through two of them; returns (n_rows, pitches)"""
    left = list(range(len(vs))); out = []
    while len(left) >= 3:
        best = None
        for i in left:
            for j in left:
                if i >= j: continue
                (x1, y1), (x2, y2) = vs[i][:2], vs[j][:2]
                L = math.hypot(x2 - x1, y2 - y1)
                if L < 1e-6: continue
                m = [k for k in left if abs((x2 - x1) * (y1 - vs[k][1]) - (x1 - vs[k][0]) * (y2 - y1)) / L <= 2.0]
                if best is None or len(m) > len(best): best = m
        if not best or len(best) < 3: break
        t = sorted(best, key=lambda k: vs[k][0] + 1e-3 * vs[k][1])
        pts = [vs[k][:2] for k in t]
        gaps = [math.hypot(pts[k+1][0]-pts[k][0], pts[k+1][1]-pts[k][1]) for k in range(len(pts)-1)]
        out.append((len(best), round(sorted(gaps)[len(gaps)//2], 2)))
        left = [k for k in left if k not in best]
    return out


res = []
for b in found:
    nets = b["nets"]
    vs = [v for n in nets for v in vias.get(n, [])]
    lay = set()
    for n in nets:
        for s in by.get(n, []):
            try: lay.add(s[5])
            except Exception: pass
    r = rows(vs)
    res.append(dict(a=b["a"], b=b["b"], wires=b["wires"], layers=sorted(map(str, lay)), vias=len(vs),
                    nets_with_via=sum(1 for n in nets if vias.get(n)), rows=len(r), row_vias=sum(x[0] for x in r),
                    pitch_mm=[x[1] for x in r][:6], open_bus=sum(1 for n in nets if n in openbus)))
res.sort(key=lambda x: -x["open_bus"])
Path("runs/builder/e315").mkdir(parents=True, exist_ok=True)
json.dump(res, open("runs/builder/e315/viarows.json", "w"), indent=0)
t = lambda k: sum(x[k] for x in res)
print(json.dumps(dict(bundles=len(res), wires=t("wires"), vias=t("vias"), rows=t("rows"), row_vias=t("row_vias"),
      open_bus_covered=t("open_bus"), n_open_bus=len(openbus), bundles_with_rows=sum(1 for x in res if x["rows"]))))
for x in res[:6]:
    print(x["a"], x["b"], x["wires"], x["vias"], x["rows"], x["pitch_mm"][:3], x["open_bus"])
