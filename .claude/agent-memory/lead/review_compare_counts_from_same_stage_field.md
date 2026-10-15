---
name: review-compare-counts-from-same-stage-field
description: REVIEW of a builder A-vs-B router trial: check both sides' numbers come from the same stage field of the result JSON (Freerouting's own unrouted vs the end open count after legalize/fallback)
metadata:
  type: feedback
---

Before accepting a "B loses against A" reading, open both result JSONs and name the field each number comes from.
pcb-fpxu steps 6 and 7 were read FAIL (43 and ~49 open "against v25's 22") by the builder and by me; step 8 found
A's 22 was `fr_final.unrouted` (Freerouting's own count, before legalize) while B's was the reroute/fallback count.
On one field (`fallback.after[1]`, end open count) A was 45 and B 41: no loss. Two windows steps were spent on
a fault that wasn't there, and a pass rule ("C <= 24") was written on the wrong baseline.

**Why:** the fr-keepout result JSON carries 4+ open counts (fr_final.unrouted, reroute.before/after[1],
stitch.after, fallback.after[1]); handoffs quote whichever is at hand.

**How to apply:** in any PLAN pass rule on open connections, name the field (default: fallback.after[1], the end
count); at REVIEW, Read result_A/result_B and compare that field.
2nd use (REVIEW c20261015-082506, v27 window 5): no fallback object when Freerouting finished with 0 unrouted (AmpOne)
-> compare fr_final.unrouted; a board that drew 0 lanes has only result_A; files come in two layouts (one result_AB
with A/B, or per side with A/A_s). Builder's "worse" counted its internal score where opens tied: recount by field.
Script: runs/lead/fpxu_w5_read2.py. Related: [[review-exact-value-acceptance-needs-repeat-runs]].
3rd (REVIEW c20261015-113416, v26 repair loop): scorer rows have two open counts too. clean_pass reads T2 =
made of required_joins.suite_nets (eval/metrics.py ~746); `all - made` counts more joins (mppt-2420-hc: 1 vs 9).
A spec's "open" for clean = suite_nets - made; a builder key on `all` is fine for A-vs-B if both sides use it.
4th (REVIEW c20261015-141229, v28 rip-up): the field note sat in the ledger and my handoff only; pcb-ykr5's bead
didn't name it, so the builder keyed on `all` again (mppt 9 vs Referee 1) and may have ripped for joins outside the required list.
Put the field (`required_joins.suite_nets - made`) IN THE BEAD SPEC; the ledger is not read by the builder.
