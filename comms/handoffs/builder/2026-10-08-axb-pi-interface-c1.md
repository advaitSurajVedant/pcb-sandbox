task: pcb-axb  status: CLOSED, no general fix, no v14, no router/ change.
pi-interface (T2 .1): the evaluator strips the GND fill because of starved_thermal at J1 pad 6 (35.56,25.4). Freerouting routed 10/10 in pass 1. The unrouted input board, refilled, already has the error, so router copper is not the cause. The human reference refilled is clean (same zone settings); which reference copper fixes it is not isolated.
xy-limit: legalize deleted 4 items after Freerouting reported 0 unrouted; 1 connection lost.
view_screen: F.Cu/B.Cu GND zones are not stitched (Freerouting cannot join zones).
Run card registry/runs/2026-10-08-builder-pi-interface-01.json; rows runs/builder/pi-interface-v13/. Helpers: scripts/pi_drc.py (DRC lines for a board), scripts/pi_zone.py (not useful, can be deleted).
Next: bead created from this task (discovered-from pcb-axb) to find the reference copper that prevents the starve. Also open: pcb-0s5 (video throughput).
Shell note: the hook blocks `$(...)`, for loops and heredocs in Bash; use the Write tool for scripts.
