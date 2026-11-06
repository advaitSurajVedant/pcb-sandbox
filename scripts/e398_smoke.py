import json, sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from router.fr_keepout import trunk_cut as tc
from router import e335_lay_search as e5
cfg = json.load(open(ROOT / "data/e398_cut.json"))
for b in ["karabas-nano_karabas-nano-revB", "Aleste-520EX_aleste"]:
    t = time.time()
    _, inp = e5.board_paths(b)
    for key, f in cfg.items():
        p = ROOT / "data/trunks" / (key + ".json")
        if not p.exists():
            continue
        plan = json.load(open(p))
        runs, order = tc.rank(plan, inp)
        k = max(1, round(len(runs) * f))
        print(b, key, "runs", len(runs), "cut", k, round(time.time() - t, 1), "s")
