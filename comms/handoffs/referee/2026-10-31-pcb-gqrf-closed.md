# Handoff: pcb-gqrf CLOSED (E252 own-finisher-v1 gain, one run)
- Run own-finisher@v1-e14-c1 on dev-v2-rs2, 56 boards ok: clean 46 vs v40 46/46, 0 lost, 0 gained. T0/T1 0. Mean T2 .9951 vs .9938/.9928.
- Opens 280 -> 128 (free 62->21, via 136->43, wires 69->51, walled 13->13). Pass mark 180 met. Finisher ran (own_finisher lines in 17 err logs).
- Runtime sum 26756 s vs 27880 s (v40 c2).
- Not checked: per-board DRC error counts vs v40; per-board opens (not in summary.json).
- Verdict E252 gain filed; evaluated.txt has "own-finisher@v1 e14 gain-unconfirmed". No scoreboard/reports json written.
- Autopsy: runs/autopsy/own-finisher@v1-e14-c1/dev-v2-rs2. Scripts: runs/referee/pcb-gqrf/ (cmp.py, per.py, per2.py).
- NEXT: 2 confirm runs (program.md gain rule) before any champion change; lead decides. Clean count did not move, so a clean-board champion promotion is unlikely.
- Bash quirk: heredocs with braces are refused; write scripts with the Write tool.
