---
name: plan-window-reroute-needs-clipped-board
description: Window re-route via Freerouting failed 3x (E139 0/10, E385 2/12) because FR reads the whole board and misreads big nets outside the window; E387 tries a clipped stand-alone window DSN
metadata:
  type: project
---
Handing Freerouting the whole board with one window's nets lifted fails: its own start count shows false opens on big nets (GND, VCC, buses, 80-700 tracks) far from the window, even after quote-name and T-joint fixes (E385 s5: Aleste 111 vs KiCad 34). Export fixes did not close the gap (1 of 4 boards within 5).

**Why:** E139 (0/10) and E385 (2/12) both put the whole board in front of FR; E267's own search failed differently (no path at half pitch).
**How to apply:** for any section/window refine, spec a clipped DSN holding only the window (lifted nets, crossings as pins, other copper as fixed obstacles), and gate first on FR start count = lifted connections. If E387 s1 fails too, stop FR as a window engine. Related: [[plan-window-blocker-is-fr-dsn-read]].
