---
name: plan-brief-autopsy-pinned-old-run
description: Brief's WHERE IT FAILS / bundle line came from v40-e14-c2 (Aleste kept 13140 mm) while the v64 autopsy says 21255; rank targets from the newest lineage autopsy
metadata:
  type: feedback
---
Rank bus-gap or cause targets from the newest scoring-lineage autopsy (runs/autopsy/fr-keepout@v64-*), not the brief's WHERE IT FAILS run. On 11-08 the brief showed v40-e14-c2, which put the Aleste gap at 13920 mm; v64-e14-c3 put it at 5806.
**Why:** if I had planned from the brief's run, the target numbers would have been off by more than 2x (E460). Per-board bundle mm are in <board>.json via_plan.bundle_report (designer_mm, kept_mm), and runs/lead/bt.py ranks them.
**How to apply:** before writing --target, run bt.py on the newest lineage dir. Also run `exp similar` and read the top hits' lessons before `exp new`: E459 repeated E437/E438 and had to be stopped.
