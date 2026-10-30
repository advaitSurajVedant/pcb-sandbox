import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EV = ROOT / "runs/eval/fr-keepout@v40-e14-c2/dev-v2-rs2"
rows = json.load(open(EV / "summary.json"))["rows"]
out = []
first = True
for r in rows:
    b = r["board"]
    d = json.load(open(ROOT / "runs/builder/e225/survey" / b / "bundles.json"))
    if first:
        print([k for k in d if k != "list"])
        first = False
    t = r["tiers"]
    out.append(dict(board=b, clean=bool(t.get("clean_pass")), bundles=d.get("bundles"), wires=d.get("wires"),
                    ours_mm=d.get("ours_mm"), des_mm=d.get("designer_mm"), vias=d.get("ours_vias"),
                    rt=r["runtime_s"], keys=None))
out.sort(key=lambda x: -(x["des_mm"] or 0))
for x in out[:20]:
    print(x["board"][9:40], x["clean"], x["bundles"], x["wires"], x["ours_mm"], x["des_mm"], int(x["rt"]))
json.dump(out, open(ROOT / "runs/builder/e225/survey.json", "w"), indent=1)
