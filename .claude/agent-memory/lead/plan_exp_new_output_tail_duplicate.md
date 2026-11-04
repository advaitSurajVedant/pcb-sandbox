---
name: plan-exp-new-output-tail-duplicate
description: lab.py exp new printed only the similar list under tail, I re-ran it and made a duplicate (E340/E341, 11-04); also lab lessons are stored cut at ~400 chars
metadata:
  type: feedback
---
After `lab.py exp new`, run `lab.py exp list | tail -3` before any retry: the "similar" list prints AFTER creation, so `| tail` hides the created line and a retry with --why-new makes a duplicate (E341 = copy of E340, stopped 11-04).
**Why:** the duplicate cost two tool calls and a stopped record in the owner's dashboard.
**How to apply:** pipe exp new through `tail -8` or check `exp list`; never re-run exp new blind.

Lab lessons are stored truncated (~400 chars, ending "…"): E338's key fact (top lay stops = exact pad check ~22k, clearance to laid wires ~8k) was only in the builder's handoff (comms/handoffs/builder/<date>-<bead>.md). Read that handoff when a lesson ends mid-sentence; write my own lessons with the numbers in the first 350 chars.
