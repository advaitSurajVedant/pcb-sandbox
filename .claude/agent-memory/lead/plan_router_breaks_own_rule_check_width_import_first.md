---
name: plan-router-breaks-own-rule-check-width-import-first
description: When a diagnose shows Freerouting's own imported copper breaks a rule its DSN already carries (track-to-track shorts), run a 1-step width/import diagnose before building the pre-ruled delete fix
metadata:
  type: feedback
---
E147 (10-26) pre-ruled "segment-only delete" when no rule mismatch and no small shortfall. Its data: 32 of 42 ExG errors track-to-track, 8 shorts, 24 at 0.119 mm vs 0.2032 in the DSN. Freerouting doesn't break its own clearance or short its own wires, so the likely cause is a width/position mismatch between the session it wrote and what KiCad imports (a bug, allowed on the frozen Freerouting step).

**Why:** a delete-less fix would hide a bug that may cost wires on every board; the diagnose slot is off-cap, so checking is free when the cap is full (E108/E148/E149).
**How to apply:** Counter the violation rows by item kinds (Track/Track vs Pad/Track) before accepting a "delete less" branch; if same-source copper collides, open a 1-step diagnose (E150 pattern): KiCad width vs session width vs DSN class width per error, earlier-stage wire or not, plus legalize deletions per board for reach. Related: [[plan-diagnose-names-post-router-stage-check-past-rule-fixes]].
