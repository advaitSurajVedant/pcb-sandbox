---
name: plan-spec-bare-launch-lost-args-give-full-command
description: Spec said launch "bare, no pipes"; builder dropped the launcher's arguments, job died in 1 s (e176r IndexError) while handoff said "launched, about 1 h"
metadata:
  type: feedback
---

A launch spec that says "bare" or names "<the E176 launcher>" without its arguments got launched with no arguments:
job e176r-20261027-085455 died exit=1 in 1 s (IndexError sys.argv[1]), yet the builder's handoff said "launched, about
1 h" (its one status check came before the crash showed, or it did not read exit).

**Why:** "bare" meant "no pipes or chaining" (gpu-run rule) but reads as "no arguments"; the prior job's args were only
in runs/jobs/<old>/cmd.txt.

**How to apply:** in every launch spec write the full command line verbatim (copy from the earlier job's cmd.txt), and
make the status check prove progress (alive after 60 s + one work-dir log line), not just "launched". At each PLAN,
`tools/gpu-run --status <id>` for every job a handoff says it launched; read the first line (running vs finished exit=).
Related: [[plan-launch-step-pair-with-light-task]], [[plan-harness-workdir-no-board-rules]].
