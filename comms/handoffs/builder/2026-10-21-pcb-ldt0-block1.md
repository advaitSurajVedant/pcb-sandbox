# Handoff: pcb-ldt0 block 1 (steps 1-2 done; task deferred; builder numbers, informational)
- Step 1: scripts/grouping_labels.py -> data/grouping/labels/ (91 boards), summary.json. Lane rule (gap < w+2c): 449 bundles,
  23 boards with 0 bundles (79 under the 1.25c rule), 34% of nets in a bundle, 5589 via spots (542 with 2+ vias).
- Step 2: scripts/grouping_step2.py: split 69 train / 22 val (data/grouping/split.json), pad-only features, baselines in
  data/grouping/step2_baselines.json. Val net-pair P/R/F1: rule .538/.034/.064; old MLP .985/.025/.049. 78% of positive pairs
  share a part: add a same-part baseline in step 3.
- Block 2 plan is in the bd notes (step 3 torch model on GPU via tools/gpu-run; step 4 feed groups to the router, judge by
  structure score). Run card registry/runs/2026-10-21-builder-ldt0-steps1-2-labels-baselines.json. No job running.
Next: after the lead's REVIEW, undefer pcb-bcw0 (plan) or schedule ldt0 block 2.
