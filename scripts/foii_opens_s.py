import sys
from pathlib import Path
sys.path.insert(0, '.')
from router.fr_keepout import reroute
d = 'runs/builder/grouping-model/step4/p2s/'
print(list(reroute._score(Path(d + 'routed.kicad_pcb'), Path(d + 'input.kicad_pcb'), Path(d + 'fr-work'))))
