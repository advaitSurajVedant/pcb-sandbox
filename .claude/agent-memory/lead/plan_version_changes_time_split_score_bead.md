---
name: plan-version-changes-time-split-score-bead
description: A version pre-checked on stored finished boards but registered with its time carved out of another stage (E501 v68) → score bead asks per-board stage split
metadata:
  type: feedback
---
When a post-pass version was pre-checked on stored, fully-routed boards but the registered version takes its time
from another stage (E501 v68: finisher gets 12% off the last-pass deadline), the screen conflates "earlier stage lost
time" with "post-pass closed N". The score bead must ask for per-board opens after the earlier stage vs the parent's
final opens, plus the post-pass's own delta; grep the slice code to name which stage pays (frozen FR or our own pass).
Also carry env flags verbatim and ask the Referee to confirm the pinned commit contains the new files (v67 lost a launch).

**Why:** otherwise a flat verdict reads "finisher useless", a loss reads "finisher harmful"; neither follows.
**How to apply:** any score bead for a version whose pre-check ran on a different time split than the registered one.
Related: [[plan-version-precheck-referee-tolerance]].
