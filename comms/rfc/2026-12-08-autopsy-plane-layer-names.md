# RFC: autopsy plane check misses our wire on inner layers (layer names)

In short: the diagnosis tool reports that we lay 0 mm of signal wire on the designer's power-plane layers, on every board where the designer names its inner layers "Inner1/Inner2" and our files say "In1/In2". The owner's ExG complaint (signals dropping to an inner layer) was real and the tool could not see it. No answer needed from the owner; the human who owns tools/ can apply the fix.

## Problem
tools/autopsy.py:1106 `_planes` returns the designer's layer names; `_signal_mm` (l.1123) tests `name in planes` against our parse_board names. On ExG (v74 q1) ours has 261.6 mm of track on In2.Cu, 157.8 mm of it on 11 chip-side nets (8-24 mm each), yet signal_mm_on_planes ours = 0.0. Evidence: runs/e605/inner2.md, scripts/e605_inner2.py.

## Fix
Normalize In<n>.Cu to Inner<n>.Cu when parse_board builds "layers" (about l.300), or map names in `_planes`/`_signal_mm`. Then re-run the autopsy on stored boards; expect signal_mm_on_planes ours > 0 on ExG and probably other boards.
