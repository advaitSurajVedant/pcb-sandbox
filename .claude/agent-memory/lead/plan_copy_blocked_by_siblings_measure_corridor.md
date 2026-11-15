---
name: plan-copy-blocked-by-siblings-measure-corridor
description: Straggler copy beside neighbour failed because the bundle's own siblings fill the slot (E543 0/13) → gate the whole-bundle re-lay on a corridor-width measure first (E544)
metadata:
  type: feedback
---
When a one-wire fix fails because the blockers are the same bundle's own wires (E543: 8 of 13 Aleste stragglers blocked by siblings XD1/XD2/A7/D3/D5/RAS1), the next step is not another lay shape: measure whether the siblings' corridor has room for all N at pitch (span v N x (w+clr), via row of N) before any copper, with a NO-ROOM branch that feeds the open retire request.
**Why:** past re-lays (E223, E254, E516, E353) spent steps laying copper before knowing if room existed; --why-new must name "own footprint only, no other net moves, width gate" or it reads as E223.
**How to apply:** for any "rip and re-lay group" idea, step 1 = offline room measure with FITS/NO-ROOM counts; run `exp list` after exp new (dup-on-retry lesson). Related: [[plan-exp-new-created-despite-similar-print]].
