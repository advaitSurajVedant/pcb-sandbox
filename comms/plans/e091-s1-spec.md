# E091 step 1: bus core fan-out fix, measured with the E089 funnel

Read first: `python3 tools/lab.py exp show E091`; `python3 tools/lab.py exp show E089` (lesson);
comms/handoffs/builder/2026-10-24-pcb-ktz4.md; runs/builder/e089/funnel.json and escape.json.

## Goal
The bus core (router/bundle_core/) loses 107 of 226 bus nets at the pad fan-out on the 3 bus boards
(bobc_matrix_clock, clock_cb2, kitspace_120-channel-test-board): 42 lanes cannot leave their pad, and 65 more die
because one ribbon mate failed and the whole ribbon was dropped. Fix only the fan-out step.

## Change (router/bundle_core/ fan-out / stub code only; core-only switch, default ON only in the bundle-core candidate)
1. Per-lane drop: when a lane's pad stub fails, remove that lane from its ribbon and still lay the other lanes
   (re-space the ribbon if the code needs it). Never drop a whole ribbon because one mate failed its stub.
2. Straight escape retry: before giving up on a pad, try one straight stub from the pad centre along the pad's long
   axis to the lane's start, on the pad's own layer, no via, same clearance checks as now.
Nothing else in the core, the hand-off or Freerouting changes. Freerouting settings are frozen.

## Measure (informational; 1 run per board, one board per call, foreground)
Re-run scripts/e089_funnel.py exactly as in E089 (core alone, arm 0 input, 150 s) with the fix on; also with
PCB_STAGES=1. Write runs/builder/e091/funnel.json with the same stage table per board, plus legality of the core's
copper (shorts, clearance errors; the scorer's or the core's own clearance check, say which).

## Done when
- The table: bus nets per first-loss stage per board, summing to 226; laid count; fan-out losses
  (lane_dropped_fanout + ribbon_dropped_whole); shorts/clearance count. Unit test for the per-lane drop in tests/.
- `python3 tools/lab.py exp step E091 --note "<laid N/226; fan-out losses M; errors K; biggest stage now>"`.
- Bar (pre-ruled): laid >= 60 AND fan-out losses <= 40 AND 0 shorts/clearance errors -> next step is arm 3
  (core buses handed to Router v40 on the same 3 boards). Laid < 60 -> say which stage now loses most; the lead stops.
- Handoff with the numbers. Do not register a version in this step.

Budget: 1 builder step (of 4).
