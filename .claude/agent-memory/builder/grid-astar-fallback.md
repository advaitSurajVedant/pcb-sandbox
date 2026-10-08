---
name: grid-astar-fallback
description: When Freerouting leaves a connection unrouted, a pcbnew grid A* (router/fr_keepout/gridroute.py) can still route it; clearance must be the netclass one
metadata:
  type: project
---

Freerouting 2.4.1 can fail a connection on an open board (synth-L2-1 N4) whatever protect/single-net/free variant is used. v17's gridroute.py (run with /usr/bin/python3, which has pcbnew+numpy, not shapely) routes it in <1 s.

**Why:** the first pi-interface run used the .kicad_pro min clearance and added 7 clearance errors; DRC uses the netclass clearance (now max'd in gridroute).
**How to apply:** any new routing pass must take clearance from netclasses and be gated by (shorts, unconnected, errors). The Bash sandbox rejects heredocs, brace+quote and chained sed: use Write/Edit for files. bms-c1 spends 273 s, so optional passes there get no time (see [[kpn-optional-pass-deadline]] if written).
