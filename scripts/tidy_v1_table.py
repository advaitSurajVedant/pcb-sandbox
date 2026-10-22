import json
from pathlib import Path
d = Path("runs/builder/tidy-small-v1/step4")
rows = json.loads((d / "score.json").read_text())
K = ("m1_vias", "m3_bends_per_10mm", "m2_detour", "m5_side_by_side", "m6_bundles")
L = ["# tidy-small-v1 step 4/6 ON run (informational, builder numbers)", "",
     "Cells: designer / OFF(v37 e10 r1) / ON. Kept pass from run.log 'via-price-second:' lines (old gate: raw DRC errors must be 0).", "",
     "| board | clean OFF x3 | clean ON | " + " | ".join(K) + " | kept |", "|" + "---|" * (len(K) + 4)]
for r in rows:
    b = r["board"]
    lg = (d / "on" / b / "run.log").read_text(errors="replace")
    i = lg.rfind("via-price-second:")
    j = json.loads(lg[i + 17:].splitlines()[0]) if i >= 0 else {}
    kept = j.get("kept") or j.get("skipped", "?")
    c = " | ".join("%s / %s / %s" % (r[k]["des"], r[k]["off"], r[k]["on"]) if k in r else "-" for k in K)
    L.append("| %s | %s | %s | %s | %s |" % (b, sum(r["off_clean"]), r["on_clean"], c, kept))
(d / "table.md").write_text("\n".join(L) + "\n")
