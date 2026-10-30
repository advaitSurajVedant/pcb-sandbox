import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
W = ROOT / "runs/builder/e225"
table = (W / "table.md").read_text().rsplit("\n", 2)[0]
zero = []
for f in sorted(W.glob("*/F/core.json")):
    d = json.load(open(f))
    n0 = sum(1 for b in d["bundles"] if not b.get("laid"))
    zero.append(f"{f.parts[-3][9:]}: {n0} of {len(d['bundles'])} bundles got 0 wires laid; {d['summary'].get('wires_laid', '?')} of {d['summary'].get('wires_planned', '?')} wires laid"
                if isinstance(d.get("summary"), dict) else f"{f.parts[-3][9:]}: {n0} of {len(d['bundles'])} bundles with 0 laid")
rows = [json.loads(x) for x in open(W / "bundles.jsonl")]
acc = sum(1 for r in rows if r.get("accepted"))
full = sum(1 for r in rows if r.get("laid") == r.get("wires"))
md = f"""# E225 step 1: bundles on boards v40 already finishes clean (informational)
Boards: the 7 dev-v2 boards v40 (e14-c2) finishes clean with >= 2 designer bundles, largest designer mm first
(Control_20Board 3087, tiny-8088 1340, srambo_1 1145, ss_relay 232, wavegen 192, 74Logic 126, Thremal-Printer 122; the next one,
nRF24breakout, has 1 bundle). Aleste, karabas-nano, P8000, nunchuk, Balthazar have bundles but are not clean under v40.
Arm F = core trunk ALL (ribbons locked) then Router v40 (e14 time plan, 6 s per required connection, min 600 s).
Arm A = router/bundle_after.py on v40's board, --cross-cost 6 --max-cut 8, accept-or-restore per bundle.
"clean" here = 0 open connections and no more KiCad DRC errors than v40's own board (v40's boards carry courtyard / mask-bridge
errors the scorer does not count); the scorer's T3 was not run. "kept mm" = the designer's side-by-side length we keep.

{table}

## Sums over the 7 boards (kept side-by-side mm; designer {sum(json.load(open(W / ('pcbench__' + s) / 'base/base.json'))['designer_mm'] for s in ['kitspace_Control_20Board','tiny-8088_Computer','srambo_1_srambo_1','kitspace_ss_relay','wavegen_waveform-generator','74Logic_SA_ADC_SA-ADC','Thremal-Printer_thermal_printer']):.0f})
- v40: 3081.7 mm.  Arm A: 3050.0 (-1.0%): 2 of 41 bundles accepted (tiny-8088 6 wires, Thremal 3 wires), every board clean; tiny-8088 lost
  41 mm kept by the accepted bundle's re-lay (score 0.837 -> 0.814), Thremal gained 9 mm.
- Arm F (srambo and 74Logic not finished, counted at v40's value): 3407 (+10.6%), but 3 boards (Control_20Board, ss_relay: 1 open each;
  wavegen: 5 opens) lose their clean state. If F kept v40's board on those three (step 2's design) the gain is tiny-8088 +12 mm and
  Thremal +16 mm = +0.9%; the +10% comes from Control_20Board (+361 mm) which is not clean.
- Arm A, per bundle (runs/builder/e225/bundles.jsonl, 41 rows): tried 41, kept {acc} ({100*acc/len(rows):.0f}%), laid whole by the core {full} of 41 (the others
  miss wires; the core cannot find a ribbon path). F: {'; '.join(zero)}.

## Not done
- Arm F on srambo_1 and 74Logic (Router v40 needs more than 580 s with ribbons fixed; a foreground call stops at 600 s and gpu-run
  accepts only committed router/ code). router/e225_long.py (new) launches both: next step, `tools/gpu-run e225f uv run python router/e225_long.py`,
  results to runs/builder/e225/<board>/F/run.json, then `python3 scripts/e225_report.py`.
- The scorer's own T3 on the arm boards; the numbers above use KiCad DRC against v40's own DRC.

## GO / NO-GO (check: GO if one arm keeps every chosen board clean and raises summed mm by >= 25%; NO-GO if both gain < 10% or lose a clean board)
**NO-GO** on the 5 finished boards for both arms: A keeps every board clean but gains -1% (accepts 2 of 41 bundles); F gains
+10.6% only counting a board it leaves open, and loses 3 clean boards, so neither passes. The two pending F runs cannot make F
keep every board clean, though srambo_1 could change the F sum. The bundle score (+0.10) is not met either: A +0.008 mean over 7 boards (tiny-8088 -0.023, Thremal +0.076), F
mixed (Control +0.12, wavegen -0.34).
"""
(W / "step1.md").write_text(md)
print(md[-1500:])
