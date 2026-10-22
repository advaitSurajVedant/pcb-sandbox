---
name: plan-lever-clause-names-probe-form
description: PLAN — a PART 1 "lever exists?" park clause must name the form its probe uses (e.g. whole-board vs pad-shaped pour), else a k<N close leaves an ambiguous untested form
metadata:
  type: feedback
---
A pre-ruled lever-check clause ("pour alone joins < 5 of 5 -> no lever") must say which form the probe tests and
whether other forms are covered by the close.

**Why:** pcb-3b49 (2026-10-22, fr-keepout v41) probed whole-board GND/+3V3 pours on pwm-2420: 4 of 5, closed
"no lever"; the builder flagged that pours shaped to U1's pad groups (no overlap) were never tested. The clause's
wording ("no routing order can clean this board with a pour") claimed more than the probe showed, so REVIEW had to
leave the shaped form as a PLAN choice instead of a clean park.

**How to apply:** in the spec, write "probe form: X; a close covers X only" or list the fallback form inside the same
PART 1 (cheap: same script, one more variant). At REVIEW, honor the close for the tested form; offer the untested
form as a separate 1-step probe with its own pre-ruled clause, not as a reopen of the closed one.
Related: [[plan-test-lever-inertness-before-building]].
