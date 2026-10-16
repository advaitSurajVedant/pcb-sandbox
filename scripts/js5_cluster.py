import json,os,glob
base='runs/eval/joint-search-v4-place-v2-rs-e9-r1/place-v2-rs/'
rows=[json.loads(l) for l in open(base+'rows.jsonl')]
out=[]
for r in rows:
    t=r['tiers']; d=t['detail']
    if t.get('clean_pass'): continue
    b=r['board']; bd=base+b+'/'
    files=sorted(os.listdir(bd))
    pl=sorted(os.listdir(bd+'place')) if os.path.isdir(bd+'place') else []
    out.append(dict(b=b,req=d.get('required'),unc=d.get('unconnected_legal'),err=d.get('error_types'),T1=t['T1_shorts'],P0=r['P0_ok'],pw=r['placer'].get('wall_s'),rw=r['router'].get('wall_s'),files=files[:12],pl=pl[:12]))
for o in out: print(json.dumps(o)[:420])
