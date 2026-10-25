[E089] diagnose, budget 1 builder step. Read first: `python3 tools/lab.py exp show E089` and `python3 tools/lab.py exp show E088` (its lesson).

Goal: find which stage of our bundle core's OWN run loses the bus nets. Today the core (router/bundle_core, as E088 left it: each net at its own width/clearance, mask margin only track-to-pad) lays 7 of 226 bus nets on bobc_matrix_clock (2/83), clock_cb2 (2/23), kitspace_120-channel-test-board (3/120). Measure only; change no routing behaviour.

Inputs:
- E088 runs and scripts: scripts/e088_core.sh (core alone per board), scripts/e088_stat.py (dropped_stub, dropped_clear, short, ribbons_whole, whole_dropped_conns), scripts/e088_replay.py (how the bus-net set is built from the designer's copper), runs/builder/e088/s1.json (numbers now), runs/builder/e088/<board>/.
- Core stages: router/bundle_core/core.py (corridor.search -> placed/left corridors; ribbons; stubs.py fan-out; Checker drops), __main__.py ("not_placed_in_corridor").

Do:
1. Add logging only (a counter dict per bus net, written to a JSON beside the core's output): for each bus net the FIRST stage that loses it, one of: no_corridor (search found none), corridor_left_room (left for lack of room / over cap), ribbon_not_laid (corridor placed, ribbon not drawn in it), ribbon_dropped_whole (+ reason), lane_dropped_fanout (dropped_stub), dropped_clear_or_short, laid. A net with several connections: use its first-lost connection's stage, and also keep per-connection counts.
2. Run the core alone on the 3 boards with PCB_STAGES=1, ONE board per foreground Bash call (they took 196 s, 19 s, 154 s), timeout 560000. Never background a run inside the step (it dies with the step; a hook now refuses it).
3. Write runs/builder/e089/funnel.json: per board, bus nets per stage (must sum to that board's bus nets; 7 laid in all, give or take run noise) and connections per stage; print one table of at most 12 lines.
4. If lane_dropped_fanout is the biggest stage over the 3 boards: count how many of those pads have the designer's escape stub on the same layer in the designer's copper (same source e088_replay.py reads). Else name the biggest stage and its top reason.

Done when: funnel.json exists and sums check; `python3 tools/lab.py exp step E089 --note "<stage table in one line; biggest stage and count>"`; handoff names the biggest stage per board. No registration, no gpu-run job. Label numbers informational.
