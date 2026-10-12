---
name: review-apply-step-and-confirm-word
description: REVIEW of a Referee step that applied a patch I had checked, beside a builder fresh-route confirm; what a confirm word does not say; STATUS byte cap in apply.py
metadata:
  type: feedback
---

REVIEW c20261011-214828 (place-v2 patch applied to eval/, pcb-g10x; builder confirm pcb-uzgx read PLACEMENT-EFFECT).

1. An apply step of a patch I already checked is reviewed in one check.py run: `git diff A B -- eval` piped to
   `git patch-id --stable` equals the patch file's id; the changed files are byte-equal to the scratch tree of the
   earlier check; `git diff --stat <last known commit> A -- eval` is empty; `git apply -R --check` passes; each
   waiting patch passes `git apply --check`; the two test files run by sys.executable with `-p no:cacheprovider` and
   PYTHONDONTWRITEBYTECODE=1, then `git status --porcelain -- eval` is empty.
   **Why:** the Referee's "IN TREE" is its own report; the patch-id and the bytes are mine and cost one call.
   **How to apply:** then a lead note on the task ("checked, no stop"), because the next step looks for a stop note.

2. A confirm word (fresh routes of the search's returned placement against its state 0 placement) says the existing
   version's pick is real. It does not say what a next version adds.
   **Why:** I had fixed "PLACEMENT-EFFECT = next block is placement variety" at the PLAN; the data confirm v2's pick,
   but the room for more variety was not measured (18 of 20 boards had time for 2 placements), and the search's own
   stored count was below both fresh routes of the same placement on 3 of 7 boards (one route per placement
   overstates the pick; more candidates overstate more).
   **How to apply:** at the REVIEW put both under Risks beside the word; at the PLAN the block's spec says how the
   pick is confirmed (fresh routes of pick and state 0) and names the time per trial. Hedge when I have not checked
   that the search's count is the scorer's measure.

3. apply.py asserts the STATUS byte size (under 60,000) and the line count before any write.
   **Why:** my first texts gave 60,571 bytes; the assert stopped the run with nothing written, and three trims got to
   59,979. Reads over 60 KB need offset/limit.
   **How to apply:** move the paragraph I replace verbatim to the Risks archive in the same run, and write new text
   about as long as what leaves. awk programs with braces are refused in Bash like heredocs: a look.py by Write.

Related: [[review-release-content-step-and-switch-version]], [[plan-fresh-route-confirm-and-risks-cut]].
