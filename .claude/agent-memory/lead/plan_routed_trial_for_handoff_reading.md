---
name: plan-routed-trial-for-handoff-reading
description: PLAN that turns a builder's "rule value A is looser than rule value B" reading into a routed trial with a control (DSN clearance against the solder mask margin, 2026-10-11); how to keep it a measurement with no line, and what the stored runs give for sizing
metadata:
  type: feedback
---

Rule: before ordering a routed trial of a reading about what the frozen router hands to Freerouting, rg the router for the function that already writes that value, and name it in the spec as the hook for a wrapper in scripts/.

**Why:** PLAN c20261011-030937 (pcb-0suz). I was about to write "a default-off flag in router/fr_keepout", which is a change to the frozen line and a counted step. One rg (`def \w*(dsn|clearance)` and `clamp_dsn|board_minima` over router/fr_keepout/*.py) showed keepout.clamp_dsn(text, minima) already raises every DSN clearance to min_clearance, called through the module at __main__.py:59 and reroute.py:88. A wrapper around it from scripts/ covers the first pass and every reroute round with nothing under router/ changed: a [measure] bead with no line.

**How to apply:**
- Spec parts in this order: reach count with no routing (join the stored Referee rows), routed trial, optional no-routing read of the other boards. Arms run in the same wave (equal load). One value for the raised arm, written in the spec.
- Verdict words fixed in the spec on the scorer-side open count (CLOSES / HELPS / HARMS / NO DIFFERENCE), a check 0 (the control's DSN has the stored DSN's sha256, so the harness is the pin's form), a witness that the raised value is in every DSN of a run, and a named stop if the wrapper cannot reach a call.
- Expected controls and wave sizes come from one jq over the two boards' rows in all stored place-v1 runs: .tiers.T2_legal_completion, .tiers.T5_runtime_s, .tiers.detail.unconnected_legal / deleted_copper / error_types (rows.jsonl sits under <run>/place-v1/). Include the human-placement side as the no-harm arm.
- CORRECTED 2026-10-11 (REVIEW 030937): the dev-suite run runs/eval/fr-keepout@v21-e6-aa1/dev-v2/<board>/s0/ DOES keep input.kicad_pcb and fr-work/board.dsn (56 of 56 boards read by my gap_default.py; aa2 and aa3 not looked at). I had written "results.jsonl only" without listing a board directory: ls one before writing what a run keeps.
- A deferred bead with two statements that disagree: decide it in the PLAN by a bead note with "due at the first of: ...", and say in STATUS that the decision is mine. See [[plan-best-near-suite-ceiling]] and [[plan-method-step-after-diagnosis]].
- Cost: about $1.9 of 4 in 19 calls; STATUS Next has room for the heading and 4 bullets when the file is at 60 lines.
