---
name: plan-owner-says-file-bumped-verify-before-acting
description: PLAN when the owner says eval/VERSION now reads X but it doesn't → check pcb's queue AND `tools/pcb requests-json`; a release RFC without the words "eval/VERSION" is listed as a lead "decide" request whose Approve can't write the file — reword it while nothing is queued
metadata:
  type: feedback
---
When an owner answer states a human-only file changed ("the version file now reads e12"), check it first:
`cat eval/VERSION`, `git log --oneline -3 -- eval/VERSION`, the RFC's status line, `ls ~/.local/state/pcb/decisions/`
(queued approvals) and `timeout 90 tools/pcb requests-json` (how pcb lists each open request: kind, detail, human).

Real root cause (found c20261023-191937-c1, after FOUR owner yes answers over 10-22..10-23): the e12 RFC said "scorer
version file", never "eval/VERSION" or "evaluator release". tools/pcb release_in and needs_human grep for exactly those
words, so pcb listed it as kind "decide", human false ("lead can handle"): no "eval/VERSION becomes e12" Approve existed.
The owner kept answering the dashboard's STATUS-note briefs (their buttons say "Yes, I approve the request itself" but
only commit STATUS.md) and wrote "i'm confused i approve it but it didn't work?". Earlier cycles blamed the note-vs-request
channel only and sent the owner round again three times — check pcb's own listing before telling the owner what to click.

Fix: with no approval queued for it, reword one sentence of the RFC so it names eval/VERSION ("evaluator release eN"),
re-run requests-json until it reads "release eN, human true"; then a fresh [human] line: where to approve, what the
Approve should say, "if it doesn't say that, tell us". Never edit the RFC once an approval is queued (pcb drops it on a
hash change). Playbook bullet: cut-evaluator-release-13.

**Why:** a release-dependent run started on the owner's word would count under neither release (pcb-d90n), and each
wasted round costs the owner's trust and a paused day.
**How to apply:** any RFC that needs a human-only file change: verify pcb's classification the cycle it is written;
reply under each owner answer with what was found, own the mistake plainly. Two owner answers to one question → the
later commit's wording wins. Answers given during a cycle appear in ~/.local/state/pcb/dash/actions.log before STATUS.md.
Related: [[plan-switch-preroute-plan-pass-on-all-starters-first]], [[review-never-idle-fix-unregistered-waiting-for-owner]].
