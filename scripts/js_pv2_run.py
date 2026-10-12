"""One run of the rip trial on a place-v2 board from its stored state 0 (pcb-wwkg). Informational.
usage: python3 scripts/js_pv2_run.py <board> <a|b route> <A|B run> <outroot>
Run A = base sets (rip_k 1, no rule), run B = rule "one". budget 300, seed 0. Writes <outroot>/<board>/<route><run>/
out.kicad_pcb, info.json, row.json; prints one JSON line."""
import hashlib
import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, os.getcwd())
sys.path.insert(0, "scripts")
os.sched_setaffinity(0, set(range(8, 16)) | set(range(24, 32)))
from js_pv2_common import BOARDS, wd  # noqa: E402
from eval import metrics  # noqa: E402
from router.search.loop import search  # noqa: E402

board, route, run, root = sys.argv[1], sys.argv[2], sys.argv[3], Path(sys.argv[4])
d = Path(wd(board, route)).resolve()
s0, inp = d / "routed.kicad_pcb", d / "placed.kicad_pcb"
state0_s = BOARDS[board][4 if route == "a" else 5]
out = (root / board / f"{route}{run}").resolve()
out.mkdir(parents=True, exist_ok=True)
load1 = os.getloadavg()[0]
t0, started = time.monotonic(), time.strftime("%T")
info = search(inp, out / "out.kicad_pcb", 300.0, 0, 1, str(s0), state0_s, "one" if run == "B" else None)
info["wall_s"] = round(time.monotonic() - t0, 1)
(out / "info.json").write_text(json.dumps(info) + "\n")
sv = info.get("state0_value") or {}
row = {"board": board, "route": route, "run": run, "load1": load1, "started": started,
       "state0_sha256": info.get("state0_sha256"), "s0_unconnected": sv.get("unconnected"),
       "sets_planned": info.get("sets_planned"), "moves_tried": len(info["moves"]),
       "moves": info["moves"], "final_unconnected": info.get("final_unconnected"), "wall_s": info["wall_s"],
       "kept_moves": info.get("kept_moves"), "T0": None, "T1": None, "T2": None, "open_scorer": None}
if info.get("final_unconnected") is not None and sv and info["final_unconnected"] < sv["unconnected"]:
    t = metrics.tiers(str(inp), str(out / "out.kicad_pcb"))
    row.update(T0=t["T0_integrity_ok"], T1=t["T1_shorts"], T2=round(t["T2_legal_completion"], 5),
               open_scorer=t["detail"].get("unconnected_legal"))
if info.get("moves"):
    mv = [json.loads(x) for x in (out / "out.moves.jsonl").read_text().splitlines() if x.strip()]
    row["move_detail"] = [{"nets": m["n_nets"], "ripped": m["ripped"], "s": m["s"], "kept": m["kept"],
                           "before": m["before"], "after": m["after"]} for m in mv]
(out / "row.json").write_text(json.dumps(row) + "\n")
print(json.dumps({k: row[k] for k in ("board", "run", "load1", "s0_unconnected", "sets_planned", "moves_tried",
                                      "final_unconnected", "wall_s", "T0", "T1", "T2")}))
