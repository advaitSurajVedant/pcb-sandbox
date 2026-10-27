import json, sys
from pathlib import Path
sys.path.insert(0, '.')
from eval import drc, metrics
from router.fr_keepout.e161 import rules_board
b='74Logic_SA_ADC_SA-ADC'
d=Path('runs/e143/e161/pcbench__'+b)
rb=rules_board(d/'input.kicad_pcb', d/'routed.kicad_pcb')
s=drc.run(str(d/'routed.kicad_pcb'), rules_from=str(rb), severity_overrides=metrics.POLICY, return_report=True)
rep=s['report']
print(list(rep.keys()))
v=rep['violations'][0]
print(json.dumps(v)[:900])
Path('runs/builder/e173').mkdir(parents=True,exist_ok=True)
json.dump(rep, open('runs/builder/e173/74logic_report.json','w'))
