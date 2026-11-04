---
name: plan-partial-fix-shifts-class-stop-open-new
description: When a fix half-works and a different class becomes the biggest loss (E350 pads .073->.127, own_earlier_legs 7970 mm), stop it and open a new exp on that class instead of stretching the old idea
metadata:
  type: feedback
---
E350 (search sees exact pads) lifted the bus search from .073 to .127 pooled but missed .20; the loss that was left was a different cause (the bundle's own earlier legs, 7970 mm), not more pad error. I stopped E350 at 1/3 steps with a lesson that kept E350_FIX as the new base, and opened E352 (ribbon lay) on own_earlier_legs.
**Why:** one idea per experiment; using the leftover budget on a second idea muddles the verdict, and the 3-slot cap means the slot is worth more on the new class.
**How to apply:** at PLAN, read the class table after a fix; if the top class changed, stop with the numbers, set the fixed arm as the base for every later arm (and tell the open learn beads to use it), and open the new class's experiment. Also check that the class probe uses the fixed model (E350's probe still used the old pad mask). See [[plan-choice-oracles-hidden-by-lay-mechanics]].
