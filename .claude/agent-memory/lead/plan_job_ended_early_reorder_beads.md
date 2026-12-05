---
name: plan-job-ended-early-reorder-beads
description: Job ended hours before ETA (E573 1.6 h est, 30 min real) → launch the waiting long job first, drop the dep, read beside it; a diag's "cause mix" rule can flip on one board
metadata:
  type: feedback
---
E573 fresh-board job, ETA 12:30, ended 11:21 (small boards finish fast). The E575 7 h launch was blocked by a bd dep on the read bead.
**Why:** a dep on a read step idles the machine for a whole builder step; reads are light (no Freerouting) and can run beside the job. Also the builder starts its in_progress bead first, so set the read bead back to open.
**How to apply:** at PLAN, check `exit_code` in runs/jobs/<id>/ before trusting a STATUS ETA; if done, `bd dep remove` long-launch ← read, reopen read bead. For a cause-share CALL, report shares with and without the largest board (E573: epapercard 20 of 38 opens flips DIFFERENT→SAME) and check opens-free boards' DRC v designer's board as control.
