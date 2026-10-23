---
name: review-pending-pin-move-repoint-on-screen-yes
description: REVIEW with a queued pin-move (measuring) task to the router champion while a newer router version screens - note on the pin task that YES re-points it to the new version
metadata:
  type: feedback
---
When a pin move to router champion vN waits (e.g. on a release bump or the job slot) and a newer version v(N+k) is
screening against vN, append a note to the pin task: screen YES -> pin the new version instead (its command from its
registration commit), NO -> vN as written. Pre-rule it in the ledger row too.

**Why:** c20261022-235633-c1: pcb-d90n (pin to v40) waited on e12 while pcb-olus screened v46; pinning v40 and then
v46 would cost two measuring runs under the 1-in-5 cap, for one decision.
**How to apply:** use `bd update <id> --append-notes`; also when a screened version is a stack of fixes, record which
lever actually acted in the builder rows (v46: the post-retry never fired, guard + trim did). Related:
[[review-window-spent-gate-waits-on-scores-never-idle]], [[plan-pin-move-spec-from-registration-commit]].
