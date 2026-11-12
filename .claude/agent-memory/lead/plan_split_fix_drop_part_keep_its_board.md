---
name: plan-split-fix-drop-part-keep-its-board
description: When a follow-up drops one part of a two-part fix, keep the board that part helped in the run list (E513 dropped the margin that gave ExG 9->2, ExG first left out)
metadata:
  type: feedback
---
When a stopped fix had two parts (E508: margin + pad rings) and the follow-up keeps one (E513 rings only), the run list must include the board each dropped part helped (ExG's 9->2 came from the margin), and the directive text must not credit the follow-up with that gain. Also: a "launch next arm if NO-GAIN" decision must be written into the read bead that will make the call (E511 arm V), not only in STATUS; copied launchers must pool <=6 runs; set budget at 2x real steps at creation (lab.py counts start+end notes).

**Why:** advisor caught all four on 11-11 PLAN 185810 after STATUS was written.

**How to apply:** for any split-part follow-up, list per part: which board it helped / hurt, and keep all of them in the check. Related: [[plan-canary-loss-split-rule-parts-scope]], [[plan-step-count-doubled-and-bd-notes-overwrite]].
