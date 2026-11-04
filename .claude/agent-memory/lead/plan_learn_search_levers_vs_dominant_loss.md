---
name: plan-learn-search-levers-vs-dominant-loss
description: When a diagnose finds the dominant loss outside the levers a learning search varies (E334: lay runs 1/4 of designer length; layer/order <5%), add a measure that separates the two before the search runs
metadata:
  type: feedback
---
E334 (11-04) split the bus lay's lost designer side-by-side mm: "run shorter than the designer's" 76%/67%, wrong layer 1.5%, path 1%, gap 3%. E335's headroom search varies only layer and order.
Rule: keep the directive's search (cheap, the evidence decides) but add a coverage measure (laid mm / designer mm per variant), so a fail says "lay length is the limit" instead of "no gain".
**Why:** a search over the wrong levers fails silently and its lesson blames the learning idea.
**How to apply:** at PLAN, compare a learn experiment's varied choices with the newest diagnose's top reason; append the separating measure to the bead (--append-notes, see [[plan-bd-update-notes-replaces]]).

- 11-04 outcome: E335 confirmed it: 8 layer/order variants all at coverage ~0.25, headroom 0/4 named, 5/30 training -> stopped; E336 searches run-length levers (extend, whole-bundle via-row layer change) with the same lay-alone reward, gated on E334 step 3 naming the cause.
- 11-04 E334 step 3: the short runs were a hard-coded stop rule (lane_ribbon_lay t_s/t_e, 1.5 mm short of the pad boxes: laid mm = run_mm), not blocks/trims/time. Two diagnose steps + one search spent before reading the code's own stop rule. Next time: first diagnose step greps the stage's stop/margin parameters before measuring blocks.
