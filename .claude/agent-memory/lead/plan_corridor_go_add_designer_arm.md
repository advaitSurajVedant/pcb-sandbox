---
name: plan-corridor-go-add-designer-arm
description: Paired run of our locked bus vs plain can't name the part if it fails; add an arm with the designer's copper locked (E485 s3)
metadata:
  type: feedback
---
A no-job corridor GO (E485 s2: 0 hits, 0 vias) still crossed 54 nets on its layer, the E477 failure mode (locked bus, opens 50->95). Spec the launcher with 3 arms in one job: A plain, B our bus, C the designer's bus copper locked (oracle that passed the checker). C>A means locking costs; C ok and B worse means our path does.
**Why:** a B-vs-A NO-GO alone repeats E477's lesson without naming path vs lock.
**How to apply:** any locked-plan paired run: add the designer-copper arm, and write planned count-once mm, bus vias at import and crosser NET NAMES before launch. lab.py has no lead note command (`exp budget --add 0` is refused); put record corrections in bead/STATUS/handoff.
