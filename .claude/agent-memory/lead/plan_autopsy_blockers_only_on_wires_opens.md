---
name: plan-autopsy-blockers-only-on-wires-opens
description: Autopsy per-open 'blockers' list is filled only for wires-class opens (E310 B 02: 16 of 49), never for via/free; blame-by-blocker specs cover the wires class only
metadata:
  type: project
---
The autopsy JSON (runs/autopsy/... or a builder's per-stage copy) has a 'list' of opens with keys a, b, blockers, class, length, net, power, width. 'blockers' is non-empty only on wires-class opens (E310 karabas lanes board stage 02: 16 of 49; the 26 via and 7 free opens had none).

**Why:** E312 (2026-11-01) drops lanes blamed by Freerouting's own pass; the blame can only come from the 16 wires opens, so the spec adds "lanes of nets left open" to catch the rest.

**How to apply:** when a spec blames copper for opens, say which classes have blocker data; for via opens (lanes taking via room) name another measure (open nets, via-room count) or accept that the drop set misses them. Related: [[plan-split-violations-not-deletions]].
