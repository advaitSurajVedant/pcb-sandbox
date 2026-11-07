---
name: plan-blockers-by-lift-test-not-hit-list
description: Name the copper that walls a stuck net by single-net lift arms, not by the nets its failed path hits (E411 hit list wrong, E414 named GND/CHUK_P_GND); also lab.py exp budget takes --add N --why
metadata:
  type: feedback
---
The nets a failed path *hits* (E410 hit list, lifted inside square+2 mm in E411) were not the wall; whole-board single-net lift arms (E414 s1, control 9/9) named GND (+BATT) and CHUK_P_GND (NRF_CSN), and NRF_SCK needs a pair.
**Why:** E411 lifted the hit nets and got worse (unlaid 17->25); the wall was other nets, farther than 2 mm.
**How to apply:** for a walled/boxed connection, spec a lift-one-net-at-a-time arm set with an all-lifted control, then a radius sweep to size the section. Tool note: `lab.py exp budget E<n> --add N --why "..."` (not --reason, not --why-budget).
