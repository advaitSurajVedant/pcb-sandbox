import json, sys
from pathlib import Path
sys.path.insert(0, '.')
from eval import drc, metrics
from router.fr_keepout.e161 import rules_board


def et(b, r):
    s = drc.run(str(b), rules_from=str(r), severity_overrides=metrics.POLICY)
    return {t: c.get("error", 0) for t, c in s["by_type"].items() if c.get("error", 0)}


out = {}
for b in ['74Logic_SA_ADC_SA-ADC', 'Horticulture_Light_EQ_3-Band_3_channel_led_driver_rev0.4', 'nunchuk_rf_hw_NunchukRF_V3']:
    d = Path('runs/e143/e161/pcbench__' + b)
    ref = Path('runs/eval/fr-keepout@v40-e13-c1/dev-v2-rs2/pcbench__' + b + '/s0/routed.kicad_pcb')
    rb = rules_board(d / 'input.kicad_pcb', d / 'routed.kicad_pcb')
    out[b] = {'v40_ref': et(ref, rb), 'kept': et(d / 'routed.kicad_pcb', rb)}
    print(b[:12], out[b], flush=True)
json.dump(out, open('runs/builder/e161/v40_errtypes.json', 'w'), indent=1)
