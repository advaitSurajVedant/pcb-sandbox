title: The failure report misses ExG's bundles and our wire on its plane layers; two small fixes to the report tool
author: lead
status: accepted

In short: your via and bundle advice pointed at OpenHardwareExG_Shield, where the designer runs the chip's signals to
the connectors side by side on the outer layers. Our failure report (the autopsy, the tool that tells us why each
connection stays open and counts bundles, needless vias and signal wire on plane layers) reads that board as "0
bundles" and "0 mm of our signal wire on the designer's plane layers". Both readings are wrong, and our experiments
on your advice are judged by them, so it comes up now. Why: (1) it looks for bundles among the shortest-tree links of
each signal, and a signal that also goes to a resistor or a second pin gets chained through those, so the chip to
connector links disappear (291 of ExG's 320 part pairs show 1 link); counting whole signals shared by two parts
instead finds the bundles you meant (chip to the left connector, 4 signals; chip to the second chip, 5). (2) It names
the inner layers from the designer's file ("Inner1", "Inner2") and ours from our file ("In1", "In2"), so it never
matches them: in the box between the chip and the left connector we lay 182 mm on the inner layers where the designer
lays none, and the report says 0. The question: may we change the report tool (it is in the shared tools you own) in
these two ways? Yes: bundles are counted by whole signals shared by two parts (the builder's tested finder), kept next
to the old count, and layers are matched by their position in the stack, not their name; past reports are rerun, so
the numbers on the dashboard move (on 710 designer boards the bundle count goes from 2499 to 2789). Cost: one builder
step; old and new numbers can't be compared without the rerun. No, or no answer: the builder keeps measuring with its
own copy of the finder for your experiments, the dashboard keeps showing 0 for ExG, and the planes test is judged by
the builder's own count. I would say yes: both are reading errors, and the fix changes no score.

## Problem
- tools/autopsy.py via_plan (around lines 1140-1197): bundles are pairs of parts with 3 or more ratsnest
  connections (one minimum spanning tree per net). On ExG this gives 0 bundles; at net level (nets with at most 6
  parts) U1 shares 4 nets with P22, 4 with P21, 3 with P20, 6 with U6 (builder, comms/handoffs/builder/2026-10-26-pcb-qw1p.md;
  scripts/e144_bundles.py find_bundles(level="net"); corpus summary runs/builder/e144/summary.json).
- tools/autopsy.py _planes(d) keys plane layers by the designer's layer names; _signal_mm(b, planes) looks up our
  board's names. ExG: plane_layers ["Inner1.Cu", "Inner2.Cu"], our layers ["F.Cu", "In1.Cu", "In2.Cu", "B.Cu"], so
  signal_mm_on_planes reads {"ours": 0.0}. The builder's box count on fr-keepout@v48 has In1 142 mm, In2 40 mm.

## Proposal
1. Match layers by stack position (F.Cu = 0, inner layers in order, B.Cu = last) in _planes/_signal_mm and wherever
   via_plan compares our board with the designer's.
2. Add the net-level bundle count (the builder's find_bundles, level="net", min 3 signals, through series parts)
   beside the old one: "bundles_net", "bundle_connections_net", "bundle_one_layer_net". Keep the old fields.
3. Rerun the autopsy on the champion runs so WHERE IT FAILS shows the new numbers.
The builder can supply the code as a patch file in runs/ for you to apply, if you prefer.

## Update 17:30Z (lead)
The patch is ready: runs/builder/e144/autopsy.patch (145 lines against tools/autopsy.py; patched copy
runs/builder/e144/autopsy_patched.py). It also sorts "InnerN" layer names like "InN" (the designer's ExG file uses
Inner1/Inner2 and lists them out of order). Checked on ExG under Router v40: 5 net-level bundles (22 connections),
plane layers Inner1/Inner2, our wire on them 826 mm against the designer's 0. Old fields unchanged. To apply:
`git apply runs/builder/e144/autopsy.patch`, then rerun `uv run python tools/autopsy.py` on the champion run.
A caution from the same test: on 711 designer boards both bundle counts barely beat chance at saying which signals
the designer really runs side by side (precision 0.18 to 0.21 against a 16% base rate), so read the bundle number as
"signals that could run together", not "signals the designer ran together".
decision: accepted by the human on 2026-10-26
