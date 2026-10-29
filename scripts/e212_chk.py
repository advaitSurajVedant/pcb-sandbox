import json
for t in ('k_arm1','k_arm2','k_arm3','p_arm0','p_arm3'):
    r=json.load(open('runs/builder/e214/%s.json'%t))['bundles']
    print(t,'kept',sum(b.get('kept',b['wires']) for b in r),'of',sum(b['wires'] for b in r),'chg',sum(1 for b in r if b.get('change')),'why',[b.get('why') for b in r if b.get('why')][:4], 'laid', sum(b['laid'] for b in r))
