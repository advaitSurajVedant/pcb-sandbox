---
name: plan-stop-on-patch-not-idea-measure-designer-pattern
description: Dry-fit STOP came from how the change was built (ends patched alone, PF sweep), not the idea; keep exp open and have next step measure the designer's pattern first (E467 s1→s2)
metadata:
  type: feedback
---
E467 s1 STOPPED (4/26 SMD, 1/12 TH) because each ribbon end was patched alone: hop vias landed on the bundle's other 0.5-pitch lanes, stubs missed pad pitch; a hop/fan pitch sweep never neared the gate. The idea (pad layer at pins, hop further out) was untested.
**Why:** a parameter sweep of our own template can't find a shape the template can't express; the designer's board holds the real one (via rows, stagger, approach direction). Advisor confirmed keeping the exp open beats a new exp that `exp similar` resists (E091 0.40).
**How to apply:** when a STOP names the implementation, not the hypothesis, keep the exp (budget permitting), spec step N+1 as "measure designer's pattern (~10 numbers per part) → copy it → same gate", plus a designer-copper-on-our-lanes control row. lab.py has no `exp note`; record the reasoning in the bead and STATUS. See [[plan-stop-rule-cause-moved-spend-last-step]].
