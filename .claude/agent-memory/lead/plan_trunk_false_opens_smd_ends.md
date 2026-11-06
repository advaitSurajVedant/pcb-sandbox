---
name: plan-trunk-false-opens-smd-ends
description: E392 (11-05) trunk false opens are an SMD-board problem only - through-hole Aleste 0/88, karabas 23/65 (wrong layer, off centre); led to E394
metadata:
  type: project
---
Freerouting credits planned trunks ending on through-hole pads (Aleste 88/88, start 1642->1465) but gave 0 credit to 23 of 65 karabas chains: 13 put B.Cu wire on F-only SMD pads with no via (a lay bug), 10 ended 2-6 um off the SMD pad centre.

**Why:** the core handoff was judged on Aleste; SMD boards hide a separate defect in the written trunk ends.
**How to apply:** when a core change is checked on hand-off credit, include an SMD-heavy board (karabas) beside Aleste; E394 fixes the ends (snap + pad layer/via). Related: [[plan-window-blocker-is-fr-dsn-read]].
