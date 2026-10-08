---
name: champion-run-lookup
description: A promoted router is recorded as <id>@v<N> with champion_run per suite; report_candidate reads that file, rebuilds it when missing and exits when its sha256 differs; main-tree runs/eval/<id>/ dirs get overwritten by other roles
metadata:
  type: project
---
The first router promote (2026-10-08, pcb-8a7: dev-v1 champion fr-keepout@v13) showed that the old
report_candidate read champion rows from `runs/eval/<champion id>/<suite>/summary.json`. With champion id =
candidate spec id, the next version would be compared with itself (only rows_equal False shows it). Main-tree
runs/eval/<id>/ dirs are not safe either: a builder subset run at 09:18 overwrote runs/eval/fr-keepout/dev/summary.json.

Fixed in pcb-urr (2026-10-08): report_candidate.baseline_rows uses champions.json `champion_run`, rebuilds it from
champion_results when missing (sha256-verified publish.py inverse), exits "champion rows were overwritten" on a
sha mismatch, and refuses champion id == candidate id. The report's champion.results.run names the file read.
Since then both smoke-v1 and dev-v1 hold fr-keepout@v13 with champion_run (lead rule: a dev promote also sets the
smoke champion; smoke never promotes on its own).

**Why:** a self-compare looks like a valid decision unless you read rows_equal.
**How to apply:** at every promote, write champion_run (runs/eval/<id>@v<N>/<suite>/summary.json) for every suite
the router now holds. `python3 runs/referee/live_champ_rows.py` loads all live champions through the tool (one JSON
line per suite, rows_equal must be true). On "overwritten": move the file aside and rerun; it rebuilds.
See [[gpu-run-detached-eval]].
