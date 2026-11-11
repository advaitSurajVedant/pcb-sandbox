import json,sys,glob,os
R='runs/eval/'
runs=[('v67c1','fr-keepout@v67-e14-c1',['OpenHardwareExG_Shield','P8000_WDC_Emulator','srambo_1'])]+[(f'v63c{i}',f'fr-keepout@v63-e14-c{i}',['OpenHardwareExG_Shield','P8000_WDC_Emulator']) for i in (1,2,3)]
out={}
for tag,d,bs in runs:
    for b in bs:
        p=glob.glob(f'{R}{d}/dev-v2-rs2/pcbench__{b}_*/s0/candidate.log')
        if not p: continue
        last=None
        for l in open(p[0]):
            if l.startswith('{'): last=json.loads(l)
        out[f'{tag}/{b}']=last
json.dump(out,open('runs/builder/e505/raw.json','w'))
def g(d,*k):
    for x in k:
        if not isinstance(d,dict) or x not in d: return None
        d=d[x]
    return d
for k,j in out.items():
    print(k,'budget',j.get('budget_s'),'cap',j.get('freerouting_cap_s'),'job',j.get('job_timeout_s'),'total',j.get('total_s'),'frfinal',j.get('fr_final'))
    print('  leg',g(j,'legalize','passes'),g(j,'legalize','deleted'),'rer',g(j,'reroute','s'),[ (r.get('fr_unrouted'),r.get('score'),r.get('accepted')) for r in g(j,'reroute','rounds') or []],'fb',j.get('fallback_s'),g(j,'fallback','tried'),g(j,'fallback','added'),g(j,'fallback','routed_fail'),g(j,'fallback','end_left_s'),'retry',j.get('retry'),'rf',j.get('retry_final'),'pour',g(j,'pour','before'),g(j,'pour','kept'))
rec=json.load(open('eval/budget_records/dev-v2-rs2-e14.json'))['boards']
print('--budget check')
for k,j in out.items():
    b=k.split('/')[1]
    r=[v for n,v in rec.items() if n.startswith('pcbench__'+b+'_')]
    print(k,j.get('budget_s'),r[0]['route_s'] if r else None)
print('--fr stages')
for b in ['OpenHardwareExG_Shield','P8000_WDC_Emulator','srambo_1']:
    for f in sorted(glob.glob(f'{R}fr-keepout@v67-e14-c1/dev-v2-rs2/pcbench__{b}_*/s0/fr-work/freerouting*.log')):
        for l in open(f):
            if 'Auto-routing stage completed' in l: print(b,os.path.basename(f),l.split('started with')[1][:100].strip())
