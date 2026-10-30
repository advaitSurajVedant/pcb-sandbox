"""E225 step 1 report: table per board and arm -> runs/builder/e225/step1.md, bundles.jsonl"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
W = ROOT / "runs/builder/e225"
BOARDS = ["kitspace_Control_20Board", "tiny-8088_Computer", "srambo_1_srambo_1", "kitspace_ss_relay",
          "wavegen_waveform-generator", "74Logic_SA_ADC_SA-ADC", "Thremal-Printer_thermal_printer"]
L = ["| board | arm | clean (no new DRC type, 0 opens) | opens | DRC viol (base) | bundles | ours mm (all bundle wires) | kept side-by-side mm | designer mm | score | vias in rows | s |",
     "|---|---|---|---|---|---|---|---|---|---|---|---|"]
tot = dict(base=0.0, A=0.0, F=0.0, des=0.0)
okb = dict(A=True, F=True)
for s in BOARDS:
    b = "pcbench__" + s
    base = json.load(open(W / b / "base/base.json"))
    ev = [json.loads(x) for x in open(ROOT / "runs/eval/fr-keepout@v40-e14-c2/dev-v2-rs2/results.jsonl") if b in x]
    rt = ev[0]["runtime_s"] if ev else None
    L.append(f"| {s} | v40 | yes | 0 | {base['drc_viol']} | {base['bundles']} | {base['ours_mm']} | {base['kept_mm']} | {base['designer_mm']} | {base['score']} | {base['ours_vias_grouped']} | {rt} |")
    tot["base"] += base["kept_mm"]
    tot["des"] += base["designer_mm"]
    for arm in "AF":
        f = W / b / arm / "run.json"
        if not f.exists():
            L.append(f"| {s} | {arm} | not run yet | | | | | | | | | |")
            okb[arm] = False
            tot[arm] += base["kept_mm"]
            continue
        r = json.load(open(f))
        opens = r.get("opens")
        clean = (opens == 0 and r.get("drc_viol", 99) <= base["drc_viol"])
        if not clean:
            okb[arm] = False
        L.append(f"| {s} | {arm} | {'yes' if clean else 'NO'} | {opens} | {r.get('drc_viol')} ({base['drc_viol']}) | {r.get('bundles')} | {r.get('ours_mm')} | {r.get('kept_mm')} | {r.get('designer_mm')} | {r.get('score')} | {r.get('ours_vias_grouped')} | {r.get('total_s')} |")
        tot[arm] += r.get("kept_mm") or 0
# per-bundle outcomes (arm A) -> bundles.jsonl
n = 0
with open(W / "bundles.jsonl", "w") as o:
    for s in BOARDS:
        f = W / ("pcbench__" + s) / "A/bundles.jsonl"
        if f.exists():
            for line in open(f):
                try:
                    d = json.loads(line)
                except Exception:
                    continue
                d.update(board=s, arm="A")
                o.write(json.dumps(d) + "\n")
                n += 1
print("\n".join(L))
print(json.dumps(dict(tot, bundles_rows=n, all_clean=okb)))
(W / "table.md").write_text("\n".join(L) + "\n" + json.dumps(tot) + "\n")
