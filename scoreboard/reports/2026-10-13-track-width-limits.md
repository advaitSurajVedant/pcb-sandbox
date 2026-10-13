# Track-width limits: the designer's narrowest width on every net of every suite board

INFORMATIONAL, no score (2026-10-13 11:55, Referee, task pcb-bwt0). Nothing was routed, no row and no tier was read, no
file under eval/, no suite file and no project file was changed. The tables are made from the suites' INPUT
side: each input board joined by pad to the designer's board, beside the class width the input project file
gives each net. Rules: the head of scoreboard/tools/track_width_limits.py, written before the first table.

Words: limit = the narrowest track the designer drew on that net (NET), or anywhere on the board when the net
has no designer track or does not join (BOARD, the fall-back of letter 1B); given = the width the suite's
rule file names for the net today; RAISE = given below the limit, LOWER = given above it, SAME = within
0.001 mm. A board CHANGES under option 4C with letter 1B when at least one net reads RAISE or LOWER.

| suite | boards | tabled | change | RAISE only | LOWER only | both | stay | change under 1A | nets | RAISE | LOWER | SAME | no limit |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| dev-v1 | 97 | 97 | 5 | 4 | 0 | 1 | 92 | 2 | 755 | 59 | 43 | 653 | 0 |
| dev-v2 | 56 | 56 | 34 | 15 | 10 | 9 | 22 | 4 | 3627 | 351 | 134 | 3142 | 0 |
| place-v1 | 34 | 34 | 21 | 14 | 4 | 3 | 13 | 3 | 1395 | 244 | 48 | 1103 | 0 |
| place-v2 | 35 | 35 | 20 | 8 | 10 | 2 | 15 | 2 | 1678 | 200 | 179 | 1299 | 0 |

The line for the request, one a suite:

- dev-v1: 4C with 1B changes the rule file of 5 of 97 boards (97 tabled)
- dev-v2: 4C with 1B changes the rule file of 34 of 56 boards (56 tabled)
- place-v1: 4C with 1B changes the rule file of 21 of 34 boards (34 tabled)
- place-v2: 4C with 1B changes the rule file of 20 of 35 boards (35 tabled)

## dev-v1

- Reference kind: {'PLANTED': 90, 'SUITE-REFERENCE': 7}; by kind (boards, of them changing, changing under 1A): PLANTED 90, 0, 0; SUITE-REFERENCE 7, 5, 2.
- Kinds other than DESIGNER and PLANTED, named: SUITE-REFERENCE: LibreSolar__bms-c1__bms-c1__6e9938, opulo-inc__lumenpnp__blade-ph-idc-adapter__33b689, opulo-inc__lumenpnp__pi-interface__548176, opulo-inc__lumenpnp__xy-limit__804daf, scottbez1__smartknob__view_screen__b865c8, scottbez1__splitflap__chainlinkBuddyTDisplay__09c071, scottbez1__splitflap__sensor_smd__7b9970.
- Boards that change: 5 of 97 (RAISE only 4, LOWER only 0, both 1); with at least one RAISE: 5.
- Of them, boards that change only through the fall-back (no net the designer drew a track on reads RAISE or LOWER): 0: none.
- Boards whose rule file would stay as it is: 92 ({'all_same': 92}): 92 boards, named in the .json.
- Under letter 1A (one limit a board): 2 boards change, on 25 nets.
- Nets: 755 with a pad key (755 join a designer net; 0 more nets have pads but no pad key and are not tabled). Limit source: {'NET': 721, 'BOARD': 34, 'NONE': 0}. Direction: {'RAISE': 59, 'LOWER': 43, 'SAME': 653, 'NO-LIMIT': 0, 'NO-GIVEN': 0}.
- UNDER-MIN (limit below the input rule file's own minimum track width): 0 nets on 0 boards: none. UNDER-FLOOR (below the width check's floor of today): 0 nets on 0 boards: none.
- Reference without any track: none. Input project file unreadable: none. Not tabled: none.

## dev-v2

- Reference kind: {'DESIGNER': 56}; by kind (boards, of them changing, changing under 1A): DESIGNER 56, 34, 4.
- Kinds other than DESIGNER and PLANTED, named: none.
- Boards that change: 34 of 56 (RAISE only 15, LOWER only 10, both 9); with at least one RAISE: 24.
- Of them, boards that change only through the fall-back (no net the designer drew a track on reads RAISE or LOWER): 1: pcbench__cat-trainer_teensy_base_pcb.
- Boards whose rule file would stay as it is: 22 ({'all_same': 22}): pcbench__AVR-ZIF-Programmer_AVR-ZIF-Prog (all_same), pcbench__Horticulture_Light_EQ_3-Band_3_channel_led_driver_rev0.4 (all_same), pcbench__NRC2016_usb_sio (all_same), pcbench__Neptune-Hardware_DataAcquisitionBoard (all_same), pcbench__NiMH-Charger_NiMH_Charger (all_same), pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator (all_same), pcbench__PCB_serie_led_strip (all_same), pcbench__RASPMINI_RASPmini (all_same), pcbench__SynthDrumTrigger_Synth_Drum_Trigger (all_same), pcbench__USBtin_USBtin (all_same), pcbench__esp-leipa_esp-12 (all_same), pcbench__f.60_keyboard (all_same), pcbench__karabas-nano_karabas-nano-revB (all_same), pcbench__kitspace_120-channel-test-board (all_same), pcbench__kitspace_RPi_shield (all_same), pcbench__kitspace_ss_relay (all_same), pcbench__kitspace_tt_nano_HAT_b1 (all_same), pcbench__makerspace-emonth_load_box (all_same), pcbench__mearm-base-pcb_ServoPCB (all_same), pcbench__mechkeys_lfk78-jtag (all_same), pcbench__nRF24breakoutBoard_nRF24-breakout (all_same), pcbench__tiny-8088_Computer (all_same).
- Under letter 1A (one limit a board): 4 boards change, on 131 nets.
- Nets: 3627 with a pad key (3627 join a designer net; 0 more nets have pads but no pad key and are not tabled). Limit source: {'NET': 2920, 'BOARD': 707, 'NONE': 0}. Direction: {'RAISE': 351, 'LOWER': 134, 'SAME': 3142, 'NO-LIMIT': 0, 'NO-GIVEN': 0}.
- UNDER-MIN (limit below the input rule file's own minimum track width): 0 nets on 0 boards: none. UNDER-FLOOR (below the width check's floor of today): 0 nets on 0 boards: none.
- Reference without any track: none. Input project file unreadable: none. Not tabled: none.

## place-v1

- Reference kind: {'DESIGNER': 34}; by kind (boards, of them changing, changing under 1A): DESIGNER 34, 21, 3.
- Kinds other than DESIGNER and PLANTED, named: none.
- Boards that change: 21 of 34 (RAISE only 14, LOWER only 4, both 3); with at least one RAISE: 17.
- Of them, boards that change only through the fall-back (no net the designer drew a track on reads RAISE or LOWER): 1: cat-trainer_teensy_base_pcb.
- Boards whose rule file would stay as it is: 13 ({'all_same': 13}): 1-Wire-Wing-pcb_1-Wire_Wing (all_same), 16x12-bits-I2C_I2C_Servo (all_same), AVR-ISP_level-shifter_AVR-ISP_level-shifter (all_same), Amiga-A1012-PCB_Amiga-A1012 (all_same), Open-Source-Power-Supply_PowerSupply_PCB (all_same), SynthDrumTrigger_Synth_Drum_Trigger (all_same), Teensy-3.5-Breakout-Boaard_Teensy_35_Breakout_v2 (all_same), WordClock_v2.0_WordClock_v2 (all_same), led_array_atmega8_led_array (all_same), one-shift-register_one-shift-register (all_same), ozinverter_ozinverterkicad (all_same), rgb-led_rgb-led-v2 (all_same), two-daisy-chained-shift-registers_two-shift-registers (all_same).
- Under letter 1A (one limit a board): 3 boards change, on 63 nets.
- Nets: 1395 with a pad key (1395 join a designer net; 0 more nets have pads but no pad key and are not tabled). Limit source: {'NET': 1215, 'BOARD': 180, 'NONE': 0}. Direction: {'RAISE': 244, 'LOWER': 48, 'SAME': 1103, 'NO-LIMIT': 0, 'NO-GIVEN': 0}.
- UNDER-MIN (limit below the input rule file's own minimum track width): 0 nets on 0 boards: none. UNDER-FLOOR (below the width check's floor of today): 0 nets on 0 boards: none.
- Reference without any track: none. Input project file unreadable: none. Not tabled: none.

## place-v2

- Reference kind: {'DESIGNER': 35}; by kind (boards, of them changing, changing under 1A): DESIGNER 35, 20, 2.
- Kinds other than DESIGNER and PLANTED, named: none.
- Boards that change: 20 of 35 (RAISE only 8, LOWER only 10, both 2); with at least one RAISE: 10.
- Of them, boards that change only through the fall-back (no net the designer drew a track on reads RAISE or LOWER): 3: ESP07-Breakout_ESP07-Breakout, S4A-Mini-board_s4a-mini-board, rgb-strip-controller__autosave-rgb-strip.
- Boards whose rule file would stay as it is: 15 ({'all_same': 15}): DasBlinkinput_Das_Blinkinput (all_same), LED_port-status_LED_port-status (all_same), LiPoSensor_lipo_sensor (all_same), Mini-Ultra-8-MHz_RS-MINI-ULTRA-8M (all_same), NiMH-Charger_NiMH_Charger (all_same), PCB_small_halogen_replacement (all_same), Photodiode_dethead (all_same), Prototyping_Workshop_Prototyping_PCB (all_same), bee-light-measurement-matrix_bee-light-measurement-matrix (all_same), bobc_matrix_clock (all_same), fan_controller_fan_controller (all_same), filament_extruder_extruder (all_same), kitspace_120-channel-test-board (all_same), kitspace_Potentiometer_mount_16LED (all_same), shutter_Shutter_V4 (all_same).
- Under letter 1A (one limit a board): 2 boards change, on 96 nets.
- Nets: 1678 with a pad key (1678 join a designer net; 0 more nets have pads but no pad key and are not tabled). Limit source: {'NET': 1454, 'BOARD': 224, 'NONE': 0}. Direction: {'RAISE': 200, 'LOWER': 179, 'SAME': 1299, 'NO-LIMIT': 0, 'NO-GIVEN': 0}.
- UNDER-MIN (limit below the input rule file's own minimum track width): 0 nets on 0 boards: none. UNDER-FLOOR (below the width check's floor of today): 0 nets on 0 boards: none.
- Reference without any track: none. Input project file unreadable: none. Not tabled: none.

## Controls

a. Against the earlier count (runs/referee/pcb-r4xs/nets.tsv), both ways: PASS.
   - dev-v2 | fr-keepout@v21-e7-c1: GIVEN-NARROWER 296, of them RAISE here 296; GIVEN-WIDER 50, of them LOWER here 50; misses 0; table nets (source NET, RAISE or LOWER) on the 56 boards that run counted which it does not name: 0.
   - place-v2 | grid-place-v2-e7-aa1: GIVEN-NARROWER 169, of them RAISE here 169; GIVEN-WIDER 87, of them LOWER here 87; misses 0; table nets (source NET, RAISE or LOWER) on the 25 boards that run counted which it does not name: 0.
   - place-v2 | joint-search-v2-place-v2-e7-r1: GIVEN-NARROWER 191, of them RAISE here 191; GIVEN-WIDER 100, of them LOWER here 100; misses 0; table nets (source NET, RAISE or LOWER) on the 35 boards that run counted which it does not name: 0.
   - place-v2 | placement-v4-place-v2-e7-r1: GIVEN-NARROWER 191, of them RAISE here 191; GIVEN-WIDER 100, of them LOWER here 100; misses 0; table nets (source NET, RAISE or LOWER) on the 35 boards that run counted which it does not name: 0.
b. The reference as "ours": PASS. Reference pieces narrower than their own net's limit: dev-v1 0 of 4216 pieces on 97 boards; dev-v2 0 of 40406 pieces on 56 boards; place-v1 0 of 12688 pieces on 34 boards; place-v2 0 of 15214 pieces on 35 boards.
c. The riser (newer-motor-controllers_stm32f407riser, place-v2): PASS. grid-place-v2-e7-aa1: 56 nets, LOWER 56, limits mm {'0.25': 9, '0.275': 45, '0.3': 2}, given mm {'0.5': 56}; joint-search-v2-place-v2-e7-r1: 56 nets, LOWER 56, limits mm {'0.25': 9, '0.275': 45, '0.3': 2}, given mm {'0.5': 56}; placement-v4-place-v2-e7-r1: 56 nets, LOWER 56, limits mm {'0.25': 9, '0.275': 45, '0.3': 2}, given mm {'0.5': 56}. The table holds 89 nets on that board (directions {'LOWER': 89}, sources {'NET': 56, 'BOARD': 33}).
d. Tests on made-up boards: scoreboard/tests/test_track_width_limits.py (a net that joins, one that does not, a joined net without a reference
   piece, a board without a reference, RAISE / LOWER / SAME at the tolerance, both suite layouts, the input hash
   gate, control b with a case that must fail, --check on an edited table).

## What the table does not say

- LOWER is counted because 4C is worded as the designer's widths written into the rule file. The human's rule
  itself (no track narrower than the designer's) is met by raising alone: the count "with at least one RAISE"
  above is the number of boards a raise-only patch would change. Which of the two a patch does is not decided here.
- A limit with source BOARD is the fall-back of letter 1B, not a width the designer drew on that net.
- dev-v1: 90 boards have a planted reference and no designer; they are tabled from that reference and counted
  apart. Whether the rule applies to planted references is not decided here.
- Whether stored rows of boards that stay could stand, how a per-net width is written into a project file, and
  the hidden boards: not part of this step.

## Files

- Tool scoreboard/tools/track_width_limits.py (sha256 3d1c00fdf07ab0de), cfg runs/referee/pcb-bwt0/cfg.json;
  `--check` counts again and compares.
- runs/referee/pcb-bwt0/limits.tsv (sha256 3300d1ae46318be8), boards.tsv (sha256 3c2bbb2ec11584ad), summary.json, controls.py and controls.json, report.py (this report).
