"""usage: e214_sliv.py <routed> <input> <report.json> : which bundle's wires cause the new copper_sliver (remove one bundle's new tracks/vias, rerun DRC)"""
import json, subprocess, sys, os
import pcbnew
routed, inp, rep = sys.argv[1:4]
R = json.load(open(rep))['bundles']
old = pcbnew.LoadBoard(inp)
oldkeys = {(t.GetClass(), t.GetStart().x, t.GetStart().y, t.GetEnd().x if hasattr(t, 'GetEnd') else 0) for t in old.GetTracks()}
def slivers(path):
    o = path + '.drc.json'
    subprocess.run(['tools/kicad-cli', 'pcb', 'drc', '--format', 'json', '--severity-all', '--output', o, path], capture_output=True, timeout=900)
    return sum(1 for v in json.load(open(o))['violations'] if v['type'] == 'copper_sliver')
tmp = os.environ.get('TMPDIR', '/tmp') + '/sliv'
os.makedirs(tmp, exist_ok=True)
for i, b in enumerate(R):
    if i != int(sys.argv[4]) or not b['laid']:
        continue
    bd = pcbnew.LoadBoard(routed)
    nets = set(b['nets'])
    n = 0
    for t in list(bd.GetTracks()):
        if t.GetNetname() in nets and (t.GetClass(), t.GetStart().x, t.GetStart().y, t.GetEnd().x) not in oldkeys:
            bd.Remove(t); n += 1
    p = f'{tmp}/b{i}.kicad_pcb'
    pcbnew.SaveBoard(p, bd)
    s = slivers(p)
    with open('runs/builder/e214/p1d/sliv.out', 'a') as f:
        f.write(f'{i} {sorted(nets)[:3]} removed {n} slivers {s}\n')
