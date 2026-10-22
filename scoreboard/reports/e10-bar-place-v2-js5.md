# joint-search-v5 under e10 on place-v2 (the bar for placing versions), one run

In short: under the new scoring rules (on the placing suite only the designers' wide wire widths changed; its time
budget was already 600 seconds a board), the current placing champion placed and routed 19 of 35 boards clean (11 of
12 small, 7 of 18 medium, 1 of 5 large), with every placement legal, no board damaged, and one board with a short (the
same board and short as in all three old runs). Under the old rules it was clean on 21 boards in all three runs. The
two boards it lost are each short of a few connections, all on nets that now must be wide, with no width error: so
the wider wires most likely took the room those connections needed (one run cannot rule out ordinary spread, though
the three old runs all read 21). No board became newly clean. This one run is the bar a new placing version must beat
on this suite. No answer needed.

| | clean small | clean medium | clean large | clean | placement fails (P0) | integrity fails (T0) | boards with shorts (T1) | mean T2 |
|---|---|---|---|---|---|---|---|---|
| js-v5, e10, place-v2-rs2, run 1 | 11 of 12 | 7 of 18 | 1 of 5 | 19 of 35 | 0 | 0 | 1 | .94898 |
| js-v5, e9, place-v2-rs, runs 1-3 | 11 | 9 | 1 | 21, 21, 21 | 0 | 0 | 1 | .9527, .9539, .9521 |

Mean T2 per band (e10): small .9949, medium .9573, large .8088. Counted DRC errors 35 (on the unclean boards). No
board hit the time cap. Job e10-js5-r1-20261021-171303 (exit 0): wall 3143 s, 4 boards at a time, CPUs 8-15,24-31
pinned; the place runner logs no CPU time (as in every e9 place run). Inner router v34 through pin spec pin34
(unchanged by e10).

Clean in all 3 e9 runs, not clean here (2), one line each (facts from the row; open nets from the first KiCad check
after zone refill, informational):
- avr_frs_shield_avr_frs: T2 .8871, 7 opens, all on wide nets (43 of this board's nets are wide), 0 counted
  errors, 253 s.
- iCE40-IO_ICE40-IO_Rev_A: T2 .9815, 3 opens in the row (the first check lists 2 unconnected items, both GND, a
  wide net; the scorer counts after pruning illegal copper), 0 counted errors, 211 s.

Clean here, not clean in every e9 run: none. T1: NavigationThing_NavigationThing (1 short), the same in all 3 e9 runs.

Sources: table scoreboard/reports/e10-table-place-v2-js5-r1.{md,json} (tool scoreboard/tools/e10_tables.py, sha256
2b34f3e4..., rules in its docstring, frozen before the first row landed); rows
runs/eval/joint-search-v5-place-v2-rs2-e10-pin34-r1/place-v2-rs2/rows.jsonl (sha256 26f60d9e...); e9 runs
joint-search-v5-place-v2-rs-e9-pin34-r{1,2,3}/place-v2-rs (sha256 in the table json); identity: the job tree 908d491e
holds e10's content under scoreboard/tools/e10_tree_rule.py and the main tree's release record holds the e10 line.
champions.json is unchanged (no promote decision; js-v5 stays the provisional champion on place-v2).
E0: tier vectors (rows.jsonl), placed/routed boards and each board's KiCad DRC JSON (routed_drc.json, 35 of 35;
p0_drc.json beside it) are kept under the run folder; the two lost boards' first-DRC JSON after refill (informational)
is in runs/referee/pcb-u6kj/e10_js5/lost/.
