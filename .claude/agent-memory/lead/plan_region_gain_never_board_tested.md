---
name: plan-region-gain-never-board-tested
description: Main bet ran 15 exps (E236-E250) in P8000's bus-region harness, each fixing the next part, never testing the region gain on the whole board; after a near-bar NO-GO, test board transfer before another region fix
metadata:
  type: project
---
E250 stopped 2026-10-30 just short of its bar (litseq 26/44 vs search 15, bar 28; 5/6 buses legal; per-stub search 4/9, stub ends 0.05-0.27 mm from neighbours vs 0.33 needed). Fifteen core experiments stayed inside the region harness and none asked whether the region gain moves P8000's board-level opens (18, 14 wire-cause) or bundle share.

**Why:** repeat watch showed core 38 in a row without a gain; each region step moved the blame to a smaller part (see [[plan-six-part-blame-chain-measure-alone-first]]). A region gain that never reaches a scored board cannot become a version.

**How to apply:** when a region/harness experiment ends near its bar, open the next one as a whole-board transfer test (graft the legal lay into the board, v40 routes the rest; arms fixed / movable / v40 alone; template router/e077_ceiling.py), as E253 does. Only go back to region fixes (e.g. lane start further out along the spine) if the board test shows the region lay helps.
