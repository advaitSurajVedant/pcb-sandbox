---
name: plan-chained-chip-groups-one-trunk
description: Per-pair bundle lay fails on chip-to-chip chained buses (E318 Aleste D1-D2..D15-D16, run -1.6 mm, 177 wires short_blocked) -> diagnose chains as one trunk (E320)
metadata:
  type: project
---
E318 (11-03): with a legal pad check, our lane lay put 48/116 Aleste bus wires, 0/11 via rows. 26 of the 38 failed groups were
neighbouring-chip pairs (D1-D2, D2-D3 ... D15-D16) whose pin rows overlap (run_mm -1.6): the bundle finder splits one bus
chained across 16 chips into pairs, and a short straight/L lay per pair has no room. Earlier lays that "covered" more were
illegal (crossed other nets' pads in their own group: 15-59 shorts), so E315's 42 nets were overstated.

**Why:** a bundle score/lay built on adjacent-pin PAIRS misses buses that tap many chips in a row.
**How to apply:** before another Aleste lay, read E320's table (chained-trunk wires vs 177; bar 120). If chains dominate,
spec a trunk-with-taps lay; also check any lay's legality (other-net pads in own group) before trusting its coverage.
Related: [[plan-ceiling-passes-own-lay-fails-gate-coverage]].
