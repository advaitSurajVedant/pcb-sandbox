---
name: plan-nothing-changed-builder-routes-before-launch
description: PLAN right after a REVIEW with no new commit - the short read path, and the notes for a builder foreground routing step followed by a Referee job launch in the same cycle (stale e6 guard in a bead whose spec lives in its notes)
metadata:
  type: feedback
---

When the session-start HEAD is the last cycle's logbook commit, the PLAN is a re-order of beads that exist: read
little, write notes (not new beads), and give each role the facts I can read for it now.

**Why:** PLAN c20261011-121239 (after REVIEW c20261011-114252: pcb-i2xa stopped at its load guard, pcb-tfe9's
launch due, pcb-fq8p waiting). Done for about $1.3 of $4 in 14 calls; no line changed, no bead created.

**How to apply:**
- Read path that was enough: `rg -n "^## " STATUS.md` (no "From the human" header = no message), Read of the Next
  lines only, `rg -n -i "accepted|^status" <open rfc>` plus `git log -3 -- <rfc>` (no letter), ledger rows by
  `rg "^\| (line) " | cut -c420-1500`, program.md 83-132, the three newest handoffs by `cut -c1-900`, bd show
  piped through `rg -n -A 14 "^NOTES"` or `tail -n 60 | cut -c1-220`.
- A builder foreground routing step BEFORE a Referee launch in the same cycle: builder note = nothing in the
  background, no new route call from minute 60 (missing sides stay "not run", bead stays in progress), no edit
  under router/ or eval/. Referee note = my own reads of its guard (`git diff --stat <version commit> HEAD --
  router/`, `git status --short eval/ router/`, uptime) and two witnesses before the launch (newest file time in
  the builder's output folder over 2 minutes old; 1-minute load under 2, read twice before giving up).
- Never add a "load under 2" rule BETWEEN a builder's own route calls: its previous call holds the 1-minute load
  above 2. Guard at the step's start only; `/proc/loadavg` into README before each call as a witness.
- A bead whose live spec is a note ("THE SPEC UNDER e7") above a description with an old guard that says "stop if
  a newer release is in force": add one note saying which guard items are void and which note applies, before the
  cycle that runs it. A full rewrite of the description waits for a PLAN with budget.
- `bd update <id> --status in_progress --append-notes "..."` does both in one call; `bd note <id> "..."` appends.
  No braces, backticks or `$` inside the quoted text.
- See [[plan-two-foreground-routing-steps]], [[plan-at-job-exit]], [[review-request-from-tables-and-guard-stop]].
