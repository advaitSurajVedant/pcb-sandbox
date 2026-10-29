import json
d=json.load(open('runs/builder/e214/kC1.kicad_pcb.drc.json'))['violations']
for v in d:
    if v['type'] in('hole_to_hole',):
        print([(i['description'][:40],i['pos']) for i in v['items']])
d=json.load(open('runs/builder/e214/pC1.kicad_pcb.drc.json'))['violations']
for v in d:
    if v['type']=='copper_sliver': print([(i['description'][:40],i['pos']) for i in v['items']])
