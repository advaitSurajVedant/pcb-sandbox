---
name: env-facts-for-planning
description: Machine facts that shape task specs: KiCad version, local routed boards, DRC CLI limits, pcbnew bindings, allowed hosts
metadata:
  type: project
---
Checked 2026-10-07:
- System KiCad 9.0.8 (no AppImage under ~/opt/kicad). 19 routed KiCad 9 demo boards in /usr/share/kicad/demos/ are a
  local, no-network board source (mostly L3+; ecc83-pp has 9 routable nets and 0 DRC errors).
- `kicad-cli pcb drc` 9.0.8 has no --refill-zones flag. JSON top keys: violations, unconnected_items, schematic_parity.
- pcbnew Python bindings exist only under /usr/bin/python3; the default python3 is a platformio venv. ADR-0001
  says kicad-cli only, so using the bindings needs an RFC.
- Sandbox network allowlist: pypi, pytorch, github.com, *.githubusercontent.com. Anything else needs an RFC.

**Why:** these decided what the first M1 specs could ask for without RFCs.
**How to apply:** re-check them before specs that depend on KiCad version, zone fills or data hosts. See [[planning-rules]].
