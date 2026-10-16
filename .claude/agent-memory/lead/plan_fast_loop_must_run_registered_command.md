---
name: plan-fast-loop-must-run-registered-command
description: PLAN check when a builder's flag-OFF control loses boards the Referee reads clean - its script likely drops the base version's registered switches
metadata:
  type: feedback
---

When the builder's fast loop reads a board unclean with its new stage OFF where the Referee's rows read it clean, first
compare (1) the case input's sha256 with the Referee row's input_sha256 and (2) the script's argv with the registered
"command" in router/candidates/<line>.json. At PLAN c20261015-173220 the inputs matched but scripts/v29_run.py and
v29_off.py ran `router.fr_keepout IN OUT 300 k [--fr-ripup]` without v25's --grid-net-width --reroute-net-width, so
v29's whole fast loop was v21's command + rip-up (wavegen/bypass are v25's width-switch gains). Took 4 calls.

**Why:** default-off switches pile up per version; a hand-built argv silently tests an older base, and the builder's
"no clean board lost" check goes blind.
**How to apply:** in every builder router spec, require argv built from the registered command (+/- one switch), and
an OFF check on 2 boards the Referee reads clean before any ON routes. Related: [[review-submit-by-intent-when-stage-kept-nothing]].
