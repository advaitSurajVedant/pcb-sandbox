---
name: plan-relay-after-route-no-room-rip-soft-path
description: Bundle re-lay after a full route found no room (E223 s1 karabas 0/3 accepted, laid 4/6,0/6,0/6) and FR clean-up with rest locked shorted; spec harness check + rip soft-path blockers
metadata:
  type: project
---
E223 step 1 (2026-10-29): ripping one bundle's pin-to-pin copper from a v40 board leaves only the old scattered paths, so the
core's ribbon finds no path (2 of 3 bundles laid 0/6); FR on the leftover nets with the rest locked restored opens (14→10)
but added 4 shorts + 1 clearance. Each bundle took 5-13 s, so whole boards run in the foreground (no gpu-run launch step).

**Why:** a post-route pass inherits a full board; room has to be made, and the clean-up harness must be proven clean alone.
**How to apply:** for any after-route re-lay spec: (a) first test the clean-up (rip, re-route with nothing laid → same opens,
0 new DRC); (b) on "no path", rerun the search with other nets' wires as a cost, rip those nets (cap ~8), lay, re-route,
accept-or-restore. Builder also double-logged the step again (2/4 for 1 step) — see [[plan-builder-double-step-log-inflates-budget]].
