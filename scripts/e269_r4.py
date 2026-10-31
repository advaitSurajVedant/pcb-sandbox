"""E269 step 1. Usage: e269_r4.py <board-substring>. Round 4 only, on own-finisher v1's routed board and its via+free opens."""
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from router.finish import own_finisher as of  # noqa: E402
from router.fr_keepout import last_pass  # noqa: E402

AD = ROOT / "runs/autopsy/own-finisher@v1-e14-c1/dev-v2-rs2"
f = [p for p in sorted(AD.glob("*.json")) if sys.argv[1] in p.name][0]
d = json.load(open(f))
EV = ROOT / "runs/eval/own-finisher@v1-e14-c1/dev-v2-rs2" / f.stem / "s0"
routed, inp = EV / "routed.kicad_pcb", EV / "input.kicad_pcb"
miss = [o for o in d["list"] if o["class"] in ("free", "via")]
t = time.time()
before0, _, bt0 = last_pass._score(routed, inp)
out = ROOT / "runs/builder/e269" / f.stem[-20:]
cand, kept, found = of._batch(routed, inp, sorted(miss, key=lambda o: o["length"]), out, bt0, before0,
                              time.time() + 1500, big=True, fine=True)
after, _, bt1 = last_pass._score(cand, inp)
r = {"board": f.stem[-25:], "tried": len(miss), "found_before_drc": found, "kept": len(kept), "opens_before": before0[1],
     "opens_after": after[1], "new_shorts": max(0, after[0] - before0[0]), "new_drc": max(0, after[2] - before0[2]),
     "new_types": sorted(k for k, n in bt1.items() if n > bt0.get(k, 0)), "s": round(time.time() - t)}
(out / "r.json").write_text(json.dumps(r))
print(json.dumps(r))
