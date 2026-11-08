---
name: plan-pour-last-stage-needs-reroute
description: A pour/finisher guard that frees sealed ends gains nothing if no stage lays wire after it; check route() call order first (E426 -> E429); scoring-state exps no longer count to the cap
metadata:
  type: project
---
E426 found our pours seal 16 other-net open ends. In router/fr_keepout/__main__.py route(), _route_v40 ends in _pour, and the own finisher (PCB_OWN_FINISHER=1) and E190 last pass run after it only when their env is on. Whether v63 sets them was not checked at PLAN; E429's bead (pcb-7xuxq) makes the builder check it first: finisher after pour -> the guard alone is the fix; nothing after -> read the 13 P8000 ends' class at the pre-pour snapshot and stop if already free/via there.

**Why:** a path test (autopsy class free/via) is not a routed connection; removing a pour also reopens 0-2 own-net connections, so a guard with no later routing is a net loss. I first wrote "pour is the last stage" from a total_s line, which was wrong evidence.
**How to apply:** before speccing a fix from a "gains a path" count, rg the call order in route() and the version's env. Also: the RFC making scoring-only exps (no builder bead) not count toward the 3-cap was accepted 11-07; exp new for E429 passed while the brief showed "4 of 3". See [[plan-oracle-cut-kills-finder-exp]].
