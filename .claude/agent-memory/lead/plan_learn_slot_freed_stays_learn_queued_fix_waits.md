---
name: plan-learn-slot-freed-stays-learn-queued-fix-waits
description: Learn exp stopped (E149) while a queued non-learn fix (legalize segment delete) was promised that slot: Direction keeps a learning bet open, so the slot stays learn; the fix waits for the scoring exp's verdict
metadata:
  type: feedback
---
When a learning-bet exp stops and a queued fix (not learning) was earmarked for "the freed slot", check program.md Direction: main bet + learning bet + one more. The freed learn slot goes to a new learning exp; the queued fix takes the "one more" slot when that exp (often the one being scored) ends. Say the change plainly in STATUS Now.

**Why:** otherwise the learn directives (D006, D009, D012 on E149) are left with only stopped exps = parked, and the cap is still 3.

**How to apply:** derive the next learn test from the failed part (E149: threshold set the share 82% on PSLab → E153 fixes the share per board, model ranks only). Relinking directives needs `directive read D<n> --exp E<n> --reading ... --plan ...` (no --note-only form). `exp new` output tail shows only the similar list; confirm creation with `exp list`. See [[plan-directive-orphaned-after-exp-stop]], [[plan-cap-full-fix-ready-builder-idle-queue-not-diagnose]].
