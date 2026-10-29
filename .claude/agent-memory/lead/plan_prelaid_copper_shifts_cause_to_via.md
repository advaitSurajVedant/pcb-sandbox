---
name: plan-prelaid-copper-shifts-cause-to-via
description: Pre-laid fixed copper at pins (E197 straight stubs on karabas-nano) cut wire-blocked opens little but pushed opens into via-need (5.0 -> 14.7) by covering via spots; gate later pre-laid-copper exps on total opens and report via-cause
metadata:
  type: feedback
---
Pre-laid fixed copper next to pins moves opens to another cause instead of removing them. E197 (10-29): straight stubs from all 239 long-row pins on karabas-nano, 3 runs each vs plain v40: opens 38.3 vs 22.0, wires-cause 16.7 vs 14.7, via-cause 14.7 vs 5.0, vias 283 vs 356 (only 116 of 239 stubs left a via spot).

**Why:** a target-cause-only gate (wires-cause halves) would miss a run where total opens rise through another cause.

**How to apply:** any experiment that lays copper before the router (ribbons, stubs, reserved corridors; E200 and D013 ideas 3-5) needs in its GO bar "total opens, shorts, DRC do not rise" and must report opens by cause per run, especially via-cause. Related: [[plan-two-half-gate-one-half-strong-directive-go]].
