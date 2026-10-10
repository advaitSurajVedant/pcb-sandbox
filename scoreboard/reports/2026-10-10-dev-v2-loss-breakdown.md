Diagnosis from stored rows; not a result, no verdict.

# dev-v2 loss breakdown: champion fr-keepout v16 and plain Freerouting 2.4.1 (e5 stored rows)

Task pcb-nig. Tool: scoreboard/tools/loss_breakdown.py (no routing, no DRC). Rows: runs/referee/loss-breakdown/rows.jsonl (224 rows). Numbers: the .json beside this file.

Inputs (.rows[] of each):

- aa1: runs/eval/fr-keepout@v16-e5-aa1/dev-v2/summary.json (56 rows, sha256 822df209a3d2)
- aa2: runs/eval/fr-keepout@v16-e5-aa2/dev-v2/summary.json (56 rows, sha256 f0c009705afb)
- aa3: runs/eval/fr-keepout@v16-e5-aa3/dev-v2/summary.json (56 rows, sha256 1636197d62d8)
- plain: runs/eval/freerouting-2.4.1-e5-aa1/dev-v2/summary.json (56 rows, sha256 188088bbf462)

## Definitions

- lost = tiers.detail.unconnected_legal. fr_unrouted = candidate_info.fr_final.unrouted: the last score line of Freerouting's first pass, in Freerouting's own count.
- A = min(lost, fr_unrouted). B = after_router = max(0, lost - fr_unrouted). A + B = lost on every row (asserted). A row without fr_unrouted is not split. No class names a cause.
- B is split by which deletion count is above 0 on that board and run: router (legalize.deleted + starved.deleted) and evaluator (tiers.detail.deleted_copper).
- time_cap, champion: field candidate_info.reroute.remaining_s, threshold <= budget_s - 20 - job_timeout_s = 77.0 s (20 = REROUTE_MARGIN_S of the v16 router, 20c48ec). It says that at least the job timeout (203 s) had passed when the reroute stage began. That time holds the export, the first pass, the import and the legalize stage, and the first pass's own duration is not stored, so it is an upper bound on "the first pass ran to its job timeout". Rows without remaining_s: no if total_s < job_timeout_s, else unknown.
- time_cap, plain: field candidate_info.freerouting_s, threshold >= job_timeout_s (203 s).
- Values next to the champion's threshold (remaining_s, largest yes / smallest no): aa1 72.5 / 102.9; aa2 72.4 / 102.0; aa3 72.5 / 103.5.
- freerouting_exit: aa1 ok 56; aa2 ok 56; aa3 ok 56; plain ok 55 ("killed" would be the hard limit freerouting_cap_s).
- Evaluator error rows (own class, connections not counted): aa1: none; aa2: none; aa3: none; plain: pcbench__Horticulture_Light_EQ_3-Band_3_channel_led_driver_rev0.4.

## (i) Champion per board: mean of 3 runs, sorted by lost

25 of 56 boards lose no connection in any run and are not listed. Class columns are means over the runs.

| board | required | lost mean | lost min-max | A, time cap | A, no time cap | B, router deleted only | B, both deleted | not split (fr_unrouted not stored) | time_cap yes (runs) | fr_unrouted > lost (runs) | router deleted mean | evaluator deleted mean |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| pcbench__Aleste-520EX_aleste | 1616 | 673.7 | 673-675 | 673.7 | 0 | 0 | 0 | 0 | 3 | 3 | 32 | 11 |
| pcbench__kitspace_120-channel-test-board | 249 | 122.7 | 121-126 | 42.7 | 0 | 0 | 80 | 0 | 3 | 0 | 587.3 | 70.7 |
| pcbench__kitspace_PSLab | 339 | 83.7 | 83-85 | 83.7 | 0 | 0 | 0 | 0 | 3 | 2 | 0 | 0 |
| pcbench__karabas-nano_karabas-nano-revB | 613 | 65.7 | 65-67 | 65.7 | 0 | 0 | 0 | 0 | 3 | 0 | 0 | 0 |
| pcbench__kitspace_dropbot-front-panel | 205 | 52.7 | 46-65 | 0 | 1 | 0 | 51.7 | 0 | 0 | 0 | 338 | 198.3 |
| pcbench__NRC2016_usb_sio | 83 | 33.7 | 33-34 | 0 | 3 | 10.3 | 20.3 | 0 | 0 | 0 | 222 | 6.3 |
| pcbench__srambo_1_srambo_1 | 132 | 26.7 | 26-28 | 0 | 0 | 0 | 26.7 | 0 | 0 | 0 | 144 | 43 |
| pcbench__wavegen_waveform-generator | 146 | 22.7 | 22-23 | 0 | 22.7 | 0 | 0 | 0 | 0 | 3 | 0 | 0 |
| pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator | 361 | 21.7 | 19-23 | 0 | 1 | 0 | 20.7 | 0 | 0 | 0 | 140 | 55.3 |
| pcbench__4_digit_hex_display_4_digit_display | 108 | 13 | 11-15 | 0 | 6 | 0 | 7 | 0 | 0 | 0 | 79 | 16.7 |
| pcbench__bypass_crossmix_bypass_crossmix | 122 | 13 | 13-13 | 0 | 13 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| pcbench__pwm-2420-lus_pwm-2420-lus | 263 | 10 | 10-10 | 0 | 10 | 0 | 0 | 0 | 0 | 3 | 0 | 0 |
| pcbench__cat-trainer_teensy_base_pcb | 67 | 8.3 | 8-9 | 0 | 1 | 7.3 | 0 | 0 | 0 | 0 | 83 | 0 |
| pcbench__prog-cc-100mA_prog-cc-100mA | 66 | 7.3 | 6-8 | 0 | 7.3 | 0 | 0 | 0 | 0 | 1 | 0 | 0 |
| pcbench__kitspace_BalthazarKeyboard3-keycaps | 317 | 7 | 7-7 | 0 | 7 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| pcbench__mearm-base-pcb_ServoPCB | 14 | 7 | 7-7 | 0 | 2 | 0 | 5 | 0 | 0 | 0 | 21 | 4 |
| pcbench__Horticulture_Light_EQ_3-Band_3_channel_led_driver_rev0.4 | 334 | 5 | 5-5 | 0 | 0 | 0 | 5 | 0 | 3 | 0 | 20 | 13 |
| pcbench__nunchuk_rf_hw_NunchukRF_V3 | 102 | 5 | 5-5 | 0 | 5 | 0 | 0 | 0 | 0 | 0 | 5 | 5 |
| pcbench__esp-leipa_esp-12 | 23 | 4 | 4-4 | 0 | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| pcbench__74Logic_SA_ADC_SA-ADC | 448 | 3 | 3-3 | 0 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| pcbench__OpenHardwareExG_Shield_OpenHardwareExG_Shield | 382 | 2.3 | 2-3 | 0 | 2.3 | 0 | 0 | 0 | 0 | 2 | 18 | 0 |
| pcbench__ThinkerShield_ThinkerShield | 75 | 2 | 2-2 | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 11 | 0 |
| pcbench__deskbot_breakout | 34 | 2 | 2-2 | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| pcbench__hm-mod-rpi-rtc_hm-mod-rpi-rtc | 47 | 1.7 | 1-2 | 0 | 1.7 | 0 | 0 | 0 | 0 | 1 | 0 | 0 |
| pcbench__mini-whip_mini-whip | 28 | 1.7 | 1-2 | 0 | 1.7 | 0 | 0 | 0 | 0 | 1 | 0 | 0 |
| pcbench__SynthDrumTrigger_Synth_Drum_Trigger | 51 | 1 | 1-1 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| pcbench__kitspace_RPi_shield | 22 | 1 | 1-1 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| pcbench__kitspace_flypi | 114 | 1 | 1-1 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| pcbench__mechkeys_isp | 31 | 1 | 1-1 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| pcbench__mppt-2420-hc_mppt-2420-hc | 315 | 1 | 1-1 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 12 | 0 |
| pcbench__tiny-8088_Computer | 284 | 0.3 | 0-1 | 0 | 0.3 | 0 | 0 | 0 | 0 | 2 | 0 | 0 |

## (ii) The 10 boards with the most lost connections (champion, mean of 3 runs)

Sum of the per-board means: 1200.7 lost connections.

| board | required | lost mean | share of all lost | cumulative |
|---|---|---|---|---|
| pcbench__Aleste-520EX_aleste | 1616 | 673.7 | 56.1% | 56.1% |
| pcbench__kitspace_120-channel-test-board | 249 | 122.7 | 10.2% | 66.3% |
| pcbench__kitspace_PSLab | 339 | 83.7 | 7.0% | 73.3% |
| pcbench__karabas-nano_karabas-nano-revB | 613 | 65.7 | 5.5% | 78.8% |
| pcbench__kitspace_dropbot-front-panel | 205 | 52.7 | 4.4% | 83.2% |
| pcbench__NRC2016_usb_sio | 83 | 33.7 | 2.8% | 86.0% |
| pcbench__srambo_1_srambo_1 | 132 | 26.7 | 2.2% | 88.2% |
| pcbench__wavegen_waveform-generator | 146 | 22.7 | 1.9% | 90.1% |
| pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator | 361 | 21.7 | 1.8% | 91.9% |
| pcbench__4_digit_hex_display_4_digit_display | 108 | 13 | 1.1% | 93.0% |

Without pcbench__Aleste-520EX_aleste (shares of the other boards' lost, mean and range of the 3 runs): A 55.0% (53.7 to 55.7), of it with time cap 36.4% (35.4 to 37.2) and without 18.6% (18.3 to 19.0); B 44.8% (44.1 to 46.1).

## (iii) Totals per class and run

Each cell: connections (share of the run's lost; boards with the class).

| class | aa1 | aa2 | aa3 | plain |
|---|---|---|---|---|
| A, time cap | 866 (72.4%; 4) | 863 (71.4%; 4) | 868 (72.5%; 4) | 764 (51.7%; 3) |
| A, no time cap | 99 (8.3%; 23) | 98 (8.1%; 22) | 97 (8.1%; 22) | 86 (5.8%; 19) |
| A, time cap unknown | 0 (0.0%; 0) | 0 (0.0%; 0) | 0 (0.0%; 0) | 0 (0.0%; 0) |
| B, router deleted only | 10 (0.8%; 2) | 40 (3.3%; 3) | 9 (0.8%; 2) | 0 (0.0%; 0) |
| B, evaluator deleted only | 0 (0.0%; 0) | 0 (0.0%; 0) | 0 (0.0%; 0) | 0 (0.0%; 0) |
| B, both deleted | 220 (18.4%; 8) | 207 (17.1%; 7) | 222 (18.5%; 8) | 0 (0.0%; 0) |
| B, neither deleted | 0 (0.0%; 0) | 0 (0.0%; 0) | 0 (0.0%; 0) | 0 (0.0%; 0) |
| B, evaluator deleted > 0 (router: not stored) | 0 (0.0%; 0) | 0 (0.0%; 0) | 0 (0.0%; 0) | 545 (36.9%; 26) |
| B, evaluator deleted 0 (router: not stored) | 0 (0.0%; 0) | 0 (0.0%; 0) | 0 (0.0%; 0) | 0 (0.0%; 0) |
| not split (fr_unrouted not stored) | 1 (0.1%; 1) | 1 (0.1%; 1) | 1 (0.1%; 1) | 83 (5.6%; 3) |
| lost, all classes | 1196 (31 boards) | 1209 (30 boards) | 1197 (30 boards) | 1478 (36 boards) |
| required (rows counted) | 8927 | 8927 | 8927 | 8593 |
| router deleted | 1708 | 1721 | 1708 | not stored |
| evaluator deleted | 413 | 497 | 360 | 5722 |
| time_cap yes / no / unknown (rows) | 5 / 51 / 0 | 5 / 51 / 0 | 5 / 51 / 0 | 5 / 50 / 0 |
| prune rounds, max | 25 | 19 | 16 | 24 |
| evaluator error rows | 0 | 0 | 0 | 1 |

Lead's check values (sum of lost per champion run 1196 / 1209 / 1197): aa1 1196 ok, aa2 1209 ok, aa3 1197 ok.

B, neither deleted (a count with its boards, no cause named): none.

Listed apart, fr_unrouted above lost (later stages connected some; all of the row's lost is in A): pcbench__Aleste-520EX_aleste (aa1 693 > 675, aa2 691 > 673, aa3 691 > 673, plain 684 > 666); pcbench__AmpOne_dev-AmpOne (plain 2 > 0); pcbench__OpenHardwareExG_Shield_OpenHardwareExG_Shield (aa2 3 > 2, aa3 3 > 2); pcbench__USBtin_USBtin (aa1 1 > 0, aa2 1 > 0, aa3 1 > 0); pcbench__hm-mod-rpi-rtc_hm-mod-rpi-rtc (aa2 2 > 1); pcbench__kitspace_PSLab (aa1 85 > 83, aa2 85 > 83); pcbench__mini-whip_mini-whip (aa1 2 > 1); pcbench__prog-cc-100mA_prog-cc-100mA (aa3 8 > 6); pcbench__pwm-2420-lus_pwm-2420-lus (aa1 13 > 10, aa2 13 > 10, aa3 13 > 10); pcbench__tiny-8088_Computer (aa2 1 > 0, aa3 1 > 0); pcbench__wavegen_waveform-generator (aa1 28 > 22, aa2 27 > 23, aa3 25 > 23, plain 16 > 13).

fr_unrouted not stored (lost not split): aa1: pcbench__mppt-2420-hc_mppt-2420-hc; aa2: pcbench__mppt-2420-hc_mppt-2420-hc; aa3: pcbench__mppt-2420-hc_mppt-2420-hc; plain: pcbench__OpenHardwareExG_Shield_OpenHardwareExG_Shield, pcbench__mppt-2420-hc_mppt-2420-hc, pcbench__tiny-8088_Computer.

The router's own counts, stored by its DRC gate (not the Referee's count), champion runs:

- aa1: stitch.after sums to 1199 on 56 rows, lost on the same rows 1196; 3 rows differ, by at most 1. Reroute stage, unconnected before -> after: 617 -> 524 (the 31 rows that store both; the set differs between runs). Rows with a second legalize pass: 0.
- aa2: stitch.after sums to 1213 on 56 rows, lost on the same rows 1209; 3 rows differ, by at most 2. Reroute stage, unconnected before -> after: 1290 -> 1213 (the 32 rows that store both; the set differs between runs). Rows with a second legalize pass: 0.
- aa3: stitch.after sums to 1202 on 56 rows, lost on the same rows 1197; 3 rows differ, by at most 2. Reroute stage, unconnected before -> after: 1293 -> 1202 (the 32 rows that store both; the set differs between runs). Rows with a second legalize pass: 0.

## (iv) Plain Freerouting 2.4.1 (one run) against the champion mean

Router deletions, reroute and stitch: not stored (plain Freerouting has no such stage). Boards where neither loses a connection are not listed.

| board | required | lost (plain) | fr_unrouted | time_cap | A, time cap | A, no time cap | B, evaluator deleted > 0 (router: not stored) | not split (fr_unrouted not stored) | evaluator deleted | prune rounds | T3 | lost (champion mean) | plain - champion |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| pcbench__Aleste-520EX_aleste | 1616 | 666 | 684 | yes | 666 | 0 | 0 | 0 | 160 | 22 | 87 | 673.7 | -7.7 |
| pcbench__karabas-nano_karabas-nano-revB | 613 | 137 | 75 | yes | 75 | 0 | 62 | 0 | 519 | 24 | 527 | 65.7 | 71.3 |
| pcbench__kitspace_120-channel-test-board | 249 | 112 | 23 | yes | 23 | 0 | 89 | 0 | 919 | 17 | 230 | 122.7 | -10.7 |
| pcbench__kitspace_dropbot-front-panel | 205 | 104 | 3 | no | 0 | 3 | 101 | 0 | 1257 | 22 | 202 | 52.7 | 51.3 |
| pcbench__OpenHardwareExG_Shield_OpenHardwareExG_Shield | 382 | 61 | not stored | no | 0 | 0 | 0 | 61 | 300 | 9 | 289 | 2.3 | 58.7 |
| pcbench__srambo_1_srambo_1 | 132 | 54 | 0 | yes | 0 | 0 | 54 | 0 | 545 | 22 | 332 | 26.7 | 27.3 |
| pcbench__NRC2016_usb_sio | 83 | 42 | 0 | no | 0 | 0 | 42 | 0 | 341 | 11 | 164 | 33.7 | 8.3 |
| pcbench__kitspace_PSLab | 339 | 40 | 3 | no | 0 | 3 | 37 | 0 | 232 | 11 | 206 | 83.7 | -43.7 |
| pcbench__4_digit_hex_display_4_digit_display | 108 | 29 | 9 | no | 0 | 9 | 20 | 0 | 305 | 22 | 73 | 13 | 16 |
| pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator | 361 | 26 | 5 | no | 0 | 5 | 21 | 0 | 195 | 14 | 218 | 21.7 | 4.3 |
| pcbench__pwm-2420-lus_pwm-2420-lus | 263 | 26 | 6 | no | 0 | 6 | 20 | 0 | 121 | 11 | 154 | 10 | 16 |
| pcbench__nunchuk_rf_hw_NunchukRF_V3 | 102 | 25 | 7 | no | 0 | 7 | 18 | 0 | 222 | 11 | 111 | 5 | 20 |
| pcbench__cat-trainer_teensy_base_pcb | 67 | 21 | 1 | no | 0 | 1 | 20 | 0 | 88 | 5 | 35 | 8.3 | 12.7 |
| pcbench__mppt-2420-hc_mppt-2420-hc | 315 | 16 | not stored | no | 0 | 0 | 0 | 16 | 89 | 15 | 58 | 1 | 15 |
| pcbench__bypass_crossmix_bypass_crossmix | 122 | 15 | 10 | no | 0 | 10 | 5 | 0 | 24 | 4 | 23 | 13 | 2 |
| pcbench__kitspace_BalthazarKeyboard3-keycaps | 317 | 13 | 11 | no | 0 | 11 | 2 | 0 | 6 | 3 | 5 | 7 | 6 |
| pcbench__makerspace-emonth_load_box | 130 | 13 | 1 | no | 0 | 1 | 12 | 0 | 90 | 7 | 145 | 0 | 13 |
| pcbench__wavegen_waveform-generator | 146 | 13 | 16 | no | 0 | 13 | 0 | 0 | 12 | 5 | 16 | 22.7 | -9.7 |
| pcbench__esp-leipa_esp-12 | 23 | 10 | 0 | no | 0 | 0 | 10 | 0 | 84 | 12 | 15 | 4 | 6 |
| pcbench__prog-cc-100mA_prog-cc-100mA | 66 | 8 | 8 | no | 0 | 8 | 0 | 0 | 0 | 0 | 0 | 7.3 | 0.7 |
| pcbench__mearm-base-pcb_ServoPCB | 14 | 7 | 2 | no | 0 | 2 | 5 | 0 | 25 | 5 | 13 | 7 | 0 |
| pcbench__mechkeys_isp | 31 | 7 | 0 | no | 0 | 0 | 7 | 0 | 38 | 4 | 26 | 1 | 6 |
| pcbench__deskbot_breakout | 34 | 6 | 2 | no | 0 | 2 | 4 | 0 | 32 | 7 | 4 | 2 | 4 |
| pcbench__tiny-8088_Computer | 284 | 6 | not stored | no | 0 | 0 | 0 | 6 | 37 | 11 | 19 | 0.3 | 5.7 |
| pcbench__ESPLux_Board | 54 | 4 | 1 | no | 0 | 1 | 3 | 0 | 14 | 4 | 16 | 0 | 4 |
| pcbench__ThinkerShield_ThinkerShield | 75 | 3 | 0 | no | 0 | 0 | 3 | 0 | 12 | 4 | 9 | 2 | 1 |
| pcbench__beast-phat_beast-phat | 42 | 3 | 0 | no | 0 | 0 | 3 | 0 | 13 | 5 | 16 | 0 | 3 |
| pcbench__kitspace_flypi | 114 | 2 | 0 | no | 0 | 0 | 2 | 0 | 11 | 4 | 14 | 1 | 1 |
| pcbench__rotorcontrol_nanomount | 18 | 2 | 0 | no | 0 | 0 | 2 | 0 | 12 | 5 | 4 | 0 | 2 |
| pcbench__SynthDrumTrigger_Synth_Drum_Trigger | 51 | 1 | 1 | no | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 1 | 0 |
| pcbench__USBtin_USBtin | 54 | 1 | 1 | no | 0 | 1 | 0 | 0 | 0 | 0 | 4 | 0 | 1 |
| pcbench__hm-mod-rpi-rtc_hm-mod-rpi-rtc | 47 | 1 | 0 | no | 0 | 0 | 1 | 0 | 3 | 2 | 4 | 1.7 | -0.7 |
| pcbench__kitspace_Control_20Board | 235 | 1 | 0 | no | 0 | 0 | 1 | 0 | 6 | 3 | 14 | 0 | 1 |
| pcbench__kitspace_RPi_shield | 22 | 1 | 1 | no | 0 | 1 | 0 | 0 | 0 | 0 | 5 | 1 | 0 |
| pcbench__mini-whip_mini-whip | 28 | 1 | 1 | no | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 1.7 | -0.7 |
| pcbench__ponchoeduciaaiot_ponchoeduciaaiot | 115 | 1 | 0 | no | 0 | 0 | 1 | 0 | 10 | 8 | 42 | 0 | 1 |
| pcbench__74Logic_SA_ADC_SA-ADC | 448 | 0 | 0 | yes | 0 | 0 | 0 | 0 | 0 | 0 | 96 | 3 | -3 |
| pcbench__Horticulture_Light_EQ_3-Band_3_channel_led_driver_rev0.4 | 334 | error row | 1 | yes | 0 | 0 | 0 | 0 | - | - | - | 5 | - |

Plain loses fewer than the champion's mean on 7 boards: pcbench__Aleste-520EX_aleste (666 against 673.7, champion runs 673-675); pcbench__kitspace_120-channel-test-board (112 against 122.7, champion runs 121-126); pcbench__kitspace_PSLab (40 against 83.7, champion runs 83-85); pcbench__wavegen_waveform-generator (13 against 22.7, champion runs 22-23); pcbench__hm-mod-rpi-rtc_hm-mod-rpi-rtc (1 against 1.7, champion runs 1-2); pcbench__mini-whip_mini-whip (1 against 1.7, champion runs 1-2); pcbench__74Logic_SA_ADC_SA-ADC (0 against 3, champion runs 3-3). Fewer than every champion run on 5 of them. More than the mean on 27, the same on 21. Plain is one run: its own run-to-run range is not measured here.

## (v) Conclusion

1. Champion v16, 3 runs: class A (Freerouting's first pass ended with them unrouted) is 80.3% (79.5 to 80.7) of the lost connections, class B (lost although the first pass counted them routed) 19.7% (19.2 to 20.4), not split 0.1% (0.1 to 0.1); shares are of each run's lost count, range = the 3 runs.
2. Shares of all lost, by sub-class: A with time cap 72.1% (71.4 to 72.5) on 4 / 4 / 4 boards (runs 1 / 2 / 3), A without 8.2% (8.1 to 8.3); B on boards with router deletions only 1.6% (0.8 to 3.3), evaluator only 0.0% (0.0 to 0.0), both 18.0% (17.1 to 18.6), neither 0.0% (0.0 to 0.0). Budget 300 s per board, job timeout 203 s.
3. The 10 boards with the most lost connections hold 93.0% of the champion's lost connections (the first one 56.1%); 25 of 56 boards lose none in any run.
4. Plain Freerouting 2.4.1, one run, 55 boards without its error row: 1478 lost against 1195.7 (champion mean, same boards); plain loses fewer on 7 boards, more on 27, the same on 21.
5. These fields cannot tell: which connections are lost (no net or pad in a row, so A and B are counts by subtraction and a board can hide swaps); why (a deletion count above 0 is on the board, not on the lost connection); whether fr_unrouted and lost count the same thing (Freerouting's count against KiCad's); the first pass's own duration for the champion (time_cap is an upper bound); router deletions for plain Freerouting.
