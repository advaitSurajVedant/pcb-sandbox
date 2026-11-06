---
name: plan-window-reroute-putback-gate
description: Before a window re-route/refine loop, gate on put-back rate; E139 (0/10) and E267 (0/26) lifted whole nets in a window and FR put none back
metadata:
  type: project
---
Window re-route tools failed twice to put lifted copper back whole (E139 scripts/e139_relay.py 0/10, E267 0/26; FR plateaus, NPTH DRC noise).
**Why:** a refine loop on windows (E385, D015) is worthless if the harness can't restore a complete window.
**How to apply:** spec the harness step with a put-back gate (E385 s2: 8/12 windows whole, no new DRC, <60 s), lift only in-window pieces with cut points as fixed ends, and bd search "window" for old tools to reuse.

- 11-05 E385 s3: identity arm 12/12 but FR arm 0/12; window DSN that keeps the other nets' real opens (Aleste ~150) lets FR spend its pass on them → spec window DSNs with only the lifted nets' connections from the start.
