---
name: plan-prelaid-copper-shifts-cause-to-via
description: Pre-laid FIXED copper at pins failed twice on karabas-nano (E197 stubs 38.3 open, E200 ribbons 49 vs plain 22; via-cause 5 -> 15-16) by covering via spots and rip-up room; next pre-route tries leave wires movable (E201), gate on total opens + via-cause
metadata:
  type: feedback
---
Pre-laid fixed copper next to pins moves opens to another cause instead of removing them, and it held across two designs:
- E197 (10-29): straight stubs from all 239 long-row pins, 3 runs vs plain v40: opens 38.3 vs 22.0, wires 16.7 vs 14.7, via 14.7 vs 5.0.
- E200 (10-29): ribbons, 106 wires in 19 designer-matching groups, all legal: opens 49 vs 22, wires 23.7 vs 14.7, via 16 vs 5, free 9.3 vs 2.3, vias 292 vs designer 555. Even the target cause got worse.

**Why:** Freerouting cannot move fixed wires, so they take via spots beside pins and the rip-up room; a gate on the target cause alone would miss the shift.

**How to apply:** any pre-route idea (D013 ideas 3-5, corridors) must leave its wires movable (unlocked, DSN not protect) or reserve room only until laid (E201: bundle nets routed alone, then released). GO bar always has total opens, shorts, DRC not rising and via-cause per run. When the read is a single compare.json with a clear NO-GO, the lead reads it at PLAN and closes the read task (saves a builder step). Related: [[plan-two-half-gate-one-half-strong-directive-go]].
