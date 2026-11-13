import pcbnew,sys,collections
b=pcbnew.LoadBoard('runs/eval/fr-keepout@v68-e14-c1/dev-v2-rs2/pcbench__kitspace_120-channel-test-board/s0/routed.kicad_pcb')
for n in ['Net-(C26-Pad1)','Net-(C32-Pad1)','Net-(C95-Pad1)']:
    ni=b.GetNetsByName()[n]; code=ni.GetNetCode()
    print(n)
    for f in b.GetFootprints():
        for p in f.Pads():
            if p.GetNetCode()==code: print(' ',f.GetReference(),f.GetFPID().GetLibItemName(),p.GetNumber(),p.GetPosition().x/1e6,p.GetPosition().y/1e6,f.GetOrientationDegrees(),f.GetLayerName())
    print(' tracks',sum(1 for t in b.GetTracks() if t.GetNetCode()==code))
print(len(b.GetFootprints()))
