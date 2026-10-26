import json,glob
for f in glob.glob('runs/builder/e101/e110/*.events.json'):
    ev=json.load(open(f)); d=[e for e in ev if 'dump' in e]
    rej=[e for e in ev if e.get('kept') is False and e.get('reach')=='free']
    print(f.split('/')[-1], len(ev), 'dumpevents',len(d), 'nonempty',sum(1 for e in d if e['dump']), 'free-rejected',len(rej))
    for e in rej[:6]: print('  ',e['net'],e.get('worse'),json.dumps(e.get('new_by_obj'))[:150])
