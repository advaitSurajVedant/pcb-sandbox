"""joint-search-v3 T2 (informational): version 3's search by its command on one place-v2 board, then the end-to-end
scorer on the returned placement (the form the Referee scores: search returns a placement, the scorer routes it).
usage: python scripts/js3_t2.py BOARD [BOARD ...]   (one board at a time; CPUs 8-15,24-31)
Writes runs/builder/joint-search-v3-reg/t2/<board>/{out.kicad_pcb,search.json,row.json}; appends a line to t2.jsonl."""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

R = Path(__file__).resolve().parent.parent
SRC = R / "runs/eval/placement-v4-place-v2-e7-r2/place-v2"
OUT = R / "runs/builder/joint-search-v3-reg/t2"
CPUS = set(range(8, 16)) | set(range(24, 32))
pin = lambda: os.sched_setaffinity(0, CPUS)  # noqa: E731

for b in sys.argv[1:]:
    d = OUT / b
    d.mkdir(parents=True, exist_ok=True)
    pl = SRC / b / "place"
    load1 = os.getloadavg()[0]
    t0 = time.time()
    cmd = [sys.executable, "-m", "router.search.place_search", str(pl / "input.kicad_pcb"), str(pl / "fixed.json"),
           str(d / "out.kicad_pcb"), "--budget-s", "300", "--copper-contact", "--work", str(d / "ps-work")]
    p = subprocess.run(cmd, cwd=R, capture_output=True, text=True, timeout=400, preexec_fn=pin)
    search_s = round(time.time() - t0, 1)
    row = {"board": b, "load1": load1, "search_s": search_s}
    try:
        info = json.loads(p.stdout.strip().splitlines()[-1])
        (d / "search.json").write_text(json.dumps(info))
        row.update(returned=info.get("returned"), value=info.get("value"),
                   trials={t["setting"]: t.get("status") for t in info["trials"]})
    except Exception:
        row["search_error"] = (p.stdout + p.stderr)[-300:]
    if (d / "out.kicad_pcb").exists():
        t1 = time.time()
        q = subprocess.run([sys.executable, "-m", "eval.e2e", str(pl / "input.kicad_pcb"), str(pl / "fixed.json"),
                            str(d / "out.kicad_pcb"), str(d / "wd")], cwd=R, capture_output=True, text=True,
                           timeout=700, preexec_fn=pin)
        try:
            s = json.loads(q.stdout.strip().splitlines()[-1])
            row.update({k: s.get(k) for k in ("P0_ok", "T0", "T1", "T2", "T3", "clean", "open", "unrouted", "error")
                        if k in s})
        except Exception:
            row["score_error"] = (q.stderr or q.stdout)[-300:]
        row["score_s"] = round(time.time() - t1, 1)
    (d / "row.json").write_text(json.dumps(row))
    with open(OUT / "t2.jsonl", "a") as f:
        f.write(json.dumps(row) + "\n")
    print(json.dumps({k: v for k, v in row.items() if k != "trials"}))
