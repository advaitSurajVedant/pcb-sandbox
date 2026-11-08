---
name: plan-hop-needs-free-layer-check-rows
description: Before specing a ribbon layer-hop version from a designer-behaviour diagnose, check per-layer blockers in rows (E443: ribbons on both layers + other nets at all 12) → lift-arm oracle first (E444)
metadata:
  type: feedback
---
Designer "moves the ribbon layer at the crossing" (E443 B=5/12, 3 mm proximity test) does not mean a hop works for us: rows.json ours_cross_layers showed our ribbons on BOTH layers (1-4 per layer) plus 0-37 other nets at every crossing.

**Why:** a hop needs a free layer at the crossing; with ribbons and FR wires on both, the version would free nothing (E353's via rows already failed for room).

**How to apply:** after a "what does the designer do" diagnose, print per-layer blocker vs other-net counts from its rows before a version; if both layers are taken, run a lift-arm oracle (ribbon-only / non-ribbon / all, plus via-row room) with a numeric gate (E444: >=6/12). Cap full → open it as diagnose tagged to the bundle directive (D003).
