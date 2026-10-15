---
name: plan-preapproved-release-still-needs-version-bump
description: PLAN of a release program.md calls "approved, no request needed" (e9, 2026-10-14) — eval/VERSION is still human-owned, so the release step must end with a name-bump request
metadata:
  type: feedback
---

A release that program.md pre-approves still needs the human to write eval/VERSION (ownership.json lists it as
human-only; the Referee's brief: "the human approves by committing eval/VERSION"). The Referee's own step plan for
e9 said only EVALUATOR="e9" in code and missed the bump.

**Why:** PLAN c20261014-203509: without the bump, the record step and every e9 count would stall a cycle with no
request in front of the human.

**How to apply:** in the release step's spec, end it with "write a short comms/rfc/ request that asks only for the
eval/VERSION bump (content already approved)"; put the record and scoring after the bump; forewarn the human on a
[human] line ("one click soon, no answer needed now"). In REVIEW, check the request asks for nothing more. See
[[release-accept-version-bump]] for what the dashboard writes on accept.
