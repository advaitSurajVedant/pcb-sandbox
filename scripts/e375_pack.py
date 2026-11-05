"""E375: write data/trunks-v62/: Aleste = the new lay (S-shape candidates), karabas-nano = the v61 plan unchanged (new lay is worse there)."""
import json, shutil
from pathlib import Path
R = Path('.')
o = R / 'data/trunks-v62'; o.mkdir(exist_ok=True)
d = json.load(open(R / 'runs/builder/e375/full/aleste/kept.json'))
d['board_key'] = '1efb10c525127ea8'; d['board'] = 'pcbench__Aleste-520EX_aleste'
json.dump(d, open(o / '1efb10c525127ea8.json', 'w'))
shutil.copy(R / 'data/trunks/c82febb9497cd46e.json', o / 'c82febb9497cd46e.json')
print(sorted(p.name for p in o.iterdir()), len(d['segments']))
