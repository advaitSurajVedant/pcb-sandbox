---
name: plan-owner-example-board-measure-reads-zero
description: PLAN rule when an owner directive points at a board and the autopsy measure the owner's experiments are judged by reads 0 there (D012 ExG: 0 bundles, 2 needless vias)
metadata:
  type: feedback
---

When a directive names a board as its example, first read the autopsy numbers its experiments will be judged by on THAT board. D012 (2026-10-26): owner saw the designer fan ExG's chip signals out with no vias; the order test gave ExG 0 bundles, 2 needless vias (designer 0), 0.0 mm signal on planes — the measure couldn't see the problem, so E142/E143's ExG checks would read 0 vs 0.

**Why:** a fix judged by a measure blind to the owner's example "passes" or "fails" on noise, and the owner reads it as ignoring their advice ([[plan-directive-measured-where-n-a-reopen-unrun-exp]]).

**How to apply:** put the diagnose of the measure on the example board first (p0, E144 s1), chain the fix experiment on it (bd dep add), tell the owner the gap in plain words in the reading. tools/autopsy.py is human-owned: builder writes the corrected finder in scripts/ + an RFC.
