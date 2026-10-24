"""E066 step 1 part 0: per open connection of v40's stored end boards (run 1), what blocks it. System python3.
    python3 scripts/e066_part0b.py <board-substring> [max_opens]"""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, ".")
import re  # noqa: E402
import shutil  # noqa: E402
import subprocess  # noqa: E402
import tempfile  # noqa: E402

from router.bundle_finish.blocked import Model  # noqa: E402

_BR = re.compile(r"\[([^\]]*)\]")


def run_drc(board, dst):
    with tempfile.TemporaryDirectory() as td:
        w = Path(td) / "board.kicad_pcb"
        shutil.copyfile(board, w)
        for ext in (".kicad_pro", ".kicad_dru"):
            p = Path(board).with_suffix(ext)
            if p.exists():
                shutil.copyfile(p, w.with_suffix(ext))
        subprocess.run(["tools/kicad-cli", "pcb", "drc", "--format", "json", "--severity-all", "--units", "mm",
                        "-o", str(dst), str(w)], capture_output=True, timeout=900)


def connections_pos(report):
    out = []
    for v in report.get("unconnected_items") or []:
        its = v.get("items") or []
        if len(its) != 2:
            continue
        nets = [m.group(1) for m in (_BR.search(i.get("description") or "") for i in its) if m]
        if nets and nets[0]:
            ps = [(float(i["pos"]["x"]), float(i["pos"]["y"])) for i in its]
            out.append((nets[0], its[0].get("uuid"), its[1].get("uuid"), ps[0], ps[1]))
    return out

raw = json.load(open("runs/builder/e066/part0_raw.json"))
sub = sys.argv[1]
mx = int(sys.argv[2]) if len(sys.argv) > 2 else 25
row = [r for r in raw if sub in r["board"] and r["run"] == 1][0]
row["routed"] = row["routed"].replace("/runs/wt/e11-v40-r1/", "/")
out = Path("runs/builder/e066") / row["board"][:30]
out.mkdir(parents=True, exist_ok=True)
t0 = time.monotonic()
run_drc(row["routed"], out / "drc.json")
rep = json.load(open(out / "drc.json"))
conns = connections_pos(rep)
t1 = time.monotonic()
m = Model(row["routed"])
t2 = time.monotonic()
step = max(1, len(conns) // mx)
rows = []
for net, ua, ub, pa, pb in conns[::step][:mx]:
    r = m.solve(net, pa, pb)
    r.update(net=net, dist=round(((pa[0] - pb[0]) ** 2 + (pa[1] - pb[1]) ** 2) ** .5, 1))
    rows.append(r)
summ = {k: sum(1 for r in rows if r["reach"] == k) for k in ("free", "bundle", "walled", "capped")}
json.dump(dict(board=row["board"], left=row["left"], n_opens=len(conns), sampled=len(rows), summ=summ, rows=rows,
               drc_s=round(t1 - t0, 1), model_s=round(t2 - t1, 1), solve_s=round(time.monotonic() - t2, 1)),
          open(out / "part0.json", "w"))
print(row["board"][:28], "opens", len(conns), "sampled", len(rows), summ, "drc/model/solve s",
      round(t1 - t0), round(t2 - t1), round(time.monotonic() - t2))
