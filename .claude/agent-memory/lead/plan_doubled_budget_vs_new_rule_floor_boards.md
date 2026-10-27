---
name: plan-doubled-budget-vs-new-rule-floor-boards
description: A launcher that doubles the old clamped budget is not the new rule: floor boards (600 s) get 1200 vs e14's 630-690; also check launcher concurrency before a long job
metadata:
  type: project
---
E161 launcher set each board's time to 2 x e13 budget. On floor boards (e13 = 600 s) that is 1200 s, but the e14 rule
clamp(6 s x conns, 600, 14400) gives 630-690 (hex_display 648, nunchuk_rf 630, poncho 690). Its default concurrency
was 2 (about 7 h for 18 jobs); 8 at once is about 3 h (E158 ran 24 at once fine on 32 cores).

**Why:** a read judging "within budget" against the doubled number would pass boards the scorer would cut.
**How to apply:** before a launch under a new time rule, compare the launcher's per-board time with
eval/budget_records/<suite>-<release>.json (script in runs/lead/e161_budget_check.py) and read the launcher's
concurrency argument (rg ThreadPoolExecutor/argv). Fix in the read's notes when code can't change before launch
(gpu-run needs committed code). Related: [[plan-time-gate-fails-use-preapproved-raise]].
