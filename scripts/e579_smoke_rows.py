"""Write a 2-row smoke file for e579_dev_table.py from stored e581 r1 results: python scripts/e579_smoke_rows.py <out.jsonl>.
The typed opens (1) prove nothing: the table must show the autopsy's own causes."""
import json
import sys

d = "runs/e581/out/r1/"
rows = [{"board": b, "run": 1, "arm": "v74", "kind": "own", "opens": 1, "vias": 0, "seconds": 0, "shorts": 0,
         "drc_errors": 0, "routed": d + n + "/routed.kicad_pcb", "input": d + n + "/placed.kicad_pcb"}
        for b, n in (("bobc", "bobc_matrix_clock"), ("ch_own", "kitspace_120-channel-test-board"))]
open(sys.argv[1], "w").write("\n".join(json.dumps(r) for r in rows) + "\n")
