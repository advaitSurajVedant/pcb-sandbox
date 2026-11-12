---
name: plan-launch-bead-needs-stages-flag
description: A read rule built on per-stage deletion rows needs PCB_STAGES=1 in the launch bead; E521 could not measure per-wire deletions because v68 ran without it
metadata:
  type: project
---
A diag that reads "which stage deleted what" is unreadable when the run had stage snapshots off (E521 on v68: only log
counts + per-net length, against an assumed last Freerouting file p2-out-2). E520's launch bead had the per-arm
deletion read rule but no PCB_STAGES=1; added 11-12 15:05.

**Why:** a 6-hour job whose read rule needs data the run does not keep is wasted.
**How to apply:** when a read rule names per-stage or per-wire rows, grep the launch bead for PCB_STAGES before it goes
ready; a lost-copper check must name the last FR output from the log, not assume it. Follow-up all-board count = E522.
Strategy 11-12 15:05: E520 NO-HEADROOM -> RFC retire bus-first main line. See [[plan-oracle-arm-wins-via-control-mechanism]].
