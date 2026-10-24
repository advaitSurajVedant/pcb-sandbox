# bundle-core@v3 on dev-v2-rs2 under e11: line_gain NO

line_gain: verdict no; rule: lead's stop rule in pcb-yca1 after run 1 (job stopped): (a) 5 of v40's 45 boards unclean in run 1 (pcbench__4_digit_hex_display_4_digit_display, pcbench__74Logic_SA_ADC_SA-ADC, pcbench__NRC2016_usb_sio, pcbench__Thremal-Printer_thermal_printer, pcbench__mppt-2420-hc_mppt-2420-hc): lost >= 1 whatever runs 2-3 read; run 1 clean 41 vs 45; vs: fr-keepout@v40 (e11 r1-r3 on dev-v2-rs2, provisional router champion; pcb-16b5, pcb-d5az)

Router commit 9ce84234. Mode stopped (job e11-bc3-screen-20261023-203924, exit stopped). Bar: v40 clean in every run 45 ({'small': 26, 'medium': 11, 'large': 8}).

| run | clean | small | medium | large |
|---|---|---|---|---|
| cand r1 | 41 | 25 | 9 | 7 |

## Run 1: M1 line (facts for the lead's reading; no M1 word here)

Clean small 25 vs 26, medium 9 vs 11 (sum 34 vs 37). Facts: {"small_ge_26": false, "medium_ge_11": false, "no_t0_t1": true, "share_ge_0_8": false}.
Lost small/medium boards of the bar (3):
- pcbench__4_digit_hex_display_4_digit_display (medium): opens 1, unconnected_legal 1, T3 0, counted {}
- pcbench__NRC2016_usb_sio (medium): opens 3, unconnected_legal 3, T3 0, counted {}
- pcbench__Thremal-Printer_thermal_printer (small): opens 2, unconnected_legal 2, T3 2, counted {"annular_width": 2}
T0/T1 on any board (0): none

Core share, run 1 (small + medium, BUNDLE_CORE_SUMMARY lines):

| band | boards | found | made | made/found | unexplained | core_s sum | handed off by reason |
|---|---|---|---|---|---|---|---|
| small | 26 | 389 | 237 | 0.609254 | 0 | 0.0 (0 boards) | {"frees_room": 10, "no_direct_path": 53, "not_placed_in_corridor": 59, "walls_off": 30} |
| medium | 13 | 464 | 178 | 0.383621 | 0 | 0.0 (0 boards) | {"frees_room": 11, "no_common_layer": 20, "no_direct_path": 150, "not_placed_in_corridor": 50, "walls_off": 55} |
| both | 39 | 853 | 415 | 0.486518 | 0 | 0.0 (0 boards) | {"frees_room": 21, "no_common_layer": 20, "no_direct_path": 203, "not_placed_in_corridor": 109, "walls_off": 85} |
No summary line (0): none. Bad summary (0): none. Other keys: {"req": 39, "yielded": 39}.

## M2 table: unconnected_legal per large board (informational, decides nothing here)

| large board | v40 r1 | v40 r2 | v40 r3 | min | median | max | cand r1 | below v40 min |
|---|---|---|---|---|---|---|---|---|
| pcbench__74Logic_SA_ADC_SA-ADC | 0 | 0 | 0 | 0 | 0 | 0 | 1 | no |
| pcbench__Aleste-520EX_aleste | 441 | 654 | 447 | 441 | 447 | 654 | 644 | no |
| pcbench__AmpOne_dev-AmpOne | 0 | 0 | 0 | 0 | 0 | 0 | 0 | no |
| pcbench__Horticulture_Light_EQ_3-Band_3_channel_led_driver_rev0.4 | 1 | 1 | 1 | 1 | 1 | 1 | 0 | yes |
| pcbench__OpenHardwareExG_Shield_OpenHardwareExG_Shield | 12 | 13 | 13 | 12 | 13 | 13 | 16 | no |
| pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator | 17 | 17 | 18 | 17 | 17 | 18 | 16 | yes |
| pcbench__badge2016_Badge_init | 0 | 0 | 0 | 0 | 0 | 0 | 0 | no |
| pcbench__f.60_keyboard | 0 | 0 | 0 | 0 | 0 | 0 | 0 | no |
| pcbench__karabas-nano_karabas-nano-revB | 40 | 39 | 41 | 39 | 40 | 41 | 122 | no |
| pcbench__kitspace_120-channel-test-board | 69 | 69 | 69 | 69 | 69 | 69 | 64 | yes |
| pcbench__kitspace_BalthazarKeyboard3-keycaps | 4 | 5 | 5 | 4 | 5 | 5 | 4 | no |
| pcbench__kitspace_Control_20Board | 0 | 0 | 0 | 0 | 0 | 0 | 0 | no |
| pcbench__kitspace_PSLab | 68 | 59 | 60 | 59 | 60 | 68 | 73 | no |
| pcbench__kitspace_dropbot-front-panel | 0 | 0 | 0 | 0 | 0 | 0 | 0 | no |
| pcbench__mppt-2420-hc_mppt-2420-hc | 0 | 0 | 0 | 0 | 0 | 0 | 1 | no |
| pcbench__pwm-2420-lus_pwm-2420-lus | 5 | 5 | 5 | 5 | 5 | 5 | 6 | no |
| pcbench__tiny-8088_Computer | 0 | 0 | 0 | 0 | 0 | 0 | 0 | no |
Large boards below v40's min per run: [3]; in every run: 3. Large clean per run: [7] (bar 8).

Rows sha256: {"bar1": "9a7ca124a35051fb56f864e1567566ffb265c1b778685eb4b820a342e2ce4ce2", "bar2": "bd72623a72fba7e0c4e3660f4e78a38031046438eecbfd2d7770e670c92f151f", "bar3": "efcc43ae38f89fc6353c6a48af36e4793e6def16116d8d9e82e57494741e500e", "cand1": "871200d50be4877e7b8b432e0b5fcc3bbf50f7b3ab6f4b4d11107c714af77706"}
Main-tree read accepted by: ['only_e12_stage']
Tidy / structure numbers decide nothing (owner's answer of 2026-10-21, option (a)).
