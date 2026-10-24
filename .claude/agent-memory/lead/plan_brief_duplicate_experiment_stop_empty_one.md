---
name: plan-brief-duplicate-experiment-stop-empty-one
description: PLAN when the brief lists two open experiments with the same title (a lab.py exp new ran twice) — stop the one with 0 steps, extend the real one's budget if its first step logged twice
metadata:
  type: feedback
---
If the brief shows two experiments with the same title (E077/E078 on 10-24: `exp new` ran twice in one PLAN, the 2nd got the why-new text), stop the one with 0 steps: `lab.py exp stop E<dup> --lesson "Duplicate of E<n>..."`. It frees the 3-experiment slot.
**Why:** a duplicate holds a slot and confuses the owner's dashboard; directives may link to both.
**How to apply:** after `exp new` in a PLAN, check `lab.py brief` lists it once. Also: a builder step can log 2 lab steps (start + end note), see [[plan-lab-step-count-can-jump-two-per-builder-step]]; extend the real one by 1 with that reason.
Also checked 10-24: gpu-run accepts `python3 <script>` (PATH python3 = /usr/bin/python3 with pcbnew), so pcbnew jobs need no uv wrapper.
