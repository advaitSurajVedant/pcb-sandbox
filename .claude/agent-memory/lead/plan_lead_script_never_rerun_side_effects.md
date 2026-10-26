---
name: plan-lead-script-never-rerun-side-effects
description: A runs/lead/*.py plan script with exp stop/new, directive read and bd create must run once; re-running it (even "--dry") repeats every side effect
metadata:
  type: feedback
---
Run a runs/lead/<x>.py plan script exactly once; to check results use `lab.py brief` / `bd list`, never the script again.
**Why:** 2026-10-26 01:03 (E127) I re-ran it with a made-up `--dry` flag it did not parse: exp new was refused (cap full),
the regex took "E108" from the refusal text, so D003/D006/D009 got linked to E108 (lab.py has no unlink) and a duplicate
bd task was created. Fix used: `directive read D<n> ... --exp <right> --note "<slip>"`, bd close the dup.
**How to apply:** in such scripts, take the new id only from the "created" line (or `exp list` after), raise if the
create failed, and guard side effects behind an explicit `if __name__ == "__main__"` + no argument-free re-run.
Same PLAN's decision (kept here): a learned via-spot ranker that beat the rule in windows (26/35 vs 0) lost live to the
finisher's own plain spots (32 vs 36 of 100; the window baseline was weaker than the live one). Stopped E126 and opened a
learn exp on the cause left (wires: bundle shifts), whose s1 measures headroom (first-fit vs best-of-all) before training.
Related: [[plan-long-lab-args-via-script-and-time-gain-in-rfc]], [[plan-exp-new-tail-hides-created-line-check-list-before-retry]].
