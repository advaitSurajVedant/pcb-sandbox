import sys
sys.path.insert(0,'scripts')
import e144_bundles as B
from pathlib import Path
rows,seg,bi=B.find_bundles(Path.home()/"pcb-data/pcbench/OpenHardwareExG_Shield_OpenHardwareExG_Shield/unrouted.kicad_pcb")
for r in rows[:12]: print(r['a'],r['b'],r['n'],r['one_layer'])
