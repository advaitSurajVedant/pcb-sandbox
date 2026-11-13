"""E531 stage 1 (system python3, pcbnew): dump routed board geometry to JSON (mm)."""
import json, glob, os, sys
import pcbnew

M = 1e6
out = 'runs/builder/e531/dump'
os.makedirs(out, exist_ok=True)
for f in sorted(glob.glob('runs/autopsy/fr-keepout@v68-e14-c1/dev-v2-rs2/pcbench__*.json')):
    d = json.load(open(f))
    b = pcbnew.LoadBoard(d['routed'])
    nets = {}
    pads = []
    for fp in b.GetFootprints():
        for p in fp.Pads():
            bb = p.GetBoundingBox()
            lay = [b.GetLayerName(l) for l in p.GetLayerSet().Seq() if b.GetLayerName(l) in ('F.Cu', 'B.Cu')]
            pads.append(dict(net=p.GetNetname(), ref=fp.GetReference(), lib=str(fp.GetFPID().GetLibItemName()),
                             num=p.GetNumber(), rot=round(fp.GetOrientationDegrees(), 3), side=b.GetLayerName(fp.GetLayer()),
                             x=p.GetPosition().x / M, y=p.GetPosition().y / M,
                             bb=[bb.GetLeft() / M, bb.GetTop() / M, bb.GetRight() / M, bb.GetBottom() / M], layers=lay))
    trk = []
    vias = []
    for t in b.GetTracks():
        if t.GetClass() == 'PCB_VIA':
            vias.append(dict(net=t.GetNetname(), x=t.GetPosition().x / M, y=t.GetPosition().y / M, d=t.GetWidth() / M))
        elif t.GetClass() == 'PCB_TRACK':
            trk.append(dict(net=t.GetNetname(), layer=b.GetLayerName(t.GetLayer()), x1=t.GetStart().x / M, y1=t.GetStart().y / M,
                            x2=t.GetEnd().x / M, y2=t.GetEnd().y / M, w=t.GetWidth() / M))
        else:
            trk.append(dict(net=t.GetNetname(), layer=b.GetLayerName(t.GetLayer()), arc=1, x1=t.GetStart().x / M, y1=t.GetStart().y / M,
                            x2=t.GetEnd().x / M, y2=t.GetEnd().y / M, w=t.GetWidth() / M))
    eb = b.GetBoardEdgesBoundingBox()
    json.dump(dict(board=d['board'], rules=d['rules'], opens=sorted(set(o['net'] for o in d['list'])),
                   open_list=[(o['net'], o['class']) for o in d['list']],
                   edge=[eb.GetLeft() / M, eb.GetTop() / M, eb.GetRight() / M, eb.GetBottom() / M],
                   pads=pads, tracks=trk, vias=vias), open(out + '/' + d['board'] + '.json', 'w'))
    print(d['board'][8:30], len(pads), len(trk), len(vias))
