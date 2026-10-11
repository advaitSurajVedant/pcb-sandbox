"""pcb-x0cy item 2: 20 stock + 20 island fallback() replays on pcb-r6xi's RX5808 pre_fallback board, 4 at a time.
usage: fallback_island_rx.py  -> runs/builder/fallback-island/rx1.tsv"""
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
B = ROOT / "runs/builder/route-repeat"
O = ROOT / "runs/builder/fallback-island"
O.mkdir(parents=True, exist_ok=True)


def one(job):
    mode, k = job
    env = dict(os.environ)
    env.pop("PYTHONHASHSEED", None)
    if mode == "island":
        env["FB_ISLAND"] = "1"
    w = O / "rx1" / f"{mode}{k:02d}"
    p = subprocess.run([sys.executable, str(ROOT / "scripts/route_repeat_fb.py"), str(B / "rx1/keep/pre_fallback.kicad_pcb"),
                        str(B / "rx1/fr-work/input.kicad_pcb"), str(w)], env=env, capture_output=True, text=True, cwd=ROOT)
    try:
        j = json.loads([x for x in p.stdout.splitlines() if x.startswith("{")][-1])
        rec = json.loads((w / "rec.json").read_text())
    except Exception as e:
        return [mode, str(k), "error", type(e).__name__ + " " + p.stderr[-80:].replace("\n", " ")]
    pr = ",".join(x["ua"][:8] + ">" + x["ub"][:8] for x in rec["paths"])
    return [mode, str(k), str(j["added"]), str(j["after"]), pr, ",".join(str(o) for _, o, _ in j["paths"]), str(j["s"])]


jobs = [(m, k) for m in ("stock", "island") for k in range(20)]
with ThreadPoolExecutor(4) as ex:
    rows = list(ex.map(one, jobs))
hdr = ["mode", "run", "added", "after[shorts,errors,unconnected]", "pair_ua>ub", "path_ok", "s"]
(O / "rx1.tsv").write_text("\n".join("\t".join(r) for r in [hdr] + rows) + "\n")
for m in ("stock", "island"):
    r = [x for x in rows if x[0] == m]
    print(m, "accepted", sum(1 for x in r if len(x) > 2 and x[2] not in ("error", "0", "None")), "of", len(r))
