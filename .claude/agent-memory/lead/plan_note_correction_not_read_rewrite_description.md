---
name: plan-note-correction-not-read-rewrite-description
description: Builder repeated a gate that a lead bd note had corrected (E575 run-1 gate) -> put corrections in the bead description; one-board-driven CALL -> override pending per-net read
metadata:
  type: feedback
---
A gate correction written only in bead notes was not used: the builder's handoff (E575, 12-05) repeated the stricter gate from the description. Rewrite the description itself (`bd update <id> -d`), keep notes for history.
**Why:** builders read the description as the spec; notes are long and stale-heavy.
**How to apply:** any changed gate/rule -> new description, say "description now holds it" in STATUS.

Also (E573 12-05): a pre-registered CALL that fires on the pooled count but one board holds half the opens (epapercard 20/38) -> rule it as fired, record an override of the consequence (no RFC yet) pending a one-step offline per-net read of that board; don't relabel by dropping the board. Related: [[plan-prereg-count-clause-premise-refuted]].
