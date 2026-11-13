import json,glob
for f in sorted(glob.glob('runs/eval/fr-keepout@v69-e14-c*/dev-v2-rs2/results.jsonl')):
    for l in open(f):
        r=json.loads(l);b=r['board']
        if any(k in b for k in ('ExG','pwm','P8000','mppt')):
            t=r['tiers'];d=t['detail']
            print(f.split('/')[2][-2:],b[9:25],'shorts',t['T1_shorts'],'drc',t['T3_drc_errors'],t['T3_all'],'compl',t['T2_legal_completion'],'unconn',d['unconnected_legal'],'req',d['required'])
