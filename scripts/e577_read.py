import re,glob,sys,os
d='runs/e577/pcbench__epapercard_epapercard/'
fs=[d+'input.kicad_pcb']+sorted(glob.glob(d+'stages/*.kicad_pcb'))+[d+'routed.kicad_pcb']
for f in fs:
    t=open(f).read()
    seg=re.findall(r'\(segment[^\n]*?\(layer "?([\w.]+)"?\)',t)
    seg+=re.findall(r'\(segment(?:(?!\n\s*\(segment)(?!\n\s*\(via).)*?\(layer "?([\w.]+)"?\)',t,re.S) if not seg else []
    from collections import Counter
    print(os.path.basename(f),dict(Counter(seg)),'vias',len(re.findall(r'\n\s*\(via\b',t)))
t=open(d+'input.kicad_pcb').read()
print(re.search(r'\(layers.*?\n\t\)',t,re.S).group(0)[:500])
ec=re.findall(r'\((gr_\w+)[^\n]*?(?:\n[^\n]*?){0,6}?\(layer "Edge.Cuts"\)',t)
print('edge items',len(ec),dict(Counter(ec)))
