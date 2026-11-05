---
name: plan-hold-handoff-never-checked
description: E142/E145/E358 judged a use_layer layer hold as a lever without checking Freerouting kept it (E361: 1-2/11 kept) → check the hand-off sticks before reading an oracle
metadata:
  type: feedback
---
A layer hold passed to Freerouting as a class (use_layer) rule was judged three times (E142, E145, E358: "held nets wall others in", "oracle no gain") but E361 found the rule reached every DSN and was mostly NOT obeyed (kept >= .8 on plan: P8000 1-2/11, PSLab 1-2/6, karabas 5/7; held nets still took vias).
**Why:** an oracle that never took effect says nothing about the lever; three lessons were built on it.
**How to apply:** any oracle/hold/plan handed to Freerouting: its check must first count how much of the hand-off survived in the output (kept share per item), and gate the lever reading on that (E362: >= 80% kept). Related [[plan-oracle-fails-on-lay-move-learning-to-lay]].
