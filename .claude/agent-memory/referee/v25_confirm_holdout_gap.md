---
name: v25-confirm-holdout-gap
description: pcb-981x — v25 e9 confirm job (r2, r3) launched 10-15; hidden-test runner scores e8 terms, not the clean rule (request pcb-4x89)
metadata:
  type: project
---
pcb-981x step A 10-15 (c20261015-110817): job e9-v25-confirm-20261015-112605, commit 2d0751d1, release 147094a,
plan runs/referee/pcb-981x/confirm.json (make_confirm.py plan|gate). NEXT: Step B table, handoff
2026-10-15-pcb-981x-poll-1.md "Next". Poll 1 at 11:44: running; aa_runs.py rows sit in the WORKTREE
(runs/wt/<name>/runs/eval/<id>/) until each run ends, so an empty runs/eval/<id> is not a failure.

Hidden-test gap (Step C pre-check, confirmed by code): eval/holdout.py prepare() builds no e9 rule set →
metrics takes the e8 branch on hidden boards. width_form() demands limit "1B" (a rule-set fix must change it).
tools/holdout (human-owned) answers on mean_t2 ±0.005 and t0t1 only — never clean counts, though program.md's
promotion rule says "no fewer clean boards". connectivity.write_list needs the designer's ROUTED board (not in
hidden folders, never fetchable) → hidden required list must come from the board's own nets (11/91 suite boards
differ). designer_sets(unrouted) == designer_sets(raw) on 91/91 dev-pool boards.
**Why:** v25's hidden test (October's last run) waits on the human's answer to comms/rfc/2026-10-15-holdout-clean-rule.md.
**How to apply:** never run v25's hidden test before the answer; a hidden-only fix is named hN (h3), and a request
must not write "eval/VERSION" with an eN (tools/pcb reads the highest eN as a release).
