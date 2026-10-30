import json, glob, re, sys, math
sys.path.insert(0, '.')
import pcbnew

def pts_of(o):
    return [o['a'], o['b']]

rows = []
for f in sorted(glob.glob('runs/autopsy/fr-keepout@v40-e14-c2/*/*.json')):
    d = json.load(open(f))
    if not isinstance(d.get('list'), list):
        continue
    w = [o for o in d['list'] if o['class'] == 'walled']
    if not w:
        continue
    des = pcbnew.LoadBoard(d['designer'])
    ours = pcbnew.LoadBoard(d['routed'])
    print('BOARD', d['board'])
    print(' classes:', [(n, c.GetClearance() / 1e6, c.GetTrackWidth() / 1e6) for n, c in des.GetNetClasses().items()])
    zones = [(z.GetNetname(), z.GetLayerSet().Seq()) for z in des.Zones()]
    print(' designer zones:', sorted(set((n, tuple(des.GetLayerName(l) for l in ls)) for n, ls in zones)))
    for o in w:
        for end in ('a', 'b'):
            x, y = o[end]
            p = pcbnew.VECTOR2I(int(x * 1e6), int(y * 1e6))
            info = []
            for pad in des.GetPads():
                if pad.GetNetname() == o['net'] and (pad.GetPosition() - p).EuclideanNorm() < 300000:
                    info.append(('pad', pad.GetParentFootprint().GetReference(), pad.GetNumber(), round(pad.GetSizeX() / 1e6, 2), round(pad.GetSizeY() / 1e6, 2), pad.GetDrillSize().x / 1e6))
            tr = []
            for t in des.GetTracks():
                if t.GetNetname() != o['net']:
                    continue
                if t.GetClass() == 'PCB_VIA':
                    if (t.GetPosition() - p).EuclideanNorm() < 800000:
                        tr.append(('via', round((t.GetPosition() - p).EuclideanNorm() / 1e6, 2)))
                else:
                    for q in (t.GetStart(), t.GetEnd()):
                        if (q - p).EuclideanNorm() < 200000:
                            tr.append(('trk', des.GetLayerName(t.GetLayer()), t.GetWidth() / 1e6))
                            break
            print(' ', o['net'], end, o[end], 'designer:', info[:1], tr[:4])
