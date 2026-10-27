---
name: plan-rules-switch-also-turns-on-plan-path
description: E180 spec first said "with_rules, PCB_E161=1 as E176" for a v40-only learn test; PCB_E161 also turns on the via-free plan path → spec its own rules switch
metadata:
  type: feedback
---
A v40-only test that needs the boards' design rules must not reuse PCB_E161=1: that flag also turns on the via-free plan path. Spec a separate rules switch (copy .kicad_dru/.kicad_pro into the work dir only) and a dry check that the planner is off.

**Why:** my own previous Next line warned about it, and I still wrote PCB_E161 into the E180 bead; caught only when reading STATUS for the rewrite (10-27).

**How to apply:** before writing a builder spec, read the last Next section's "note for the next ..." lines; reuse a harness flag only after naming everything it turns on. Related: [[plan-harness-workdir-no-board-rules]].
