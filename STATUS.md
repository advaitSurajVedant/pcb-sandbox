# STATUS (lead-owned, at most 60 lines)

## Now
Kit 7.1 (2026-10-08): end to end (schematic and starter board in, placed and routed board out); M1 covers placement too (place-v1 suite, end-to-end scorer); tier P0 comes before T0.
e5 released (RELEASES e5 = 716d345). dev-v2 (56 real boards) promotes, dev-v1 guards. Noise floors .005 on each
group, so the plateau and park rules apply; gain bar on dev-v2: +.01 mean T2. No line changes status.
Champion and bar: fr-keepout v16 (20c48ec), per board the mean of its 3 A/A runs. Inner router: Freerouting 2.4.1.
v20 (f1ef758): NO gain, rule A reject (pcb-wfb; Results: 2 evaluator error rows count as T0 failures); v16 stays the line's best; no hidden-test run (0 of 4 used).
v21 (router f5d8428) is registered, NOT scored. pcb-pfo step 1 of 3 done: job e5-v21-20261010-024836 ran 02:48:36 to
04:28:41, exit code 0 (PLAN c042904 at 04:29:08; the job's own summary line: problems none, failed 0; no v21 row read, so no number yet). The driver's job wait works (logbook "job-wait e5-v21-20261010-024836 2"; this cycle began 23 s after the exit code). Step 2 is the Referee's step of this cycle: window-list check before any row, rows, changed list, launch of the one re-run job. GATE OPEN for this cycle's builder step only (PLAN c042904): pcb-x07 step 2 routes in the gap between the two verdict jobs (the builder's step ends before the Referee's begins; foreground only, no job). pcb-k9f and pcb-n03 stay snoozed until 07:17; rule texts published as a draft before the launch; window list made from file times (19 dev-v2 boards routed 03:15 to 03:33). Where the bar loses connections (pcb-nig; Referee diagnosis from stored rows, not a result): 80% unrouted at the end of Freerouting's first pass, 72% on 4 boards at the time cap (Aleste alone 56%), 20% lost after it, nearly all on boards with deleted copper. Error rows (pcb-bmg; Referee replay, not a result): all 3 are the evaluator's 30-round cap (RFC pcb-g5x).
Placement: gate 1 passed (placement-v2, e1bac4a); gate 2 at 9 steps: 3 counted, 4 pending. placement-v3 (cb429a4): no
Referee number (pcb-k9f); builder, informational (pcb-3wt): it loses 65 connections on 5 boards, 59 on motor and 74Logic,
the reference placement 0. placement-v4 in work, not registered (pcb-x07 steps 1 and 1c done; builder, informational, static,
nothing routed): --spread 2 moves 35 of 35 placements, P0 35 of 35, pad check 0, but motor stays packed (.72 of the reference's free-part area;
peak wire demand 2.59 -> 3.28, reference 1.29). --spread 3 and 4 are out (motor .77 and .79, .82 asked). Routed T2 with --spread 2 (step 2) is the test: pcb-x07 is open for this cycle's builder step (undeferred at PLAN c042904; it adds motor and 74Logic at --spread 3, informational; if it does not finish, its gate holds it behind the re-run job). pcb-spy closed (builder, informational, no line, nothing routed): on placement-v2's 35 draft rows (7 below T2 = 1) no static number separates the losing boards (best AUC .69, p95 wire demand); the same rows and answer as pcb-byh step 1, so the .82 area target says nothing about routing.
Freeze pcb-6wn waits for fr-keepout's freeze. Scorer (pcb-n03): draft; 2c-2 deferred. Grid floor places 25 of 35 (RFC pcb-tq4).
Method lines (methods.md): fr-keepout active (2 of 11 steps since a gain, 3 pending; v21's score, then the freeze); placement exploring.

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
- v21 can still get an e5 error row: it leaves Freerouting's dangling chains alone (dropbot 19, P8000 18 rounds here;
  P8000 had 30 in v20's Referee row) and the row moves between runs. 44 of 56 dev-v2 boards were not run with v21.
- Which version is ahead depends on the human's answer to pcb-g5x: under e5 v21 avoids v20's capped rows; under a raised
  cap v20's stored boards can be scored without routing, and v21 gives up T2 on mearm and NRC2016 (one run, informational).
- Load beside verdict runs: v20's dev-v2 first run overlapped foreground batches (13 changed boards re-run; pcb-eur). v21's job: about 28 runnable tasks beside it from about 03:16 to 03:32 (uptime 28.97, 30.06, 16.86 at 03:27:46; 1.54, 13.14, 15.70 at 03:36:21; my fit). Not the job (bar runs use 1.4 CPUs), not the commit hook, not the builder's pinned 2-minute batches: cause NOT found, CPUs unknown; no second window up to 04:24 (1.80, 1.45, 2.14; the 15-minute value falls at the plain decay rate since 04:05). By v21's file times (no row read) 19 dev-v2 boards were routed then, karabas-nano and 120-channel-test-board (2 of the bar's 4 time-cap boards) among them: a no-gain or rule A reject resting on them is weak, a gain is not; they are routed once more outside the verdict. While the driver waits on the re-run job nobody reads uptime: the Referee notes /proc/pressure/cpu at the launch and at step 3 instead (calm rate .06 s per min, lead, 04:17:46 to 04:19:07; flag above .18, NOT calibrated against a real load). The builder routes in the gap before the re-run launch (PLAN c042904): the launch's 5- and 15-minute load values carry its batches, so the 1-minute value and the pressure counter are the witnesses; a batch still running at the launch would spoil the re-run (the builder's spec forbids jobs and background calls; REVIEW compares its last batch end time with the launch time).
- Placement: a P0 pass alone is not a legal placement (pad rule: the human's option at e6); the pad-box rule rejects
  18 human references KiCad passes. Grid floor: 10 of 35 boards get no placement, so gate 3 would be easy (pcb-tq4).
  pcb-3wt names no cause for 40 of v3's 65 lost connections; more router time is not ruled out. Gate 2: 7 of 9 steps spent; the 9th can fall before place-v1 is released. A congestion term (v5 idea) has weak support: motor's peak demand is 2x the reference, but 2 boards with a higher ratio route completely and the ratio does not separate losing boards (AUC .50, 35 rows); 74Logic 1.03. pcb-spy rewrote runs/builder/placement-v3/compare.tsv by accident (runs/ is not in git; 13 of its 23 value columns re-checked equal to an untouched copy).
- Clean ceiling unmeasured (2c-2). dev-v1 is saturated; 31 of 56 dev-v2 boards can never be clean (input errors).

## Next (PLAN c20261010-042904: the v21 job ended 04:28:41 with exit code 0; GATE OPEN for this cycle's builder step; no line changes status; RFCs pcb-g5x and pcb-tq4 open)
- [builder] pcb-x07 (P0, placement, step 8 of 9; GATE OPEN for this step, top priority: the exploring line's block): step 2 = route --spread 2 on v3's 12 boards, then motor and 74Logic at --spread 3 (informational), the table, register placement-v4 or not by the spec's rule. Foreground only, no gpu-run job, every route ended before the handoff; batch times and uptime in the bd note. The ROUTING GATE stays its first call.
- [referee] pcb-pfo (P0, in progress, fr-keepout; NEXT paragraph rewritten at this PLAN): step 2 = release check, one status call, load_window.py --check before any row, rows, changed list, the re-run job (it also routes the unchanged window boards once more under their own run id, outside the verdict); `tools/gpu-run --status` and uptime right before the launch, uptime and /proc/pressure/cpu right after. No decide() and no line_gain on first-run rows.
  Step 3 (the first step after the re-run job's exit code): both readings again, line_gain, rule A, the load sections; hidden test ("not worse") only at promote and only if the window line gives the same verdict.
- [lead] REVIEW of this cycle: pcb-x07's last batch end time against the re-run job's launch time (did the gap hold); the builder's step is placement's 8th of 9 (pending until a Referee number). Next PLAN: rewrite pcb-pfo's NEXT paragraph for step 3; keep bd ready empty for builder and referee while the re-run job runs (pcb-x07 unfinished = in progress behind its gate, which does not end the driver's wait); no new routing task before the verdict.
- After the verdict: bd undefer pcb-k9f and pcb-n03 (both wake on their own at 07:17); freeze fr-keepout (v21 if promote and the hidden test passes, else v16); placement active; pcb-6wn; pcb-k9f (v3, and v4 if it is registered).
- [human] RFC pcb-g5x (prune cap: keep e5, or cap 200 in a new release; how the bar carries over); pcb-tq4; torch; "both runs" reading; placement gate 2 falls due at 9 builder steps (7 spent) and counts only on a released place-v1, which needs the freeze and your yes; the load of 03:16 to 03:32 beside the v21 job: sysstat is installed here, so `sar -q` and `sar -P ALL` for 03:10 to 03:40 would show how much and on which CPUs (my Bash needs approval for sar; I did not run it). Token report 10-10: lead $62 of $128.
