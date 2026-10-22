---
name: pin37-move
description: pcb-l0hq step 2b LAUNCHED 10-22 04:47 (job e11-js5-pin37-r1-20261022-044720), task deferred; NEXT step 3 bar report vs pin34 r1 once the job ends
metadata:
  type: project
---
Step 2a (cycle 20261022-040123): runs/referee/pcb-l0hq/make_pin_spec.py [--check] [--tree] writes pin_v37.json
(sha 4c79fe8d): v37 cf3c429b, eval_commit 6be720d, 300 s, seed 0, pin34 command + --dangling-clean.
RELEASES `pin37 c1d0aefe c1d0aefe docs/PCB_PROVISIONAL_CHAMPION.md`; champions.json placement pin still pin34.
Step 2b (cycle 20261022-043815): bare launch, args = e10-js5-r1's (from `tools/gpu-run --status <id>` cmd line)
with run id joint-search-v5-place-v2-rs2-e11-pin37-r1 and the pin swapped; rows in runs/eval/<that id>/.

**Why:** runs/ is git-ignored (.gitignore `/runs/`), so a pin file never has a commit; the RELEASES line names the
commit its sources live in (pin34 named step A's). An eval/ test file would break e11_tree_rule's 1558-file pin, so
pin tests go in scoreboard/tests/. place_release.py scores with the main tree's eval/ (EVALUATOR e11), no worktree.
**How to apply:** step 3 = scoreboard/reports/e11-bar-place-v2-js5-pin37.md vs pin34 r1 (19/35, 11/7/1): gained/lost,
opens per unclean board, all-on-wide-nets flag (pre-ruled reopen clause). A v39 screen (pcb-50m7) waits for this job.
Related: [[provisional-champions]].
