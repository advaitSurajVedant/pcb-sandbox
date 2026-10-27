---
name: plan-plan-wins-where-vias-fail-loses-clean-boards-run-both
description: E181 first true via-free plan read under board rules at e14 — big gain on via boards, breaks v40-clean boards; next = run both whole routes (E182), build+test pick on saved pairs before launch
metadata:
  type: project
---
E181 (2026-10-27) was the first run where the via-free plan really ran with the boards' own rules at e14 time: PSLab 8 open vs plain v40's 25 at equal time, 120-ch 22 (all free, FR ended 711 of 1187 s) vs 25, but 74Logic 30 open/583 errors and wavegen 25 open/20 errors (both v40-clean). Forced layer changes from the via predictor (E177, E180) lost 120-ch both times and were dropped.

**Why:** per-board choice is the failing part; pre-routing picks (E155, E159) and split budgets (E148, E154) all failed before.
**How to apply:** E182 runs both whole routes side by side, each with the full e14 time, and picks legal-first after pours. Step 1 builds it and tests the pick on saved pairs (no launch: gpu-run needs committed code); step 2 launches (task chained with bd dep). At the read, check that both routes ran on every board (per-route log lines) and contention (FR end within 20% of the alone runs). 120-ch's 22 free opens with time left = the router quitting early, a time-lever target for later. See [[plan-run-both-gain-check-second-route-ran]].
