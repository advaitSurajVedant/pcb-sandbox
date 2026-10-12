"""Table of the js-v3 trial: usage python3 scripts/js_v3_table.py <out.tsv> <setting>:<dir> ...  (informational).
Reads <root>/<dir>/<board>/info.json and out.moves.jsonl; T2/shorts/integrity from eval.metrics.tiers."""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, os.getcwd())
from eval import metrics  # noqa: E402

root = Path("runs/builder/js-v3")
rows = ["board\tsetting\tstate0_unc\tfinal_unc\tsets_planned\tmoves_tried\tmoves_kept\ttotal_s\tshorts\tintegrity_ok\tT2"]
for a in sys.argv[2:]:
    setting, d = a.split(":")
    for bd in sorted((root / d).iterdir()):
        if not (bd / "info.json").exists():
            continue
        info = json.load(open(bd / "info.json"))
        t = metrics.tiers(f"data/boards/{bd.name}/input.kicad_pcb", str(bd / "out.kicad_pcb"))
        s0 = (info.get("state0_value") or {}).get("unconnected")
        rows.append("\t".join(str(x) for x in (
            bd.name, setting, s0, info.get("final_unconnected"), info.get("sets_planned"), len(info["moves"]),
            info.get("kept_moves"), info.get("wall_s"), t["T1_shorts"], t["T0_integrity_ok"],
            t["T2_legal_completion"])))
Path(sys.argv[1]).write_text("\n".join(rows) + "\n")
print("\n".join(rows))
