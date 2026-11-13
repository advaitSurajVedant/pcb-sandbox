---
name: plan-base-gate-on-verdict-word
description: Launch bead gated on "base version accepted" stalls when the base gets no-gain but improves the target (v69 → E524 s3, 11-12)
metadata:
  type: feedback
---
A launch bead said "if v69 failed on P8000 or was not accepted, do NOT launch". v69 came back no-gain (clean 3/6 same) while P8000 improved 14->2 opens; a small builder would read "no-gain" as "not accepted" and bounce it.

**Why:** a same-job arm test (base v base+change) doesn't need the base accepted, only not broken on the target board.
**How to apply:** gate launch beads on a measurable condition (board lost, shorts), not on the verdict word; when a verdict lands, rule the gate in the bead description the same PLAN, and have the upstream bead defer the gated one to the running job's ETA.
