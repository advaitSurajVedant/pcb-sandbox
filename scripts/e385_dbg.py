import sys
sys.argv=['x']
sys.path.insert(0,'scripts')
import section_route3 as R, pcbnew
b=sys.argv
W=R.OUT/'s3work'/'Nunchuk'/'w1'
lif=pcbnew.LoadBoard(str(W/'lifted.kicad_pcb')); imp=pcbnew.LoadBoard(str(W/'imp.kicad_pcb')); out=pcbnew.LoadBoard(str(W/'outA.kicad_pcb'))
for n,bd in (('lifted',lif),('imp',imp),('out',out)):
    c={}
    for t in bd.GetTracks(): c[t.GetClass()]=c.get(t.GetClass(),0)+1
    print(n,c)
