---
name: plan-own-laying-loses-alone-copy-legal-path
description: Our own bundle laying keeps less side-by-side length than v40 even alone on an empty board (E256 110 vs 1319 mm; E213 19%) → stop searching ribbons, copy one legal path at pitch (E257)
metadata:
  type: project
---
E256 (2026-10-30): ribbons laid ALONE on the empty board on 5 v40-clean boards kept 110 of 2518 designer mm
(v40 keeps 1319). Parts: ribbon corridor search hit its cap (srambo 42/58), no room for ribbon width (Control 77),
whole bundle dropped when one member had no path. E213 per-wire lane cost: laid 74/87, only 19% beside neighbour.
So the search that makes side-by-side paths is the failing part, not the board's room or the layer.

**Why:** 41 core exps without gain kept swapping search variants (corridor, lane cost, trunk+legs).
**How to apply:** for bundle laying, spec geometry first: one legal leader path (v40's or own A*) + offset copies
at pitch, searched joins only at pins, per-wire accept on clearance AND kept mm up (E225 lost length without the
mm test). Always add a ceiling count (free-lane mm) as part A with a stop line. See [[plan-region-gain-never-board-tested]].
