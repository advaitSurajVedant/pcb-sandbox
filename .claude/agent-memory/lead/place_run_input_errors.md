---
name: place-run-input-errors
description: How to tell in a PLAN whether a place-suite board's T3 items exist before routing (p0_drc.json beside routed_drc.json), and why the manifest's input_errors filter does not answer it
metadata:
  type: project
---

A place-suite run folder (runs/eval/<run id>/place-v1/<board>/) keeps p0_drc.json next to routed_drc.json. One jq
over both files with input_filename, counting `.violations[] | select(.type == "<kind>")` and testing the item
descriptions for "Track|Via|Zone", says whether a T3 kind is on the board before routing. Seen 2026-10-10 on
1-Wire-Wing (11 and 11) and 74Logic_SA_ADC (96 and 96): solder_mask_bridge between two pads of one footprint.

**Why:** the manifest's filter_counts.input_errors comes from the pool's screen.jsonl (scripts/place_candidates.py),
not from the placed board, so a suite built with "input_errors == 0" can still hold boards that can never be clean.
The headline is the clean-pass rate, so those boards set its ceiling and are the human's option at the release.

**How to apply:** before a suite's release request, ask for the split (one footprint / two footprints fixed or free
/ routed copper / rest) from the stored reference run, as a builder measurement with no routing (pcb-9d1). Confirm
on one or two boards in the PLAN first. In a place row the tier fields are not `.tiers.T2` (that jq gave null): see
[[review-wrapper-and-place-rows]] for the field names. Related: [[wait-cycle-tasks]] (in a wait, order the release
steps that do not route, so the request reaches the human sooner).
