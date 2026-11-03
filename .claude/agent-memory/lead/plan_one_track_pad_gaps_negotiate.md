---
name: plan-one-track-pad-gaps-negotiate
description: E321 chain-trunk lay laid nets one at a time in fixed order; one-track pad gaps got taken (D chain 6/15) plus 27 shorts → E322 fixes DRC first, then negotiated congestion
metadata:
  type: project
---
When a lay threads nets between pad rows where each gap fits one track (Aleste DIP rows: 0.94 mm gap, 0.4 track + 0.2 clr),
a one-net-at-a-time lay in a fixed order fails at gap assignment, not at search: E321 laid 67/177 (bar 120), D chain 6 of
15 nets, the 9 others found an empty search queue. Its lay also added 27 shorts in a lanes-only DRC, unexplained.

**Why:** coverage gates hide illegal copper; a lay that "lays" wires with shorts would fail at the route anyway.
**How to apply:** for a follow-up lay (E322), spec the DRC fix as part (a) before any coverage work, and use negotiated
congestion (present + history cost per cell, all nets re-laid each pass) instead of order search. Grid must be pad-aligned
(0.0635 mm; 0.1/0.127 lay 0). Related: [[plan-ceiling-passes-own-lay-fails-gate-coverage]].
