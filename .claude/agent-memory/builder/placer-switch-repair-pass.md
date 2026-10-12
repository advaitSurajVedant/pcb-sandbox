---
name: placer-switch-repair-pass
description: How to add a placer constraint switch without disturbing boards that have no violation (repair pass after v4, not strict re-placement)
metadata:
  type: feedback
---

A new placer constraint (v5 --copper-edge, v6 --copper-contact) must leave boards without a violation byte-identical to v4.

**Why:** strict cell-conservative checks inside construct/refine (v6 first try) moved 14 parts on a board with no real
contact (Photodiode_dethead), breaking the registration rule "changed boards must have had a placer-made entry".

**How to apply:** run v4's construct+refine unchanged, then a `repair()` pass: detect exact contacts (grown rects, no grid
snapping), lift only those parts and re-place with the strict cell check; keep the old cell when none (count it).
Screen with scripts/pv6_run.py (same_as_v4 column). Bash: no heredocs in compound commands; use Write for scripts.
