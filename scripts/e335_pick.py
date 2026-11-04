"""E335: pick the 30 training boards (E316 train split, with designer copper) with the most finder bundles."""
import importlib.util, sys, json
from multiprocessing import Pool
from pathlib import Path
R = Path('/home/advait/pcb-sandbox')
spec = importlib.util.spec_from_file_location("autopsy", R / "tools/autopsy.py")
ap = importlib.util.module_from_spec(spec); sys.modules["autopsy"] = ap; spec.loader.exec_module(ap)
P = Path.home() / "pcb-data/pcbench"


def cnt(n):
    try:
        if not (R / "runs/fixtures" / n / "raw.kicad_pcb").exists():
            return n, -1, 0
        r = ap.bundles_only(str(P / n / "unrouted.kicad_pcb"))
        return n, r["bundles"], r["wires"]
    except Exception:
        return n, -2, 0


if __name__ == "__main__":
    tr = json.load(open(R / "runs/builder/e316/split.json"))["train"]
    with Pool(30) as p:
        res = p.map(cnt, tr)
    ok = sorted([r for r in res if r[1] > 0], key=lambda r: -r[2])
    out = R / "runs/builder/e335"
    out.mkdir(parents=True, exist_ok=True)
    json.dump(ok[:30], open(out / "train30.json", "w"))
    print(len(tr), "ok", len(ok), "nodesigner", sum(1 for r in res if r[1] == -1), "err", sum(1 for r in res if r[1] == -2))
    print([(r[0][:20], r[1], r[2]) for r in ok[:30:5]])
