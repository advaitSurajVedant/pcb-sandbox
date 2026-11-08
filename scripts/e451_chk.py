import json, pcbnew
d = json.load(open('runs/builder/e451/rows.json'))
print([b['tri'][1] for b in d['bends'][:3]], d['bends'][0]['layer'])
for f in ('data/boards/pcbench__karabas-nano_karabas-nano-revB/input.kicad_pcb', 'runs/suites/dev-v2/pcbench__karabas-nano_karabas-nano-revB/reference.kicad_pcb'):
    b = pcbnew.LoadBoard(f); t = list(b.GetTracks()); print(len(t), [(x.GetStart().x / 1e6, x.GetStart().y / 1e6, x.GetLayerName()) for x in t[:2]], b.GetFootprints()[0].GetPosition().x / 1e6)
