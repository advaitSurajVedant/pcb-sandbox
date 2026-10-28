"""Score the two arm folders of an e182 run with the new key (and copy the suite's rule files like _start does)."""
import glob, os, shutil, sys, time
sys.path.insert(0, os.getcwd())
from pathlib import Path
from router.fr_keepout import e182_both as E

b = sys.argv[1]
d = Path(glob.glob(f"runs/builder/e189/{b}/runs/eval/e189/dev-v2-rs2/*/s0")[0]).resolve()
sd = Path("runs/wt/e14-v53-r1/runs/suites/dev-v2-rs2") / d.parent.name
for arm in ("v40", "plan"):
    w = d / "e182_arms" / arm
    for suf in E.RULE_FILES:
        if not (w / ("input." + suf)).exists() and (sd / ("input." + suf)).is_file():
            shutil.copyfile(sd / ("input." + suf), w / ("input." + suf))
    t = time.time()
    print(arm, E.key(w), round(time.time() - t, 1), flush=True)
