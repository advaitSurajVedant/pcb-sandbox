import json
for B in ['kitspace_Control_20Board', 'karabas-nano_karabas-nano-revB']:
    j = json.load(open('runs/builder/e332/' + B + '/lay.json'))
    print(B, len(j['lanes']), 'lanes')
    for g in j['groups']:
        print(dict((k, v) for k, v in g.items() if k != 'parts'))
