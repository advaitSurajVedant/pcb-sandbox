---
name: plan-designer-free-critic-third-try-stop
description: Two designer-free window critics underfit (E386 own copper, E388 pads+ratsnest rho .509 < .60) → learn a choice from labels made by routing windows several ways (E389)
metadata:
  type: project
---
E386 (features from our copper) and E388 (pads + ratsnest, 123 training boards) both underfit the designer's window content: via count depends on layout choices the inputs don't show. E388: ridge .509 vs rule .355, bar .60; plain rule beat ridge on side-by-side.
**Why:** a third critic would fail the same way; the learn bet needs labels that measure the board directly.
**How to apply:** E389 makes labels by re-routing clipped designer windows under 6 FR settings (via cost, preferred direction: 8.4 levers, not frozen) and scoring vs the designer; oracle gate first (best-of-6 vs best fixed +.10). It depends on E387's lift-whole-box clip; if E387 can't route a window whole, E389 s1 stops too. Shell note: a Bash call with several heredocs + sed '&' was refused whole ("Parser skipped input"); use Write for files. See [[plan-critic-from-own-copper-underfits]], [[plan-candidate-set-oracle-cap]].
