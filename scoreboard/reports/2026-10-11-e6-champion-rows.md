# e6 bar of the champion fr-keepout@v21 and e6 reference rows (pcb-npg step 3, 2026-10-11)

Referee, evaluator e6 (release commit cce1b7c). Built by scoreboard/tools/rows_e6.py from stored rows: nothing was routed. This step holds no verdict on any version, no promote decision and no hidden-test run. fr-keepout@v21 (router f5d8428) is the champion by its e5 verdict (line_gain yes, scoreboard/reports/2026-10-10-fr-keepout-v21-e5.json) and the hidden test's yes (promote-fr-keepout-v21, not-worse).

## Bar: group means and clean counts

| suite, group | boards | bar = mean T2 of 3 runs | run means | noise floor | clean per run | clean in all 3 | noisy boards | T0 failures | error rows | shorts (worst run) |
|---|---|---|---|---|---|---|---|---|---|---|
| dev-v2, real | 56 | 0.95096 | 0.95237, 0.94965, 0.95086 | 0.005145 | 15, 17, 17 | 15 | 14 | 0 | 0 | 0 |
| dev-v1, real | 7 | 0.98287 | 0.98287, 0.98287, 0.98287 | 0.005 | 6, 6, 6 | 6 | 0 | 0 | 0 | 0 |
| dev-v1, synthetic | 90 | 1.00000 | 1.00000, 1.00000, 1.00000 | 0.005 | 90, 90, 90 | 90 | 0 | 0 | 0 | 0 |

Noisy boards on dev-v2 (scoreboard/noise/e6-dev-v2.json): pcbench__4_digit_hex_display_4_digit_display, pcbench__NRC2016_usb_sio, pcbench__OpenHardwareExG_Shield_OpenHardwareExG_Shield, pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator, pcbench__ThinkerShield_ThinkerShield, pcbench__cat-trainer_teensy_base_pcb, pcbench__deskbot_breakout, pcbench__hm-mod-rpi-rtc_hm-mod-rpi-rtc, pcbench__karabas-nano_karabas-nano-revB, pcbench__kitspace_120-channel-test-board, pcbench__kitspace_BalthazarKeyboard3-keycaps, pcbench__kitspace_dropbot-front-panel, pcbench__srambo_1_srambo_1, pcbench__wavegen_waveform-generator.

Beside, another procedure and another evaluator, shown and not compared: fr-keepout@v21's published e5 rows (ONE e5 run; scoreboard/baselines/fr-keepout@v21-e5-<suite>.json) have dev-v2 real mean T2 0.95294 and dev-v1 real 0.98287; its e5 verdict (scoreboard/reports/2026-10-10-fr-keepout-v21-e5.json) read that run plus one re-run of the boards that changed.

## Notes that go with the bar

- pcbench__prog-cc-100mA_prog-cc-100mA (T2 by run [0.984848, 0.984848, 0.984848], T3 by run [2, 2, 2], clean in 0 of 3): known scorer defect, kept: the released scorer (e5, e6) ignores a pad's drill offset and reports a false eval_net_mismatch on this board (pcb-t83, pcb-vzyj; request 'Pad model with drill offset' open in comms/rfc/). The bar keeps the released scorer's rows; the defect is on both sides of any e6 comparison (lead PLAN c20261011-050054). If a release takes the pad model, the bar is published again under that release.
- a load window lies inside aa2's dev-v2 run (scoreboard/noise/e6-dev-v2.json load_window; pcb-y6d): a cost of the load is neither shown nor ruled out; aa2 stays in the floor and in the bar (lead REVIEW c20261010-163057; the human's 'accepted' of 2026-10-10 17:23 leaves that default).

## Reference: plain Freerouting 2.4.1, e6 re-score of its e5 run (no run under e6)

| suite, group | boards | mean T2 under e6 | clean | T0 failures | shorts | e5 rows: mean T2 | e5 clean | rows changed by the re-score |
|---|---|---|---|---|---|---|---|---|
| dev-v2, real | 56 | 0.88918 | 10 | 0 | 15 on 2 boards | 0.87260 | 10 | 1 |
| dev-v1, real | 7 | 0.89949 | 4 | 0 | 0 on 0 boards | 0.89949 | 4 | 0 |
| dev-v1, synthetic | 90 | 0.98981 | 83 | 0 | 0 on 0 boards | 0.98981 | 83 | 0 |
- dev-v2 pcbench__Horticulture_Light_EQ_3-Band_3_channel_led_driver_rev0.4: e5 row 'DRCError: legal-completion pruning did not converge' (T2 counted 0); under e6 T2 0.92814, shorts 0, T3 145, prune rounds 32, error None.
- dev-v2: the reference is ahead of the bar on 1 boards ['pcbench__kitspace_PSLab'] and behind on 22 (rule: difference above max(0.03, 3 x the champion's spread); one run against a 3-run mean: a lead, not a verdict).
- dev-v1: the reference is ahead of the bar on 0 boards  and behind on 10 (rule: difference above max(0.03, 3 x the champion's spread); one run against a 3-run mean: a lead, not a verdict).

## Time cap and DRC report cap

- dev-v2, champion: boards at or over 300 s per run [0, 0, 0], censored 0; kicad-cli's cap (199 per type, 499 for clearance) reached on 13 boards {'lib_footprint_issues': 6, 'silk_over_copper': 8, 'silk_overlap': 1, 'solder_mask_bridge': 2, 'text_height': 1}; T3 is a lower bound on 2 ['pcbench__badge2016_Badge_init', 'pcbench__karabas-nano_karabas-nano-revB']; unconnected, short, clearance or crossing capped: none.
- dev-v1, champion: boards at or over 300 s per run [0, 0, 0], censored 0; kicad-cli's cap (199 per type, 499 for clearance) reached on 1 boards {'lib_footprint_issues': 1}; T3 is a lower bound on 0 ; unconnected, short, clearance or crossing capped: none.

## Checks that passed before publishing

- Every champion run: evaluator e6 at cce1b7c, publish.status e6, canary gate complete, job record done with rc 0, router f5d8428, row count, eval.compare.aggregate of the rows equal to the stored aggregate.
- Bar rows equal scoreboard/noise/e6-<suite>.json board by board (T2 per run, mean, spread, clean).
- Group means recomputed from the three runs' rows equal the noise file's to 5 decimals: dev-v2 real 0.95096, dev-v1 real 0.98287, dev-v1 synthetic 1.00000.
- Reference: each re-scored pair has the e5 row's input and routed sha256; the re-score ran with a clean eval/ that differs from cce1b7c only in the placement scorer's files; rows equal to their e5 row: dev-v2 55 of 56, dev-v1 97 of 97; a row may differ only where e5 had an error row.

## Files

- scoreboard/baselines/fr-keepout-v21-e6-dev-v2.json, scoreboard/baselines/freerouting-2.4.1-e6-dev-v2.json
- scoreboard/baselines/fr-keepout-v21-e6-dev-v1.json, scoreboard/baselines/freerouting-2.4.1-e6-dev-v1.json
- scoreboard/champions.json: evaluator e6; dev-v2 and dev-v1 name fr-keepout@v21 with these files; the e5 block is under previous; smoke-v1 is not touched (fr-keepout@v16's e3 rows).
