---
name: plan-fast-loop-job-by-stored-runtime-and-new-candidate-id
description: PLAN speccing a new line's first version - read the Referee's stored runtime_s per target board to decide in-step loop vs gpu-run job; register under a new candidate id while another version is pending in the shared candidate file
metadata:
  type: feedback
---
Before speccing a fast loop, read `runtime_s` per board in the Referee's stored results.jsonl
(runs/eval/<run id>/<suite>/results.jsonl). If every target ends far under the budget, the loop runs inside the
builder step (8 at a time, one call under 9 min), with no job, so there is no separate launch step and read step.
A new line's version on top of another line's champion gets its OWN candidate id (router/candidates/<line>.json,
version 1, `<line>@v1` in registry/pending.txt) when the shared file holds a pending version.
**Why:** PLAN c20261022-004546-c1: v37 ends the 26 small boards in 7-28 s of 600 s, so tidy-small-v1's loop costs 1
step, not 3 (code, launch, read). fr-keepout.json held pending v38 (--power-pour), and tidy-small-v1 is v37 + via
cost without the pour.
**How to apply:** name the base version's command by `git show <commit>:<candidate file>`, not by the current file.
A no-job loop's spec must say FOREGROUND (Bash timeout 600000, "don't end the step before the rows exist"):
pcb-axzf step 1 (10-22) ran "no job, each call under 10 min" as 2 background runs, ended its step, and both died at
04:46 with no rows; that cost a builder step. Again pcb-7ji9 (10-22 10:13): "foreground" stood only in STATUS
Next, not in the bead; the builder's script ran 8 runs with `&` + `wait` via run_in_background and all died 26 s in.
Put the exact call in the BEAD: "`bash <script>` in ONE Bash call, timeout 600000, NOT run_in_background". At REVIEW,
check the loop's newest file mtime vs the step's commit time before trusting "results in <dir>" in a handoff.
Third time, pcb-7z9a (E061 s2, 10-23 20:45): spec said "launch the gpu-run job as the LAST call"; near the turn cap the
builder started its shell script in the background instead, and it died (empty rows). A job launch goes FIRST in the
step, with the exact `tools/gpu-run <name> sh <script> <args>` line in the bead; extend the exp budget by 1 for it.
Related: [[plan-two-route-fast-loop-as-two-concurrent-jobs]].
