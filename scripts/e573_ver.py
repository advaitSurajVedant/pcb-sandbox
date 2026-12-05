import re, collections
from pathlib import Path
c = collections.Counter()
for p in (Path.home() / "pcb-data/pcbench").glob("*/unrouted.kicad_pcb"):
    m = re.search(r"\(version (\d+)\)", p.read_text(errors="replace")[:2000]); c[m.group(1) if m else "none"] += 1
print(sorted(c.items()))
