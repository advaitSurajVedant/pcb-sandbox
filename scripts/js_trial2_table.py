"""Step 2 table: runs/builder/js-v3/k2/<run>/<board>/ -> trial2.tsv (one line per board and run) and a summary.
columns: board, run, rule, open_state0, moves_tried, moves(set nets | items ripped | open after | kept), final_open,
shorts, integrity, total_s, scorer_unconnected(T2 from js_check via eval.metrics.tiers).
usage: python3 scripts/js_trial2_table.py [-v]   (informational)"""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, os.getcwd())
from eval import metrics  # noqa: E402

root = Path("runs/builder/js-v3")
rows = ["\t".join(["board", "run", "rule", "open_state0", "moves_tried", "moves", "final_open", "shorts",
                   "integrity_ok", "total_s", "scorer_unconnected", "T2"])]
for rd in sorted((root / "k2").glob("*/*/info.json")):
    run, board = rd.parent.parent.name, rd.parent.name
    i = json.loads(rd.read_text())
    mv = []
    lg = rd.parent / "out.moves.jsonl"
    for ln in lg.read_text().splitlines() if lg.exists() else []:
        m = json.loads(ln)
        mv.append(f"{'+'.join(m['nets']) or '-'}|{m['ripped']}|{m['after'][1]}|{'K' if m['kept'] else 'x'}")
    t = metrics.tiers(f"data/boards/{board}/input.kicad_pcb", str(rd.parent / "out.kicad_pcb"))
    rows.append("\t".join(map(str, [board, run, i.get("rip_rule"), (i.get("state0_value") or {}).get("unconnected"),
                                    len(mv), "; ".join(mv), i.get("final_unconnected"), t["T1_shorts"],
                                    t["T0_integrity_ok"], i.get("total_s"), t["detail"].get("unconnected_legal"),
                                    t["T2_legal_completion"]])))
(root / "trial2.tsv").write_text("\n".join(rows) + "\n")
for r in rows[1:]:
    c = r.split("\t")
    print(c[0][-18:], c[1], c[2], "s0", c[3], "moves", c[4], "final", c[6], "sc", c[10], "shorts", c[7], "int", c[8],
          "t", c[9])
