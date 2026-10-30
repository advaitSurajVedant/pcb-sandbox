# Handoff: pcb-ny7v (E231 launch) and pcb-bopl (E229 read), both closed

- E231: job e231-20261030-064220 started (arms on,off; same-run baseline), running at first check. Read is pcb-gfop. gpu-run must be its own Bash call (chained call was refused; the step note was already counted).
- E229 step 7 of 7: read of the PA split routes on P8000 (informational). Rule gives MIXED.
  - H (PA hole) 19.5 opens, Z (flat path) 27.5, S1/S2 27.5, designer-all 8.
  - Vias are not the cost (Z = S). About 8 opens come from our path, about 11.5 from Freerouting re-routing the 24 pushed-out nets.
  - Z has 7 self-crossings locked in: read opens only.
  - Autopsy per-arm vias and PA-net state missing (autopsy error 'per_net'); not fixed (no new code allowed).
- Files: runs/builder/e229s/read.md. No version registered.
- Lesson for lead: core fix needs both pin-order bundle laying on P8000 (E232) and a better route for the 16 pushed-out nets.
