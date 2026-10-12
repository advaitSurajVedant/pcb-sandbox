"""Collect row.json of the runs of one route into trial_<route>.tsv and print the step word.
usage: python3 scripts/js_pv2_table.py <a|b> <outdir>"""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, os.getcwd())
sys.path.insert(0, "scripts")
from js_pv2_common import BOARDS, word  # noqa: E402

route, out = sys.argv[1], Path(sys.argv[2])
cols = ("board run load1 state0_sha256 s0_unconnected sets_planned moves_tried move_nets_ripped final_unconnected "
        "wall_s T0 T1 T2 open_scorer").split()
lines, per = ["\t".join(cols)], {}
for b in BOARDS:
    for run in "AB":
        f = out / "runs" / b / f"{route}{run}" / "row.json"
        if not f.exists():
            continue
        r = json.loads(f.read_text())
        md = ";".join(f"{m['nets']}n/{m['ripped']}i:{m['before'][1]}->{m['after'][1]}{'K' if m['kept'] else ''}"
                      for m in r.get("move_detail", []))
        r["move_nets_ripped"] = md
        lines.append("\t".join(str(r.get(c)) for c in cols))
        legal = r["T0"] in (None, True) and r["T1"] in (None, 0)
        per.setdefault(b, {"board": b, "connections": BOARDS[b][1], "s0": r["s0_unconnected"], "fin": None})
        fu = r["final_unconnected"]
        if legal and fu is not None and (per[b]["fin"] is None or fu < per[b]["fin"]):
            per[b]["fin"] = fu
(out / f"trial_{route}.tsv").write_text("\n".join(lines) + "\n")
w = word(list(per.values()))
print("boards", len(per), "word", w[0], "completed", w[1], "reach", round(w[2], 5))
