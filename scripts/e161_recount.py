import json, sys
from pathlib import Path
sys.path.insert(0, '.')
from router.fr_keepout.e161 import rules_board, score
R = Path('runs/e143/e161')
bs = ['kitspace_PSLab', 'kitspace_120-channel-test-board', '74Logic_SA_ADC_SA-ADC', 'nunchuk_rf_hw_NunchukRF_V3',
      'Horticulture_Light_EQ_3-Band_3_channel_led_driver_rev0.4']
out = {}
for b in bs:
    d = R / ('pcbench__' + b)
    rb = rules_board(d / 'input.kicad_pcb', d / 'routed.kicad_pcb')
    row = {'rules_from': str(rb)}
    for k, f in (('kept', d / 'routed.kicad_pcb'), ('plan', d / 'e161-plan/routed.kicad_pcb'), ('v40x2', d / 'v40x2/routed.kicad_pcb')):
        if f.exists():
            try:
                row[k] = list(score(f, rb))
            except Exception as e:
                row[k] = 'err ' + str(e)[:80]
    out[b] = row
    print(b[:28], {k: v for k, v in row.items() if k != 'rules_from'}, flush=True)
Path('runs/builder/e161').mkdir(parents=True, exist_ok=True)
json.dump(out, open('runs/builder/e161/recount.json', 'w'), indent=1)
