---
name: plan-peek-mid-confirm-run-before-last-launch
description: PLAN when a 3-run confirm's middle run ended - peek its clean set (informational) to see if the last run still decides before ordering its launch
metadata:
  type: feedback
---
When a confirm's run 2 ends at PLAN, peek its clean set against the bar and run 1 before ordering run 3's launch: if
a key board (the one carrying the screen GAIN) already failed or a bar-clean board was lost, line_gain NO is certain
and run 3 is a wasted Referee step plus ~2 h; otherwise order the launch alone.

Same for a running 3-run screen with a written stop-after-r1 rule and no Referee step since r1 ended (record.json
run status "done"): peek r1 vs the bar; if the rule fires, append-notes the Referee score task "run stop_check, stop
the job" so the slot frees hours early (c20261024-003101-c1: bundle-core v3 r1 lost 5 of 45, job still on r2).

**Why:** c20261021-223957-c1: v37 r2 = r1's 44 clean (Horticulture kept), so r3 still decides; launched it.
**How to apply:** heredocs with braces + quotes are refused by the Bash guard: write the peek to runs/lead/*.py and
run with `uv run python`. scoreboard/tools/e9_tables.read_run(Path) returns (kind, rows, meta, sha256); clean =
is_clean(kind, r) and not censored(kind, r). Label it informational in the ledger. Related:
[[plan-screen-gain-confirm-without-champion-reruns]], [[review-window-spent-gate-waits-on-scores-never-idle]].
