# RFC: autopsy plane check misses our wire on inner layers (layer names)

status: open (waiting for the owner). From: lead, 2026-12-08.

In short: the diagnosis tool reports that we lay 0 mm of signal wire on the designer's power-plane layers, on every board where the designer names its inner layers "Inner1/Inner2" and our files say "In1/In2". The owner's ExG complaint (signals dropping to an inner layer) was real and the tool could not see it. No answer needed from the owner; the human who owns tools/ can apply the fix.

## Problem
tools/autopsy.py:1106 `_planes` returns the designer's layer names; `_signal_mm` (l.1123) tests `name in planes` against our parse_board names. On ExG (v74 q1) ours has 261.6 mm of track on In2.Cu, 157.8 mm of it on 11 chip-side nets (8-24 mm each), yet signal_mm_on_planes ours = 0.0. Evidence: runs/e605/inner2.md, scripts/e605_inner2.py.

## Fix
Normalize In<n>.Cu to Inner<n>.Cu when parse_board builds "layers" (about l.300), or map names in `_planes`/`_signal_mm`. Then re-run the autopsy on stored boards; expect signal_mm_on_planes ours > 0 on ExG and probably other boards.

## Note (lead, 12-08 20:00)
- Not new: the RFC of 10-26 (2026-10-26-autopsy-bundles-and-plane-names.md, item 1, status accepted) asked for this
  fix: match layers by their position in the stack (F.Cu first, inner layers in order, B.Cu last), not by name. It was
  applied (commit 1a5894820, +108 lines, also bundles_net) and then lost when the pcb 8.5 rewrite (commit c2e5370ec)
  replaced tools/autopsy.py: a regression. The old patch is runs/builder/e144/autopsy.patch (may need rebasing).
  (Correction to the E605 lesson, which says "never applied".)
- Use stack position, not a rename In<n> -> Inner<n>: parse_board lists the designer's layers as F.Cu, Inner2, Inner1,
  B.Cu (file order) and ours as F.Cu, In1, In2, B.Cu, so a rename may pair our In2 with the wrong plane. PLANE-WIRE
  holds either way (both inner layers are planes on ExG).
