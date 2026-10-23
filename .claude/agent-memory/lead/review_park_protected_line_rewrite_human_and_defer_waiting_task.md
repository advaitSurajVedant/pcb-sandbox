---
name: review-park-protected-line-rewrite-human-and-defer-waiting-task
description: REVIEW that parks a protected line at its last screen word, with every other line gated → post-mortem from all scored versions, rewrite (not append to) the [human] line, defer an in_progress task that waits on an owner action, name the Never-idle lever + WAITING trigger in Next
metadata:
  type: feedback
---
When a protected line parks at its last Referee screen (bundle core 2026-10-23, REVIEW c20261023-114219-c1: v2 NO,
35 vs 45, M2 1 of 17), do in one REVIEW: ledger status PARKED + 4-line post-mortem (tried / why it fell short / the
lesson / what would reopen) under its Notes, History line, gated rows say "starts only on the owner's (x)".
Rewrite the [human] line as "what next now that it parked" (fresh numbers, options re-aimed at the found cause) instead
of appending another "Update" to a long one. A Referee task in_progress that only waits on an owner action (e12 bump)
→ `bd update --status deferred` + `--append-notes` "PLAN undefers when ...", so idle Referee steps don't re-read it.
Next names the Never-idle lever (a probe form the last close did not cover) and that its park clause firing = WAITING
FOR OWNER at that REVIEW.

**Why:** the line's own share rose (.600 → .714) while clean fell (42 → 35): the post-mortem keeps that lesson. A long
appended [human] line hides the current question from the owner.

**How to apply:** `bd update --notes` REPLACES all notes (I wiped pcb-d90n's 7 KB again this REVIEW; restored from
`bd history <id> --json` → previous Issue.notes + new line). Always `--append-notes`.
Related: [[review-milestone-chain-unreachable-ask-owner-before-park]], [[review-write-waiting-for-owner-when-condition-met]].
