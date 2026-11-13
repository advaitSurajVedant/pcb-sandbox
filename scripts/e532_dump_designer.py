"""E532 (system python3, pcbnew): dump the designer's 120-channel copper to JSON (mm)."""
import json, pcbnew
M = 1e6
b = pcbnew.LoadBoard('runs/fixtures/kitspace_120-channel-test-board/raw.kicad_pcb')
pads = []
for fp in b.GetFootprints():
    for p in fp.Pads():
        pads.append(dict(net=p.GetNetname(), ref=fp.GetReference(), lib=str(fp.GetFPID().GetLibItemName()), num=p.GetNumber(),
                         rot=round(fp.GetOrientationDegrees(), 3), side=b.GetLayerName(fp.GetLayer()),
                         x=p.GetPosition().x / M, y=p.GetPosition().y / M))
trk, vias = [], []
for t in b.GetTracks():
    if t.GetClass() == 'PCB_VIA':
        vias.append(dict(net=t.GetNetname(), x=t.GetPosition().x / M, y=t.GetPosition().y / M, d=t.GetWidth() / M))
    else:
        trk.append(dict(net=t.GetNetname(), layer=b.GetLayerName(t.GetLayer()), x1=t.GetStart().x / M, y1=t.GetStart().y / M,
                        x2=t.GetEnd().x / M, y2=t.GetEnd().y / M, w=t.GetWidth() / M, arc=t.GetClass() != 'PCB_TRACK'))
json.dump(dict(pads=pads, tracks=trk, vias=vias), open('runs/builder/e532/designer.json', 'w'))
print(len(pads), len(trk), len(vias))
