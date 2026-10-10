# e5 noise floors: champion fr-keepout@v16, three A/A runs (pcb-2mc step 3)

Evaluator e5 (release commit 55827e7, eval tree 716d345); router commit 20c48ec; seed 0, 300 s per board, one board at a time, CPUs 0-7,16-23 pinned. Built from the stored rows by scoreboard/tools/noise_e5.py; files scoreboard/noise/e5-dev-v2.json and e5-dev-v1.json.
Spread = sample standard deviation of a board's T2 over the 3 runs. SE = sqrt(2 x sum of the boards' variances) / n, the SE of a difference of two single-run mean T2s. Floor = max(2.5 x SE, 0.005).

| suite | group | boards | SE | floor | SE from run means (check) | noisy | clean flips | censored |
|---|---|---|---|---|---|---|---|---|
| dev-v2 | real | 56 | 0.001667 | 0.005000 | 0.001031 | 16 | 1 | 0 |
| dev-v1 | real | 7 | 0.000000 | 0.005000 | 0.000000 | 0 | 0 | 0 |
| dev-v1 | synthetic | 90 | 0.000648 | 0.005000 | 0.000648 | 1 | 1 | 0 |

| suite | run | id | real mean T2 | real clean | synthetic mean T2 | synthetic clean | wall s | CPU s | censored | errors | at 300 s or over |
|---|---|---|---|---|---|---|---|---|---|---|---|
| dev-v2 | 1 | fr-keepout@v16-e5-aa1 | 0.930779 | 12 of 56 | - | - | 4410.0 | 6048.2 | 0 | 0 | 0 |
| dev-v2 | 2 | fr-keepout@v16-e5-aa2 | 0.929399 | 13 of 56 | - | - | 4394.1 | 6041.5 | 0 | 0 | 0 |
| dev-v2 | 3 | fr-keepout@v16-e5-aa3 | 0.930496 | 13 of 56 | - | - | 4333.0 | 6003.9 | 0 | 0 | 0 |
| dev-v1 | 1 | fr-keepout@v16-e5-aa1 | 0.923330 | 5 of 7 | 1.000000 | 90 of 90 | 983.1 | 1074.4 | 0 | 0 | 0 |
| dev-v1 | 2 | fr-keepout@v16-e5-aa2 | 0.923330 | 5 of 7 | 0.999206 | 89 of 90 | 981.6 | 1075.6 | 0 | 0 | 0 |
| dev-v1 | 3 | fr-keepout@v16-e5-aa3 | 0.923330 | 5 of 7 | 0.999206 | 89 of 90 | 960.0 | 1050.3 | 0 | 0 | 0 |

## Noisy boards, dev-v2: 16 of 56

| board | group | T2 run 1 | run 2 | run 3 | spread | clean per run |
|---|---|---|---|---|---|---|
| pcbench__kitspace_dropbot-front-panel | real | 0.7707 | 0.6829 | 0.7756 | 0.0522 | nnn |
| pcbench__mini-whip_mini-whip | real | 0.9643 | 0.9286 | 0.9286 | 0.0206 | nnn |
| pcbench__4_digit_hex_display_4_digit_display | real | 0.8796 | 0.8981 | 0.8611 | 0.0185 | nnn |
| pcbench__prog-cc-100mA_prog-cc-100mA | real | 0.8788 | 0.8788 | 0.9091 | 0.0175 | nnn |
| pcbench__hm-mod-rpi-rtc_hm-mod-rpi-rtc | real | 0.9574 | 0.9787 | 0.9574 | 0.0123 | nnn |
| pcbench__kitspace_120-channel-test-board | real | 0.5141 | 0.4940 | 0.5141 | 0.0116 | nnn |
| pcbench__srambo_1_srambo_1 | real | 0.8030 | 0.8030 | 0.7879 | 0.0087 | nnn |
| pcbench__cat-trainer_teensy_base_pcb | real | 0.8657 | 0.8806 | 0.8806 | 0.0086 | nnn |
| pcbench__NRC2016_usb_sio | real | 0.5904 | 0.5904 | 0.6024 | 0.0070 | nnn |
| pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator | real | 0.9363 | 0.9474 | 0.9363 | 0.0064 | nnn |
| pcbench__wavegen_waveform-generator | real | 0.8493 | 0.8425 | 0.8425 | 0.0040 | nnn |
| pcbench__kitspace_PSLab | real | 0.7552 | 0.7552 | 0.7493 | 0.0034 | nnn |
| pcbench__tiny-8088_Computer | real | 0.9965 | 1.0000 | 1.0000 | 0.0020 | nyy (flip) |
| pcbench__karabas-nano_karabas-nano-revB | real | 0.8940 | 0.8940 | 0.8907 | 0.0019 | nnn |
| pcbench__OpenHardwareExG_Shield_OpenHardwareExG_Shield | real | 0.9921 | 0.9948 | 0.9948 | 0.0015 | nnn |
| pcbench__Aleste-520EX_aleste | real | 0.5823 | 0.5835 | 0.5835 | 0.0007 | nnn |

## Noisy boards, dev-v1: 1 of 97

| board | group | T2 run 1 | run 2 | run 3 | spread | clean per run |
|---|---|---|---|---|---|---|
| synth-L2-1 | synthetic | 1.0000 | 0.9286 | 0.9286 | 0.0412 | ynn (flip) |

## Notes

- dev-v2 real: 2.5 x SE = 0.004168, so the floor is the 0.005 minimum. pcbench__kitspace_dropbot-front-panel carries 62 percent of the variance; with no spread on it the SE would be 0.001022. One run against the mean of the 3 runs has SE 0.001361 (informational; the floor uses the two-single-run SE).
- dev-v2 machine load (5-minute average at the start and end of each run; the job had 16 pinned CPUs): run 1 1.35 to 1.67; run 2 1.29 to 22.75; run 3 22.75 to 1.69. No run is dropped for load: no board hit the time cap.
- dev-v2 KiCad DRC report cap reached on 13 boards (boards per type: lib_footprint_issues 6, silk_over_copper 8, silk_overlap 1, solder_mask_bridge 2, text_height 1); the same types in every run: yes. Unconnected, short, clearance or crossing types capped: none (so T1, T2 and the floors are not affected). Capped types counted as errors: solder_mask_bridge on 2 boards, where T3 is a lower bound.
- dev-v1 real: no board moved; 2.5 x SE = 0, so the floor is the 0.005 minimum.
- dev-v1 synthetic: 2.5 x SE = 0.001620, so the floor is the 0.005 minimum. synth-L2-1 carries 100 percent of the variance; with no spread on it the SE would be 0.000000. One run against the mean of the 3 runs has SE 0.000529 (informational; the floor uses the two-single-run SE).
- dev-v1 machine load (5-minute average at the start and end of each run; the job had 16 pinned CPUs): run 1 1.67 to 1.29; run 2 4.09 to 4.76; run 3 1.52 to 1.44. No run is dropped for load: no board hit the time cap.
- dev-v1 KiCad DRC report cap reached on 1 boards (boards per type: lib_footprint_issues 1); the same types in every run: yes. Unconnected, short, clearance or crossing types capped: none (so T1, T2 and the floors are not affected). Capped types counted as errors: none on 0 boards, where T3 is a lower bound.
- Runs per job: dev-v2 runs 1-3 and dev-v1 run 1 in job e5-aa-j1-20261009-154227; dev-v1 runs 2-3 in job e5-aa-j2-20261009-200350, interleaved with plain Freerouting 2.4.1 runs. Over the 6 runs: canary gate flagged 120 of 120, T0 failures 0, shorts 0, error rows 0, censored 0, boards at or over 300 s 0, boards without cpu.json 0.
- Not kept (open, E0): the runs keep each board's routed file and tier vector (results.jsonl) but not its KiCad DRC JSON; eval/drc.py writes it to a temporary folder.
- Not in this report: the champion rows and the plain Freerouting 2.4.1 rows (pcb-2mc step 4), v20's verdict (pcb-wfb step 2), Freerouting 2.5.0 (pcb-14j). No hidden-test run.
