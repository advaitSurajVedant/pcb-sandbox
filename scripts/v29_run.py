"""pcb-gq13: route boards with fr-keepout + --fr-ripup (300 s, parallel), score with the e9 scorer.

usage: python3 scripts/v29_run.py <route-no> <board id ...>   (ids without the `pcbench__` prefix are fine)
Pinned to CPUs 0-7,16-23. Writes runs/builder/fr-keepout-v29/<id>/r<k>/ and merges rows into table.json
(informational: board, open ON, clean ON, the stage's own log).
"""
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

os.sched_setaffinity(0, set(range(0, 8)) | set(range(16, 24)))
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from eval import metrics  # noqa: E402

CASES = ROOT / "runs/builder/pcb-ykr5/step1/cases"
OUT = ROOT / "runs/builder/fr-keepout-v29"
BUDGET = os.environ.get("BUDGET_S", "300")


def one(args):
    k, bid = args
    src = CASES / bid / "input.kicad_pcb"
    d = OUT / bid / f"r{k}"
    d.mkdir(parents=True, exist_ok=True)
    out = d / "routed.kicad_pcb"
    t0 = time.monotonic()
    p = subprocess.run([sys.executable, "-m", "router.fr_keepout", str(src), str(out), BUDGET, str(k),
                        "--fr-ripup"], cwd=ROOT, capture_output=True, text=True)
    s = round(time.monotonic() - t0, 1)
    row = {"board": bid, "route": k, "route_s": s, "exit": p.returncode}
    try:
        info = json.loads(p.stdout.strip().splitlines()[-1])
        (d / "info.json").write_text(json.dumps(info, indent=1, default=str))
        row["fr_ripup"] = info.get("fr_ripup")
    except Exception as e:  # noqa: BLE001
        row["info_error"] = str(e)[:100]
        (d / "stderr.txt").write_text(p.stderr[-3000:])
    if out.exists():
        for ext in (".kicad_pro", ".kicad_dru"):
            if not out.with_suffix(ext).exists() and src.with_suffix(ext).exists():
                out.with_suffix(ext).write_bytes(src.with_suffix(ext).read_bytes())
        t = metrics.tiers(src, out, reference=None)
        rj = t["detail"].get("required_joins") or {}
        row.update(open=(rj.get("suite_nets") or 0) - (rj.get("made") or 0), shorts=t["T1_shorts"],
                   errors=t["T3_drc_errors"], clean=t["clean_pass"], t0=t["T0_integrity_ok"])
    return row


def main():
    k = int(sys.argv[1])
    ids = [i if i.startswith("pcbench__") else None for i in sys.argv[2:]]
    ids = [i for i in ids if i]
    with ThreadPoolExecutor(4) as ex:
        rows = list(ex.map(one, [(k, i) for i in ids]))
    tf = OUT / "table.json"
    old = json.loads(tf.read_text()) if tf.exists() else []
    old = [r for r in old if (r["board"], r["route"]) not in {(r["board"], r["route"]) for r in rows}]
    tf.write_text(json.dumps(old + rows, indent=1, default=str))
    for r in rows:
        print(json.dumps({x: r.get(x) for x in ("board", "route", "route_s", "open", "shorts", "errors", "clean", "exit")}))


main()
