---
name: plan-exit-fails-on-mask-bridge-copy-designer-via-in-pad
description: PLAN rule when a pad-exit fix lays nets only by crossing other pads' solder-mask openings (scorer counts pad-track solder_mask_bridge) — stop, copy the designer's via-in-pad
metadata:
  type: feedback
---
When a track-exit fix (E118, 10-25) lays connections only at the plain rule clearance and KiCad DRC shows
solder_mask_bridge on each, they are not clean: the scorer drops only pad-pad input bridges
(eval/rulesets.py TILE_TYPES, PROTOCOL.md FIXED_INPUT_ERRORS), track-to-pad bridges count. So the mask-safe clearance
(E096 0.264 mm) is needed, and a relaxed arm is no evidence.

**Why:** E118 31/41 laid at 0.1778 mm but 0/31 clean; at 0.264 mm 0/41. The designer used a via within 0.3 mm of 45
of 82 end pads. Vias beside the pad (E103/E104) were refused by via-to-pad clearance, so the new idea is a via INSIDE
the pad (same net: no clearance to it, no stub) → E119.

**How to apply:** pre-ruled bar missed → exp stop with both arms' numbers; next exp copies what the designer does at
those exact pads; spec "lab.py exp step once, at the end" (builders count start+end, see
[[plan-lab-step-count-can-jump-two-per-builder-step]]). Long lab/bd args: runs/lead/plan_<cycle>.py subprocess helper;
heredocs with $TMPDIR are refused (simple_expansion) → use Edit for STATUS.md.
