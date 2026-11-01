---
name: plan-copy-wires-between-runs-collide-fix-plan
description: Copying a net's wires from one Freerouting run into another collides (E302 srambo 5 shorts, widened 15) → the last open is made by the lane plan; fix the plan pre-route (E303 walled-pad check)
metadata:
  type: feedback
---
E302 (10-31 20:48): moving /A13 + its 2 neighbour lanes from the clean lanes-off srambo board into the lane board: 5 shorts, 16 crossings, /TDO opened; one widening (+7 nets) 15 shorts, still 1 open. E301 (own finisher, lanes fixed) 0/1; E298/E299 (2nd FR pass) fail too.

**Why:** two FR runs route a chip's area differently; no post-route patch fits when the fixed lanes themselves box a non-lane pin in (/A13 P11-3 next to lane A14 P11-4).
**How to apply:** when a lane board has a few opens that are non-lane pins next to lane ends, stop post-route patches (finisher, rollback, transplant) and change the lane set before routing (one FR pass). See [[plan-lane-board-never-finished-chain-finisher]].
