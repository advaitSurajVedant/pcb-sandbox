---
name: plan-check-job-board-list-vs-target
description: Before writing "the Referee job covers board X", read the job's plan.json board lists; v72 r123 (t1-t3) had no Balthazar, the board E560 targeted (q1 set)
metadata:
  type: feedback
---
Read the Referee job's plan.json `runs[*].boards` before claiming it scores the target board. E560's v72 job ran t1-t3 (the same 7 boards x3); Balthazar, ExG, PSLab, 120-ch, pwm live only in q1, so the GAIN rule "Balthazar <=1" could not be ruled; caught 6 h in (11-15 18:55).
**Why:** I dropped the builder's Balthazar sanity run on the belief the job covered it 3x.
**How to apply:** when a version targets one board, name the run (t/q) that holds it in the score bead and check plan.json at launch. Related: [[plan-launcher-inputs-spread-across-referee-runs]].
