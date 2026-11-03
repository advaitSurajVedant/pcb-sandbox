---
name: plan-per-wire-layer-before-stopping-lay
description: One-layer bus lay failing (E322 s1 62/177) jumped to 148/177 when each wire chose its layer (through-hole pins, no vias); jam was pad gaps + open field, not pins
metadata:
  type: project
---
When an offline bus/trunk lay fails its gate on one layer, check the layer set before stopping the line: E322 s1 (B.Cu only, negotiated congestion) laid 62 of 177 Aleste short-blocked wires; s2 let each wire pick B or F at through-hole pins (no vias) and laid 148 (gate 120), 0 new DRC. Shared-cell map: open field 54%, pad gaps 46%, pin escape 0.4%, so the pin-escape fix was not needed. The designer's D0-D7 also use both layers (99 vias).

**Why:** a one-layer lay can fail on capacity alone (15 parallel tracks don't fit one layer between two connectors), which looks like a method failure. Related: [[plan-lay-arm-layer-set-vs-baseline]], [[plan-one-track-pad-gaps-negotiate]].

**How to apply:** before stopping a lay line, ask whether it used every layer the pins allow; map where cells are shared before speccing a fix. When the lay passes and two exps need the one job slot, spec prep bead (no job) → combined launch bead (`bd dep add <launch> <prep>`), so the main bet's route run does not wait for the other exp's job (11-03: pcb-vsxze → pcb-a3vrd).
