#!/usr/bin/env bash
# E261: DRC violation counts of final vs ctl for each board (informational).
cd "$(dirname "$0")/.."
for t in srambo_1_srambo_1 kitspace_Control_20Board wavegen_waveform-generator; do
  d=runs/builder/e261/$t
  for a in final.kicad_pcb ctl/final.kicad_pcb; do
    tools/kicad-cli pcb drc --severity-error --format json -o $d/drc_$(basename $a).json $d/$a > /dev/null 2>&1
    echo "$t $a $(python3 -c "import json,sys;j=json.load(open(sys.argv[1]));print(len(j['violations']),len(j.get('unconnected_items',[])))" $d/drc_$(basename $a).json)"
  done
done
