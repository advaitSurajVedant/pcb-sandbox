# Handoff: referee, pcb-mrxc step 2b-0b (R3 control, R4 reading), cycle 20261014-232323-c1
Status: step run, R3 reads FAIL as computed. The cause is in the control's copy of the designer copper (runs/), and
no eval/ cause has been found. The task stays in progress. Stopped at the call cap (~58 calls, cut 60). No eval/ edit.

## What ran (informational)
- runs/referee/pcb-mrxc/s2b0b/control.py (driver, uv) + transplant2.py (system pcbnew 9.0.8): the designer's copper on
  the board the scorer takes as input (dev-v2: the rs case input; place-v2: reference.kicad_pcb set up as e2e.score
  sets a placed board). Copper on suite-netless pads is dropped, with the stub walked back. The input's .kicad_pro and
  .kicad_dru are placed beside the result, then eval.metrics.tiers runs, plus integrity.compare and all-copper
  connectivity with the stored fills and after refill_tree. 91 boards in 319 s, 6 jobs.
- Rows: s2b0b/rows.json; summary: runs/referee/pcb-mrxc/s2b0b.json; one line a board: s2b0b/show.py [ids].

## Result (s2b0b.json)
- PASS parts: 0 row errors; every zone refilled (no stale-fill type left); T0 under R4 holds on 91 of 91 (12 true as
  computed; 72 under the strict reading "added in routed" only; the other 19 also carry "fill extends outside the
  zone outline" diffs of an ADDED zone, from the designer's KiCad 4/5 stored fill as written). Z-refill opens: 0.
- FAIL parts: T1 > 0 on 2 boards (Horticulture, kitspace_Control_20Board). Counted errors outside R1 (T-net:
  shorting_items / eval_net_mismatch, 11 errors on 5 boards; 1 item_on_disabled_layer). One open join on each of 3
  boards (karabas-nano, VariableGainAmplifier_AnalogFrontEnd, newer-motor-controllers_stm32f407riser).
- Clean: 2 boards with T0 true as computed, 10 with the added zones excused (all 10 small, both R4 readings). Canary
  candidates = the 2 with T0 true (s2b0b.json clean_boards, T0 true). So the "no board clean" stop does not apply.
- Class totals: S-fab 2169, S-fab|D-own 571 (clearance; split needs per-violation rule values), S-k9 804 (now with
  zones_intersect), S-class 1319.

## Cause (control plumbing, not the scorer)
- Run 1 copied nets BY NAME (h325's transplant). Auto-named nets carry other names on the suite board. On
  kitspace_Control, a track of "Net-(C15-Pad2)" lands on pad T19.1, whose suite net is "Net-(T19-Pad1)" (probe.py).
- Run 2 maps each raw net to the suite net most of its pads have. That is wrong where a raw net's pads span several
  suite nets (rows.json transplant.nets_split): T-net went from 2 boards to 5, and 2 of the 3 opens appeared with it.
- Run 1 also lost 8 rows: SWIG leak notes printed after the JSON line. Fixed by reading the last "{" line.

## NEXT (own short step, runs/ only)
- transplant2.py: give each copied item the suite net of the pads its own copper cluster touches (per cluster, not per
  raw net), falling back to the name. Report the clusters whose pads disagree, and drop those as designer-only copper,
  or ask the lead. Then rerun control.py and read karabas-nano's open and the item_on_disabled_layer row.
  R3 PASS -> 2b-i; still FAIL -> the lead.
