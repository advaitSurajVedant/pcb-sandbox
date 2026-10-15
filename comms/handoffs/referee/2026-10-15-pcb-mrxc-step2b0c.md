# Handoff: referee, pcb-mrxc step 2b-0c (R5 redo of the designer-copper control), cycle 20261014-235305-c1
Status: step run, foreground, runs/ only, no eval/ edit, ~47 calls. R5 read strictly: FAIL, so I stop for the lead as
PLAN c20261014-235305 orders (a short, net errors and non-split opens remain). Every failure has a found cause and none
is in the copy or the scorer (`unexplained: []`). The task stays in progress. Numbers are informational.

## What ran
- runs/referee/pcb-mrxc/s2b0c/transplant3.py (system Python, pcbnew 9.0.8): designer copper clustered by the designer
  board's own KiCad connectivity (as eval/connectivity.py, a zone = one node); each cluster takes the suite net of the
  suite pads it touches (scorer's own `connectivity.matcher`), no pad -> name match; 2+ suite nets -> dropped; only
  enabled layers; then R3's netless drop unchanged. New: a contact audit (copied copper on a pad of another net: is the
  same contact in the designer's file? copper within 0.26 mm of a netless copper drawing) and `--no-r3` (cause only).
- runs/referee/pcb-mrxc/s2b0c/control3.py: 2b-0b's control + split opens per required group + per-board causes.
  91 boards in 5 min 15 s (6 jobs). Record runs/referee/pcb-mrxc/s2b0c.json, rows s2b0c/rows.json.

## Result
- Drops: 0 clusters on 0 boards, split opens 0; clusters renamed 0 (the suite keeps the designer's net names);
  layer left out 1 item (iCE40-IO, its item_on_disabled_layer error is gone).
- T0: computed 12, R4 zone-excused 91 of 91 (strict added-only 72). Every zone refilled. Z-refill opens 0.
- Clean (all small): T0 computed 2; zone-excused 10 (small 10 of 38, medium 0 of 31, large 0 of 22). Same as 2b-0b.
- Counted errors by class: S-fab 2169, S-fab|D-own 572, S-k9 804, S-class 1319, T-net 11.
- Remaining failures, 7 boards, all explained:
  - designer's own short (2: Horticulture D101.1, kitspace_Control T19.1): in the designer's file a track of
    Net-(R107-Pad2) / Net-(C15-Pad2) runs onto a pad of another net (raw nets differ where they touch). T1 1 each
    plus its 2 net errors (shorting_items + eval_net_mismatch). 2b-0b's reading ("nets copied by name") was wrong.
  - netless copper drawing (2: Photodiode_dethead 3, clock_cb2 4): designer tracks touch or nearly touch copper
    drawings inside capacitor footprints (C2, C5; C3, C4); KiCad 9 reports them as shorting_items or clearance; T1 0.
    My class map put shorting_items under T-net; by R1 they are KiCad 9 checks (S-k9).
  - R3 drop opens (3, one join each: karabas-nano GND 1 of 613, VariableGainAmplifier GND 1 of 111,
    stm32f407riser +3V3 1 of 134): the designer joined the net through copper on a pad the suite leaves netless;
    with `--no-r3` each open closes.

## For the lead (my proposal)
(a) designer's own shorts: designer facts, not a copy or scorer fault (the scorer rightly counts them; no designer
list can excuse them, it comes from the unrouted board); (b) netless drawings: class S-k9 in the control's map;
(c) R3 drop opens: read like split opens (all under 2%). With (a)-(c) R3 reads PASS -> next step 2b-i with R6
(fine-pitch loosening check) first. Medium and large stay 0 clean either way (to the human as information, R6 first).

## Next
Lead's ruling on (a)-(c); then 2b-i: R6 split of S-fab at fine-pitch pins, rule-set fix + refreeze if due, pins
(refill.py, refill_pcbnew.py, ...), tests, the name request.
