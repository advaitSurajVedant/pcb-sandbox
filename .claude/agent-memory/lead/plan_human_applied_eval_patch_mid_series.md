---
name: plan-human-applied-eval-patch-mid-series
description: PLAN when a human commit applied an accepted eval/ patch while a Referee run series (run N of 3) is open; what to check first and which Bash forms cost turns
metadata:
  type: feedback
---

When the session-start HEAD is a human commit "request accepted (change applied by Claude)", run the open series'
own guard at the PLAN (`git diff --name-only <guard commit> HEAD -- router eval`) before ordering its next run, and
put the release's record step first with the series' bead deferred.

**Why:** PLAN c20261012-080431. The human applied the h2 patch (3 files under eval/) at d12108c. pcb-jy5i step 3
(run 3 of placement-v4 on place-v2) had the guard "router/ and eval/ equal to a4ed702's" and the Referee's tree rule
"eval/ equals 9bf28c5's but for RELEASES": both fail now, and a 40-minute routing step would have stopped at call 1.
The Referee starts its in-progress bead first, so a new P0 bead alone does not reorder it.

**How to apply:**
- One call: `git apply --reverse --check <patch>`, `git show <commit> --numstat`, the guard diff, `git apply --check`
  of every other waiting patch, `tail eval/RELEASES`.
- The record step's spec: content check, the request's own Verify tests, the RELEASES line, and "rule on your tree
  rule and write it into your tools"; give the lead's read (`rg -n <changed module> eval/*.py` = who imports it) as
  something to check, not as the ruling. See [[plan-waiting-patches-and-reversed-null]].
- Leave the RFC bead that blocks the launch open with a note until the REVIEW sees the RELEASES line (no dep
  syntax to get wrong); `bd defer <series bead> --until=+8h` plus a note, through subprocess list args.
- Hidden test before the routing run when the launch carries a risk only the box can show (a no goes back to the
  human, the slowest loop).
- Stored place rows: runs/eval/<run>/place-v2/rows.jsonl (P0_ok, tiers.T1_shorts, tiers.T2_legal_completion,
  tiers.clean_pass); a count of the string shorting_items in routed_drc.json is NOT tiers.T1_shorts (clock_cb2: 5
  and 0; NavigationThing: 0 and 1). Read the row before writing "shorts on board X".
- Cost: $1.4 of $4 went before the first write, 5 calls of it on refused Bash forms: `VAR=path; cmd $VAR`, a `for`
  loop, `;`-chains with `tr` or `echo`, two jq programs in one call. Write a look.py under runs/lead/<plan>/ as the
  FIRST read of stored rows; chain plain commands with && and literal paths only.
- An answered [human] line: keep the answer verbatim, shorten the question to its topic, add an indented
  "[reply from the lead]" in plain words ending "No answer needed."; see [[plan-after-human-answers-all-lines]].
