import sys, importlib.util, json
sp = importlib.util.spec_from_file_location('autopsy', 'tools/autopsy.py'); a = importlib.util.module_from_spec(sp)
sys.modules['autopsy'] = a; sp.loader.exec_module(a)
p='runs/eval/fr-keepout@v64-e14-c3/dev-v2-rs2/pcbench__Aleste-520EX_aleste/s0/'
r=a.autopsy(p+'routed.kicad_pcb',p+'input.kicad_pcb')
print(list(r)); 
for k,v in r.items():
    if isinstance(v,list) and v: print(k,json.dumps(v[0])[:300])
