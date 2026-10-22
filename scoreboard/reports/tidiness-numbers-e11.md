# Tidiness numbers under e11: the pick, the spread floors and the tidy gain rule (pcb-932l step 1)

Referee, 2026-10-22, cycle 20261022-082316-c1. Informational until the scorer release that carries it (staged e12)
is live. Stored runs only, no routing.

In short: the owner decided (2026-10-22 06:34) that a router version that loses no clean board and comes closer to
the designers' boards on at least 2 chosen tidiness numbers, and worse on none, is kept. This step chose those
numbers by a rule written before any number was read, measured on the current router's three stored runs: wires
side by side, bends, nets in bundles, and the share of wire along the main axes. Vias, detours and one-layer nets
were not chosen: on the small boards the router is rarely 25% away from the designers on them. The router repeats
itself almost exactly between runs, so the noise floors are tiny. Two points for the lead before the release step
(end of this report) change what the rule rewards. No answer needed from the owner.

## The seven numbers

Code: scoreboard/tools/tidy_numbers.py (the Referee's own, no import of router/; moves into eval/ when e12 is staged,
the live e11 guard refuses extra eval/ files). Same definitions as the builder's informational m1-m7
(router/tidy/metrics.py): m1 vias per routed net; m2 wire length / Manhattan spanning tree of each routed net's pads;
m3 turns of >= 30 deg per 10 mm of wire; m4 per layer the longer of horizontal and vertical length (within 5 deg),
over all wire; m5 share of wire with another net's wire beside it (same layer, within 5 deg, centre distance <=
3 x (mean width + c)); m6 share of nets whose longest wire has >= 2 other nets beside it over >= 1 mm; m7 share of
routed nets with no via. c = the board's clearance frozen in the e11 structure record. One deliberate difference: the
neighbour search reaches every wire within the side-by-side limit (the builder's grid margin can miss a neighbour of a
wire wider than about 1.1 mm); a test pins it.

Cross-check against the builder's v34 rows (runs/builder/pcb-7rus/metrics.jsonl), 3 boards x (ours, designer):
- pcbench__ESPLux_Board ours: identical at the builder's c 0.2; at the record's c 0.2: no change
- pcbench__ESPLux_Board designer: identical at the builder's c 0.2; at the record's c 0.2: no change
- pcbench__Neptune-Hardware_DataAcquisitionBoard ours: identical at the builder's c 0.2; at the record's c 0.2: no change
- pcbench__Neptune-Hardware_DataAcquisitionBoard designer: identical at the builder's c 0.2; at the record's c 0.2: no change
- pcbench__NiMH-Charger_NiMH_Charger ours: identical at the builder's c 0.2; at the record's c 0.15: no change
- pcbench__NiMH-Charger_NiMH_Charger designer: identical at the builder's c 0.2; at the record's c 0.15: m5_side_by_side 0.524 -> 0.521, m6_bundles 0.45 -> 0.4
The builder used c = 0.2 mm on every board (the stored runs carry no input.rules.json); the scorer uses each board's
own frozen clearance, so m5 and m6 can differ from the builder's numbers where c is not 0.2.

## Data

v37's three e10 runs of dev-v2-rs2 (runs/eval/fr-keepout@v37-e10-r{1,2,3}; each results.jsonl sha256 is one of
the rows hashes in scoreboard/reports/e10-confirm-dev-v2-v37.json), every routed board's sha256 = its row's
routed_sha256, and the designers' boards = the KiCad 9.0.8 resaves the e11 structure records were frozen from
(56 of 56 sha256 checked). Clean per run {'r1': 44, 'r2': 44, 'r3': 44}; clean in all 3 runs:
43 ({'small': 25, 'medium': 10, 'large': 8}). Values per board = the median of the 3 runs.

## The pick

Rule (runs/referee/pcb-932l/analyze.py, written before it read any value): on the 25 small boards clean in all 3
runs, a number is chosen when >= 7 of them are >= 25% from the designer (two-sided: further either way, the owner's
'closer to the designers'; m1 one-sided per the lead: deficit = max(0, ours - designer) per net, >= 0.25 vias per net
where the designer has none) AND the median per-board run-to-run spread (max - min of 3) is below the median gap.
At most 4, by count. The builder's one-direction count is shown beside.

| number | >= 25% from designer (of 25) | one-direction count | median gap | median spread | chosen |
|---|---|---|---|---|---|
| m1 vias per net (one-sided, the rule) | 2 | 7 | 0.0 | 0.0 | no |
| m2 detour | 6 | 5 | 0.111 | 0.0 | no |
| m3 bends per 10 mm | 15 | 11 | 0.488 | 0.0 | yes |
| m4 main-axis share | 13 | 1 | 0.1 | 0.0 | yes |
| m5 side by side | 16 | 10 | 0.103 | 0.0 | yes |
| m6 nets in bundles of 3+ | 14 | 8 | 0.091 | 0.0 | yes |
| m7 one-layer nets | 4 | 1 | 0.08 | 0.0 | no |
| m1 vias per net (two-sided, shown only) | 16 | 7 | 0.1 | 0.0 | passes, shown only |

Chosen: m5 side by side, m3 bends per 10 mm, m6 nets in bundles of 3+, m4 main-axis share (tie break not used).

## Spread floors

Floor = the 90th percentile of per-board run-to-run |change| (3 pairs a board) over the 43 boards clean in all 3 runs
(the gain rule's domain); small boards only beside.

| number | floor (all bands, the rule) | small boards only | pairs |
|---|---|---|---|
| m5 side by side | 0.001 | 0.0 | 129 |
| m3 bends per 10 mm | 0.029 | 0.0012 | 129 |
| m6 nets in bundles of 3+ | 0.0 | 0.0 | 129 |
| m4 main-axis share | 0.001 | 0.0 | 129 |

v37 repeats itself: the median spread is 0 on every number and only 2 to 9 of the 43 boards vary at all, so the
floors sit at the numbers' rounding step (0.001) or at 0. The guard against noise is the median over boards, and a
candidate's own run-to-run noise is not in these floors (the confirm's 3 runs carry it).

## By size band (all 56 boards; median ours | median designer | boards >= 25% from the designer)

| number | small (26) | medium (13) | large (17) |
|---|---|---|---|
| m1 vias per net (one-sided, the rule) | 0.082 / 0.0 / 2 of 26 | 0.561 / 0.75 / 2 of 13 | 0.742 / 1.741 / 3 of 17 |
| m2 detour | 0.992 / 1.0025 / 7 of 26 | 1.012 / 0.982 / 3 of 13 | 1.025 / 0.971 / 5 of 17 |
| m3 bends per 10 mm | 2.1465 / 1.6795 / 15 of 26 | 1.798 / 1.804 / 3 of 13 | 2.153 / 2.086 / 5 of 17 |
| m4 main-axis share | 0.499 / 0.4285 / 13 of 26 | 0.505 / 0.438 / 5 of 13 | 0.548 / 0.446 / 9 of 17 |
| m5 side by side | 0.154 / 0.2225 / 17 of 26 | 0.235 / 0.355 / 9 of 13 | 0.306 / 0.477 / 11 of 17 |
| m6 nets in bundles of 3+ | 0.019 / 0.0 / 15 of 26 | 0.097 / 0.253 / 10 of 13 | 0.181 / 0.282 / 12 of 17 |
| m7 one-layer nets | 0.918 / 1.0 / 5 of 26 | 0.818 / 0.7 / 4 of 13 | 0.591 / 0.553 / 7 of 17 |
| m1 vias per net (two-sided, shown only) | 0.082 / 0.0 / 17 of 26 | 0.561 / 0.75 / 10 of 13 | 0.742 / 1.741 / 14 of 17 |

m1 both ways: one-sided (the rule), the router is at or below the designer's vias on most medium and large boards
and within 0.25 vias per net of a via-free designer on most small boards; two-sided, it is >= 25% from the designer
on 16 of the 25 small clean boards: 7 with more vias than the designer (one-direction count) and 9 with fewer.

## The gain rule (scoreboard/tools/tidy_gain.py, frozen word tidy_gain)

On boards clean in every run on both sides, per chosen number: side value = median of that side's runs; distance to
the designer (two-sided |x - designer|; one-sided max(0, x - designer)); change = bar distance - candidate distance;
M = median change over the boards. Closer = M above the floor, worse = M below minus the floor. tidy_gain yes iff no
board clean in every bar run is lost, no new T0/T1, mean T2 down at most .005, closer on >= 2 chosen numbers and worse
on none. A clean-board gain stays a gain by line_gain as before. Screen = 1 candidate run, confirm = 3; the tool reads
stored run folders (routed boards checked against the rows), so e11 screens can be re-read by the e12 rule.

Controls (bar = v37's 3 runs; informational):
- aa_v37r2: tidy_gain no; lost 0; m5 0.0 (0 closer, 1 worse), m3 0.0 (2 closer, 1 worse), m6 0.0 (1 closer, 0 worse), m4 0.0 (1 closer, 2 worse)
- v39_r1: tidy_gain no; lost 1; m5 0.0 (0 closer, 1 worse), m3 0.0 (0 closer, 0 worse), m6 0.0 (0 closer, 0 worse), m4 0.0 (1 closer, 0 worse)
- v34_r1: tidy_gain no; lost 1; m5 0.0 (2 closer, 2 worse), m3 0.0 (2 closer, 0 worse), m6 0.0 (1 closer, 0 worse), m4 0.0 (1 closer, 1 worse)
Unit tests: scoreboard/tests/test_tidy_gain.py (made-up boards: a zigzag adds bends and detour, a via moves m1/m7,
three parallel nets bundle, a wide wire's far neighbour is found; made-up records: A/A no, closer on 2 yes, worse on
one / lost board / T2 drop / new short no, one-sided below the designer never worse).

## For the lead, before step 2 (the release step)

1. m4 direction. The router is MORE axis-aligned than the designers on the small boards (one-direction count 1 of
   25, two-sided 13). Two-sided, 'closer' on m4 means fewer wires along the axes.
   If m4 is ruled one-sided like m1 (more axis-aligned never worse), it is not chosen (count 1) and the pick is m5, m3,
   m6. m5, m3 and m6 stay chosen either way (one-direction counts 10, 11, 8). The pick above follows the rule as
   written before the numbers were read; a change is the lead's ruling, recorded before step 2.
2. Domain. M is a median over ALL boards clean on both sides (43 now). A version that changes only small boards
   must move at least 22 boards toward the designer for M to leave 0 (22 of the 25 small ones). Judging the
   small-board line on small boards only (25 boards, 13 needed) would be a rule change, the lead's call.

Files: runs/referee/pcb-932l/ (compute.py, analyze.py, numbers.jsonl, step1.json, xcheck.py, controls.py,
ctl_*.json); sha256: numbers.jsonl ce84c00704b9; step1.json 92434c54eb38; analyze.py 220d49975056; compute.py 8853f598e447; scoreboard/tools/tidy_numbers.py 94acbc99b393; scoreboard/tools/tidy_gain.py c25e0f7e9178.
