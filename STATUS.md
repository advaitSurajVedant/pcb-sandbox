# STATUS (lead-owned, at most 60 lines)

## Now
Kit 7.1 (2026-10-08): end to end (schematic and starter board in, placed and routed board out); M1 covers placement too (place-v1 suite, end-to-end scorer); tier P0 comes before T0.
e5 released (RELEASES e5 = 716d345). dev-v2 (56 real boards) promotes, dev-v1 guards. Noise floors .005 on each
group, so the plateau and park rules apply; gain bar on dev-v2: +.01 mean T2. No line changes status.
Champion and bar: fr-keepout v16 (20c48ec), per board the mean of its 3 A/A runs. Inner router: Freerouting 2.4.1.
v20 (f1ef758): NO gain, rule A reject (pcb-wfb; Results: 2 evaluator error rows count as T0 failures); v16 stays the line's best; no hidden-test run (0 of 4 used).
v21 (router f5d8428) is registered, NO verdict yet. pcb-pfo step 2 of 3 done (Referee, c042904): the first-run job ran 02:48:36 to
04:28:41, exit code 0; window list re-checked before any row (same: 19 dev-v2 boards routed 03:15 to 03:33); first-run rows published, no decide(), no line_gain. First run only, NOT a result (Referee): dev-v2 real mean T2 .9529 where the bar has .9302, T0 failures 0, T1 0, no error row; 15 of 153 boards changed (14 on dev-v2), all 15 above the bar. The one re-run job e5-v21-rr-20261010-044913 ran 04:49:13 to 05:24:50, exit code 0 (PLAN c052548, job record only, no row opened: 3 runs, rc 0, none censored: the 15 changed boards, then the 12 unchanged window boards under their own run id, outside the verdict); CPU pressure beside it .056 s per min (calm .06; lead's reading 05:25:55, before the builder's step). Step 3, the verdict, is this cycle's Referee step. The gap between the two jobs held: the builder routed 04:35:12 to 04:45:45, 3.5 min before the launch. The driver's job wait works (logbook "job-wait"). pcb-k9f and pcb-n03 stay snoozed until 07:17. Where the bar loses connections (pcb-nig; Referee diagnosis from stored rows, not a result): 80% unrouted at the end of Freerouting's first pass, 72% on 4 boards at the time cap (Aleste alone 56%), 20% lost after it, nearly all on boards with deleted copper. Error rows (pcb-bmg; Referee replay, not a result): all 3 are the evaluator's 30-round cap (RFC pcb-g5x).
Placement: gate 1 passed (placement-v2, e1bac4a); gate 2 at 9 steps: 6 counted, 2 pending, so 8 spent. placement-v3 (cb429a4): no
Referee number (pcb-k9f); builder, informational (pcb-3wt): it loses 65 connections on 5 boards, 59 on motor and 74Logic,
the reference placement 0. placement-v4 (placer option --spread 2) is NOT registered; pcb-x07 closed (builder, informational, ONE run per cell,
v19 300 s, v3's 12 boards). T2 v3 -> v4: motor .826 -> .928, 74Logic .944 -> .993, 1-Wire .9375 -> .979, a123 .988 -> .994, rgb-led .985 same, but RX5808 1.0 -> .990,
and a board at 1.0 that loses T2 blocks the registration (the spec's rule). T3 worse on 4 boards, better on 2; T0 ok, T1 0 everywhere. --spread 3 (2 boards): motor .985, 74Logic .996, but a pad conflict on RX5808. So spreading helps the two packed boards and costs one control board in one run. RX5808's lost connection (PLAN c052548, stored logs): 1 on net GNDA, left unrouted when Freerouting's first pass ended after 11 s, no time cap; v3's pass ended with 0. Placement or run-to-run variation: not known, pcb-mk6 repeats the routes. The option stays off. pcb-spy closed (builder, informational, no line, nothing routed): on placement-v2's 35 draft rows (7 below T2 = 1) no static number separates the losing boards (best AUC .69, p95 wire demand); the same rows and answer as pcb-byh step 1, so the .82 area target says nothing about routing.
Freeze pcb-6wn waits for fr-keepout's freeze. Scorer (pcb-n03): draft; 2c-2 deferred. Grid floor places 25 of 35 (RFC pcb-tq4).
Method lines (methods.md): fr-keepout active (2 of 11 steps since a gain, 3 pending; v21's verdict, then the freeze); placement exploring (gate 2: 8 of 9 steps spent).

## Results (referee)
e5 (release commit 55827e7), scoreboard/reports/2026-10-10-e5-champion-rows.md and 2026-10-09-e5-noise-floor.md:
- Bar, champion v16 (mean of 3 A/A runs): dev-v2 real (56) mean T2 .9302 (runs .9308 / .9294 / .9305), clean
  12 / 13 / 13, in all 3 runs 12; dev-v1 real (7) .9233, clean 5; dev-v1 synthetic (90) .9995, clean in all 3
  runs 89. T0 failures 0, shorts 0, error rows 0, 0 censored, no board at 300 s, canaries 20 of 20 per run.
- v20 (f1ef758) against the bar, first run plus one re-run of the 13 changed boards (2026-10-10-fr-keepout-v20-e5.md):
  line_gain NO, rule A REJECT. dev-v2 real mean T2 .9369 (+.0066; +.01 needed). In both runs: 3 boards clean that
  v16 never had clean, none unclean; 4 boards up by .10 or more, none down. 2 new T0 failures, both error rows
  "pruning did not converge", each in one run (NRC2016_usb_sio run 1, 4_digit_hex_display run 2; their other runs
  score .8795 and .9630); a new T0 failure is never a gain. Clean in every run 16 against 12. No short in a scored row. Guard
  holds (real .9836 against .9233, synthetic +.0005). Slower: 12 of 56 dev-v2 boards tie through T3 and lose on time.
- Reference, plain Freerouting 2.4.1, ONE run: dev-v2 real .8726, clean 10 of 56, 15 shorts on 2 boards, 1 T0
  failure (an error row, pcb-bmg); dev-v1 real .8995, clean 4 of 7; synthetic .9898, clean 83 of 90.
- Plain Freerouting 2.5.0, 2 runs on dev-v2 (2026-10-10-freerouting-2.5.0-e5.md): NOT better than 2.4.1: mean T2
  .8459 against .8726 (paired 95% -.062 to +.018); 10 boards up, 24 down; clean 5 and 5 against 10; shorts 0 against 15.
- Noise floors .005 each (SE: dev-v2 real .001667, dev-v1 real 0, synthetic .000648). Noisy boards: 16 of 56 on
  dev-v2 (largest spread dropbot-front-panel .0522), 1 of 97 on dev-v1. DRC report cap reached on 13 dev-v2 boards.
Draft placement scorer (e6 material), informational, in no release:
- Gate 1 run (scoreboard/reports/2026-10-09-place-v1-placement-v2-draft.md): placement-v2 (e1bac4a), place-v1
  35 boards, inner router v19 (6263c98, 300 s, seed 0): P0 fails 0, T0 fails 0, T1 0 on 35, pad conflicts 0, mean
  T2 .9878, T2 = 1 on 28, T3 = 0 on 20, clean 17 of 35, 0 censored. Grid packer alone: 25 of 35 fit.
- Step 1b (scoreboard/reports/2026-10-09-place-p0-calibration.md): 139 references, 59 pass; all 36 place-v1 pass.

## Risks
- v21 can still get an e5 error row in the re-run: it leaves Freerouting's dangling chains alone (dropbot 19, P8000 18 rounds here;
  P8000 had 30 in v20's Referee row) and the row moves between runs. Its first run has none on 56 + 97 boards (Referee). The first-run mean is no verdict.
- Which version is ahead depends on the human's answer to pcb-g5x: under e5 v21 avoids v20's capped rows; under a raised
  cap v20's stored boards can be scored without routing, and v21 gives up T2 on mearm and NRC2016 (one run, informational).
- Load beside verdict runs: v20's dev-v2 first run overlapped foreground batches (13 changed boards re-run; pcb-eur). v21's job: about 28 runnable tasks beside it from about 03:16 to 03:32 (uptime 28.97, 30.06, 16.86 at 03:27:46; 1.54, 13.14, 15.70 at 03:36:21; my fit). Not the job (bar runs use 1.4 CPUs), not the commit hook, not the builder's pinned 2-minute batches: cause NOT found, CPUs unknown; no second window up to 04:24 (1.80, 1.45, 2.14; the 15-minute value falls at the plain decay rate since 04:05). By v21's file times (no row read) 19 dev-v2 boards were routed then, karabas-nano and 120-channel-test-board (2 of the bar's 4 time-cap boards) among them: a no-gain or rule A reject resting on them is weak, a gain is not; they are routed once more outside the verdict. While the driver waits on the re-run job nobody reads uptime: the Referee notes /proc/pressure/cpu at the launch and at step 3 instead (calm rate .06 s per min, lead, 04:17:46 to 04:19:07; flag above .18, NOT calibrated against a real load). The builder routed in the gap before the re-run launch (04:35:12 to 04:45:45; launch 04:49:13; no builder file is newer than the launch): the launch's 5- and 15-minute values (1.76, 2.16) carry its batches, the 1-minute value was .83; pressure total at the launch 13292784186.
- Placement: a P0 pass alone is not a legal placement (pad rule: the human's option at e6); the pad-box rule rejects
  18 human references KiCad passes. Grid floor: 10 of 35 boards get no placement, so gate 3 would be easy (pcb-tq4).
  pcb-3wt names no cause for 40 of v3's 65 lost connections; more router time is not ruled out. Gate 2: 8 of 9 steps spent; the 9th can fall before place-v1 is released. placement-v4's table is one run per cell, motor and 74Logic near the time cap: its gains are leads, and RX5808's loss (1 connection by the fraction) has no cause yet. A congestion term (v5 idea) has weak support: motor's peak demand is 2x the reference, but 2 boards with a higher ratio route completely and the ratio does not separate losing boards (AUC .50, 35 rows); 74Logic 1.03. pcb-spy rewrote runs/builder/placement-v3/compare.tsv by accident (runs/ is not in git; 13 of its 23 value columns re-checked equal to an untouched copy).
- Clean ceiling unmeasured (2c-2). dev-v1 is saturated; 31 of 56 dev-v2 boards can never be clean (input errors).

## Next (PLAN c20261010-052548: the re-run job ended 05:24:50, exit code 0; the verdict is this cycle's Referee step; no line changes status; RFCs pcb-g5x and pcb-tq4 open)
- [builder] pcb-mk6 (P0, measurement, no line): 2 more routes each of placement-v3 and of the --spread 2 placements on the 12 boards (copies under runs/builder/placement-rep, pcb-x07's command, foreground, about 26 min in 8 calls); tables rep_table.tsv and rep_fr1.tsv, readings fixed in the spec before the runs. It routes after the re-run job's end and before the Referee's step. No registration.
- [referee] pcb-pfo (P0, in progress, fr-keepout), step 3 = the verdict: status once, uptime and pressure, verdict_rerun.py set up for v21 and checked against v20's stored verdict before any re-run row is opened, then line_gain and rule A once, report .md and .json. The load line uses the lead's reading of 05:25:55, since the builder routes after it.
  Promote: the Referee creates the hidden-test task ("not worse") unless the load caveat applies; champions.json stays. Out of calls: no partial verdict.
- [lead] REVIEW: recompute the verdict's totals from the rows, KiCad DRC as second witness, deleted_own; count pcb-3yu's 3 steps at the verdict; pcb-mk6 counts for no line.
- [lead] next PLAN, after the verdict: freeze fr-keepout (v21 if promote and the hidden test says yes, else v16), placement active, joint-search exploring; bd undefer pcb-k9f and pcb-n03 (not beside a hidden-test job); pcb-6wn. Placement's 9th step from pcb-mk6's tables: register --spread 2 if RX5808's loss is run-to-run variation and motor's and 74Logic's gains hold in every run, else look at the GNDA pads.
- [human] RFC pcb-g5x (prune cap: keep e5, or cap 200 in a new release; how the bar carries over); pcb-tq4; torch; "both runs" reading; placement gate 2 falls due at 9 builder steps (8 spent) and counts only on a released place-v1, which needs the freeze and your yes; the load of 03:16 to 03:32 beside the v21 job: `sar -q` and `sar -P ALL` for 03:10 to 03:40 would show how much and on which CPUs (my Bash needs approval for sar). Token report 10-10: lead $62 of $128.
