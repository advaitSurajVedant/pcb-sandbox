"""E161 step 2 jobs: e161 arm on boards v40 e13 leaves open (runs/builder/e160/s1.json final != [0,0,0]) + 4 extra; v40x2 control on 4.
Launch: tools/gpu-run e161 uv run python -m router.e143_launch --jobs runs/builder/e161/jobs.json 2"""
import json
from pathlib import Path
root = Path(__file__).resolve().parents[1]
d = json.load(open(root / "runs/builder/e160/s1.json"))
openb = sorted(k for k, v in d.items() if v.get("final") and v["final"] != [0, 0, 0] and v["final"][1:] != [0, 0])
openb = sorted(k for k, v in d.items() if v.get("final") and v["final"][1] > 0)  # final = [shorts?, opens, drc]; opens > 0
extra = [k for k in d if any(s in k for s in ("Horticulture", "74Logic", "hex_display", "nunchuk_rf"))]
ctl = [k for k in d if any(s in k for s in ("PSLab", "120-channel", "Aleste", "karabas"))]
boards = sorted(set(openb) | set(extra))
jobs = [["e161", b] for b in boards] + [["v40x2", b] for b in ctl]
json.dump(jobs, open(root / "runs/builder/e161/jobs.json", "w"))
print(len(openb), len(boards), len(jobs), [b[:14] for b in openb])
