"""pcb-zqq3 PART 2 compare: ON final vs OFF (Referee runs); writes part2.md. Prints <=12 lines."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
P2 = ROOT / "runs/builder/grouping-model/step6/p2"
E = ROOT / "runs/eval"
off = {}
for i in (1, 2, 3):
    for ln in open(E / ("fr-keepout@v34-e9-r%d/dev-v2-rs/results.jsonl" % i)):
        j = json.loads(ln)
        off.setdefault("dev-" + j["board"].removeprefix("pcbench__"), []).append(j)
for i in (1, 2):
    for ln in open(E / ("joint-search-v5-place-v2-rs-e9-pin34-r%d/place-v2-rs/rows.jsonl" % i)):
        j = json.loads(ln)
        off.setdefault("pl-" + j["board"], []).append(j)
off["LiPoSensor"] = off.pop("pl-LiPoSensor_lipo_sensor")
rows = ["| board | ON [shorts,opens,drc] after fallback | bundle_order | total s | OFF Referee: clean / opens / T3 |", "|---|---|---|---|---|"]
for d in sorted(P2.iterdir()):
    if not d.is_dir():
        continue
    j = json.loads([x for x in open(d / "out.json") if x.startswith("{")][-1])
    fb = j["fallback"]
    o = ["%s/%s/%s" % (r["tiers"].get("clean_pass"), r["tiers"]["detail"].get("unconnected_legal"), r["tiers"].get("T3_drc_errors"))
         for r in off.get(d.name, [])]
    rows.append("| %s | %s | %s | %s | %s |" % (d.name, fb["after"], fb.get("bundle_order"), j["total_s"], "; ".join(o)))
(P2.parent / "part2.md").write_text("\n".join(rows) + "\n")
print("\n".join(rows))
