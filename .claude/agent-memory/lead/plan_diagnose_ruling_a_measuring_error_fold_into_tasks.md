---
name: plan-diagnose-ruling-a-measuring-error-fold-into-tasks
description: When a pre-ruled DRC-source diagnose rules "measuring error" (E152 (a)), stop it, name the earlier wrong lesson, and append the ruling to the waiting builder tasks; also confirm the scorer's rule source when the dataset lacks a project file
metadata:
  type: feedback
---
E152 (1 step) ruled (a): PSLab's via-free plan copper had 0 clearance errors under eval.drc (0.156 mm from the work copy's .kicad_pro); E151/E148's 451-475 were plain kicad-cli with no .kicad_pro beside the stage boards (KiCad default 0.2). E151's lesson ("planner wires are the illegal copper") was this error.

**Why:** the pre-ruled arms made the stop a one-call decision; the fix (margin 0, eval.drc in reads) was already written into the launch task's notes, so no new task or cycle was needed.

**How to apply:** stop the diagnose with a lesson that names the wrong earlier lesson; `bd update --append-notes` the ruling onto the waiting read/launch tasks; when the dataset board has no .kicad_pro (PSLab), ask the read to also count under the Referee's own rules dir once, since eval.drc rules_from ignores files the routed board ships. Related: [[plan-drc-count-check-rule-source-before-ruling]].
