---
name: plan-stored-fr-rerun-budget-minus-fr-time
description: A stored-state rerun that fakes the first Freerouting call instantly leaves more time than the scored run; spec budget minus the stored FR wall so time-gated stages (whole-route retry) act as scored
metadata:
  type: feedback
---
When speccing a builder rerun from a stored Freerouting result (scripts/fr_post_one.py style: first FR call faked from board.ses), pass the router budget minus the stored first FR call's wall seconds, and have the table say whether time-gated stages (e.g. `--retry-left`, skipped "for time" in the scored run) ran.

**Why:** pcb-fhis (2026-10-22): Hort's scored v40 runs skipped the whole-route retry for time; an instant fake FR call would let the retry run and confound the guard OFF/ON read. Also the candidate file can hold an unscored later version (v41 = v40 + via price), so take the base command from the champion's registration commit (`git show da9944fc:router/candidates/fr-keepout.json`).

**How to apply:** any stored-state harness spec; pair with [[review-time-prerule-reads-retry-segment-not-harness-wall]]. Long spec text: write it with the Write tool to runs/lead/specs/ and pass `--body-file`; a Bash heredoc failed to parse.
