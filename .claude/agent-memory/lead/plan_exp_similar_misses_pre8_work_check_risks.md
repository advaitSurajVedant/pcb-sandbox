---
name: plan-exp-similar-misses-pre8-work-check-risks
description: lab.py exp similar only knows pcb 8.0 experiments; before speccing a new exp on named boards, rg STATUS.md Risks / bd search for pre-8.0 tries on them and put "already tried" in the spec
metadata:
  type: feedback
---
`lab.py exp similar` said "nothing close" for walled power pads (E068, 10-24), yet STATUS.md Risks held a long pre-8.0
history on pwm-2420 pours (pcb-jp64, pcb-r0xj: whole-board pour 4/5, pour + path detour 5/5 on bare starter, no room
on v40's finished boards).
**Why:** pre-8.0 work lives in beads and STATUS Risks, not in lab/experiments, so the similarity check cannot see it.
**How to apply:** when a new exp names boards, one `rg -n "<board>" STATUS.md` (or `bd search "<board>" --status all`)
before writing the spec; add an "Already tried (do not repeat)" paragraph with the bead ids. See [[plan-relink-directive-from-stopped-experiment]].
