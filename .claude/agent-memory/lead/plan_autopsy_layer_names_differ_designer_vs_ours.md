---
name: plan-autopsy-layer-names-differ-designer-vs-ours
description: autopsy measure reads 0 on one board while a builder box count shows plenty (ExG signal on planes 0.0 vs 182 mm) → check the names it matches across the designer's file and ours (Inner1.Cu vs In1.Cu)
metadata:
  type: feedback
---
When an autopsy measure reads 0 on a board but a builder's own count shows a lot, check whether it compares
the designer's board with ours by NAME. ExG (2026-10-26): designer file names inner layers Inner1.Cu/Inner2.Cu,
ours In1.Cu/In2.Cu; _planes keys by designer names, _signal_mm looks up ours → signal_mm_on_planes "ours 0.0",
while E144's box count had 182 mm on In1/In2. I had told E143's builder "closing planes changes nothing on ExG"
from that 0.0 — wrong.

**Why:** tools/autopsy.py is human-owned and its numbers judge experiments; a name mismatch silently zeroes a target.
**How to apply:** before writing "the measure says 0 so arm X is moot", Read the helper (rg -n "def _planes" etc.,
~20 lines) and compare d['layers'] vs the routed board's layers in the autopsy JSON. Fix = RFC to the owner
(tools/), builder measures by stack position meanwhile, correct the task note with --append-notes.
Related: [[plan-owner-example-board-measure-reads-zero]].
