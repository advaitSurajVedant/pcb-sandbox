# P0 calibration on the human references (pcb-n03 step 1c)

**Informational (e6 draft).** eval/placement.py is not part of release e5; nothing here is a scored result.
Cycle 20261009-181750-c1. Scorer: eval/placement.py at HEAD efede87 (unchanged in this step), KiCad 9.0.8.

Question: does the official P0 (eval.placement.check) reject a human reference that KiCad passes, without a rule in
docs/PCB_END_TO_END.md section 3 (lines 66-87) that covers the reject?

**Verdict: P0 rejects 33 references that KiCad passes; a section 3 rule covers 27 of them and no section 3 rule
covers 6:** DasBlinkinput_Das_Blinkinput, MYS-PMS7003_MYS-PMS7003, Open-Source-Power-Supply_PowerSupply_PCB,
Open-Source-Power-Supply_PowerSupply_PCB_backup (cause 1 below) and
HIDIRT-for-STM32F103C8T6-DevBoard_STM32F103C8T6-DEV-BOARD-addon, motor-3xdrv8833-hw_ver1 (cause 2 below).
None of the 6 is among the 37 selectable boards, and all 37 selectable boards pass.

## Inputs and method

- runs/builder/pl/BOARD/{input.kicad_pcb, reference.kicad_pcb, fixed.json, *.kicad_pro}, read-only.
- **139 boards, not 140.** The builder's 140 rows in p0_vs_drc.jsonl include the stray directory `t1` (a copy of
  1-Wire-Wing-pcb_1-Wire_Wing: place_p0 true, 0 overlaps). It was skipped as the task says, so the builder's
  "pass and clean 56" is 55 real boards.
- `check(input, reference, fixed.json)` per board, 8 at a time, pinned to CPUs 8-15,24-31 by sched_setaffinity
  (the e5-aa job owns 0-7,16-23). Script runs/referee/p0cal/p0cal.py; rows runs/referee/p0cal/p0cal.jsonl;
  full results detail/BOARD.json; KiCad DRC JSON drc/BOARD.json; tables summary.json, evidence.json, skew.json.
- Whole run: 11.5 s wall, 89 s summed over boards.

## (a) Agreement table (139 boards)

| eval P0 | builder place_p0 | KiCad free overlaps | boards |
|---|---|---|---|
| pass | true | 0 | 55 |
| fail | false | 0 | 33 |
| fail | false | 1 or more | 51 |
| pass | false | any | 0 |
| fail | true | any | 0 |
| pass | any | 1 or more | 0 |

- eval P0 and the builder's scripts/place_p0.py give the same verdict on all 139 boards (55 pass, 84 fail).
- The courtyard-overlap part agrees with the builder's KiCad counts on all 139 boards (free pairs and totals equal;
  407 courtyards_overlap items, 129 of them between two fixed parts and not counted; no report hit the cap of 199).
- The parsed comparison passes on all 139 references (0 diffs), so every reject is a geometry or overlap reject.
- 7 references pass with fixed-fixed courtyard overlaps only, as the rule intends (4 Teensy-3.5-Breakout boards,
  kitspace_sympetrum-v2_20NFF1.1, raspberrypi-3-usb-hub_usb_hub, pwm-2420-lus_pwm-2420-lus).

## (b) The 37 selectable boards

place_p0 true, kicad_free_overlaps 0, T0 true, T1 0, T2 1.0 (t0_canon.jsonl): 37 boards, **37 pass, 0 fail**.
All 55 boards with a t0_canon row pass P0.

One of the 37 needs the builder's attention before the freeze: **raspberrypi-3-usb-hub_usb_hub has 0 free parts**
(fixed.json fixes all 21 footprints). It passes P0 trivially and is not a placement task.

## (c) The 33 boards with place_p0 false and KiCad clean

0 of 33 pass. By the reason that decides each board:

| deciding reason | boards | section 3 rule | covered |
|---|---|---|---|
| no board area: the outline does not close | 4 | "inside the board area (the outline minus internal cutouts)" | yes |
| a free part outside the board area (7 boards; 3 of them also have pad-box overlaps) | 7 | same; pad box for a part without courtyard | yes |
| pad-box overlap of a part without courtyard that has pads, part not rotated off the axes | 16 | "a part without a courtyard counts by its pads' bounding box" | yes |
| only overlaps with a footprint that has no courtyard and no pads (cause 1) | 4 | none | **no** |
| only pad-box overlaps of parts at 45 or 135 degrees, box taken in the board frame (cause 2) | 2 | none (see below) | **no** |

Evidence looked at (DRC JSON kept in runs/referee/p0cal/drc/, geometry in detail/, tools/board_summary.py):

1. **Cause 1, DasBlinkinput_Das_Blinkinput** (4 layers, 36 footprints). The only reason is "C101 overlaps G***
   (no courtyard: pad box, 0.026 mm2)". G*** is DasBlinkinput:CE_logo: no pads, no courtyard. eval/placement.py
   lines 249-250 fall back to the whole footprint's bounding box (`fp.GetBoundingBox(False)`) when a part has no
   pads. Section 3 gives such a part no extent: it names the courtyard and the pads' bounding box only. Same
   cause on MYS-PMS7003 (Other:Ebay_enclosure_100x68, an enclosure drawing around the whole board, 5 pairs up to
   507 mm2) and on both Open-Source-Power-Supply boards (MyFootprints:TO220-Small-16mmx8mm, a heat-sink drawing,
   4 pairs). Over all 84 failing boards: 132 such pairs on 11 boards; it is the only reason on these 4.
2. **Cause 2, HIDIRT-for-STM32F103C8T6-DevBoard** (33 footprints, all through-hole). The only reason is "R1
   overlaps R8 (no courtyard: pad box, 9.648 mm2)": two pikim:Resistor_Vertical_RM5.08mm at 135 and -45 degrees.
   The scorer merges the pads' board-frame boxes, which for a part at 45 degrees is about twice the part's own
   box (31.3 mm2 against 14.2 mm2). With the pad box taken in the part's own frame the overlap is 0.0 mm2
   (runs/referee/p0cal/skew_check.py, skew.json; self-check: every pad centre lies inside the own-frame box).
   Same on motor-3xdrv8833-hw_ver1 (3 pairs, all 0.0 in the own frame). On the 33 boards: 9 such pairs on 4
   boards, **0 of 9 overlap in the part's own frame**; EncoderBoard_Enc_Pan_Led and kitspace_T32_ref also have
   pairs that do not depend on rotation and stay rejected. Section 3 says "its pads' bounding box" without
   naming a frame; the board-frame reading makes a part's extent depend on its angle, which no rule asks for. I
   count it as not covered and leave the reading to the lead.
3. **Covered, ESP07-Breakout_ESP07-Breakout** (25 footprints). The only reason is "U2 outside the board area
   (10.724 mm2)". U2 is ESP8266:ESP-07v2 with a closed courtyard; the module hangs over the board edge, and U2 is
   free in fixed.json. Section 3 covers it ("every free part's courtyard inside the board area"). The same rule
   covers the other 6: bee-light-measurement-matrix C3 0.39 mm2, kitspace_Potentiometer_mount_16LED 16 LEDs at
   9.585 mm2 each, kicad-esp8266-led-shld U1 2.496 mm2 (courtyards); protoarray_proto_array U2 27.3 mm2,
   eeg_muscleboardv0 U4 96.0 mm2, ThinkerShield JP4/JP7/JP8/JP9 0.034 mm2 each (pad boxes).

The 4 boards without a board area: KiCad DRC reports invalid_outline on each ("not a closed shape" on
655_testboard, gadget-speed-radar_gadget_speed_radar_rev2, kitspace_Potentiometer_mount_24LED; "self-intersecting"
on eBUS-Adapter_Henning). KiCad agrees the outline is broken, so P0 fails closed by rule: there is no board area
to be inside of.

Rule consequence worth knowing, not a scorer bug: the pad-box rule as written rejects 16 human references that
KiCad passes, 2 of them by small overlaps only (T962A-UpgradeBoard 0.046 and 0.144 mm2, rgb-strip-controller
0.056 mm2). KiCad compares courtyards only, so a pad box inside a neighbour's courtyard margin is invisible to it.
On mavbridge_mavbridge 4 of 5 pairs involve U1 (ESP8266:ESP-12E), whose courtyard graphics pcbnew cannot close
(KiCad reports malformed_courtyard); the scorer treats it as a part without courtyard, which fits the rule.

## (d) All 84 eval fails by reason

| reason | boards | items |
|---|---|---|
| courtyards overlap with a free part (KiCad DRC) | 51 | 278 |
| pad-box overlap (a part without courtyard) | 45 | 503 |
| free part outside the board area | 16 | 38 |
| no board area (outline does not close) | 9 | 9 |
| placed board differs from input (parsed) | 0 | 0 |
| in a keep-out, DRC report capped, DRC or geometry error, uuid problems | 0 | 0 |

A board can have several reasons. Sets: courtyard overlap only 21; pad box only 22; courtyard + pad box 16;
courtyard + no area 5; courtyard + outside 5; courtyard + outside + pad box 4; no area only 4; outside only 4;
outside + pad box 3. All 9 no-area boards have a KiCad invalid_outline item.
No reference exercises the keep-out rule: no reject names a keep-out.

## (e) Raised or slow

check raised on 0 boards. No board took over 120 s: median 0.6 s, maximum 2.5 s.

## For step 1b (fixes wait for that step; nothing in eval/ changed here)

1. A footprint with no courtyard and no pads: section 3 gives it no extent. Drop the whole-footprint fallback
   (eval/placement.py lines 249-250) in the pair check and in the outside and keep-out checks; one fixture (a
   logo footprint under a free part passes).
2. The pad box of a part without courtyard: take it in the part's own frame and rotate it with the part; one
   fixture (two parts at 45 degrees side by side pass; the same two overlapping fail). This needs the lead's
   word on the reading of "pads' bounding box", since it changes what P0 accepts.
3. The two fixtures already listed for 1b (a part without courtyard overlapping by its pad box; a keep-out control
   that does not forbid footprints).
4. For the builder (pcb-512): `t1` is in the 140 rows, and raspberrypi-3-usb-hub_usb_hub has no free part.

After fixes 1 and 2 the expected change on these 139 references is 6 more passes (61 pass, 78 fail); to be
measured in step 1b, not assumed.
