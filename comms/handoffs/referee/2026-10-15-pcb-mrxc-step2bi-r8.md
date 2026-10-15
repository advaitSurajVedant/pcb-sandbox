# Handoff: referee, pcb-mrxc step 2b-i continued (R8), cycle 20261015-005223-c1
Status: R8 done and refrozen, every acceptance check of R8 item 3 met; stm32f407riser's "2-net group" was a lookup
artefact (0 multi-net groups on 91 boards by the scorer's matcher); the 3 capped lists not reached. About 57 calls,
foreground. Numbers informational. The task stays in progress.

## Probe first (R8 item 2; s2bi/r8_probe.py -> s2bi/r8/probe.json)
srambo_1 (smallest moved board), part U1 (fine pitch), designer copper, zones refilled under each rule set. T_a (net
+3V3) starts 0.12 mm from U1 pad 25 and runs 4 mm out of the courtyard; T_b (+5V) runs beside T_a's last 1 mm at 0.12.
- OLD (R6 form, intersectsCourtyard): T_a-T_b no error (the leak); T_a-pad 25 no clearance error; mask bridges 174.
- NEW (pad form below): T_a-T_b clearance error, actual 0.12 against class 0.19; T_a-pad 25 no clearance error;
  mask bridges 97; no violation with a zone item that the rule caused.
- ZT (NEW + a 1.5 mm rule on `A.Type == 'Zone' || B.Type == 'Zone'`): 166 zone errors, so KiCad 9.0.8 reads 'Zone'.
The pad form also drops a track-to-track loosening inside the courtyard (in the probe T_a erred at 0.143 from U1's
own fanout track). KiCad 9 has no test for "this spot is inside the courtyard", only "this item touches it", so
"inside its courtyard" cannot be written without the whole-segment leak. I chose the pads-only form.

## Fix (eval/rulesets.py, e9 content, unreleased)
part_clearance_condition(ref) = `(A.memberOfFootprint(ref) || B.memberOfFootprint(ref)) && A.Type != 'Zone' &&
B.Type != 'Zone'` for EVERY part clearance rule (fine pitch R6, tight pad, no courtyard; the no-courtyard tight-net
term is gone, and so is rec "clearance_nets"). Necks (track_width) unchanged: intersectsCourtyard per segment, by net
without a courtyard. Tests: eval/tests/test_rulesets.py 12 pass (3 updated, 1 new R8 test).
Refrozen (s2bi/freeze_r8.py, old tree in s2bi/bak8/rs; s2bi/freeze_r8.json): the same 25 boards as R6 (15 dev-v2,
10 place-v2); moved files: input.kicad_dru 25, input.designer.json 25, input.rules.json 1 (place-v2, the dropped
clearance_nets key); designer error counts on the moved boards unchanged (917 and 40); no clearance rule left on a
courtyard condition in any of the 91.

## Control rerun + acceptance (s2bi/control5.py = control4 with new paths; s2bi/r6_r8.py = r6.py with new paths;
## s2bi/r8_accept.py -> s2bi/r8/accept.json; summary runs/referee/pcb-mrxc/s2bi-r8.json)
- Mask bridges / starved thermals on the 5 moved boards (2b-0c, R6, R8): srambo 0/77/0; Horticulture 1/50/1;
  karabas 0/14/0 and starved 8/2/8; PSLab starved 6/0/6; 74Logic 0/0/0 and 1/1/1. All back to 2b-0c's. MET.
- 74Logic errors at fine-pitch (<= 0.65 mm) pads: 0. MET. Near them (within 0.5 mm, track to track): 109 (R6 form
  6, before R6 ~99): the designer's own errors, left out of a router's count by the designer list.
- Control: same failures, same causes as the R6 rerun on every summary key (raw R3 FAIL, R7 reading PASS). MET.
- Designers' clean boards per size band (zone-excused): small 10, medium 0, large 0, as before. MET.
- Only the three rule files moved. MET.
- Counted errors vs 2b-0c differ on 2 boards of 91: 74Logic clearance 525 -> 517 (R6 503); LED_port-status
  (place-v2) starved_thermal 8 -> 10. Cause of the second, checked: its 16 older tight-pad rules (0.23 mm, LEDs)
  had the courtyard form since 2b-0c, so its zone filled at 0.23 near them; now at the board's gap, as R8 asks.
- Split totals at 0.65 mm: counted fab-standard errors 2733 (2b-0c 2740), at pins 2 (not 74Logic), near 267.

## R8 item 4
stm32f407riser: s2bi/group2net.py (s2bi/group2net.json). The scorer's matcher (footprint uuid, pad number and
position) finds 0 groups on 2+ suite nets on all 91 boards. 2b-i's lookup ignored position: U7 pad "2" and X1 pad
"5" each appear twice on that board on different nets, and the required list holds one copy of each. No list
error, so nothing to fix or leave out.

## Next
1. The 3 designer lists capped at 199 (Horticulture annular_width; badge2016, karabas-nano solder_mask_bridge):
   still a pre-record condition. Rows already carry detail.designer_capped when a routed board has errors of a
   capped type (eval/metrics.py). Options: complete the list (DRC by layer or region, merged), or rule that the flag
   is enough. The lead decides.
2. 2b-ii: pins (test_p1_release: rulesets.py, rs_cases.py, eval/suites/rs/**, readers, tests), eval tests green, the
   e9 name request.
