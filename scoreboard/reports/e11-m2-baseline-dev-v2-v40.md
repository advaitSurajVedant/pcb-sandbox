# M2 baseline: router champion v40's open connections on the large boards of dev-v2-rs2 (e11)

Informational for the bundle core's second milestone (fewer open connections than the champion on 8 or more large boards, at 600 s a board); decides nothing. unconnected_legal = KiCad's unconnected items on the scored board (tiers.detail); opens = required connections not made (required_joins all - made).

| large board | r1 | r2 | r3 | min | median | max | opens r1/r2/r3 |
|---|---|---|---|---|---|---|---|
| pcbench__74Logic_SA_ADC_SA-ADC | 0 | 0 | 0 | 0 | 0 | 0 | 1/1/1 |
| pcbench__Aleste-520EX_aleste | 441 | 654 | 447 | 441 | 447 | 654 | 444/655/450 |
| pcbench__AmpOne_dev-AmpOne | 0 | 0 | 0 | 0 | 0 | 0 | 0/0/0 |
| pcbench__Horticulture_Light_EQ_3-Band_3_channel_led_driver_rev0.4 | 1 | 1 | 1 | 1 | 1 | 1 | 3/3/3 |
| pcbench__OpenHardwareExG_Shield_OpenHardwareExG_Shield | 12 | 13 | 13 | 12 | 13 | 13 | 13/14/14 |
| pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator | 17 | 17 | 18 | 17 | 17 | 18 | 19/19/20 |
| pcbench__badge2016_Badge_init | 0 | 0 | 0 | 0 | 0 | 0 | 4/4/4 |
| pcbench__f.60_keyboard | 0 | 0 | 0 | 0 | 0 | 0 | 0/0/0 |
| pcbench__karabas-nano_karabas-nano-revB | 40 | 39 | 41 | 39 | 40 | 41 | 46/45/47 |
| pcbench__kitspace_120-channel-test-board | 69 | 69 | 69 | 69 | 69 | 69 | 69/69/69 |
| pcbench__kitspace_BalthazarKeyboard3-keycaps | 4 | 5 | 5 | 4 | 5 | 5 | 4/5/5 |
| pcbench__kitspace_Control_20Board | 0 | 0 | 0 | 0 | 0 | 0 | 0/0/0 |
| pcbench__kitspace_PSLab | 68 | 59 | 60 | 59 | 60 | 68 | 68/59/60 |
| pcbench__kitspace_dropbot-front-panel | 0 | 0 | 0 | 0 | 0 | 0 | 0/0/0 |
| pcbench__mppt-2420-hc_mppt-2420-hc | 0 | 0 | 0 | 0 | 0 | 0 | 8/8/8 |
| pcbench__pwm-2420-lus_pwm-2420-lus | 5 | 5 | 5 | 5 | 5 | 5 | 5/5/5 |
| pcbench__tiny-8088_Computer | 0 | 0 | 0 | 0 | 0 | 0 | 0/0/0 |

Sum of unconnected_legal per run: [657, 862, 659]. Large boards clean per run: [8, 8, 8] (pcbench__74Logic_SA_ADC_SA-ADC, pcbench__AmpOne_dev-AmpOne, pcbench__badge2016_Badge_init, pcbench__f.60_keyboard, pcbench__kitspace_Control_20Board, pcbench__kitspace_dropbot-front-panel, pcbench__mppt-2420-hc_mppt-2420-hc, pcbench__tiny-8088_Computer).

Rows sha256 (= scoreboard/reports/e11-rebar-confirm-dev-v2-v40.json cand1-3): {"v40_r1": "9a7ca124a35051fb56f864e1567566ffb265c1b778685eb4b820a342e2ce4ce2", "v40_r2": "bd72623a72fba7e0c4e3660f4e78a38031046438eecbfd2d7770e670c92f151f", "v40_r3": "efcc43ae38f89fc6353c6a48af36e4793e6def16116d8d9e82e57494741e500e"}
Tool: runs/referee/pcb-yca1/m2_baseline.py. Main-tree read accepted by: ['only_e12_stage'].
