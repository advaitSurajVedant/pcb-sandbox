---
name: plan-exp-new-output-tail-duplicate
description: Duplicate experiments opened twice (E341 retry after tail hid output; E354 = E339 because my exp similar words missed it, 11-04); lab lessons cut at ~400 chars
metadata:
  type: feedback
---
After `lab.py exp new`, run `lab.py exp list | tail -3` before any retry: the "similar" list prints AFTER creation, so `| tail` hides the created line and a retry with --why-new makes a duplicate (E341 = copy of E340, stopped 11-04).
**Why:** the duplicate cost two tool calls and a stopped record in the owner's dashboard.
**How to apply:** pipe exp new through `tail -8` or check `exp list`; never re-run exp new blind.

Second case (E354, 11-04 12:22): I ran `exp similar` with my own short words ("designer via sites handed to Freerouting as movable vias"), it showed E204/E206/E228 but not E339/E242/E249; exp new then listed E339 at 0.70: the same finisher on the champion's leftovers. My own STATUS Next "Not re-tried" line already named E339.
**How to apply:** before exp new, (1) `rg -n "<lever words>" STATUS.md` on the "Not re-tried" line, (2) run `exp similar` with the exact --title AND --change text I'm about to submit, (3) read the top 3 lessons. Then open. See [[plan-brief-autopsy-older-run-check-summary]].

Lab lessons are stored truncated (~400 chars, ending "…"): E338's key fact (top lay stops = exact pad check ~22k, clearance to laid wires ~8k) was only in the builder's handoff (comms/handoffs/builder/<date>-<bead>.md). Read that handoff when a lesson ends mid-sentence; write my own lessons with the numbers in the first 350 chars.
