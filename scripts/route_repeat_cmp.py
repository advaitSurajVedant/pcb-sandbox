"""pcb-r6xi: compare the two route runs of part A step 1 (stage by stage)."""
import hashlib
import json
from pathlib import Path

B = Path(__file__).resolve().parents[1] / "runs/builder/route-repeat"
for i in (1, 2):
    d = B / f"rx{i}"
    print(i, [p.name for p in sorted(d.iterdir())][:12])
    fw = d / "fr-work"
    if not fw.exists():
        cands = [p for p in d.rglob("board.ses")]
        print("ses", cands[:3])
        fw = cands[0].parent if cands else None
    if fw:
        for n in ("board.dsn", "board.ses", "p2-0.dsn", "p2-0.ses"):
            p = fw / n
            print("  ", n, hashlib.sha256(p.read_bytes()).hexdigest()[:12] if p.exists() else None)
    ln = [x for x in (d / "run.log").read_text().splitlines() if x.startswith("{")][-1]
    j = json.loads(ln)
    print("  ", json.dumps({k: j[k] for k in ("fr_final", "legalize", "starved", "reroute", "stub", "stitch") if k in j}))
