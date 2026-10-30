import json,glob,os,subprocess,collections
R='runs/builder/e216'
out=[]
for d in sorted(glob.glob(R+'/[kp]_*_*')):
    a=json.load(open(d+'/autopsy.json')); b=json.load(open(d+'/bundles.json'))
    dr=json.load(open(d+'/drc.json'))
    bn=set(n for x in b['list'] for n in x['nets'])
    ops=[o for o in a['list']]
    sig=[o for o in ops if not o.get('power')]
    cnt=collections.Counter(o['class'] for o in ops)
    wb=[o for o in ops if any(n in bn for n in o['blockers'])]
    wcl=[o for o in ops if o['class']=='wires']
    own=[o for o in ops if o['net'] in bn]
    vt=collections.Counter(v['type'] for v in dr['violations'])
    core=json.load(open(d+'/core.json'))['summary']
    out.append(dict(run=os.path.basename(d),opens=a['opens'],cls=dict(cnt),power=a['power_opens'],bundle_net_opens=len(own),blocked_by_bundle=len(wb),wires_cls=len(wcl),wires_cls_blocked_by_bundle=len([o for o in wcl if any(n in bn for n in o['blockers'])]),drc=dict(vt),unconn=len(dr['unconnected_items']),laid=core['wires_laid'],bun_mm=b['ours_mm'],bun_vias=b['ours_vias'],grp=b['ours_vias_grouped'],bundles=b['bundles'],wires=b['wires'],live=a['live']['score']))
for o in out: print(json.dumps(o))
json.dump(out,open(R+'/read.json','w'),indent=1)
