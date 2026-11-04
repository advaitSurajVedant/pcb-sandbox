---
name: plan-builder-turn-cap-close-out-at-plan
description: Builder hit the turn cap after writing a complete result (E352 step 3, 3 full lay re-runs) → lead records the verdict/stop and closes the bead at PLAN; specs cap re-runs at one
metadata:
  type: feedback
---
When the builder's step dies on max turns but its result file is complete (ops report says so), stop or score the experiment and close the bead at PLAN instead of spending a builder step on close-out.
**Why:** E352 step 3 (11-04) wrote step3.txt with a gate line, then ran out of turns on 3 re-runs of the 34-board lay; only bd close / verdict / handoff were missing.
**How to apply:** read comms/ops/ newest report; if "result on disk", act on it. In lay-measure specs write "re-run the full lay at most once". See [[plan-prep-bead-left-in-progress-blocks-launch]].
