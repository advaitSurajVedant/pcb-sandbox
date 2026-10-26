for s in karabas PSLab 120ch; do
  f=runs/builder/e138/run/T-$s/routed.kicad_pcb
  tools/kicad-cli pcb drc --format json --severity-all --output runs/builder/e140/drc_T-$s.json $f >/dev/null 2>&1
  python3 scripts/e140_shorts.py runs/builder/e140/drc_T-$s.json $s
done
