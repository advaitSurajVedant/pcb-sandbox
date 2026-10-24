# E067 step 1 (builder): push chain in the bundle finisher, check on stored boards, register bundle-finish-v2

Read first: `python3 tools/lab.py exp show E067` and `E066`; your handoffs comms/handoffs/builder/2026-10-24-pcb-03r9.md
(step 3: Horticulture run 3, shifts 0.25-0.45 mm blocked, 0.5 mm hits neighbours) and 2026-10-24-pcb-n26v.md (v1 wiring).

Why: bundle-finish-v1 cleaned Horticulture (a large board Router v40 leaves 1 connection open) in stored runs 1, 2 and in
the Referee's run 1 (46 clean vs 45). The gain rule counts a board only if it is clean in EVERY run; stored run 3 shows
the case v1 gives up on: the shift that would free the path runs into the neighbouring wires.

Change (router/bundle_finish, behind a new flag e.g. `--bundle-finish-chain`, only read when `--bundle-finish` is on;
without it the output is v1's byte for byte):
1. When a shift of the blocking bundle collides with a neighbour bundle (or single wire) on the same layer, shift that
   neighbour by the same amount in the same direction, then its neighbour (depth 2 at most). Keep pads, vias and
   other layers as they are; a chain that would move a wire onto a pad, a via, the edge or a keepout is refused.
2. Same keep rule as v1: keep the step only if no violation type rises (scorer-side check you used in step 3).
3. Same time rules as v1: hard stop at start+budget-10 s, skip under 15 s left, any error keeps v40's board.
4. Extend the BUNDLE_FINISH line with chain=<max depth used>.

Check (informational, foreground, each board's real time left as its deadline; no gpu-run job, the Referee's job holds
the slot until about 08:30):
| board, run | opens before -> after | scorer clean | s | time left |
- Horticulture stored v40 end boards r1, r2, r3: want r3 closed and clean; r1, r2 still clean.
- Boards the Referee's run 1 left with opens and some time, from runs/eval/bundle-finish@v1-e11-r1/dev-v2-rs2/<board>/s0/
  (read only; do NOT touch runs/eval/bundle-finish@v1-e11-r2 or -r3, the job is writing them): nunchuk, ponchoeduciaaiot,
  pwm-2420-lus, P8000, BalthazarKeyboard3. Want: never worse, back before the deadline.
- One clean board: byte-identical, finisher not called.
- tests/test_bundle_step.py still passes; add one test: flag off = v1 output.

Done when:
- Horticulture r3 scores clean and nothing above got worse: register bundle-finish-v2 = bundle-finish-v1's command
  (from its registration commit: `git log --format=%h -1 -- router/candidates/` around the v1 entry) + the flag, version
  map with parent bundle-finish-v1 (`lab.py version add`, your brief says how), experiment E067.
- Else: do not register; the handoff names in one line what stops the chain on run 3 (the next step fixes that).
Budget: 1 builder step (E067 step 1 of 3).
