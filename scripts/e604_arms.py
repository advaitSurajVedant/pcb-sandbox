"""E604 step 0: which v74 arm was kept (from candidate.log's e565 info). Writes runs/e604/arms.md."""
import json, glob, re
from pathlib import Path
R = Path(__file__).resolve().parents[1]
rows = ["| board | run | A opens | A runtime | B opens | B runtime | picked | arms dir stored |", "|---|---|---|---|---|---|---|---|"]
for r in ("t1", "t2", "t3"):
    for b in ("P8000", "srambo", "tiny-8088", "Control"):
        for d in glob.glob(f"{R}/runs/eval/fr-keepout@v74-e14-{r}/dev-v2-rs2/*{b}*/s0"):
            txt = Path(d, "candidate.log").read_text(errors="replace")
            e = None
            for ln in txt.splitlines():
                if '"e565"' in ln:
                    try:
                        e = json.loads(ln[ln.index("{"):]).get("e565")
                    except ValueError:
                        m = None
            if not e:
                rows.append(f"| {b} | {r} | ? | | ? | | ? | |"); continue
            A, B = e.get("A", {}), e.get("B", {})
            rows.append(f"| {b} | {r} | {A.get('opens')} | {A.get('runtime_s')} | {B.get('opens')} | {B.get('runtime_s')} | {e.get('picked')} | {Path(d).parent.joinpath('arms').exists()} |")
Path(R, "runs/e604").mkdir(exist_ok=True)
Path(R, "runs/e604/arms.md").write_text("# E604 arms (v74 t1-t3)\n\n" + "\n".join(rows) + "\n")
print("\n".join(rows))
