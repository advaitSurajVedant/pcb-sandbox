---
name: review-lever-zero-check-designer-layout-before-park
description: REVIEW when a builder's new pass acts on 0 items (rowed 0 groups) and its own "works" test is red — run the pass read-only on the designers' boards to split "bug" from "no room" before parking
metadata:
  type: feedback
---
pin-rows step 2 (pcb-qfkv, REVIEW c20261020-085330): apply_rows rowed 0 of 7 groups on the targets' js-v5
placements, and the builder's free-board test (the only proof the pass can row at all) was red. A park on that
alone could be a park on a bug. A 10 s read-only run of the same function on data/boards/placement/<id>/
reference.kicad_pcb (designer layout) and input.kicad_pcb rowed 5 of 21 groups: the pass works, crowding is the
cause. step1.json added the decisive fact: the designers row 0 of the targets' 7 groups themselves.

**Why:** an early-park clause met by a 0 count is only sound if the lever can act somewhere; the designers' boards
are the free control. **How to apply:** before parking on "acted on 0", run the builder's function on 3-8
reference boards (script under runs/lead/, /usr/bin/python3 for pcbnew; `python3 -c` asks approval), and check
whether the designers do the thing on the target boards. Related: [[review-lever-gate-failed-read-work-files-for-cause]],
[[plan-park-clause-count-boards-where-lever-holds-most-opens]].
