"""pcb-bsz step 2: placement-v5 candidate on the 34 ids of eval/suites/place-v1.json.
usage:
  bsz_suite.py place "FLAGS"          place every id with the flags (4 at a time), P0, sha vs the Referee's stored v4
                                      placed board; rows -> runs/builder/placement-v5-motor/suite/place.jsonl
  bsz_suite.py route [N] [BOARD...]   route (pin f5d8428, 300 s) up to N changed boards (default 4) that have no row in
                                      suite/routes.jsonl yet, 4 at a time (named boards: those, in that order)
Prints at most 20 lines."""
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SUITE = ROOT / "runs/builder/placement-v5-motor/suite"
STORED = ROOT / "runs/eval/placement-v4-place-v1-p1/place-v1"
IDS = json.load(open(ROOT / "eval/suites/place-v1.json"))["ids"]


def env(b):
    return dict(os.environ, BSZ_BOARD=b, BSZ_OUT=str(SUITE.relative_to(ROOT)))


def place_one(args):
    b, flags = args
    p = subprocess.run(["uv", "run", "python", "scripts/bsz_trials.py", "place", b] + flags, capture_output=True,
                       text=True, cwd=ROOT, env=env(b))
    ln = [x for x in p.stdout.splitlines() if x.startswith("{")]
    rec = json.loads(ln[-1]) if ln else dict(trial=b, error=p.stderr[-200:])
    st = STORED / b / "placed.kicad_pcb"
    import hashlib
    rec["board"] = b
    rec["stored_sha"] = hashlib.sha256(st.read_bytes()).hexdigest() if st.exists() else None
    rec["changed"] = rec.get("sha") != rec["stored_sha"]
    return rec


def route_one(name):
    b, _, r = name.partition(":")  # BOARD or BOARD:r2
    p = subprocess.run(["uv", "run", "python", "scripts/bsz_trials.py", "route", f"{b}:{r or 'r1'}"], capture_output=True,
                       text=True, cwd=ROOT, env=env(b))
    return p.stdout.strip().splitlines()[-1:] or [p.stderr[-200:]]


if __name__ == "__main__":
    SUITE.mkdir(parents=True, exist_ok=True)
    if sys.argv[1] == "place":
        flags = sys.argv[2].split()
        with ThreadPoolExecutor(4) as ex:
            rows = list(ex.map(place_one, [(b, flags) for b in IDS]))
        (SUITE / "place.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
        bad = [r["board"] for r in rows if r.get("exit") != 0 or not r.get("p0")]
        print(json.dumps(dict(boards=len(rows), exit0=sum(r.get("exit") == 0 for r in rows),
                              p0=sum(bool(r.get("p0")) for r in rows), failed=bad,
                              max_place_s=max((r.get("place_s") or 0) for r in rows),
                              changed=sum(r["changed"] for r in rows),
                              changed_ids=[r["board"][:18] for r in rows if r["changed"]])))
    else:
        n = int(sys.argv[2]) if len(sys.argv) > 2 else 4
        named = sys.argv[3:]
        rows = [json.loads(x) for x in open(SUITE / "place.jsonl")]
        done = {json.loads(x)["trial"] for x in open(SUITE / "routes.jsonl")} if (SUITE / "routes.jsonl").exists() else set()
        todo = named or [r["board"] for r in rows if r["changed"] and r["board"] not in done]
        todo = todo[:n]
        with ThreadPoolExecutor(4) as ex:
            for b, out in zip(todo, ex.map(route_one, todo)):
                print(b[:22], out[0][:200])
        print("left:", len([r for r in rows if r["changed"]]) - len(done) - len(todo))
