---
name: plan-dryfit-zone-from-designer-bbox-too-wide
description: E469 s1 cut zones = designer's whole first-via bbox, fit trivially passed but mm 824->426; next step computes zones from pins with via-pitch arithmetic and measures designer mm in zone to pick the gate
metadata:
  type: feedback
---
A dry-fit NO-GO whose zones came from the designer's whole fan-out bbox (J5 24.5x13.9 mm) did not discriminate: fit 26/26 only because the zones were emptied, 398 of 824 mm cut. Don't act on the pre-written NO-GO branch.

**Why:** the zone size was an artifact of the input, not the idea; pre-written branch assumed other nets filled zones.

**How to apply:** spec the next step with explicit pitch arithmetic (0.8 via + 0.2 = 1.0 mm pitch; 0.45 lanes must fan to 1.0 before a via row; zone = stub + via rows + fan depth) and have the builder count the designer's side-by-side mm inside the same zones with the same counter — that number decides whether an absolute mm gate is fair. Related: [[plan-prewritten-branch-check-against-data]].
