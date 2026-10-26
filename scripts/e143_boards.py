"""E143: list the dev-v2-rs2 boards of the v40 e13 baseline with copper layer count and e13 budget.
Prints one line per board (about 11)."""
import re, sys
from pathlib import Path
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
from eval import budget
d = root / "runs/autopsy/fr-keepout@v40-e13-c1/dev-v2-rs2"
for f in sorted(d.glob("*.json")):
    bid = f.stem
    if bid == "summary":
        continue
    name = bid.replace("pcbench__", "")
    p = Path.home() / "pcb-data/pcbench" / name / "unrouted.kicad_pcb"
    n = len(re.findall(r"\(\d+ \S+ (?:signal|power|mixed|jumper)", p.read_text(errors="replace")[:20000])) if p.exists() else -1
    print(name, "layers", n, "budget", int(budget.for_board("dev-v2-rs2", bid)["route_s"]))
