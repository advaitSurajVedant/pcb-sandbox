---
name: plan-record-step-plus-scratch-build-and-write-area-check
description: PLAN that orders a short release-record step (S4b) and fills the rest of the Referee's step with the next step's build in a scratch folder; check the write area of every file a step creates
metadata:
  type: feedback
---

PLAN c20261014-125101 (~1.1 USD, 14 calls). S4b (one RELEASES line, ~10 min) alone would cost a whole cycle. I
merged it with S5 as a BUILD ONLY in runs/referee/<bead>/s5/, gated: only if S4b passed, and only if done by call
20; no eval/ file but RELEASES may change (witness: git status --short eval/). The move into eval/ is the next step.

**Why:** an eval/ edit in the same step as a record step would break the record step's expected-red clause (new
eval/ names outside the allowed set) and make every eval/ file a new release; a scratch build keeps both clean.
The Referee's plan said "new boards roots" without a place: the boards lie in data/boards/ (the builder's area),
which the Referee may not write. I found it only by reading the suite json's `source`/`boards_root` keys.

**How to apply:**
- Before ordering a step that creates files, read where the inputs live (suite json: `source`, `boards_root`) and
  compare with the role's write area in CLAUDE.md; rule the layout in the spec, ask for file:line of the readers.
- Name accepted open points (here P4, the suite names) in the order itself.
- A release record that needs a later commit's hash (suite lines) rides with the following step (S6).
- One Write-tool script: pre-check, slice clause sections by header (list.index), bd update via subprocess, swap
  only Next's PLAN and REFEREE lines, keep the replaced lines in comms/plans/<date>-plan-<cycle>.md.

- 2nd use (PLAN c20261014-130957): the gated part 2 was not reached (S4b ended ~call 31). Re-ordered it as a whole
  step BY REFERENCE to the earlier note's item (no re-copy), listing only the changes: gate removed, end witness
  tightened (eval/ now fully clean), expected-red test named, a partial stop at call 40 with a PARTIAL note. ~$0.9.

- 3rd use (PLAN c20261014-132608, S5 complete + MOVE, ~$1.1): a test that reads git HEAD (never the work tree) does not
  see files a step adds to eval/; the widening of its expected-red clause takes effect only in the steps after. Say so
  in the order, and pair "any other red test" with "take the move back" so a stop leaves eval/ clean. Check first
  with `rg -n HEAD scoreboard/tests eval/tests` which tests read HEAD (here only one).

- 4th use (PLAN c20261014-135129, move redo + gated read-only inventory of the next step, ~$0.8): before ordering an
  edit of a test that pins files, check it does not pin itself (test_p1_release exempts itself at :111); ask that a new
  pin be a function of a root folder, so its negative check runs on a scratch copy, not on tracked files.

- 5th use (PLAN c20261014-143736, S6b, ~$1.0, 12 calls): a step that both edits eval/ and writes the successor of a
  HEAD-reading tree guard: ask for the guard BY CONTENT (blob ids, core takes rev or working files), not by a commit
  hash, so it lands in the same step; its own HEAD test is the one allowed red (message names only this step's eval/
  files) plus a green working-files run; the next step reruns at the new HEAD. Inline python -c with braces and
  awk are blocked by the sandbox: write a script file with the Write tool.

Related: [[plan-yes-arrives-order-apply-step-only]], [[review-apply-taken-back-on-head-reading-test]].
