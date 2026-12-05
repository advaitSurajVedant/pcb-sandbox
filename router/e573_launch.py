"""E573 step 2: route the 12 fresh boards (runs/e573/boards.json) with v73, each at its e14 budget (route_s of the board's
prep, 6 s x required clamped 600..14400), PCB_STAGES=1, then DRC (own rules) and tools/autopsy.py per board.
usage: e573_launch.py [--parallel 1] [--only SUBSTR[,SUBSTR]] [--budget S] [--out DIR] [--dry-run]
Out: <out>/<board id>/{input.*, routed.kicad_pcb, stages/, stdout.txt, stderr.txt, autopsy.json, row.json}; rows.jsonl;
prints one JSON summary (opens and cause counts per board; shares with and without the largest-open board).
Informational. Resumable: a board with row.json is skipped."""
import argparse
import json
import os
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from router.fr_keepout import two_arm  # noqa: E402

FLAGS = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
         "--dangling-clean", "--power-pour-after", "--retry-left"]  # the candidate's flags (router/candidates/fr-keepout-v74.json)
MOD = "router.fr_keepout.v73"


def one(b, a):
    out = Path(a.out) / b["id"]
    if (out / "row.json").is_file():
        return json.loads((out / "row.json").read_text())
    out.mkdir(parents=True, exist_ok=True)
    src = ROOT / "runs/e573/boards" / b["id"]
    for f in ("input.kicad_pcb", "input.kicad_pro", "input.kicad_dru"):
        shutil.copyfile(src / f, out / f)
    inp, o = str(out / "input.kicad_pcb"), str(out / "routed.kicad_pcb")
    bud = a.budget or b["route_s"]
    env = dict(os.environ, PCB_STAGES="1")
    env.pop("PCB_E143_VIA", None)
    t = time.time()
    with open(out / "stdout.txt", "w") as f, open(out / "stderr.txt", "w") as e:
        rc = subprocess.run(["uv", "run", "python", "-m", MOD, inp, o, str(bud), "0"] + FLAGS, cwd=ROOT, env=env,
                            stdout=f, stderr=e).returncode
    row = dict(id=b["id"], band=b["band"], pads=b["pads"], required=b["required"], budget_s=bud, rc=rc,
               runtime_s=round(time.time() - t, 1))
    if Path(o).is_file():
        row.update(two_arm.score_arm(inp, o, tag="e573") or {})
        r = subprocess.run(["uv", "run", "python", "tools/autopsy.py", "board", o, "--input", inp], cwd=ROOT,
                           capture_output=True, text=True)
        try:
            ap, _ = json.JSONDecoder().raw_decode(r.stdout.lstrip())
            (out / "autopsy.json").write_text(json.dumps(ap, indent=1))
            row["causes"] = ap["classes"]
            row["power_opens"] = ap.get("power_opens")
            row["vias"] = ap.get("vias")
        except Exception as ex:  # noqa: BLE001
            row["autopsy_err"] = repr(ex)[:120]
    (out / "row.json").write_text(json.dumps(row))
    with open(Path(a.out) / "rows.jsonl", "a") as f:
        f.write(json.dumps(row) + "\n")
    return row


def shares(rows):
    tot = dict(free=0, via=0, wires=0, walled=0)
    for r in rows:
        for k, v in (r.get("causes") or {}).items():
            tot[k] = tot.get(k, 0) + v
    n = sum(tot.values())
    return dict(counts=tot, pct=dict((k, round(100.0 * v / n)) for k, v in tot.items()) if n else {})


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--parallel", type=int, default=1)
    p.add_argument("--only", default="")
    p.add_argument("--budget", type=float, default=0)
    p.add_argument("--out", default=str(ROOT / "runs/e573/out"))
    p.add_argument("--dry-run", action="store_true")
    a = p.parse_args()
    bs = json.loads((ROOT / "runs/e573/boards.json").read_text())["boards"]
    if a.only:
        ks = a.only.split(",")
        bs = [b for b in bs if any(k in b["id"] for k in ks)]
    if a.dry_run:
        bs = sorted(bs, key=lambda b: b["pads"])[:1]
    with ThreadPoolExecutor(a.parallel) as ex:
        rows = list(ex.map(lambda b: one(b, a), bs))
    worst = max(rows, key=lambda r: r.get("opens", 0)) if rows else None
    clean = [r["id"] for r in rows if r.get("opens") == 0 and r.get("errors") == 0 and r.get("shorts") == 0]
    print(json.dumps(dict(boards=[dict((k, r.get(k)) for k in ("id", "band", "opens", "errors", "shorts", "causes", "runtime_s", "rc"))
                                  for r in rows],
                          clean=len(clean), n=len(rows), shares_all=shares(rows),
                          shares_without_largest=shares([r for r in rows if r is not worst]),
                          largest=worst and worst["id"])))


if __name__ == "__main__":
    main()
