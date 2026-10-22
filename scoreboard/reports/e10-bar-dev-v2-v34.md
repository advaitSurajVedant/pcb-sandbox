# Router v34 under e10 on dev-v2 (the bar for router versions), one run

In short: under the new scoring rules (600 seconds a board on the routing suite, and the designers' wide wire widths
now required), the current router finished 42 of 56 boards clean (25 of 26 small, 10 of 13 medium, 7 of 17 large),
with no board damaged and no short. Under the old rules it was clean on 43 boards in all three of its runs. Three of
those boards are not clean now, each by one or two missing connections and no width error: on one board
(ponchoeduciaaiot) one missing connection is a wide net, on another (NunchukRF) the missing ones are ordinary nets on a
board that has wide nets, and the third (wavegen) has no wide net at all, so the longer time budget or ordinary
run-to-run spread changed it (one run cannot tell which). Two boards became clean that were not clean in every old
run (dropbot front panel, mearm ServoPCB). This one run is the bar a new router version must beat on this suite; the
router's two more runs come only when a version passes its screen. No answer needed.

| | clean small | clean medium | clean large | clean | integrity fails (T0) | boards with shorts (T1) | mean T2 |
|---|---|---|---|---|---|---|---|
| v34, e10, dev-v2-rs2, run 1 | 25 of 26 | 10 of 13 | 7 of 17 | 42 of 56 | 0 | 0 | .983057 |

Mean T2 per band: small .999182, medium .996670, large .947986. Counted DRC errors 29 (on the unclean boards).
No board hit the time cap. Job e10-v34-r1-20261021-151059: wall 6721 s, CPU 8715 s, CPUs 8-15,24-31 pinned.

Clean in all 3 e9 runs, not clean here (3), one line each (facts from the row; open nets from the first KiCad check
after zone refill, informational, equal to the rows' open counts):
- pcbench__nunchuk_rf_hw_NunchukRF_V3: T2 .9810, 2 opens (BOOT0, NRF_MOSI; neither is one of its 2 wide nets), 0
  counted errors, 88 s.
- pcbench__ponchoeduciaaiot_ponchoeduciaaiot: T2 .9826, 2 opens (GND; Net-(R14-Pad2), its wide net at 0.8 mm), 0
  counted errors, 32 s.
- pcbench__wavegen_waveform-generator: T2 .9932, 1 open (Net-(J4-Pad6)); no wide net on this board: time budget or
  spread, not widths. 0 counted errors, 64 s.

Clean here, not clean in every e9 run (2): pcbench__kitspace_dropbot-front-panel, pcbench__mearm-base-pcb_ServoPCB.

Sources: table scoreboard/reports/e10-table-dev-v2-v34-r1.{md,json} (tool scoreboard/tools/e10_tables.py, rules in
its docstring, written before the tally); rows runs/eval/fr-keepout@v34-e10-r1/dev-v2-rs2/results.jsonl (sha256
48b5a601...); e9 runs fr-keepout@v34-e9-r{1,2,3}/dev-v2-rs (sha256 in the table json); identity: the run tree
6be720d5 holds e10's content under scoreboard/tools/e10_tree_rule.py and the main tree's release record holds the e10
line. champions.json is unchanged (no promote decision; v34 stays the provisional champion).
E0: tier vectors and routed boards are kept; the runner keeps no KiCad DRC JSON (as for every e9 run); the three lost
boards' first-DRC JSON is in runs/referee/pcb-u6kj/e10_v34/lost/.
