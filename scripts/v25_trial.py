"""pcb-qckl item 3 [measure, informational]: fr-keepout-v25's switch --reroute-net-width, side on2 = v24's command +
the switch, one route a side. Sides off and on are read from runs/builder/v24-trial/ (not routed again).
  v25_trial.py prepare   folders on2/ with v24's placed inputs and rule files
  v25_trial.py route     route every missing on2 side (300 s budget, seed 0; foreground; no route starts 200 s after the call began)
  v25_trial.py report    runs/builder/v25-trial/{table.tsv,rows.json,summary.json}
Words (fixed in the task before the data): T = thin pieces 1B on on2, C = C_1B summed. FIXED T<=5 and C>=947;
FIXED-COSTS T<=5 and C<947; NOT-FIXED T>5; NOT MEASURED a side missing."""
import csv
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import v24_trial as T  # noqa: E402

V24 = Path("runs/builder/v24-trial")
OUT = Path("runs/builder/v25-trial")
BOARDS = T.BOARDS
EXTRA = ["--grid-net-width", "--reroute-net-width"]


def prepare():
    keep = OUT / "_attempt1_reroute_only"  # first attempt: the switch widened only the second pass's session
    for b in BOARDS:
        old = OUT / b / "on2"
        if old.exists() and not (keep / b).exists():
            keep.mkdir(exist_ok=True)
            shutil.move(str(old), str(keep / b))
    if (OUT / "table.tsv").exists() and not (keep / "table.tsv").exists():
        shutil.copyfile(OUT / "table.tsv", keep / "table.tsv")
    for b in BOARDS:
        d = OUT / b / "on2"
        d.mkdir(parents=True, exist_ok=True)
        for f in ("placed.kicad_pcb", "placed.kicad_pro"):
            shutil.copyfile(V24 / b / "on" / f, d / f)
        shutil.copyfile(V24 / b / "limits.json", OUT / b / "limits.json")
    print(json.dumps({"prepared": len(BOARDS)}))


def route():
    start = time.monotonic()
    n = 0
    for b in BOARDS:
        d = OUT / b / "on2"
        if (d / "routed.kicad_pcb").exists() or not (d / "placed.kicad_pcb").exists():
            continue
        if time.monotonic() - start > 200:
            continue
        log = open(d / "router.log", "w")
        log.write(f"loadavg before route: {Path('/proc/loadavg').read_text().strip()}\n")
        log.flush()
        t0 = time.monotonic()
        p = subprocess.Popen(["taskset", "-c", T.CPUS, "uv", "run", "python", "-m", "router.fr_keepout",
                              str(d / "placed.kicad_pcb"), str(d / "routed.kicad_pcb"), "300", "0"] + EXTRA,
                             stdout=log, stderr=subprocess.STDOUT)
        try:
            p.wait(timeout=360)
        except subprocess.TimeoutExpired:
            p.kill()
            p.wait()
        (d / "route.json").write_text(json.dumps({"wall_s": round(time.monotonic() - t0, 1), "rc": p.returncode}))
        n += 1
        print(b, p.returncode, flush=True)
    left = sum(1 for b in BOARDS if not (OUT / b / "on2" / "routed.kicad_pcb").exists())
    print(json.dumps({"routed_now": n, "left": left}))


def report():
    rows = []
    for b in BOARDS:
        for side, root in (("off", V24), ("on", V24), ("on2", OUT)):
            if (root / b / side / "routed.kicad_pcb").exists():
                T.OUT = root
                T.analyse(b, side, rows)
    cols = ["board", "side", "thin_nets_1B", "thin_pieces_1B", "stages_1B", "thin_nets_1A", "thin_pieces_1A",
            "stages_1A", "C_1B", "C_1A", "C_raw", "total"]
    with open(OUT / "table.tsv", "w", newline="") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(cols)
        for r in rows:
            w.writerow([r[c] for c in cols])
    s = {}
    for side in ("off", "on", "on2"):
        rs = [r for r in rows if r["side"] == side]
        s[side] = {"boards": len(rs), "T": sum(r["thin_pieces_1B"] for r in rs), "C_1B": sum(r["C_1B"] for r in rs),
                   "C_1A": sum(r["C_1A"] for r in rs), "C_raw": sum(r["C_raw"] for r in rs)}
    if s["on2"]["boards"] == len(BOARDS):
        t, c = s["on2"]["T"], s["on2"]["C_1B"]
        word = ("FIXED" if c >= 947 else "FIXED-COSTS") if t <= 5 else "NOT-FIXED"
    else:
        word = "NOT MEASURED"
    s["word"], s["label"] = word, "informational"
    (OUT / "summary.json").write_text(json.dumps(s, indent=1))
    (OUT / "rows.json").write_text(json.dumps(rows, indent=1))
    print(json.dumps(s))


if __name__ == "__main__":
    {"prepare": prepare, "route": route, "report": report}.get(sys.argv[1] if len(sys.argv) > 1 else "", lambda: print(__doc__))()
