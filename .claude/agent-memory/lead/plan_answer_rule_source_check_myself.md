---
name: plan-answer-rule-source-check-myself
description: Builder skipped a "which DRC rule does the Referee use" check (E538 s2); one rg in eval/ answered it at PLAN — do such checks myself, gate the score bead on the rest
metadata:
  type: feedback
---
When a builder closes a version step with a "not checked: which rule/setting does the Referee use" item, answer it at PLAN with one rg in eval/ (E538: eval/drc.py run(rules_from=input) copies the input board's .kicad_pro, so offline DRC without it was the artifact, not the Referee). Spend the next builder bead only on what needs board work (P8000 copper legality), and create the score bead now, blocked on that bead (bd dep add <score> <check>; verify with bd ready -l role:referee).

**Why:** a whole builder step for a one-line lookup wastes budget; a score bead that goes ready before a legality check can burn a ~15 h job.
**How to apply:** any version with open "check X" items: lookup items yourself, board items to one bead, score bead blocked on it, gate text says "edge items count, no artifact exemption". See [[plan-diag-between-branches-name-defect]].
