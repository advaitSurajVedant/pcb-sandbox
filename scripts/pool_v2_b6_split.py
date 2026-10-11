"""pcb-i2xa step 4: DRC-only split of the 6 rule-B-only boards (no routing). Writes runs/builder/pool-v2-b6/split.tsv."""
import json
import subprocess
import sys
from pathlib import Path

R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R))
sys.path.insert(0, str(R / "scripts"))
import pool_v2_cands as C  # noqa: E402

B6 = R / "runs/builder/pool-v2-b6"
rows = []
for line in (B6 / "boards.txt").read_text().splitlines():
    b = line.split("\t")[0]
    v4 = C.board_split(b, C.POOL / b / "placed.kicad_pcb", C.POOL / b / "drc.json", C.PL / b / "fixed.json")
    g = None
    gp = B6 / "grid" / b / "place" / "placed.kicad_pcb"
    if json.loads((B6 / "grid" / b / "pack.json").read_text())["status"] == "ok":
        d = B6 / "grid" / b / "drc.json"
        subprocess.run([str(R / "tools/kicad-cli"), "pcb", "drc", "--format", "json", "--severity-all", "-o", str(d),
                        str(gp)], capture_output=True, timeout=300)
        g = C.board_split(b, gp, d, C.PL / b / "fixed.json")
    def pl(s):
        return None if s is None else s.get("placement", s.get("PLACEMENT"))
    rows.append({"board": b, "v4": v4, "grid": g})
    print(b, json.dumps(v4)[:150], json.dumps(g)[:150] if g else "no grid placement")
(B6 / "split.json").write_text(json.dumps(rows, indent=1))
