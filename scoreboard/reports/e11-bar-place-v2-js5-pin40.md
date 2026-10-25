# joint-search-v5 on place-v2 with router v40 inside (pin40), e12, one run: the new bar for placing versions

In short: the placing champion was run once more on the placing suite, now with router version 40 (the new router champion) doing the routing inside it instead of version 37. It placed and routed 19 of 35 boards clean, against 19 with version 37 (11 of 12 small, 7 of 18 medium, 1 of 5 large): no board became clean and none was lost. Placement fails 0, damaged boards 0, boards with a short 1; mean completion .9407 vs .9423. The placement line's reopen clause (a router version that cleans a board whose missing connections are all on wide-wire nets, once pinned) is not met. The pin moves whatever the count (program.md, Promotion); this one run is the bar a new placing version must beat on this suite under the pin40 router. No answer needed.

| | clean small | clean medium | clean large | clean | P0 fails | T0 fails | T1 boards | mean T2 | counted errors | censored |
|---|---|---|---|---|---|---|---|---|---|---|
| js-v5, pin40 (router v40), e12, run 1 | 11 | 7 | 1 | 19 | 0 | 0 | 1 | .9407 | 29 | 0 |
| js-v5, pin37 (router v37), e11, run 1 (the pin37 bar) | 11 | 7 | 1 | 19 | 0 | 0 | 1 | .9423 | 29 | 0 |

T1 boards here: NavigationThing_NavigationThing. Gained: none. Lost: none.

Reopen clause: (1) NOT MET; (2) not measured (the builder's room premise check), as the pin37 read; (3) not this read's.

Boards not clean here, facts from the row; first check = KiCad's first DRC on the stored routed board after zone refill (informational; the scorer counts opens after pruning illegal copper):

| board | band | T2 | opens | counted errors | runtime s | first check unconnected / on wide | all on wide | clean with pin37 |
|---|---|---|---|---|---|---|---|---|
| FlashProgrammer_flash_programmer | medium | .9220 | 11 | 0 | 278.749 | 11 / 0 | no | no |
| LED_port-status_LED_port-status | medium | .9265 | 10 | 16 | 256.229 | 10 / 0 | no | no |
| LiPoSensor_lipo_sensor | small | .9394 | 4 | 0 | 228.015 | 4 / 0 | no | no |
| NavigationThing_NavigationThing | medium | .9667 | 3 | 6 | 202.192 | 3 / 3 | yes | no |
| OpenHardwareExG_Shield_OpenHardwareExG_S | large | .7618 | 92 | 0 | 277.442 | 91 / 1 | no | no |
| TMC261-stepstick_TMC261-stepstick-v1.1 | large | .7107 | 70 | 0 | 277.578 | 70 / 18 | no | no |
| VariableGainAmplifier_AnalogFrontEnd | medium | .9820 | 2 | 0 | 232.691 | 2 / 0 | no | no |
| avr_frs_shield_avr_frs | medium | .9032 | 6 | 0 | 255.398 | 6 / 6 | yes | no |
| bobc_matrix_clock | large | .6108 | 72 | 0 | 278.449 | 72 / 0 | no | no |
| bypass_crossmix_bypass_crossmix | medium | .9918 | 1 | 0 | 227.33 | 1 / 0 | no | no |
| clock_cb2 | medium | .9912 | 1 | 7 | 229.569 | 1 / 0 | no | no |
| iCE40-IO_ICE40-IO_Rev_A | medium | .9815 | 3 | 0 | 219.051 | 2 / 2 | yes | no |
| kitspace_120-channel-test-board | large | .6627 | 84 | 0 | 280.784 | 84 / 0 | no | no |
| kitspace_Driverino-Shield | medium | .9528 | 6 | 0 | 260.113 | 6 / 0 | no | no |
| kitspace_USB-C-Screen-Adapter-LDR6023SS | medium | .9559 | 6 | 0 | 238.052 | 6 / 0 | no | no |
| newer-motor-controllers_stm32f407riser | medium | .6642 | 56 | 0 | 279.414 | 45 / 0 | no | no |

one run: a gained or lost board is not separated from run-to-run spread.

Run: job e12-js5-pin40-r1-20261024-132854 (job commit db70c1a3), eval/jobs/place_release.py with the pin37 job's arguments, the inner router through pin spec runs/referee/pcb-d90n/pin_v40.json (fr-keepout v40, router da9944fc, evaluator commit 88a24b80, 300 s a board, seed 0). Scored under e12; e12 changes no tier (pcb-932l rescore 182/182), so the pin37 e11 run compares as stored.
Rules: runs/referee/pcb-d90n/read_pin40.py docstring (sha256 7179bc94a45a). Rows sha256, tallies and per-board facts: the .json beside this file; DRC JSONs: runs/referee/pcb-d90n/pin40_drc/.
