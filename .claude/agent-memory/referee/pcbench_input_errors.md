---
name: pcbench-input-errors
description: pcbench real boards often ship with fixed footprint DRC errors (courtyard overlap, mask bridge); the dev-v1 "0 input errors" rule drops most of them
metadata:
  type: project
---

Of the builder's 64 dev-v2 boards (pcbench pool), only 25 have 0 input DRC errors; 31 more carry errors that name
only pads and footprints (courtyards_overlap, malformed_courtyard, solder_mask_bridge, drill_out_of_range), and 8
have invalid_outline. dev-v2 (e5) keeps the 31 (make_dev2.FIXED_INPUT_ERRORS, recorded per board) and drops the 8.

**Why:** these errors are identical in both arms (T0 fixes footprints), but those boards can never be clean.

**How to apply:** for place-v1 / P0 (pcb-n03), expect pre-existing courtyard overlaps between fixed parts on
many pool boards: P0 should judge only overlaps involving a free part, and the input's own overlaps must not
fail P0. Check input error types before choosing a selection rule for any pcbench suite. See [[release-freeze]].
