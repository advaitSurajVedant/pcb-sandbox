# joint-search-v5 on place-v2 with router v37 inside (pin37), e11, one run: the new bar for placing versions

In short: the placing champion was run once more on the placing suite, now with router version 37 (the current
router champion) doing the routing inside it instead of version 34. It placed and routed the same 19 of 35 boards
clean as with version 34 (11 of 12 small, 7 of 18 medium, 1 of 5 large): no board became clean and none was lost,
every placement was legal, no board was damaged, and the one short is the same board as before. The mean completion
is a little lower (.9423 vs .9490), almost all of it on the 5 large boards (medium .9560 vs .9573, small the same),
and none of it changes a board's clean status. So moving the
placing suite to router version 37 neither helps nor hurts the clean count, and the placement line's reopen clause
("a router version that cleans a board whose missing connections are all on wide-wire nets, once pinned") is not met:
the three boards whose missing connections all sit on wide-wire nets are still unclean. This one run is the bar a new
placing version must beat on this suite under the pin37 router. No answer needed.

| | clean small | clean medium | clean large | clean | placement fails (P0) | integrity fails (T0) | boards with shorts (T1) | mean T2 | counted errors |
|---|---|---|---|---|---|---|---|---|---|
| js-v5, pin37 (router v37), e11, place-v2-rs2, run 1 | 11 of 12 | 7 of 18 | 1 of 5 | 19 of 35 | 0 | 0 | 1 | .942332 | 29 |
| js-v5, pin34 (router v34), e10, place-v2-rs2, run 1 (the e10 bar) | 11 | 7 | 1 | 19 | 0 | 0 | 1 | .94898 | 35 |

Mean T2 per band, pin37 vs pin34: small .9949 vs .9949, medium .9560 vs .9573, large .7668 vs .8088. No board hit
the time cap (censored: none). T1: NavigationThing_NavigationThing (1 short) in both runs.

Gained (clean here, not in the pin34 run): none. Lost (clean in the pin34 run, not here): none.

Reopen clause of the placement line (comms/plans/methods.md, placement row):
- (1) a wide-net board cleaned once pinned: NOT MET (no gained board at all).
- (2) a pin-v37 run with 2 or more room-short boards: not measured by this read (room-short is the builder's room
  premise check).
- (3) the human's word: not this read's.

Boards not clean here (16, the same 16 as in the pin34 run), facts from the row; "first check" = KiCad's first DRC on
the stored routed board after zone refill, its unconnected items and how many sit on one of the board's wide nets
(informational; the scorer counts opens after pruning illegal copper, so the two can differ):

| board | band | T2 | opens | counted errors | runtime s | first check: unconnected / on wide nets | all on wide |
|---|---|---|---|---|---|---|---|
| FlashProgrammer_flash_programmer | medium | .9716 | 4 | 0 | 226 | 4 / 0 | no |
| LED_port-status_LED_port-status | medium | .9265 | 10 | 16 | 209 | 10 / 0 | no |
| LiPoSensor_lipo_sensor | small | .9394 | 4 | 0 | 213 | 5 / 0 | no |
| NavigationThing_NavigationThing | medium | .9444 | 5 | 6 | 157 | 5 / 5 | yes (and 1 short) |
| OpenHardwareExG_Shield_OpenHardwareExG_Shield | large | .7723 | 88 | 0 | 235 | 87 / 0 | no |
| TMC261-stepstick (TMC261-stepstick-…) | large | .6901 | 75 | 0 | 220 | 75 / 20 | no |
| VariableGainAmplifier_AnalogFrontE… | medium | .9910 | 1 | 0 | 215 | 1 / 0 | no |
| avr_frs_shield_avr_frs | medium | .8871 | 7 | 0 | 207 | 7 / 7 | yes |
| bobc_matrix_clock | large | .6811 | 59 | 0 | 216 | 59 / 0 | no |
| bypass_crossmix_bypass_crossmix | medium | .9426 | 7 | 0 | 211 | 7 / 0 | no |
| clock_cb2 | medium | .9823 | 2 | 7 | 214 | 2 / 0 | no |
| iCE40-IO_ICE40-IO_Rev_A | medium | .9815 | 3 | 0 | 187 | 2 / 2 | yes |
| kitspace_120-channel-test-board | large | .6908 | 77 | 0 | 226 | 77 / 0 | no |
| kitspace_Driverino-Shield | medium | .9685 | 4 | 0 | 215 | 4 / 0 | no |
| kitspace_USB-C-Screen-Adapter-LDR6… | medium | .9632 | 5 | 0 | 209 | 5 / 0 | no |
| newer-motor-controllers_stm32f407r… | large | .6493 | 58 | 0 | 224 | 47 / 0 | no |

One run cannot separate a gained or lost board from run-to-run spread; with no board changing either way, the
clean count reads the same under both pins.

Run: job e11-js5-pin37-r1-20261022-044720 (exit 0), eval/jobs/place_release.py with js-v5's e10 arguments, 4 boards
at a time on CPUs 8-15,24-31, the inner router through pin spec runs/referee/pcb-l0hq/pin_v37.json (fr-keepout v37,
router commit cf3c429b, evaluator commit 6be720d, 300 s a board, seed 0); every row carries that pin. Scored under
e11 (no tier differs from e10 on this suite, so the pin34 e10 run compares as stored).

Rules: runs/referee/pcb-l0hq/read_pin37.py docstring (frozen in runs/referee/pcb-l0hq/frozen_step3.sha256 before its
first run; its docstring says "~08:35" but the clock read 08:15:43 at that first run, so the rules were written
before 08:15). Rows sha256, tallies and per-board facts: the .json beside this file; first-check DRC JSONs:
runs/referee/pcb-l0hq/pin37_drc/.
