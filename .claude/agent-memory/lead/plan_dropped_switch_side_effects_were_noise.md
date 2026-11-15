---
name: plan-dropped-switch-side-effects-were-noise
description: A switch dropped for side effects on other boards (necks: pwm +3 DRC, mppt lost clean) - measuring showed the side effects were not caused by it; rebuild from the board's own rule (E554 -> E555)
metadata:
  type: project
---
E554 s2 (11-15): the neck switch (E413/E528) was dropped for pwm +3 clearance rows and mppt losing clean. Measured: pwm rows were unnecked +3V3 stubs 0.025 short (FR gap after layout shift), mppt was not even in the neck list (its opens = E524 noise 1-5). The real defects: hand list missed one dru net (/3.3V_ISO) and necked pwm GND with no dru rule.

**Why:** a switch's "side effect" on a board it barely touches is often run noise; banning it cost ExG ~8-17 opens for weeks.
**How to apply:** before listing a switch as closed for side effects, check whether the side-effect board's DSN even changed under it. Rebuild from the board's own rule source (.kicad_dru), not a hand list; watch E231's trap (area-scoped neck → track_width errors outside the area). See [[plan-diag-call-names-known-switch]].
