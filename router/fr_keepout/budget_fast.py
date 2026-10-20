"""Fast loop at a chosen budget: v34's registered command alone (no --fr-regions), each output scored by the e9
scorer into one row of OUT.jsonl. Informational only.
usage: uv run python -m router.fr_keepout.budget_fast OUT.jsonl --boards a,b [--budget-s 300] [--workers N]
       [--cpus 0-7,16-23] [--src-root runs/builder/pcb-ykr5/step1/cases]
boards: substrings of the folder names under --src-root (each holds input.kicad_pcb and its sidecar files)."""
import json
import os
import re
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

SRC = "runs/builder/pcb-ykr5/step1/cases"


def parse_cpus(s):
    out = set()
    for part in s.split(","):
        a, _, b = part.partition("-")
        out.update(range(int(a), int(b or a) + 1))
    return out


def main(argv):
    out_jsonl = Path(argv[0])
    boards, workers, budget, cpus, src_root = [], 1, 300, "0-7,16-23", SRC
    extra = []
    a = list(argv[1:])
    while a:
        k = a.pop(0)
        if k == "--boards":
            boards = a.pop(0).split(",")
        elif k == "--workers":
            workers = int(a.pop(0))
        elif k == "--budget-s":
            budget = int(a.pop(0))
        elif k == "--cpus":
            cpus = a.pop(0)
        elif k == "--src-root":
            src_root = a.pop(0)
        elif k == "--extra":  # pcb-e8ir: extra router arguments, space separated, e.g. "--grid-ripup --ripup-reserve 90"
            extra = a.pop(0).split()
    if cpus:
        try:
            os.sched_setaffinity(0, parse_cpus(cpus))  # children inherit
        except (AttributeError, OSError):
            pass
    from eval import metrics
    reg = json.load(open("router/candidates/fr-keepout.json"))
    root = out_jsonl.parent / (out_jsonl.stem + "_work")
    folders = sorted(x.name for x in Path(src_root).iterdir() if (x / "input.kicad_pcb").exists())
    names = [next(n for n in folders if b in n) for b in boards]

    def one(b):
        src = Path(src_root) / b / "input.kicad_pcb"
        d = root / b
        d.mkdir(parents=True, exist_ok=True)
        out = d / "routed.kicad_pcb"
        fill = {"{input}": str(src), "{output}": str(out), "{budget_s}": str(budget), "{seed}": "0"}
        cmd = [fill.get(x, x) for x in reg["command"]] + extra
        t0 = time.time()
        p = subprocess.run(cmd, capture_output=True, text=True)
        (d / "candidate.log").write_text((p.stdout or "") + "\n" + (p.stderr or ""))
        for ext in (".kicad_pro", ".kicad_dru"):
            if not out.with_suffix(ext).exists() and src.with_suffix(ext).exists():
                out.with_suffix(ext).write_bytes(src.with_suffix(ext).read_bytes())
        row = {"board": b, "budget_s": budget, "rc": p.returncode, "wall": round(time.time() - t0)}
        try:
            logs = sorted(d.rglob("freerouting.log"))
            for i, fl in enumerate(logs):
                shutil.copy(fl, d / f"freerouting_{i}.log")
            txt = logs[-1].read_text() if logs else ""
            row["main_start_unrouted"] = next(iter(int(x) for x in re.findall(r"started.*?for (\d+) unrouted items", txt)), None)
        except Exception:
            pass
        try:
            t = metrics.tiers(src, out, reference=None)
            rj = t["detail"].get("required_joins") or {}
            row.update(opens=rj.get("suite_nets", 0) - rj.get("made", 0), errors=t["T3_drc_errors"], clean=t["clean_pass"])
        except Exception as e:
            row["err"] = str(e)[:200]
        with open(out_jsonl, "a") as f:
            f.write(json.dumps(row) + "\n")
        print(json.dumps(row)[:300], flush=True)

    with ThreadPoolExecutor(workers) as ex:
        list(ex.map(one, names))


if __name__ == "__main__":
    sys.path.insert(0, ".")
    main(sys.argv[1:])
