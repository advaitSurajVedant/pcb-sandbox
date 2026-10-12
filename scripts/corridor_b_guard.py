"""pcb-2f59 step 0: list part-B SAME-RULES boards and check the overlay's three inputs. Prints <=20 lines."""
import collections
from pathlib import Path

rows = [ln.split("\t") for ln in Path("runs/builder/open-conn-human/conn.tsv").read_text().splitlines()[1:]]
cnt = collections.Counter(r[1] for r in rows if r[0] == "B" and r[6] == "SAME-RULES")
runs = {r[1]: r[2] for r in rows if r[0] == "B"}
for b, n in cnt.most_common():
    run = runs[b]
    base = Path("runs/builder/pool-ref-route") / b / run / "wd"
    ok = [(base / "routed.kicad_pcb").exists(), (base / "placed.kicad_pcb").exists(),
          (Path("runs/fixtures") / b / "raw.kicad_pcb").exists()]
    print(n, b, run, ok)
