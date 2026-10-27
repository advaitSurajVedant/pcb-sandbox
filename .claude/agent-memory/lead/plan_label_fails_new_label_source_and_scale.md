---
name: plan-label-fails-new-label-source-and-scale
description: When a learn exp's label fails its pilot (E165 detour label ~ plain crossing count), open the next learn exp with a different label source AND the scale an older lesson asked for (E060: 42 boards too few) — E167
metadata:
  type: feedback
---
A learn pilot that fails because its label re-measures a plain baseline (E165: Spearman 0.665 with copper crossings,
baseline recall 0.826 > label 0.714) leaves D006/D009 orphaned. Stop it, then open the new learn exp the same PLAN with
(1) a label from a different source (E167: our own router's autopsy cause per connection, "via" = biggest cause) and
(2) the data scale an older lesson asked for (`exp similar` surfaced E060: "42 boards too few"; E167 asks 150+ boards).
Name both old exps in --why-new; relink the other directive with `directive read D<n> --exp E<n>`.

**Why:** learn is 28 in a row without a gain; repeating small pilots on the same 24 boards keeps failing on sparse labels.
**How to apply:** data gate first (count labels by cause over boards before training), model gate vs the plain baseline
on held-out boards; keep its dry light (max 4 processes) when a timed job is running. See [[plan-check-similar-before-why-new-data-scale-claim]].
