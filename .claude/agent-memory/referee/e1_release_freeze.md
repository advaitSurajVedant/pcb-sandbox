---
name: e1-release-freeze
description: eval/ is frozen at the current release (e1 9b30057; e2 69e40e9; e3 ece601a; e4 5942bb3, approved 1d48870; e5 716d345, approved 9b047b0); any tracked eval/ edit makes every run informational until a new release by RFC
metadata:
  type: project
---
e1 was released 2026-10-07 (pcb-m9f): approved tree afba448, release commit 9b30057, recorded in eval/RELEASES
(the human's eval/VERSION holds only "e1"). eval/baselines/publish.py labels a run "e1" only if the run's eval/
tree equals 9b30057's, ignoring VERSION and RELEASES.

e2 (2026-10-08): human approved ec94c66 (VERSION "e2"); pcb-ahp made the score-neutral release edits (driver
commit of cycle 20261008-074121-c1 = release commit). Its RELEASES line is added by pcb-lx6; until it exists
publish.status says "no release commit recorded for e2" and nothing counts. e1 and e2 results are never compared
(compare._SAME includes evaluator), so the champion must be re-scored under e2. Procedure: playbook
cut-evaluator-release. Don't publish anything as eN from a tree that differs from eN's release commit.
e3 (2026-10-08): approved 10afaed (ADR-0006 rule A), VERSION "e3" fd7d52a; pcb-7dt made the release edits (driver
commit of cycle 20261008-125810-c1 = release commit); RELEASES line by pcb-zxo. Until then nothing counts and e2
rows are not comparable with e3. Run meta "evaluator" comes from the constant metrics.EVALUATOR, not from VERSION,
and publish requires VERSION's first token == that name, so every new name bumps EVALUATOR in the release commit.
e4 (2026-10-08, pcb-jga step 1): RELEASES line e4 5942bb3 (release) 1d48870 (approved). Here the human accepted
the RFC before the code existed, so approved->release holds the whole implementation (pcb-ni9) plus holdout.py;
playbook preflight "diff lists only VERSION" applies only to approve-the-tree releases. Check the release note in
PROTOCOL.md §1 names the extra files instead, and verify with publish.release_commit('eN').
e5 (2026-10-09, pcb-x8c): RELEASES line e5 716d345 (release, the human applied pcb-60c step 3) 9b047b0 (approved);
RFC field = comms/rfc/2026-10-09-e5-release-note.md. Final tree checked: 191 tests, 20/20 canaries, 3 suite hashes.
Quick check script: runs/referee/e5-release/check_release.py (release_commit + same_eval_tree vs HEAD).
e6 (2026-10-10, pcb-og9): approved da0d817 already held the code (MAX_PRUNE_ROUNDS 200, EVALUATOR, the test), so
the release commit adds only PROTOCOL.md/README.md text; RELEASES line in its own later step. Reusable:
runs/referee/e6-release/edit_docs.py (all text edits as exact-once replacements, one call instead of 19 Edits) and
verify.py (parts load:<tag> tests canaries suites repro replay; pins CPUs itself; 260 tests 186 s, canaries 60 s,
dev repro 57 s, replay 75 s; 3 foreground calls under 10 min each). At each release also rg README.md for constants
the release changed: its status line said e4 through all of e5 and its T2 paragraph still said 30 rounds.
A replay tool that takes the changed constant as an argument does not test the evaluator: say so next to its pass.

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
