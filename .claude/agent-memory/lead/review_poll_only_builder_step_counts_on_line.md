---
name: review-poll-only-builder-step-counts-on-line
description: REVIEW counting rule - a builder step on a line's task that only polled its running job (commit = tokens.jsonl only) still counts toward that line's window; a later gain restarts at the steps after the version's build
metadata:
  type: feedback
---
A builder step spent on a line's in-progress task counts on that line even when it only polled a still-running job
(commit has tokens.jsonl only, no handoff). Only a builder with NO task counts on no line (older precedent).
**Why:** program.md counts "builder steps on a line", not output; REVIEW c20261016-185206 counted pcb-rk4p step 2c
(js-v6's ON job still running) as window 3 of 6. On a confirmed gain the count restarts at the number of builder steps
after the gaining version's build (js-v4 precedent: 4 of 6), not at 0.
**How to apply:** check the builder commit's --stat; tokens.jsonl only + task in_progress = a poll step, count it and
say so in the Notes line. Pre-write "if it confirms, restarts at N of 6" in the since-gain cell. See
[[plan_driver_wait_idles_inprogress_builder_and_base_on_pending_verdict]].
