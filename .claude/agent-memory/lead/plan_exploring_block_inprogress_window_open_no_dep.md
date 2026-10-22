---
name: plan-exploring-block-inprogress-window-open-no-dep
description: PLAN ordering an exploring line's 2-step block before the active line's next window step - close the finished active task, set the exploring task in_progress, create the window task open with no bd dep
metadata:
  type: feedback
---
To run an exploring line's block before the active line's next window step: close the active line's finished task (its version already registered), set the exploring task in_progress (claim picks in_progress first), and create the window task OPEN, P1, with no `bd dep` on the exploring task.
**Why:** a dep on a multi-step task (pcb-ldt0, 8 protected steps) blocks until it closes, never after one block; a deferred window task leaves the builder idle if the block ends early.
**How to apply:** put "keep in_progress at the end of step N; defer at the end of the block's last step" in the exploring task's notes. If it defers early, the window task runs and REVIEW applies [[review-compressed-block-keeps-next-step-on-line]]. (PLAN c20261021-182505-c1: ldt0 block 2, window pcb-b68j.) The builder writes its own "defer at end of step N" into the notes: when a block runs one more step for a gpu-run launch (committed code only, so launch = the step after the code), append a lead note that countermands it by name, and move the window task's step number in its notes too (PLAN c20261021-183642-c1: ldt0 step 6 = launch).
