---
name: plan-knob-splits-boards-choose-per-board-and-bash-guard
description: PLAN when every arm of a knob wins some boards and loses others (E140 take-back shares) → stop, new exp chooses per board; plus the Bash guard blocks shell functions and $VAR in bd commands
metadata:
  type: feedback
---
When all arms of one knob trade boards (E140: 15% take-back PSLab 11/120ch 40 but karabas 143; 72% the reverse; v40 63/61/19), stop the knob search and open an exp that chooses per board (E148: a plain board fact first, as the old pre-rule named, else run both and keep the better). A good model whose hard use fails (E145 0.821 held-out, hold walls nets in) → stop with a card, new learn exp with a softer use of the same model (E149: model picks which plan wires stay).

**Why:** another share or threshold sweep is the same knob; the evidence says the boards differ, not the share.

**How to apply:** for bd tasks in Bash, no `f(){ ... }` functions and no `$VAR` (guard: "brace with quote", "simple_expansion"): one `bd create ... | grep -o "pcb-[a-z0-9]*"` per line, then `bd dep add` with the literal ids in the next call. Related: [[plan-bracket-take-back-share-fold-into-next-job]], [[plan-bd-deps-blocks-direction]].
