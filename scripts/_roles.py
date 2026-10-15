import json
for r in json.load(open('runs/builder/pcb-fpxu/step5/corridors.json')): print(r['board'], r['role'])
