import json,os,glob
base='runs/eval/joint-search-v4-place-v2-rs-e9-r1/place-v2-rs/'
rows=[json.loads(l) for l in open(base+'rows.jsonl')]
for r in rows:
    t=r['tiers']
    if t.get('clean_pass'): continue
    b=r['board']; w=base+b+'/place/placed.ps-work'
    vs=sorted(os.listdir(w)) if os.path.isdir(w) else []
    print(b[:28],t['detail']['required'],t['detail']['unconnected_legal'],vs, [f for f in os.listdir(base+b+'/place') if f.endswith('.json') and 'search' in f or f.endswith('.log')])
