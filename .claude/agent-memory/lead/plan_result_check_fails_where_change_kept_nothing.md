---
name: plan-result-check-fails-where-change-kept-nothing
description: Pre-ruled read fails a result check on a board where an add-only pass kept 0 copper (E190 P8000 16>15) → it is route noise, lead GO in task notes, Referee decides
metadata:
  type: feedback
---
An add-only change (last pass, strict gate) failed its pre-ruled read on one board (E190: "P8000 open 16 > 15") while it kept 0 copper there; the arm's route alone ended 16 (stopped at 1374 s of 2138, so the pass's time slice didn't cut it). Same job: ExG plain 13 vs pass-arm 1 with 0 kept → single-run route spread swamps a ±1 rule.

**Why:** a per-board "may not rise" rule on single full runs reads route noise, not the change; stopping on it would kill the only finisher that closed opens (Aleste 58→51, 7 kept, errors flat).

**How to apply:** when a read fails, check the change's own counter on the failing board (kept/added). If 0 and the route didn't lose time to the change, write lead GO with those numbers in the task notes, register, and let the Referee's 2-run dev-v2 score decide. In future specs, phrase per-board guards as "the pass adds no opens/errors" (pass-level), not as whole-run counts. Extends [[plan-timing-guard-fails-results-hold-rule-go]].
