import json, sys
sys.path.insert(0,'router')
import e227_handoff as H
t=json.load(open('runs/builder/e546/table2.json'))
INP="runs/eval/fr-keepout@v71-e14-t1/dev-v2-rs2/pcbench__karabas-nano_karabas-nano-revB/s0/input.kicad_pcb"
s={}
for r in t['rows']:
    for st in r['stations']:
        for n in st.get('ours_only',[]): s.setdefault(n,set()).add(r['run'])
print('rows',[(r['run'],r['net']) for r in t['rows']], 'excluded', t['excluded'])
bn,_,_=H.bundle_nets(INP)
for n in sorted(s): print(n, sorted(s[n]), 'BUNDLE' if n in bn or n.lstrip('/') in bn else '')
