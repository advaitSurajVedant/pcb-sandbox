---
name: plan-room-cut-free-board-path-displaces-too-many
description: E223 s2 - ribbon path found on an empty board then cutting nearby nets displaced 5-64 nets; Freerouting could not re-route them (karabas 2/21, P8000 4/13 accepted) -> spec path search on the routed board with a per-crossed-net cost and a cut cap
metadata:
  type: project
---
Making room for a re-laid bundle ribbon by searching its path on a board WITHOUT other nets, then ripping every other net near it, displaces 5-64 nets on karabas-nano; Freerouting's re-route of them then raised opens 10 -> 30/47 (E223 step 2, 2026-10-29). Bundles that needed no room were the only ones accepted (karabas 11, 12; P8000 2, 4, 8, 11).

**Why:** the free-board path ignores what is already routed, so it goes through the densest copper; the cut set is the path's neighbourhood, not its crossings.

**How to apply:** for a post-route re-lay, spec the path search ON the routed board with other nets' tracks as costed obstacles (price per crossed net, each net once), a cap on cut nets (3 / 8), and a Freerouting budget scaled to the rip (>=120 s; 40 s runs were too short). E224's who-yields model is meant to set that price later. Related: [[plan-relay-after-route-no-room-rip-soft-path]], [[plan-prelaid-lost-fifth-time-bundle-after-route]].
