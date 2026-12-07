---
name: plan-launcher-free-not-record-layout
description: E597 launcher's "FREE/our placer" arm was a different layout from the record's picked one (USB-C 38/42 parts moved); hash-compare FREE vs stored record layout before any long launch
metadata:
  type: feedback
---
Before launching a placement job whose check says "FREE in the record band", sha1 + per-part position diff the launcher's FREE placed.kicad_pcb against the record's stored picked layout (runs/e595-repair/out/<board>/placed.kicad_pcb). E597 (12-07): e589_launch build_layout (state0 + --copper-contact) moved 38 of 42 parts v the joint-search v10 pick.

**Why:** a 6-7 h job would have gone VOID on the band check; the same confound sits under E589-E596 "our placer's spot" claims (E594 avr_frs).

**How to apply:** band arm = byte copy of the record layout (RECORD x3, run first so the next PLAN reads it in ~1 h); launcher layout = OWN x1 for attribution. Also read the launcher's rank/selection key: E597's rank_board sorted spots by distance to the designer's reference poses (oracle a pipeline never has) → spot id order. Builder's "no diff" vs an earlier job is not "no diff vs the record". See [[plan-diag-launcher-command-not-pipeline]], [[plan-free-arm-beats-record-compare]].
