Goal (E066 step 1, informational): measure, on Router v40's STORED end boards, whether a bundle finisher can close
the opens v40 leaves, in the time v40 leaves before the board's cap. `python3 tools/lab.py exp show E066` has the idea.

Inputs
- v40 = fr-keepout@v40 (provisional champion; registration commit da9944fc; scored e11 r1-r3 on dev-v2-rs2). Its
  stored routed end boards and per-board rows (runtime_s, opens, shorts, DRC) are in the Referee's e11 rows for those
  runs (scoreboard/; `bd search "v40 e11 rs2" --status all` finds the paths). The 11 boards v40 leaves unclean in any
  run: 2 small/medium + 9 large.
- Code to reuse: router/bundle_core (ribbons, grid, draw.py path search and its no_path_cap / no_path_room counters).
- No Freerouting run in this step. Freerouting and v40's settings stay as they are (frozen).

PART 0 (one small table, runs/builder/e066/step1.json): per unclean board and run: v40 runtime_s, the board's time
cap, time left, open connections (router's own count and the scorer's unconnected count), and for each open whether
a straight grid path exists past v40's copper (yes / blocked by how many bundles of parallel wires).

PART 1 (new router/bundle_finish/, off unless called; a test in tests/ shows a clean board passes through unchanged):
for each open connection: find the bundles (2+ parallel wires of other nets) on the cheapest blocked path; try moving
the WHOLE bundle sideways (shift all its wires together by one or more track pitches, same layer) or re-laying it
beside its neighbours; then lay the open connection. Keep a move only if the board stays legal (no short, no new DRC
error, no other connection opened). Stop at the board's time left.

Done when: step1.json has PART 0 for all 11 boards and the finisher's result on each (opens before / after, new DRC,
seconds), the test passes, and the handoff gives the gate: all opens closed legally within the time left on at least
1 large board or 2 boards (informational). Gate missed: name the main blocker (no time left, no legal shift, DRC) in
numbers. Do not register a version this step.
Budget: 1 builder step. Print at most 20 lines; details to files.
