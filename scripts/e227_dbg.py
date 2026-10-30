import sys
sys.path.insert(0,'router')
import e227_handoff as h, pcbnew
S='runs/structure-freeze/dev-v2-rs2/pcbench__tiny-8088_Computer/input.kicad_pcb'
R='runs/suites/dev-v2/pcbench__tiny-8088_Computer/reference.kicad_pcb'
n,_,_=h.bundle_nets(S)
print(sorted(n)[:5])
b=pcbnew.LoadBoard(R)
ts=list(b.GetTracks()); print(len(ts), [t.GetNetname() for t in ts[:5]])
bi=pcbnew.LoadBoard(S); print(len(list(bi.GetTracks())), bi.FindNet(sorted(n)[0]))
