---
name: h2-record-tree-rule
description: Release h2 recorded (pcb-47ma closed) and the place-v2 tree rule since h2 — which trees count, the one tool that holds the rule, what stops in the main tree, and the lessons for recording a human-applied release
metadata:
  type: project
---

Release h2 (the hidden-test path's stand-in for uv) was applied by the human at d12108c and recorded by me on
2026-10-12 (pcb-47ma, closed): eval/RELEASES line h2, release commit = approved commit = d12108c. Follows
[[holdout-place-path]]; unblocks pcb-ne85.

**Tree rule since h2 (my ruling):** a place-v2 run counts from a tree when `git status --porcelain -- eval` is empty,
`git diff --name-only 9bf28c5 <tree> -- eval` names only eval/RELEASES and h2's three files (eval/PROTOCOL.md,
eval/holdout_place.py, eval/tests/test_holdout_place.py), and each named one has d12108c's blob id. The text and the
check live in scoreboard/tools/place_v2_tree_rule.py (RULE, decide, read; `... [REV]`, exit 1 = does not count); read
by runs/referee/placement-v4-place-v2/rec.py, place_v2_version_run.py and noise_place_v2_e7.py. dev-v2, dev-v1 and
place-v1 runs still need a tree whose eval/ is fdd5eef's.

**Why:** the 23 files eval.place_suite can load (static import closure, runs/referee/h2-record/closure.py) hold none
of the three and are 9bf28c5's byte for byte. A worktree for every place-v2 run would cost setup for no scoring byte.

**How to apply:**
- First call of a place-v2 run or publish step: `uv run python scoreboard/tools/place_v2_tree_rule.py` (ok true).
- A new tool for place-v2 (the step-4 verdict copy of gain_place_e7.py) reads a wave as counting on
  same_eval_tree_as_release OR tree_rule_ok, and says that runs 1, 2 and run 3 were scored in trees that differ in the
  three files. Records keep same_eval_tree_as_release with its true value (false since h2).
- The next release that touches eval/ needs the rule widened in that ONE module (with its blob condition and a test
  on fixed commits, never HEAD).
- Open: pcb-vb42 — decide_place_v1_e7.py (section-6 reading on place-v1 rows) stops in the main tree since d12108c
  (rule R7's allowed list); until ruled, from a worktree at a4ed702. The lead's pcb-jy5i guard
  (`git diff --name-only a4ed702 HEAD -- router eval` prints nothing) now prints the three files + RELEASES: run 3
  waits for the lead's word on my proposed reading.

Lessons (recording a release the human applied):
- Approved commit = the human's commit whose tree holds the accepted text ("request accepted (change applied by
  Claude)"), as for h1; the answer letter in STATUS.md is named in the note, not in the line.
- Verify tools that read `git status -- eval` BEFORE the step's own RELEASES edit: afterwards the status is dirty
  until the driver commits and the check can only be simulated (noise_check_sim.py).
- Run the scoreboard tests with `-rs`: a guard that skips a test hid that a published tool had stopped in the tree.
- A published tool that stores its tree block and compares files byte for byte fails --check after any later eval/
  release: compare with the stored block kept and print whether it moved; never edit a pinned RULES text for it.
- A 25-call record step took 38 calls: the tool edits of the rule were the cost; read the guards of every tool that
  names the release commit (rg the short sha in scoreboard/tools) before estimating.
