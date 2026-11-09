"""E485 s2 row (b): designer KK1 centreline (trimmed to the bus) + OUR construction (+-0.9, chamfer, fans) -> data/trunks-e485-D."""
import json, sys, math, pathlib, importlib.util
R = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R))
from router.e485 import corridor as K
sp = importlib.util.spec_from_file_location('autopsy', R / 'tools/autopsy.py'); ap = importlib.util.module_from_spec(sp)
sys.modules['autopsy'] = ap; sp.loader.exec_module(ap)
b = ap.parse_board(R / 'runs/builder/e478/s3/work/B-aleste/input.kicad_pcb'); nm = b['nets']
KKN = ['/Clocks & CRTC/KK0', '/Clocks & CRTC/KK1', '/Clocks & CRTC/KK2']
key = '1efb10c525127ea8'
FAR = {KKN[0]: (222.25, 69.85), KKN[1]: (224.79, 69.85), KKN[2]: (229.87, 69.85)}
pins = {}
for n in KKN:
    ps = [(p[0], p[1]) for p in b['pads'] if nm[p[7]] == n]
    pins[n] = (max(ps, key=lambda q: q[1]), min(ps, key=lambda q: math.dist(q, FAR[n])))
dz = json.load(open(R / ('data/trunks-e484/%s.json' % key)))
# designer KK1 on F.Cu is the top-edge stretch (41.91,64.77) -> (226.06,57.15); it reaches the pins through B.Cu runs (not used here)
chain = [(41.91, 64.77), (114.3, 64.77), (123.19, 64.77), (129.54, 58.42), (180.34, 58.42), (181.61, 57.15), (226.06, 57.15)]
pins = {n: (chain[0], chain[-1]) for n in KKN}
segs, info = K.bundle(chain, KKN, pins, 'F.Cu')
d = R / 'data/trunks-e485-D'; d.mkdir(exist_ok=True)
json.dump({'stats': {}, 'segments': segs, 'vias': [], 'board_key': key, 'board': 'Aleste'}, open(d / (key + '.json'), 'w'))
print(json.dumps({'chain_verts': len(chain), 'chain_ends': [chain[0], chain[-1]], 'twist': info['twist'], 'segs': len(segs)}))
