---
name: plan-skip-reason-name-check-code-meaning
description: A diagnose reports a reason code (E112 "no_path_cap") → rg its meaning in router/ before speccing the fix; "cap" was the search's node cap, not corridor capacity
metadata:
  type: feedback
---
When a diagnose's reading names a reason code (E112: 60 of 91 bus conns "no_path_cap"), rg the code in router/ before
writing the next spec. "no_path_cap" read like corridor capacity but is stubs.LAST_CAP: the last path search stopped
at its node cap (route2 max_exp=60000, draw.py:71) with nodes still queued, so room vs search budget was still unknown.

**Why:** a capacity fix (E075-style learned caps) would have attacked the wrong part; one rg (1 call) showed the real limit.

**How to apply:** if slots are full (3 counted), the next step is a cheap diagnose with a default-off multiplier switch
(E113: x1/x4/x16, foreground, x1 must reproduce the old count) and a pre-ruled reading; the counted core exp opens when
a slot frees. Related: [[plan-guarded-step-was-noop-dump-rejects-diagnose]].
