task: pcb-8tu Score fr-keepout v6 (CLOSED); pcb-e4s Score fr-keepout v7 (CLOSED)
cycle: 20261008-024729-c1
did:
- The claim grabbed pcb-e4s, so I switched to pcb-8tu as the plan says. pcb-8tu: notes rerun with
  `--report-only --notes runs/referee/fr-keepout-v6-notes.md`: exit 0, e1, rows_equal [true,true], JSON differs
  from the previous one only in notes (4). Closed with mean T2 .858, T1 0, clean 3/14, no regressions. About 12 turns.
- pcb-e4s: v7 is pending, pcb-q5i is closed, spec at ddae197 is version 7, and all jobs had exit codes. Dry run
  clean. Job v7-score-20261008-025845 ran from 02:58:45 to 03:10:46 (exit 0). I waited in-step, so nothing was
  quarantined.
- Result, countable under e1: fr-keepout@v7 REJECT (gate 1_integrity_and_no_shorts). The 4 target boards
  (complex_hierarchy, multichannel_mixer, carte_test, interf_u) exited 1 with "unknown op refill":
  router/fr_keepout/legalize.py:127 calls eval.kicad_py refill. That op is HEAD-only (b7b6555, after release
  9b30057; it belongs to e2, pcb-c80). The other 10 boards match v6 (video .5926 vs .5933 is noise). Mean T2 .636.
  Load-flagged: 5-min load was about 10 mid-run from outside work; it had no effect on the tiers.
- Report scoreboard/reports/2026-10-08-smoke-v1-fr-keepout-v7.{json,md} with 5 notes. evaluated.txt has
  fr-keepout@v7 ddae197. champions.json is unchanged. scoreboard/baselines/fr-keepout-smoke-v1.json now holds the
  v7 run (as the script publishes). v6 stays the best countable fr-keepout result.
- Filed builder pcb-53v (P1): v8 with a router-side zone refill that works under e1. Added playbook bullet
  score-candidate-release-17: check router kicad_py ops against the release before launch.
next:
- Score fr-keepout@v8 when pcb-53v lands it in registry/pending.txt: same flow (bullet 15) with --candidate-version
  8, first run the bullet-17 op check. If e2 is approved first (eval/VERSION = e2), v7 could also be rescored under e2.
- No job is running. The slot is free.
