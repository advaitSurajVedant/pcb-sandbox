---
name: plan-flipper-boards-early-finish-retry-lever
description: PLAN with the only line's last queued step in flight -> read flipper boards' stored stage JSON; early finish + varying passes = whole-route retry lever
metadata:
  type: feedback
---
When the only reopened line has one queued step left (Never idle would run dry next), read the champion's flipper boards
(clean in some of the Referee's runs only) in their stored candidate.log line-2 JSON (reroute rounds/before/after,
fallback_start_s). If they finish far below budget_s and the stage input already differs between runs, the
lever is a whole-route retry in the time left that keeps the better end score (inert on boards clean on attempt 1). Clean
in every run on 2 flippers = a gain, so pre-create that builder task (blocked by the step in flight) with its submit rule.

**Why:** PLAN c20261022-043815: v37's wavegen/hm-mod-rpi-rtc ended at 14-59 s of 560 in all 3 e10 runs (runs/lead/flip_stages.py);
wavegen's reroute input varied (1 vs 2 opens), so retrying only the later stages would not reach it -> pcb-n5fn (v40).

**How to apply:** use a python file for the parse; `{...}`/`$i` in Bash is refused. If the step in flight fails its
submit rule, note on its bead that the line goes on to the queued step instead of re-parking. Related:
[[review-park-last-active-line-never-idle-to-queued-reopen]].
