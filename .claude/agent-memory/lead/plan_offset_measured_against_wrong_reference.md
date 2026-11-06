---
name: plan-offset-measured-against-wrong-reference
description: E399 "vias/edge pins 0.3-4.6 mm off" was distance to the designer's uncut wire; in the clipped DSN they sit 0.000 mm on wire ends (E400 s1)
metadata:
  type: feedback
---
Before planning a fix on an "end is X mm off" finding, ask: off from what, in which file? E399 measured clipped-window ends against the designer's unclipped wire ends; edge pins are meant to sit at the clip crossing, so the offset was by design. E400 s1 re-measured in the file Freerouting reads: 0.000 mm. A whole step (hand-place on designer ends) was planned on that premise.
**Why:** a wrong reference turned a non-cause into a planned oracle step.
**How to apply:** spec offsets as "distance to the nearest same-net wire end in the input file the tool reads"; for clipped copies never compare with the unclipped board. Related [[plan-fr-pad-centre-snap]].
