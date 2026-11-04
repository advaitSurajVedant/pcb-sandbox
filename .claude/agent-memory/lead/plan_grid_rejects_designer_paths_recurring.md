---
name: plan-grid-rejects-designer-paths-recurring
description: Lay's grid/pad check rejecting the designer's own paths found 5 times (E087, E116, E193, E338, E340: 69% of R's pad stops under 0.25 mm deep near pin rows) but never fixed; E343 is the fix. Also: a gate read through that check measures the check
metadata:
  type: feedback
---
Before speccing a new bus-lay idea, replay the designer's bus wires through the lay's own blocking map and pad check, and fix the check if it blocks them.

**Why:** E087 (10-24), E116 (10-25), E193 (10-28) each found our grid/clearance rules reject the designer's paths; each lesson stayed with its old code. E335-E338 (11-04) spent 4 learn steps on plan/order/length/wire-by-wire while the lay's 0.25 mm grid still found no single-wire path 1557 times. E340 (11-04): designer's own paths replayed kept .387 (search .265); 322 stopped at the pad check, 87% within 3 mm of a pin row, 69% under one grid cell deep. E342's learn gate (fan-out replay F vs S, +.04 < .05) was read through the same check (F's stops 97% pad check), so it measured the check, not the model's headroom.

**How to apply:** when a lay/router rejection count is dominated by "no path" or pad stops, open the fix (check in true geometry at KiCad's clearance, verify with kicad-cli DRC) as a core experiment, not another count (E343). When a learn gate's arm is itself blocked by a known-bad check, stop the learn exp honestly at its gate and have the fix experiment re-measure the gate; reopen learning on that number. See [[plan-oracle-fails-on-lay-move-learning-to-lay]].
