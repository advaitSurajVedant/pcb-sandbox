---
name: plan-oracle-contaminated-by-known-bad-half
description: E474 s2 ORACLE (designer layers) ran on our known-bad fans; its NO-GO said "layer not the part" but failures were fan-blocked ends → rerun oracle with the other half fixed to designer
metadata:
  type: feedback
---
An oracle row only isolates a part when every OTHER part in it is the designer's (or known good). E474 s2 fed designer
layers per net but kept our row b fans (fan-fan 40, already known bad); lanes failed "end blocked by row b fans", and
the builder called "layer is not the part" (10/24 laid, J5-RN5 6.4 vs 163.5).

**Why:** a stop rule fired on a contaminated measurement would have closed a hypothesis untested.

**How to apply:** before accepting an oracle NO-GO, check which pieces in that row were ours; if one is a known-bad
half, the last step is the clean oracle (other half fixed to designer) with a control row (e.g. per-wire plain vs
per-wire + bonus vs block). Gate on "all laid" before any mm counts; no stub polys for unlaid pins. Related:
[[plan-designer-passes-swap-halves]], [[plan-hybrid-split-both-halves-oracle-layer]].
