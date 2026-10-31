#!/usr/bin/env bash
# E261 part C: split round 1, keep only stand-ins that split, save r1/, rebuild, route all 5 (foreground), count.
cd "$(dirname "$0")/.."
T="srambo_1_srambo_1 kitspace_Control_20Board wavegen_waveform-generator Thremal-Printer_thermal_printer tiny-8088_Computer"
for t in $T; do
  rm -f runs/builder/e261/$t/report.json
done
python3 scripts/e261_count.py 2>/dev/null | tail -6 > runs/builder/e261/r1_count.txt
for t in $T; do
  cp runs/builder/e261/$t/report.json runs/builder/e261/$t/r1_split.json
done
cp runs/builder/e261/s4_counts.json runs/builder/e261/r1_counts.json
python3 - <<'EOF'
import json
T = "srambo_1_srambo_1 kitspace_Control_20Board wavegen_waveform-generator Thremal-Printer_thermal_printer tiny-8088_Computer".split()
keep = {}
for t in T:
    keep[t] = json.loads(open("runs/builder/e261/%s/r1_split.json" % t).read()).get("ok_bidx", [])
json.dump(keep, open("runs/builder/e261/keep1.json", "w"))
print(keep)
EOF
for t in $T; do
  d=runs/builder/e261/$t
  rm -rf $d/r1; mkdir -p $d/r1
  cp $d/input.kicad_pcb $d/out.kicad_pcb $d/final.kicad_pcb $d/plan.json $d/report.json $d/run.log $d/r1/
  python3 scripts/e261_build.py $t 0.8 runs/builder/e261/keep1.json 2>&1 | tail -1 | cut -c1-300
done
printf '%s\n' $T | xargs -P 5 -n 1 bash scripts/e261_route.sh
python3 scripts/e261_count.py 2>/dev/null | tail -6 > runs/builder/e261/r2_count.txt
cat runs/builder/e261/r1_count.txt runs/builder/e261/r2_count.txt
