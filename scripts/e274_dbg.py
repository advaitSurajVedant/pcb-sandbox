import sys
sys.path.insert(0, "scripts")
import e266_split as S
from pathlib import Path
for n in sorted(p.name for p in Path("runs/builder/e274").iterdir() if p.is_dir() and not p.name.startswith("_")):
    p = Path("runs/builder/e270") / n / "s0/input.kicad_pcb"
    try:
        S.ap.parse_board(p)
        print(n, "ok")
    except Exception as e:
        print(n, e, p.exists())
