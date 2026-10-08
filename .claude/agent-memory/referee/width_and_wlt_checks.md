---
name: width-and-wlt-checks
description: Per-candidate manual checks e3 lacks — zero-width fallback copper scores clean (pcb-9dk) — and score_release wlt_champ is [wins, losses, ties]; plus the dev-<tag> move_old collision
metadata:
  type: project
---
pcb-9dk (2026-10-08): fr-keepout v17's grid fallback drew 0.0 mm tracks on opulo pi-interface (board min track width
0). KiCad DRC passes them and e3 own_checks have no width check, so the board scored T2 1.0 / clean and was one of 2
T2 wins. Found only by reading the routed copper. RFC comms/rfc/2026-10-08-evaluator-track-width-check.md, bug pcb-p60.

score_release.py prints "wlt_champ" as [wins, losses, ties] (report fields comparison.wins/losses/ties). The v16 e3
close quoted "4-92-1" as if W-T-L; it is 92 losses (T5). Always quote W-T-L from the report fields.

score_release step 9 (move_old) renames runs/eval/<id>/<suite> to <suite>-<router tag> and fails AFTER the run if that
name exists (it did: dev-20c48ec). Check `ls runs/eval/<id>/` before launch and move the old dir aside by hand.

**Why:** a metric hole looks like a clean win; a post-run failure costs a --skip-run resume.
**How to apply:** for any candidate whose router draws its own copper, run `python3 runs/referee/width_scan.py <run>`
until a width check is released, and hold a promote that rests on narrow copper. See [[champion-run-lookup]].
