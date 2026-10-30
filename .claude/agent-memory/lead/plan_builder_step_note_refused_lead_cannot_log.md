---
name: plan-builder-step-note-refused-lead-cannot-log
description: lab.py exp step is builder-only; when a builder's step note is refused (sandbox filter, E210 s7 10-29), the lead puts the numbers in exp stop --lesson / directive plan instead
metadata:
  type: feedback
---
`lab.py exp step` refuses the lead ("only the builder does this"). When a builder handoff says its step note was refused (E210 step 7, pcb-tbp1, 2026-10-29: sandbox filter), don't spend a call on logging it.

**Why:** tried it 10-29; lab.py refused, one call lost.
**How to apply:** if the exp ends, put the step's numbers in `exp stop --lesson`; if it continues, add them to the next bead's notes (`bd update --append-notes`) so the builder logs them in its next step note. Related: [[plan-builder-double-step-log-inflates-budget]].
