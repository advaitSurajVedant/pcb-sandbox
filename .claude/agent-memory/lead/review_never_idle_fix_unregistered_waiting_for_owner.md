---
name: review-never-idle-fix-unregistered-waiting-for-owner
description: REVIEW where the last Never-idle small fix closed with nothing registered and no line has a lever → WAITING FOR OWNER line at top of Now, builder follow-up as a [human] option, no-answer = cycles stay paused
metadata:
  type: feedback
---
When the fallback line's last planned small fix closes unregistered (its own pre-rule failed) and every other line is
parked or gated on a missed milestone, the REVIEW writes "WAITING FOR OWNER:" first in Now (program.md "No waiting
cycles"), rewrites the [human] line's default from "(a) happens" to "the cycles stay paused", and adds the builder's
unproven follow-up as a last option (d) with its odds — no bead for it.

**Why:** c20261023-122250-c1 (pcb-r0xj v47: plan acted on 5 v40-clean boards, limit 3). Never idle only says "take
up an owner idea without its protected budget"; the search net had none spent but is gated on M1 by the owner's own
plan, and the e12 bump is a human file — so nothing was left to start without the owner.

**How to apply:** check bd ready for both roles is empty and every deferred bead waits on the owner before writing
WAITING; keep options in letter order; Next lists what each answer starts. See [[review-park-last-active-line-never-idle-to-queued-reopen]] for the case where a reopen is already queued (then no WAITING).
Also (c20261023-124331-c1): even when the owner's answer already said "small fixes, then wait for my plan", add a fresh short [human] line on the pause (pcb moves answered lines out, so the WAITING would lose its question).
