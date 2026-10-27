---
name: plan-why-new-check-beads-not-only-exp-similar
description: exp similar only searches lab experiments; a pre-8.0 bead (pcb-sxa7, near-clean boards read 10-23) had done the E172 work, so a why-new "never looked at" was false — bd search before writing why-new
metadata:
  type: feedback
---

Before writing a --why-new that says "nobody looked at X", run `bd search "<words>" --status all` and rg STATUS.md
Risks too: `lab.py exp similar` only matches lab experiments (E0xx+), not pre-8.0 beads.

**Why:** E172 (10-27, near-clean boards Balthazar/nunchuk/poncho/pwm) claimed no past look; STATUS Risks and bead
pcb-sxa7 (runs/builder/fr-keepout-near/stage-read.md) had already listed every open and its stage ("fallback").
lab.py has no exp edit, so the false why-new stays in the record.

**How to apply:** if caught after `exp new`, append the correction to the builder bead (bd update --append-notes:
start from the old table, measure only the new part) and say it in the handoff. The new part here was real: whether
Freerouting laid the wires and our import deleted them (E168-E171 findings came after pcb-sxa7). See
[[plan-check-similar-before-why-new-data-scale-claim]].
