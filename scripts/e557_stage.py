import re,sys,math,json
D='runs/eval/fr-keepout@v71-e14-t1/dev-v2-rs2/pcbench__Aleste-520EX_aleste/s0/'
for f in ['fr-work/score.kicad_pcb','fr-work/p2-out-0.kicad_pcb','fr-work/p2-out-2.kicad_pcb','stages/01-import.kicad_pcb','stages/02-legalize.kicad_pcb','stages/03-reroute.kicad_pcb','routed.kicad_pcb']:
    try:t=open(D+f).read()
    except Exception as e: print(f,'missing');continue
    v=[(float(a),float(b)) for a,b in re.findall(r'\(via\s+\(at ([-\d.]+) ([-\d.]+)\)',t)]
    print(f,len(v),[x for x in v if math.hypot(x[0]-195.58,x[1]-76.2)<0.3])
