---
name: plan-designer-oracle-illegal-narrow-not-clearance
description: Designer's own paths can break the net-class rule (P8000 bus 0.5 mm pitch < 0.254+0.254); never lower clearance to fit them, narrow the width instead
metadata:
  type: project
---
E237 (2026-10-30): our layer laid 24/44 P8000 PA connections on the designer's own paths at the class clearance 0.254;
42/44 at the board minimum 0.15, but that board had 85 kicad-cli clearance errors (kicad-cli applies the net-class value).
The designer's bus runs at 0.5 mm pitch with 0.254 wires (gap 0.241-0.248), so "designer path" is not a legal oracle at
class width + class clearance.

**Why:** a builder asked "is 0.15 legal?"; the answer is no (DRC errors rank above length/vias; E231's narrow wires passed DRC,
so KiCad checks width only against the board minimum).
**How to apply:** when a designer-copper oracle fails by a hair, spec narrower wires (min(class, pitch - clearance) >= board
min) at the class clearance plus an exact distance check, with "0 new clearance and track_width DRC errors" in the bar
(E238). Related: [[plan-layer-fails-designer-paths-trace-test]].
Outcome E238 s1: ALONE 24 -> 40/44 legal (mask margin -0.75 cell; exact test must see the input's own tracks or 6 clearance
errors), but SEQUENCE fell 20 -> 13: a fix that helps each wire alone can hurt laying in sequence. Spec both arms in every
lay-layer bar, and a per-fail "who refused it" table before the next change.
