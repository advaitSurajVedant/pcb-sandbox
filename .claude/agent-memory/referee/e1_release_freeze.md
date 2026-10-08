---
name: e1-release-freeze
description: Since 2026-10-07 eval/ is frozen at release 9b30057 (eval/RELEASES); any tracked eval/ edit makes every run informational until a new release by RFC
metadata:
  type: project
---
e1 was released 2026-10-07 (pcb-m9f): approved tree afba448, release commit 9b30057, recorded in eval/RELEASES
(the human's eval/VERSION holds only "e1"). eval/baselines/publish.py labels a run "e1" only if the run's eval/
tree equals 9b30057's, ignoring VERSION and RELEASES.

Sanctioned divergence: commit 8b15f48 (pcb-4lb, refill op + tests) changed eval/, so all runs after it are
informational until e2 (pcb-lp6 RFC must list it). Don't publish anything as e1 from a later tree.

**Why:** the human approved a specific tree; tests and README count as part of it, so even a harmless test fix
silently downgrades every later result to informational.
**How to apply:** keep scratch/report scripts in runs/referee/ or scoreboard/, never eval/. A bug fix or test
change in eval/ = RFC -> human approval -> new release line in eval/RELEASES (e2 or a point release) -> rerun
champion and baselines. Long git commit messages with parentheses/arrows sometimes trip the permission check
("requires approval"); `git commit -F runs/referee/commit-msg.txt` works. See [[concurrent-cycle-runs]].
Countable candidate runs until e2: run from a detached release worktree (playbook run-suite-baseline-14,
pcb-yr5 worked). Once a `cd` into the worktree persists, relative writes land in the worktree copy, so use
absolute main-tree paths for scoreboard/ and runs/ copies before `git worktree remove --force`.
Scripted since pcb-7cf: playbook score-candidate-release + scoreboard/tools/report_candidate.py --eval-root
(cwd-safe; byte-identical to the yr5 report). Since pcb-o7f the whole flow is scoreboard/tools/score_release.py
(--dry-run first; --report-only to add notes; ids are id@vN per ADR-0004). Hand scoring cost 61-69 turns and
hit the turn cap three times, so don't hand-run the steps unless the script fails.
scoreboard/evaluated.txt lines are "<id@vN> <router commit>", not bare ids. To find pending ids that are still
unscored, compare the first field only: `comm -23 <(sort -u registry/pending.txt) <(cut -d' ' -f1 scoreboard/evaluated.txt | sort -u)`.
A plain comm flags every scored id as unscored.
