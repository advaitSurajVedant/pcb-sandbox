---
name: plan-locked-bus-cost-is-crosser-vias
description: E477 s4 locking one bus (Aleste D65-D79) kept it (0->266 pair-mm) but crossers went via-class (29->74 opens, 50->95 total); next = designer crosser-layer table
metadata:
  type: project
---
Locking only one planned bus keeps it but its crossers fail on layer change: Aleste opens 50 -> 95, crossers open 41 -> 82, via-class 29 -> 74, wires-class 12 -> 6 (E477 s4, 11-09). In plain A, 41 of 50 opens already cross that lane.

**Why:** the bus itself isn't the problem; the crossing zone is. Rows were enough to read the gate at PLAN (no builder read step needed); s5 went to the discriminator (designer's crosser layers / via rows near the lane) instead.

**How to apply:** next bus test must plan the crossers too (layer before bus, crosser via rows, or bus hop). Distinguish from E443/E444 (crosser lift at crossing freed 1/12). Karabas arms A/B were the same code path (s5): band 7 is one noisy draw. Related: [[plan-fixed-wire-gate-cost-side]].

Update 11-09 (s5): the cause was the plan SPLITTING the bus over both layers (KK0/KK1 B.Cu, KK2 F.Cu), so crossers met copper on both. The designer keeps the bus on one layer and hops it as a group (3-4 vias/net); 74/93 crossers via-free. → E478: shared layer per stretch, s1 paper gate (hops <= 8, hop rows fit) before any run. Before blaming a lock, check which layer each bundle wire got.
