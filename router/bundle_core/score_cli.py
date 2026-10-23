"""uv run python -m router.bundle_core.score_cli <board> <rules_from> -> one JSON line {"score": [s, u, e], "opens": [[[x,y],[x,y]],..]}
(runs under uv: eval.drc needs packages the core's system python lacks)."""
import json
import sys

from eval import drc, metrics
from router.fr_keepout import reroute

from .yielding import open_pairs

board, src = sys.argv[1], sys.argv[2]
r = drc.run(board, rules_from=src, severity_overrides=metrics.POLICY, return_report=True)
print(json.dumps({"score": list(reroute.gate_score(r, r["unconnected"])),
                  "opens": [[list(a), list(b)] for a, b in open_pairs(r["report"])]}))
