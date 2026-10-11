"""pcb-sw8s: run one wave of boards (4 at a time), in the fixed order: place-v1 first, then dev-v2 by
fallback.tried (largest first), ties by name. usage: fb_reach_wave.py <start> <count>
Prints one JSON line; per-board rows are in runs/builder/fallback-reach/rows/."""
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "runs/builder/fallback-reach"


def order():
    L = json.loads((OUT / "list.json").read_text())
    L = sorted(L, key=lambda e: (e["suite"] != "place-v1", -e["tried"], e["board"]))
    sel = os.environ.get("FB_ONLY")  # file with "suite\tboard" lines (supplement pass)
    if sel:
        keep = {tuple(x.split("\t")) for x in Path(sel).read_text().splitlines() if x}
        L = [e for e in L if (e["suite"], e["board"]) in keep]
    return L


def one(e):
    t = time.monotonic()
    p = subprocess.run(["uv", "run", "python", str(ROOT / "scripts/fb_reach_board.py"), e["suite"], e["board"], os.environ.get("FB_REPS", "5")],
                       capture_output=True, text=True, cwd=ROOT)
    return {"board": e["board"], "rc": p.returncode, "s": round(time.monotonic() - t, 1),
            "err": p.stderr[-150:] if p.returncode else ""}


def main():
    if "--supp" in sys.argv:  # supplement pass: boards that hit the 30 s deadline, 90 s, 2 replays per side
        sys.argv.remove("--supp")
        os.environ.update(FB_DEADLINE_S="90", FB_REPS="2", FB_ROWS="rows_d90", FB_ONLY=str(OUT / "hit_boards.tsv"))
    a, n = int(sys.argv[1]), int(sys.argv[2])
    todo = order()[a:a + n]
    t = time.monotonic()
    with ThreadPoolExecutor(4) as ex:
        res = list(ex.map(one, todo))
    rows = []
    for e in todo:
        f = OUT / os.environ.get("FB_ROWS", "rows") / f"{e['suite']}__{e['board']}.json"
        r = json.loads(f.read_text()) if f.exists() else {}
        rows.append((e["board"][:28], r.get("witness")))
    print(json.dumps({"start": a, "n": len(todo), "wall_s": round(time.monotonic() - t), "bad_rc": [x for x in res if x["rc"]],
                      "witness": rows}))


main()
