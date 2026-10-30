---
name: plan-whole-board-gate-kept-zero-per-net-accept
description: E242 s2 model spots beat random 11 vs 1 nets but a whole-board "no new DRC" gate kept 0 (leftover dangling stubs) → spec per-net accept + strip dangling before the gate
metadata:
  type: feedback
---
When a finisher shows a clear signal (E242 s2: model spots connect 11 of 29 via-cause nets on 120-channel + PSLab,
random 1, none 0) but keeps nothing because one board-level gate fails (+16/+4 track/via_dangling, hole_to_hole from
spots whose route did not finish), the next spec adds: strip dangling pieces after import, a drill-clearance filter
on candidate spots, and per-net accept (keep a net's new copper only if it adds 0 DRC). Judge by opens KEPT, not connected.

**Why:** an all-or-nothing gate turns a working model into "kept 0" and reads as a NO-GO for the wrong part.
**How to apply:** any finisher/add-only stage spec: write per-net accept into the change and "kept" into the GO line.
Related: [[plan-via-opens-have-no-blockers-rip-nothing]].
