import json, sys, math
from collections import Counter
from pathlib import Path
ROOT = Path("/home/advait/pcb-sandbox"); sys.path.insert(0, str(ROOT))
from eval import drc, metrics, sexpr, geom
C = ROOT / "runs/builder/e485/C"; S = C / "stages"


def items(p):
    t = sexpr.parse_file(p)
    return {geom.uuid_of(c): c for c in geom.copper(t) if geom.uuid_of(c)}


a = items(S / "01-import.kicad_pcb"); b = items(S / "02-legalize.kicad_pcb")
gone = set(a) - set(b)
r = drc.run(S / "01-import.kicad_pcb", rules_from=C / "input.kicad_pcb", severity_overrides=metrics.POLICY,
            return_report=True)["report"]
rows = []; kkgone = set()
for v in r.get("violations") or []:
    its = v.get("items") or []
    hit = [i for i in its if i.get("uuid") in gone]
    if any("KK" in (i.get("description") or "") for i in hit):
        rows.append(dict(type=v["type"], items=[(i.get("description") or "")[:60] + ("*" if i.get("uuid") in gone else "") for i in its]))
        kkgone |= {i["uuid"] for i in hit if "KK" in (i.get("description") or "")}


def ln(c):
    s, e = geom.xy(c, "start"), geom.xy(c, "end")
    return math.hypot(s[0] - e[0], s[1] - e[1]) if s and e else 0


print("KK items removed by violation:", len(kkgone), "mm", round(sum(ln(a[u]) for u in kkgone if sexpr.head(a[u]) == "segment"), 1))
print(Counter(x["type"] for x in rows))
(ROOT / "runs/builder/e487").mkdir(parents=True, exist_ok=True)
(ROOT / "runs/builder/e487/s1_legalize_loss.json").write_text(json.dumps(rows, indent=1))
for x in rows[:6]:
    print(x["type"], x["items"])
