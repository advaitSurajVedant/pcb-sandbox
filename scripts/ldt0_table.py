import json
from pathlib import Path

R = Path("runs/builder/pcb-ldt0/step6")
rows = [json.loads(l) for l in open(R / "rows_suite.jsonl")]
keys = ["open_spaces", "side_by_side", "wasted_mm2", "via_spots", "bundle_breaks"]
lines = ["# pcb-ldt0 step 7: same_part ON vs v34 e10 r1 (informational, builder numbers)", "",
         "| board | ON clean | opens | err | v34 clean | opens | err | " + " | ".join(keys) + " |", "|" + "---|" * (7 + len(keys)) + ""]
for r in rows:
    s = r["ratio"] or {}
    lines.append(f"| {r['board'][8:]} | {r['clean']} | {r['opens']} | {r['T3']} | {r['v34_clean']} | {r['v34_opens']} | {r['v34_T3']} | "
                 + " | ".join("-" if s.get(k) is None else f"{s[k]:.3f}" for k in keys) + " |")
mean = {k: [r["ratio"][k] for r in rows if (r["ratio"] or {}).get(k) is not None] for k in keys}
lines += ["", "Mean ratio over boards (ON): " + ", ".join(f"{k} {sum(v)/len(v):.3f}" for k, v in mean.items())]
(R / "step7.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines[:3] + lines[4:]))
