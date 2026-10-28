---
name: plan-per-board-run-label-noise-measure-first
description: Per-board learn labels from one time-limited run looked like noise (E185 via cost: every changed cost beat default, no trend) → spread gate must test noise; diagnose repeats before the next learn exp
metadata:
  type: feedback
---
A learn experiment whose labels are one time-limited Freerouting run per board/setting (E185: best via cost per board, 20 boards) passed its spread gate but the model tied a fixed setting (1156 vs 1155 opens). The table showed noise: draco 163 → 137/142/129 at all three changed costs, Roomba 33 → 26/26/23, Lys 15/13/21/18 with no trend; two rows broken (opens > connections with partial 1.0).

**Why:** a spread gate ("best setting differs by 2+ opens on 6 boards") is passed by pure run noise; Freerouting under time limits and shared load moves 10-30% run to run (also v40 120ch 37 vs 25). The owner (D006) also asked for a couple hundred boards; 20 was below it.

**How to apply:** before a learn exp on per-board run labels, pre-rule a noise check (repeat ≥2 runs of the same arm, or a one-thread fixed-pass repeatable run) and compare effect vs spread; sanity-check label rows (opens ≤ connections). E191 is the diagnose for this; read with scripts/e191_read.py. Related: [[plan-label-fails-new-label-source-and-scale]].
