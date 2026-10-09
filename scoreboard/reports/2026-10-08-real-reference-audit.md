# Real-reference audit (pcb-2rk): why built GitHub boards score T2 < 1 under e3
Method: runs/referee/ref_audit.py = scripts/build_boardset.process check (strip_board, teardrop-free reference,
eval.metrics.tiers) on runs/tmp/_upgraded/<bid>.kicad_pcb after a KiCad 9 refill, with (pro) and without (nopro)
the migrated <bid>.kicad_pro. Data: runs/referee/ref-audit/<bid>-*.json, _table.json, _detail.txt. e3 evaluator.
Harvest state = nopro for the KiCad 5 boards (T2 matches the manifest) and pro for Vectorscope and mppt.

| board (bid) | Cu | req | T2 manifest | T2 nopro / pro | T3 pro | deleted pro (main types) | zones stripped pro (cause) | rounds | top DRC types pro (199 cap = *) | cause of loss |
|---|---|---|---|---|---|---|---|---|---|---|
| PocketBeagle (86a185) | 4 | 296 | .186 | .186 / 1.000 | 14 | 20 (h2h 12, edge 8) | 0 (nopro: 15, clearance) | 15 / 1 | edge 8, h2h 6 | b1 241 |
| OLIMEX ESP32-PoE G1 (73afce) | 2 | 305 | .351 | .370 / .934 | 151 | 305 (dangling 203, edge 83, hole_cl 23) | 1 (starved_thermal) | 11 / 29 | edge 114, hole_cl 25, drill 8, silk* | b1 172, b2 18, c 2 |
| hackrf operacake (a36941) | 4 | 334 | .674 | .674 / .976 | 76 | 31 (dangling 23, edge 8) | 0 | 15 / 5 | edge 58, drill 12, h2h 4, silk* | b1 101, b2 8 |
| splitflap chainlinkDriver (af8cb6) | 2 | 201 | .861 | .861 / .945 | 31 | 41 (edge 24, dangling 17) | 0 | 9 / 5 | edge 29, dangling 2 | b1 17, b2 11 |
| fomu tomu-fpga (c65882) | 4 | 112 | .009 | .036 / .232 | 909 | 669 (dangling 248, hole_cl 209, annular 196, net_mismatch 134) | 2 (solder_mask_bridge) | 4 / 17 | edge 210*, hole_cl 203*, annular 196, net_mismatch 134 | b1 22, a2+b2 77, c 9 |
| emard ulx3s (3848da) | 4 | 827 | .374 | .375 / .375 | 1524 | 4097 (dangling 2052, clearance 1590, hole_cl 395, drill 388, via_dia 388) | 5 (starved_thermal) | 17 / 17 | clearance 528*, hole_cl 207*, mask_bridge 200*, drill 199*, via_dia 199* | a1 112, clr 86, hole_cl 4, joint 304, c 11 |
| Vectorscope (fed669) | 2 | 59 | .475 | - / .475 | 659 | 99 (via_dangling 83) | 1 (starved_thermal) | - / 5 | clearance 202*, shorting 199*, mask_bridge 199*, hole_cl 31 | a1 15, c 16 |
| LibreSolar mppt-1210-hus (c08716) | 2 | 290 | .979 | - / .979 | 30 | 66 (via_dangling 51) | 2 (zones_intersect, same net) | - / 9 | via_dangling 16, courtyards 10, edge 3 | a1 5, b2 1 |

Classes: (a1) whole-zone fill strip from one non-short error, then a via/track_dangling cascade; (a2) evaluator
false positive (below); (b1) project rules not carried at harvest (no .kicad_pro: KiCad 9 Default clearance 0.2 mm
vs designed 0.1524 mm); (b2) KiCad 9 board-setup minimums the KiCad 5 design never had (edge clearance 0.5 mm,
hole clearance 0.25, min drill/annular/via); (c) left after all exclusions (what-if runs) = in the design file.
"joint" = only recoverable by excluding several types together (single exclusions do not separate it).

## Connections lost per cause, summed over the 8 boards (harvest state; total 1232 of 2424 required)
| cause | lost | boards |
|---|---|---|
| b1 .kicad_pro not carried (pcb-ivc) | 553 | PocketBeagle 241, OLIMEX 172, hackrf 101, Fomu 22, splitflap 17 |
| a1 whole-zone strip (starved_thermal 4 boards, zones_intersect 1) | 132 | ulx3s 112, Vectorscope 15, mppt 5 |
| b2 KiCad 9 board-setup minimums | 38 | OLIMEX 18 (edge 7, hole_cl 10), splitflap 11 (edge 0.27 vs 0.5), hackrf 8, mppt 1 |
| a2+b2 jointly (Fomu: net_mismatch, annular 0.05 vs 0.1, hole_cl, h2h, edge) | 77 | Fomu |
| ulx3s clearance 0.1915 vs 0.2 (86 alone) + hole_cl 4 + joint cascade 304 | 394 | ulx3s |
| c in the design file | 38 | Vectorscope 16, ulx3s 11, Fomu 9, OLIMEX 2 |
Prune rounds (up to 29, 1-3 dangling stubs per round) and the 199 report cap change runtime and make T3 a lower
bound; no T2 effect seen (more rounds delete the rest). Dangling deletions are consequences, never root causes.

## Would pass (T2 = 1) if (a) and (b) were fixed
- Yes, 4 of 8: PocketBeagle (1.0 with pro alone), hackrf (pro + edge), splitflap (pro + edge), mppt (pro + edge +
  zones_intersect). Remaining T3: PocketBeagle hole_to_hole 6 (two CGND vias 0.133 mm apart at (169.31, 97.05)),
  hackrf U1 0.254 mm thermal drills below the 0.3302 minimum, splitflap 2 real stubs ((66.79, 41.16) 0.41 mm).
- No: OLIMEX .993 (2 unconnected already in the reference), ulx3s .987 (10-11 in the reference; also needs the
  0.19 mm clearance excluded), Fomu .920 (9), Vectorscope (280 of 333 pads have no net, 45 on footprints with an
  empty reference; 18 unconnected before any deletion: an incomplete netlist in the design file, not checked
  against the original).

## Suspected evaluator bug (bead pcb-a69)
- a2: eval.metrics.own_checks flags blind/micro vias against pads on layers they do not reach, because
  geom.layers_of(via) is ('*.Cu',). Fomu: 134 of 134 eval_net_mismatch items are vias on F.Cu-only pads (U9.1-4
  USB edge contacts 130, B.Cu pads 4), e.g. Micro Via GND In2.Cu-B.Cu at (22.34, 26.035) in U9.1 (+5V). KiCad
  reports that via as via_dangling with no shorting_items there. All 134 are deleted in round 1. Fix needs e4.

## Recommendations to the lead (policy, one line each)
1. Rerun the harvest check after pcb-ivc on all 34 rejected references; b1 alone accounts for 45 % of the loss.
2. Decide by RFC whether starved_thermal and same-net zones_intersect should strip a whole zone fill (neither can
   short; they cost ulx3s 112, Vectorscope 15, mppt 5).
3. For KiCad 5 references, decide whether unset KiCad 9 minimums (edge 0.5, hole clearance 0.25, annular 0.1)
   should apply at harvest, or come from the design (KiCad 5 edge clearance = netclass clearance).
4. Reject netlist-incomplete boards at harvest (pads without a net > 50 %, as in Vectorscope).
5. ulx3s: 528 clearance errors at 0.19 mm vs 0.2 mm look systematic (KiCad 5 to 9 geometry or a looser design
   rule); unresolved here: not a dev-v2 candidate until explained.
