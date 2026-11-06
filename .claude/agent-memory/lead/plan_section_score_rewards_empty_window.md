---
name: plan-section-score-rewards-empty-window
description: E385 s2 section score rose when the window was emptied (Aleste 0.368->0.502 with 79 opens) and FR saw 1700-3600 start violations on the untouched board → check score's open weight and an identity arm before judging a window harness
metadata:
  type: feedback
---
A window-quality score built to gate a refine loop rated a stripped window (79 opens) above the routed one: opens weighed less than vias/bundle terms. Same step: Freerouting reported 1700-3600 violations on the UNTOUCHED window DSN (rules mismatch), so 0/12 put back whole said little about the idea.
**Why:** a refine loop gated on such a score would keep deletions; a harness with mismatched rules fails for plumbing reasons, not the idea (third window harness at 0, after E139, E267).
**How to apply:** before a window/section harness is judged, require (1) an identity arm (put original copper back, no routing: whole, 0 new DRC), (2) start violations near 0 on an untouched window, (3) score of an opened window < routed one. See [[plan-window-reroute-putback-gate]].
