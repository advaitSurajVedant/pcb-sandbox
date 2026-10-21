---
name: review-check-credited-stage-ran-and-bg-loop-mtime
description: REVIEW - before crediting a gain to a stage or accepting an "inert" switch close, check the stage/switch actually ran (attempts in rows, its own log line in ON logs); "fast loop running" claim = newest file mtime vs step commit
metadata:
  type: feedback
---
Before a ledger/STATUS line says which stage a gain came from, count that stage's attempts in the Referee's stored
rows (one jq over runs/eval/<ver>-e9-r*/<suite>/results.jsonl, `.candidate_info.<stage>` grouped by tostring).
On 2026-10-16 v30 was credited for "rip-up + grid fallback" for 3 cycles (and to the human); fr_ripup had
attempts [] in all 224 rows: the gain was the fallback's alone. Correct STATUS, the [human] line and the best cell.

A builder handoff that says "fast loop running in the background": `find <dir> -type f -printf '%T+ %p\n' | sort
| tail` against the step's commit time. Same second = it died with the step (3rd time 2026-10-16). Append a
bead note: rerun in foreground calls under 9 min, pinned to CPUs 0-7,16-23 while a Referee job runs.

Same check before a "park if none clean" read: a lever's own status per row (js7 rows: `.open_moves.status`).
On 2026-10-16 the near-5 read's first rows said "no time" (placer 268 s + route ~250 s of 600): the lever never
ran, so "none clean" would not test it. Rule the count as "ok rows only" in ledger + STATUS before the read lands.

Same check before accepting a builder's "inert" close of a switch job: rg every ON candidate.log for the switch's
own log line and its set value. On 2026-10-20 (pcb-e8ir) the job got `--extra=--grid-ripup ...` as ONE token;
budget_fast.py only reads `--extra` + next token and skips unknown args silently: 0 of 9 logs had "grid_ripup:",
reserve_s 9-11 not 90 (smoke had it). I had pre-ruled a park on it; voided it, granted 2 steps (pcb-utbh).
gpu-run passes "$@" verbatim (printf %q into cmd.txt), so `--status` shows the real argv.

**Why:** a wrong attribution steers the next window step at the wrong stage; a dead loop costs a builder step.
**How to apply:** every REVIEW that writes a version's description or reads an in-progress builder step.
Related: [[review-read-batch-first-rows-per-side-results]], [[plan-long-wave-launch-side-work-and-runner-gap]].
