"""pcb-0suz part C: unconnected items in routed_drc.json of stored P-side runs for two boards, plus the end of
fr-work/freerouting.log. Writes runs/builder/fr-clearance-trial/partc.txt (prints 14 lines)."""
import json
import pathlib
import re

R = pathlib.Path(__file__).resolve().parents[1]
RUNS = ["placement-v4-place-v1-p1", "placement-v4-place-v1-p1-aa2", "placement-v4-place-v1-p1-aa3",
        "joint-search-v2-place-v1-p1", "joint-search-v2-place-v1-p1-rr"]
lines = []
for b in ("RX5808_diversityModule", "74Logic_SA_ADC_SA-ADC"):
    for r in RUNS:
        d = R / "runs/eval" / r / "place-v1" / b
        try:
            u = json.loads((d / "routed_drc.json").read_text()).get("unconnected_items") or []
        except Exception as e:  # noqa: BLE001
            lines.append(f"{b[:8]} {r}: no routed_drc ({e.__class__.__name__})")
            continue
        its = ["; ".join(f"{i['description'][:44]} @({i['pos']['x']:.2f},{i['pos']['y']:.2f})" for i in x["items"]) for x in u]
        log = ""
        fl = d / "fr-work/freerouting.log"
        if fl.exists():
            t = fl.read_text(errors="replace")
            m = re.findall(r"unrouted[^\n]{0,60}", t)
            log = (m[-1] if m else "") + " | " + t.strip().splitlines()[-1][:90]
        lines.append(f"{b[:8]} {r.replace('-place-v1', '')}: {len(u)} open: {' || '.join(its)} :: {log}")
(R / "runs/builder/fr-clearance-trial/partc.txt").write_text("\n".join(lines) + "\n")
print("\n".join(lines)[:3500])
