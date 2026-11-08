---
name: plan-autopsy-via-label-optimistic-check-rfc
description: Before a finisher/via diagnose on autopsy "via"/"free" opens, check E265 and the approved-unapplied clearance RFC; the label is optimistic
metadata:
  type: feedback
---
Autopsy "via"/"free" paths use a smaller gap than the board's real rule (RFC 2026-10-28, approved, never applied:
helper waited for "A for both"). E265 (10-31): KiCad rejected 29 of 30 autopsy paths. E434/E435 (11-07) re-learned
it: finisher no path at 0.244 and 0.05 mm on Aleste (replay matched only 6/21 by name: a matching artifact, not
proof they aren't open; don't tell the owner "not in DRC" from a name match).
**Why:** three diagnose steps spent rediscovering a known label error.
**How to apply:** when a plan targets autopsy free/via opens that our search can't lay, first `exp similar` with
"finisher grid no path autopsy" and rg comms/rfc for autopsy; push the RFC to the owner instead of a new diagnose.
