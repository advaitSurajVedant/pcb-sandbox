---
name: plan-alone-confirm-failed-cause-moved
description: Main bet alone-confirm missed bar (E511 S1 30 v A0 33, via 21->11 but wires +5) -> stop per pre-reg, 1-step per-connection diff diag before next core
metadata:
  type: project
---
E511's alone confirm (11-12): bus-seeded S1 30 open v plain A0 33, both same 9832 s budget; via opens 21->11 but wires 10->15, free 2->4, partial score worse. Pre-registered 27-36 band -> stopped; did not let the via split rescue it.
**Why:** a cause that moves is not a cause that shrinks; a one-seed via drop paired with new wires opens may be the bus blocking neighbours.
**How to apply:** when a main-bet confirm misses, stop per its branch, then a 1-step no-job per-connection diff (closed/new opens, blocker = bus yes/no) picks the next core bet (E515). Also: job ended before the read bead's defer -> remove its block on the next launch bead the same PLAN. See [[plan-deferred-read-check-job-done-early]].
