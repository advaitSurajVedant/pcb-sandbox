"""pcb-mk6: copy the 12 placed boards of placement-v3/-v4 into runs/builder/placement-rep/{v3,v4}-{r2,r3}; sha check."""
import hashlib, json, shutil, sys
from pathlib import Path
R = Path("runs/builder")
boards = [json.loads(l)["board"] for l in open(R / "placement-v3/route.jsonl")]
files = ["placed.kicad_pcb", "placed.kicad_pro", "placed.kicad_prl", "drc.json"]
sh = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
ok = tot = 0
for v in ("v3", "v4"):
    src = R / ("placement-" + v)
    for r in ("r2", "r3"):
        dst = R / "placement-rep" / f"{v}-{r}"
        dst.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src / "eval_p0.jsonl", dst / "eval_p0.jsonl")
        for b in boards:
            (dst / b).mkdir(exist_ok=True)
            for f in files:
                if (src / b / f).exists():
                    shutil.copyfile(src / b / f, dst / b / f)
            tot += 1
            ok += sh(src / b / "placed.kicad_pcb") == sh(dst / b / "placed.kicad_pcb")
print(f"copy check: {ok} of {tot} placed.kicad_pcb match; boards={len(boards)}")
json.dump(boards, open(R / "placement-rep/boards.json", "w"))
