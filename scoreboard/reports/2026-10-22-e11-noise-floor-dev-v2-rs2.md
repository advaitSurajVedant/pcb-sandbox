# e11 noise floors: fr-keepout@v40, three runs (its e11 screen and confirm runs, Referee pcb-16b5, read as A/A runs; pcb-gpui part 1)

A measurement: no verdict on any version, no hidden-test run, scoreboard/champions.json not changed (the champion file was written by pcb-d5az; re-runs of the noisy boards for the bar are pcb-gpui part 2, held by the lead).
Evaluator e11; eval_commit of the 3 runs: 88a24b80f97a35d988458a1a0e60b5c905590e56 (release commit 88a24b80; the runs import eval from the job's worktree at that commit); router commit da9944fc; seed 0, 600 s per board, one board at a time, CPUs 8-15,24-31 pinned; job e11-v40-r1-20261022-075056 (run 1) and e11-v40-r23-20261022-101621 (runs 2 and 3). Built from the stored rows by scoreboard/tools/noise_e11.py (arithmetic: noise_e6.py and noise_e5.py, unchanged); file scoreboard/noise/e11-dev-v2-rs2.json.
Spread = sample standard deviation of a board's T2 over the 3 runs. SE = sqrt(2 x sum of the boards' variances) / n, the SE of a difference of two single-run mean T2s. Floor = max(2.5 x SE, 0.005). The formula is the e5 one (scoreboard/tools/noise_e5.py), fixed before these rows were read.

## How the 3 runs are made

- The 3 runs are fr-keepout@v40's runs under e11 on dev-v2-rs2 that made it the provisional router champion (Referee pcb-16b5 screen and confirm, pcb-d5az promotion): run 1 = job e11-v40-r1 (07:50:56 to 10:02:55 on 2026-10-22), runs 2 and 3 = job e11-v40-r23 (10:16:21 to 14:40:16). One command (router commit da9944fc), the e11 release worktree (88a24b80), seed 0, 600 s a board, one board at a time, CPUs 8-15,24-31 pinned in all three. They are read here as the champion's A/A runs; nothing new is routed.
- Censored rows (killed at the wall cap: row status timeout or cpu.json status started) are listed and never scored, as in every earlier noise file.
- E0: the dev runner keeps no KiCad DRC JSON in a board folder (pcb-9v24); each board keeps its routed file and tier vector. A DRC JSON backfill for these three runs is not part of this step.

| suite | group | boards | mean T2 of the 3 runs | SE | 2.5 x SE | floor | SE from run means (check) | noisy | clean flips | censored |
|---|---|---|---|---|---|---|---|---|---|---|
| dev-v2-rs2 | real | 56 | 0.982514 | 0.001879 | 0.004698 | 0.005000 | 0.001616 | 6 | 0 | 0 |

| suite | run | id | real mean T2 | real clean | synthetic mean T2 | synthetic clean | wall s | CPU s | censored | errors | T0 failures | at 600 s or over |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| dev-v2-rs2 | 1 | fr-keepout@v40-e11-r1 | 0.983084 | 45 of 56 | - | - | 7918.4 | 10491.7 | 0 | 0 | 0 | 0 |
| dev-v2-rs2 | 2 | fr-keepout@v40-e11-r2 | 0.981199 | 45 of 56 | - | - | 7939.5 | 10517.3 | 0 | 0 | 0 | 0 |
| dev-v2-rs2 | 3 | fr-keepout@v40-e11-r3 | 0.983260 | 45 of 56 | - | - | 7893.6 | 10495.8 | 0 | 0 | 0 | 0 |

## Error rows and T0 failures (the evaluator's rule): 0

None in the 3 runs.

## Noisy boards, dev-v2-rs2: 6 of 56

| board | group | T2 run 1 | run 2 | run 3 | spread | clean per run | wall s run 1 / 2 / 3 | CPU s run 1 / 2 / 3 | ran in the beside window of run |
|---|---|---|---|---|---|---|---|---|---|
| pcbench__Aleste-520EX_aleste | real | 0.7330 | 0.6050 | 0.7294 | 0.0729 | nnn | 571.0 / 587.1 / 574.6 | 693.3 / 714.6 / 710.5 | - |
| pcbench__kitspace_PSLab | real | 0.7994 | 0.8260 | 0.8230 | 0.0146 | nnn | 577.6 / 578.0 / 577.6 | 640.3 / 662.3 / 658.4 | - |
| pcbench__kitspace_BalthazarKeyboard3-keycaps | real | 0.9875 | 0.9843 | 0.9843 | 0.0018 | nnn | 560.2 / 572.8 / 571.6 | 662.8 / 655.5 / 647.4 | - |
| pcbench__karabas-nano_karabas-nano-revB | real | 0.9347 | 0.9364 | 0.9331 | 0.0016 | nnn | 577.3 / 578.9 / 577.8 | 673.9 / 676.1 / 673.2 | - |
| pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator | real | 0.9529 | 0.9529 | 0.9501 | 0.0016 | nnn | 473.9 / 399.0 / 443.3 | 638.0 / 560.7 / 604.5 | - |
| pcbench__OpenHardwareExG_Shield_OpenHardwareExG_Shield | real | 0.9686 | 0.9660 | 0.9660 | 0.0015 | nnn | 547.8 / 559.1 / 552.9 | 672.6 / 675.1 / 668.6 | - |

## What ran beside each run (CPUs 0-7,16-23; the job had 8-15,24-31)

No other tools/gpu-run job ran from 07:50:56 to 14:40:16 on 2026-10-22 (runs/referee/pcb-gpui/jobs_beside.py reads the job folders); other roles' cycle steps may have run short commands on the other CPUs, not recorded per minute here. No number above is changed for anything in this section: the floors come from all 3 runs.

## Notes

- dev-v2-rs2 real: 2.5 x SE = 0.004698, so the floor is the 0.005 minimum. pcbench__Aleste-520EX_aleste carries 96 percent of the variance; with no spread on it the SE would be 0.000377. One run against the mean of the 3 runs has SE 0.001534 (informational; the floor uses the two-single-run SE).
- dev-v2-rs2 machine load (5-minute average at the start and end of each run; the job had 16 pinned CPUs): run 1 0.45 to 1.62; run 2 1.5 to 2.11; run 3 2.11 to 2.66. Censored rows (killed at the wall cap): 0; rows at or over 600 s: 0. No run is dropped for load. This line used only those two 5-minute values per run. Per board, the 1-minute load at its start and at its end (cpu.json load_start[0], load_end[0]) was at most 16.67 / 7.67 / 8.76 in run 1 / 2 / 3, and 8 / 2 / 4 boards started or ended above 6.
- dev-v2-rs2 KiCad DRC report cap reached on 13 boards (boards per type in run 1: annular_width 1, lib_footprint_issues 6, silk_over_copper 8, silk_overlap 1, solder_mask_bridge 2, text_height 1); the same types in every run: yes. Unconnected, short, clearance or crossing types capped: none (so T1, T2 and the floors are not affected). Capped types counted as errors: annular_width, solder_mask_bridge on 3 boards, where T3 is a lower bound.
- Checks over the 3 runs: each run's rows give its stored summary aggregate through eval/compare.aggregate (n, mean_T2, clean_pass_rate, T0_failures, total_T1) and each board's T2 and clean status through eval/compare.board_value; canary gate flagged 87 of 87; T0 failures 0, shorts 0, error rows 0, censored 0, boards at or over 600 s 0, boards without cpu.json 0.
- E0: board folders with a kept KiCad DRC JSON: 0 of 168. The runs keep each board's routed file and tier vector (results.jsonl); the DRC JSON is not kept (the dev runner keeps none, pcb-9v24; not backfilled for these runs).
- Not in this report: the champion rows (bar), the reference rows under e11 and scoreboard/champions.json (written by pcb-d5az, not changed here); any candidate's verdict.
