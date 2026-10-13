import json,glob
fs=sorted(glob.glob('scoreboard/reports/*joint-search-v2-place-v2-e7-run*.json'))+sorted(glob.glob('scoreboard/reports/*placement-v4-place-v2-e7-run*.json'))
keep=('board','T1','T0','T3','T2','state','run_dir')
for f in fs:
    d=json.load(open(f))
    print(f.split('/')[-1], 'run_id', d['run_id'], list(d['rows'][0].keys()))
    for r in d['rows']:
        b=str(r.get('board',r.get('name','')))
        if (r.get('T1') or 0)>0 or 'clock_cb2' in b or 'Navigation' in b:
            out=dict((k,r[k]) for k in r if k in keep)
            print('  ',str(out)[:300])
    print('  search keys', list(d.get('search',{}).keys()))
