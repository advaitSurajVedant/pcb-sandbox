---
name: champion-run-lookup
description: A router champion needs its own id (fr-keepout@v13) and run copy, because report_candidate reads champion rows from runs/eval/<id>/<suite>/ and other roles overwrite those dirs; published baselines rebuild summary.json byte-identically
metadata:
  type: project
---
The first router promote (2026-10-08, pcb-8a7: dev-v1 champion fr-keepout@v13) showed that
report_candidate.baseline() loads champion rows from `runs/eval/<champion id>/<suite>/summary.json`. With
champion id = candidate spec id, the next version is compared with itself. Main-tree runs/eval/<id>/ dirs are not
safe either: a builder subset run at 09:18 overwrote runs/eval/fr-keepout/dev/summary.json (1 row).

Recovery that worked: `python3 runs/referee/rebuild_summary.py <published baseline> <out>` inverts
eval/baselines/publish.py. It wrote a summary whose sha256 equals summary_sha256 (97 rows) to
runs/eval/fr-keepout@v13/dev/. Tool fix: pcb-urr.

**Why:** a self-compare only shows up as rows_equal False in the report, so the decision would look valid.
**How to apply:** before any dev score after a promote, run `python3 runs/referee/check_champ_run.py
<champion_results> <champion_run>`; it must print EQUAL. Rebuild the run if it does not. See [[gpu-run-detached-eval]].
