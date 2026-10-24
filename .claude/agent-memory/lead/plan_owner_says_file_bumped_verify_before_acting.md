---
name: plan-owner-says-file-bumped-verify-before-acting
description: PLAN when the owner's answer says a human-only file (eval/VERSION) now reads X → cat it + git log; if not, the cause is that STATUS-note answers commit STATUS.md only; tell the owner the exact approve action (pcb inbox / pcb decide <rfc> accepted release:eN)
metadata:
  type: feedback
---
When an owner answer states a human-only file changed ("the version file now reads e12"), check it first:
`cat eval/VERSION`, `git log --oneline -3 -- eval/VERSION`, and the RFC's status line. In c20261023-124331-c1 and
again c20261023-182931-c1 the answers said e12, the file read e11 (last change = the e11 bump; RFC still open).

Root cause (tools/pcb, found 18:31 10-23): "answer to the lead's note" commits STATUS.md only. pcb writes
eval/VERSION only when the request itself is approved: `pcb inbox` (Approve = "eval/VERSION becomes eN"), the
dashboard's requests, or `pcb decide comms/rfc/<file>.md accepted release:eN`. Approvals are applied only when no
cycle is running (and wait out a live hidden test); if the RFC file changes after the approval (sha check), the
approval is dropped. The logbook shows each approval as a "request" row, a note answer as a "reply" row.

**Why:** a release-dependent run started on the owner's word would count under neither release (pcb-d90n note), and
the owner decides from what we write, so the mismatch and the exact fix must reach them in plain words.
**How to apply:** reply under the answer with what you found; a fresh [human] line naming the one action (the
request's title + Approve, or the pcb decide command) and "answering this line with words changes only this page";
keep the waiting task deferred in the same cycle (the file can't change mid-cycle), note it, never edit the RFC; the
next PLAN undefers it if the file reads eN. Two owner answers to one question → the later commit's wording wins.
Related: [[plan-switch-preroute-plan-pass-on-all-starters-first]], [[review-never-idle-fix-unregistered-waiting-for-owner]].
