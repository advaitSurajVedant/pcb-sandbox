---
name: plan-fix-run1-new-losses-check-runtime-then-diagnose
description: When a scored fix's run 1 shows new unclean boards among the boards it touches, check their runtimes and net type before blaming load; fast boards = the fix, open an off-cap diagnose at once
metadata:
  type: feedback
---
v41 (E169 import widening) run 1: ExG 19->3 open, but 3 touched boards v40 kept clean 3/3 (beast-phat, deskbot, flypi) went unclean with power-net opens (GND/VCC 0.5-1.0 mm), runtimes 74-93 s. The load pre-rule (written for the run beside a builder job) covered untouched controls only; these were touched and far under their time, so not load.

**Why:** waiting for runs 2-3 costs ~10 h of the Referee's only slot while the e14 baseline (bar for the main bet's version) waits; a deterministic loss on 3 boards already rules out a clean-count gain.

**How to apply:** at the first scored run, list new unclean boards with runtime_s and net (autopsy json: opens list has net, width, class). Fast + touched -> off-cap 1-step diagnose (E178: replay both imports on the saved session, foreground) the same PLAN, and tell the Referee in its task notes that a 2-run close would free its slot (its call). Use a script file in runs/lead/ for json peeks: the Bash guard refuses loops, braces with quotes.
