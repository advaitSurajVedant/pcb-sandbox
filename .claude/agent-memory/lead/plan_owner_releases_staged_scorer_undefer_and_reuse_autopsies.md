---
name: plan-owner-releases-staged-scorer-undefer-and-reuse-autopsies
description: When the owner releases a staged scorer (e14 06:34 10-27), the Referee's release task sits deferred and is invisible in open lists; a learn gate on dev boards can label from the Referee's autopsies without rerouting
metadata:
  type: feedback
---
Owner wrote e14 into eval/VERSION; the Referee's release task (pcb-ke52) was DEFERRED, so `bd list --status open,in_progress` missed it.
**Why:** a deferred task never wakes on an owner answer; the yardstick runs (v40 x3 under the new scorer) gate every later version.
**How to apply:** after an owner answer, `bd list --status blocked,deferred` and undefer (`bd update <id> --defer ""`) + note the job order (one gpu job per role: after the running score job). Versions in flight stay scored under the old scorer.
Also: a learn model gate on dev target boards (E167 top-50 recall on PSLab/120ch/Aleste) needs no new routing: labels from runs/autopsy/<champion runs>/<suite>/<board>.json ('list' = opens with cause, 'routed' = board) → foreground step, keeps the builder gpu slot for the main bet. See [[plan-count-double-logged-steps-before-extending]].
