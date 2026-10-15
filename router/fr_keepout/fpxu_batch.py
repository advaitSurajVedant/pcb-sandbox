"""pcb-fpxu fast loop: A = v25 alone vs B = v25 + fixed lanes, per board.
usage: fpxu_batch.py out.jsonl [--seconds S] [--boards a,b] [--workers N]
Run through tools/gpu-run. Plan stages use /usr/bin/python3 (pcbnew); route uses this interpreter.
Row keeps A and B: fr_final, fallback 'after' triple (second number = open, third = errors)."""
import argparse
import json
import subprocess
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
T = ROOT / "router/fr_keepout/lanes_trial.py"
NEAR = ["OpenHardwareExG_Shield_OpenHardwareExG_Shield", "hm-mod-rpi-rtc_hm-mod-rpi-rtc",
        "ThinkerShield_ThinkerShield"]
lock = threading.Lock()


def run(py, *a):
    return subprocess.run([py, str(T), *a], capture_output=True, text=True, cwd=ROOT)


def brief(x):
    fb = x.get("fallback")
    after = fb.get("after") if isinstance(fb, dict) else str(fb)[-120:]
    return {"fr_final": x.get("fr_final"), "fallback_after": after, "output": x.get("output")}


def one(b, role, secs, out):
    row = {"board": b, "role": role, "seconds": secs}
    for mode in ("strip", "plan", "add"):
        p = run("/usr/bin/python3", mode, b)
        if p.returncode:
            row["error"] = mode + ": " + p.stderr[-200:]
            break
        if mode == "plan":
            row["plan"] = json.loads(p.stdout.strip().splitlines()[-1])
    if "error" not in row:
        p = run(sys.executable, "route", b, str(secs), "AB")
        res = ROOT / "runs/builder/pcb-fpxu/step5b" / b / "result_AB.json"
        if res.exists():
            d = json.loads(res.read_text())
            for k in "AB":
                row[k] = brief(d.get(k, {}))
        else:
            row["error"] = "route: " + p.stderr[-200:]
    with lock:
        with open(out, "a") as f:
            f.write(json.dumps(row, default=str) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--seconds", type=int, default=300)
    ap.add_argument("--boards", default="")
    ap.add_argument("--workers", type=int, default=1)
    a = ap.parse_args()
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    rows = json.loads((ROOT / "runs/builder/pcb-fpxu/step5/corridors.json").read_text())
    todo = [(r["board"], r["role"]) for r in rows] + [(b, "near") for b in NEAR]
    if a.boards:
        want = a.boards.split(",")
        todo = [t for t in todo if t[0] in want]
    done = set()
    if out.exists():
        done = {json.loads(ln)["board"] for ln in out.read_text().splitlines()}
    todo = [t for t in todo if t[0] not in done]
    with ThreadPoolExecutor(max(1, a.workers)) as ex:
        list(ex.map(lambda t: one(t[0], t[1], a.seconds, out), todo))


if __name__ == "__main__":
    main()
