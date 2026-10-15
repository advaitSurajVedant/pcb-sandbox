"""pcb-6ixe step 2 fast loop: placer (+ --halo H) then v21 at 300 s (e2e default pin), scored by the e9 scorer.
usage: pv10_run.py OUTDIR HALO RUN BOARD[,BOARD...]   (informational; pinned to CPUs 0-7,16-23)"""
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.sched_setaffinity(0, set(range(0, 8)) | set(range(16, 24)))
from eval import e2e, place_suite, rs_cases  # noqa: E402

out, halo, run, boards = Path(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4].split(",")
MAN = ROOT / "eval/suites/rs/place-v2-rs/place-v2-rs.json"
man, broot = rs_cases.place_view(MAN, place_suite.BOARDS, ROOT / "runs/builder/placement-v10/step1/_boards")
cmd = ["uv", "run", "python", "-m", "router.place.placer", "INPUT.kicad_pcb", "FIXED.json", "OUT.kicad_pcb",
       "--budget-s", "300", "--channel", "1", "--spread", "2", "--halo", halo]
pin = {**e2e.INNER_ROUTER}
e2e.warm_tree(e2e.tree(pin["commit"], pin.get("eval_commit")))
cfg = {"source": "placer", "boards_root": str(broot), "out": str(out / run), "pin": pin, "cmd": cmd,
       "placer_cap_s": 300.0, "placer_tree": str(ROOT), "w1": bool(man.get("w1")), "rs": True}


def one(b):
    row = place_suite.one_board(b, cfg)
    row["run"] = run
    with open(out / "rows.jsonl", "a") as f:
        f.write(json.dumps(row) + "\n")
    t = row["tiers"]
    return b, row["P0_ok"], t.get("clean_pass"), t["detail"].get("required_joins")


out.mkdir(parents=True, exist_ok=True)
with ThreadPoolExecutor(len(boards)) as ex:
    for r in ex.map(one, boards):
        print(json.dumps(r)[:300])
