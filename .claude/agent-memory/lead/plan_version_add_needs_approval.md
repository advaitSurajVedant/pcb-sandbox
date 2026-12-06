---
name: plan-version-add-needs-approval
description: lab.py version add refused for "approval" in builder and lead sessions (v75, 12-06); a directive's scoring must not queue behind a diagnose job
metadata:
  type: project
---
`python3 tools/lab.py version add ...` came back "requires approval" in the builder step and in my own PLAN (12-06 01:10, v75). This is the session's permission check, not lab.py; v74 and earlier versions registered without it.
**Why:** a non-interactive session can't approve a prompt, so the Referee bead waits with no version to score.
**How to apply:** the bead spec gives one plain standalone call (no pipe, `;`, `&&`, `$` or backticks) plus "if refused, paste the text and stop". A second refusal → a [human] line or RFC on the permission. Gate the score bead with a bd dep on the registration bead. Also: D012's scoring runs before a diagnose job (E580); never queue a directive behind other work. See [[plan-score-bead-gate-by-dep-not-text]].
