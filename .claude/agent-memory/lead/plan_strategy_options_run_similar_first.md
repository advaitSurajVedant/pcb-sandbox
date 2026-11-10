---
name: plan-strategy-options-run-similar-first
description: Lead-written strategy (11-10) first picked a window rip-up repair that E267/E339 had already failed; run exp similar on every option before choosing the pick
metadata:
  type: feedback
---
Run `lab.py exp similar` on each strategy option before writing the Pick, not after.
**Why:** 11-10 08:45 fallback strategy (strong-model step never ran) picked "window rip-up after Freerouting" as the new main bet; exp similar then showed E267 (window re-route failed before negotiation, 26 PSLab windows) and E339 (rip-and-put-back failed, 6 boards). Pick had to be rewritten to the untried option (DSN per-net layer rules, max similarity 0.27).
**How to apply:** in STRATEGY or a fallback strategy, one `exp similar` per option; an option over ~0.3 needs its why-new in the file. Related: [[plan-strategy-request-silent-stall-rfc]].
