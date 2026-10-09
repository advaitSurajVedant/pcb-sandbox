---
name: width-and-wlt-checks
description: Per-candidate manual checks e3 lacks — zero-width fallback copper scores clean (pcb-9dk), use compare_reports.py --width — and score_release wlt_champ is [wins, losses, ties]
metadata:
  type: project
---
pcb-9dk (2026-10-08): fr-keepout v17's grid fallback drew 0.0 mm tracks on opulo pi-interface (board min track width
0). KiCad DRC passes them and e3 own_checks have no width check, so the board scored T2 1.0 / clean and was one of 2
T2 wins. Found only by reading the routed copper. RFC comms/rfc/2026-10-08-evaluator-track-width-check.md, bug pcb-p60.

score_release.py prints "wlt_champ" as [wins, losses, ties] (report fields comparison.wins/losses/ties). The v16 e3
close quoted "4-92-1" as if W-T-L; it is 92 losses (T5). compare_reports.py prints W/T/L as wins/ties/losses.

pcb-zwy (2026-10-08): scoreboard/tools/compare_reports.py --new/--old <report.json> --width <run dir> replaces the
cmp_vN_vM.py / width_scan.py one-offs (counts only new copper vs runs/suites/<suite>/<board>/input). score_release
move_old now adds -prev-<UTC> when <suite>-<tag> is taken, and preflight refuses a missing --notes file.

**Why:** a metric hole looks like a clean win; hand-written per-run helpers pushed score steps past the turn cap.
**How to apply:** after every score, one compare_reports.py call with --width; hold a promote that rests on tracks
< 0.1 mm until a width check is released. A new finding gets its own bead. See [[champion-run-lookup]].
e4 (pcb-ni9, 2026-10-08) adds own check eval_track_width (floor max(input min_track_width, 0.1); canaries
zero_width_track/narrow_track with expect_types). Once e4's RELEASES line exists, --width is a cross-check only.
v17's kept dev run = runs/eval/fr-keepout/dev-956f47f (dirs are named dev-<router commit>); e4 rescore pi-interface T2 .6, T3 17.
