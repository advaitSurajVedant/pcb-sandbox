---
name: plan-section-lift-whole-power-net
description: Section repair that lifts a whole blocker net (GND/VCC) and relays it in a 16 mm window loses 1-6 of its own connections (E420 s1 3/10) → spec segment-only lift near the line
metadata:
  type: feedback
---
Section repair ladder on v63 boards (E420 s1): 3 of 10 wires opens closed (PSLab only), 0 DRC; Nunchuk misses came from lifting a whole power net and relaying it inside a 16 mm window, losing 1-6 of its own connections.

**Why:** a window relay can only rebuild the copper inside the window; a whole-net lift removes copper outside it too.
**How to apply:** when specifying a lift/relay repair, lift only the blocker's segments near the stuck line and relay in place joining kept stubs; between-lines result (3 vs stop <3, pass 5) → spend the last budget step on the named mechanic, not on new boards. Related: [[plan-clip-harness-seven-rounds-go-in-place]].
