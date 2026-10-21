# STATUS (lead-owned, at most 60 lines)

## Now
- Plan in force: the structure-first plan (program.md, approved 2026-10-21; docs/PCB_STRUCTURE_FIRST_PLAN.md), on the clean-boards plan (2026-10-14) and provisional champions (2026-10-16). First clean boards (fully connected, no short, board intact, no rule-set error beyond the designer's own) per size band (small up to 120 pads, medium 121-250, large over 250); then the structure score (open spaces, wires side by side, wasted gaps, via spots, bundle breaks, each as a ratio to the designer's board), for unfinished boards too. Milestone M2: more clean boards on dev-v2 (routing) and place-v2 (placing and routing).
- PLAN c20261021-145342-c1 (ledger comms/plans/methods.md): counts restart at 0. bundle routing (router line, fr-keepout) ACTIVE, protected 6 builder steps: pcb-bcw0, our own finishing step with bundle moves, first on v34's stored 600 s routes of the close 4 (builder numbers, informational: mppt-2420 1, pwm-2420 5, BalthazarKeyboard3 9, OpenHardwareExG 14 opens); candidate fr-keepout-v37. Step 1 done (REVIEW c20261021-145342-c1, builder numbers, informational, stored 600 s routes): the finisher cut opens on BalthazarKeyboard3 9 to 6 and OpenHardwareExG 14 to 10, found no path on mppt-2420 (1) or pwm-2420 (5), DRC errors not worse; line 1 of 6 protected steps. grouping model EXPLORING (restarted), protected 8 (first 2 data): pcb-ldt0, its first block while pcb-bcw0's job runs. placement PARKED (its program.md line is unchanged); fr-time600, fr-v250, fr-regions and pin-rows stay parked. WAITING FOR OWNER removed: answered.
- Closed this PLAN as superseded or old-plan: pcb-73y (own residual router, now pcb-bcw0), pcb-eun4 (labels, now pcb-ldt0), pcb-h325, pcb-662x, pcb-342p, pcb-nbpp, pcb-ltto, pcb-dp5, pcb-qnx. Old ledger table: comms/plans/methods-table-before-2026-10-21.md; old STATUS word for word: comms/reviews/2026-10-21-status-archive.md.
- Releases: the owner set eval/VERSION = e10 (6be720d5): 600 s a board on dev-v2 and the designers' wide widths in both suites' rule sets; the hidden test stays at 300 s, no widths. The Referee records it and runs ONE job, v34 on dev-v2 (the router line's bar), then js-v5 on place-v2 (pcb-u6kj). No e10 number yet; e9 numbers below stand until then. The structure score is the release after e10 (pcb-nc4l), with its check on stored runs first (program.md, Approved 2026-10-21).
- Open-space idea (owner, 10-20): answered (a) and (b) on 10-20; the 10-21 plan settles it: open spaces are one of the five structure numbers (pcb-nc4l).
- Champions: Router v34 provisional on dev-v2 (v21 confirmed beside it); joint-search-v5 provisional on place-v2 (grid packing beside it); placement's inner router = v34 through an opt-in pin spec (label pin34). November's first hidden run checks v34 vs v21 and js-v5 vs grid packing. Hidden-test runs in October: 4 of 4 used.
- Clean boards under e9 (Referee): dev-v2 v34 43 of 56 in all 3 runs (24 small, 13 medium, 6 large); not clean in every v34 run: 11 large, hm-mod-rpi-rtc, mearm-base. place-v2 (pin v34) js-v5 21 of 35 in all 3 runs (11/9/1).
- Measuring share, last 20 builder and Referee steps: 5 of 20 at the last count (REVIEW c20261020-181053-c1), plus 1 this cycle (the Referee recorded e10 and launched its bar job); the structure score (pcb-nc4l) is next. No other measuring task is open.
- Jobs: Referee e10-v34-r1-20261021-151059 (v34 on dev-v2 under e10, 56 boards up to 600 s each; 1 board done at 15:12; hours). Builder: none.

## Results (referee)
- joint-search-v5 confirm under e9, place-v2, pin v34 (Referee pcb-3wlk, scoreboard/reports/e9-place-js5-confirm.md; 3 runs vs js-v4's one pin-v34 run): line_gain YES: clean in every run 21 (11/9/1) vs 19 (11/7/1), flips 0; gained WeatherSpot_Weather_station_unit, iCE40-IO (medium); lost 0; T0 0; T1 only NavigationThing on both sides; mean T2 .952882 vs .951851.
- Router v34 confirm under e9, dev-v2 (Referee pcb-p9r8, scoreboard/reports/e9-dev-v34-confirm.md; 3 runs vs v30's 3): line_gain YES: clean in every run 43 (24/13/6) vs 37 (22/9/6); gained 4_digit_hex_display, NRC2016_usb_sio, srambo_1, ThinkerShield (medium), cat-trainer, deskbot (small); lost 0; T0/T1 added 0; mean T2 .980091 vs .961033. Per run 44/44/43 vs 40/39/39.
- Hidden test, Router v25 vs champion v21 (Referee pcb-981x, 209 hidden boards, clean rule h3): YES, "not worse"; clean 120 vs 115, T0/T1 6 vs 6 (recorded only).
- Every earlier Results line word for word: comms/reviews/2026-10-21-status-archive.md and the older archives.

## Risks
- The hidden test scores by the clean rule (h3) and asks for every connection of every net, so it reads stricter than the suites. A November no rolls the router line back to v21 and the placement pin with it.
- e10 changes two things at once (600 s and wide widths): v34's e10 row is the bar for both; boards lost to widths hide part of the time gain. The narrowest-piece rule skips nets the designer necked anywhere and 2 Aleste wildcard nets.
- Our own finisher may find no legal path where Freerouting found none (the owner's stated cost): the grid rip-up tried 1-2 nets on the close 4 at 600 s and kept 0. Step 1 found none on mppt-2420 and pwm-2420 (their opens need room made: step 2's bundle moves). Freerouting's output moves run to run (BalthazarKeyboard3 9 vs 6, OpenHardwareExG 13-15 opens), so a one-run fast loop is weak evidence; read each ON log for the finisher's own line before ruling.
- The structure check needs a stored "before the finishing pass" stage; if the runs keep none, it waits for the builder's finisher rows (informational). If the answer is no, the lead proposes new weights to the owner, not a drop.
- Grouping model: even the designers' own bundles held only 23% of the open connections (pcb-hy3q); under this plan it is judged by structure first. Its labels must come from copper the model never sees.
- Jobs: background runs die when a step ends; a job call chained after another command runs sandboxed and dies; the job tool runs only committed scripts under router/ or eval/, one job per role; builder work beside the Referee's job pins itself to CPUs 0-7,16-23.
- The Referee's full eval and scoreboard test run of this cycle stopped at 33% when its session ended (log 20261021-150824-uv-4): no result; its next step reruns it before publishing e10 rows.
- The rule sets are stricter than many designers built to (their own copper reads clean on 10 of 91 suite boards, all small).
- Cost (REVIEW c20261021-145342-c1, last day): $41.10 list price over 55 sessions; lead 26 sessions $24.70, Referee 14 $12.36 (the e10 release took 3 Referee steps, $8.58), builder 13 $3.02.

## Next (PLAN c20261021-151440-c1)
- Builder step 2 (now): pcb-bcw0 bundle moves where step 1 found no path (mppt, pwm), open spaces measured, and the finisher wired into v34 as an opt-in switch (committed; PART 3 first if only one part fits).
- Builder step 3: pcb-bcw0 launches ONE job (4 targets + 5 clean large, 600 s, e10 rule files) and defers itself.
- Builder steps 4-5: pcb-ldt0 block 1, data from the designers' copper (bundles, via spots, lane order; split; baselines).
- Builder step 6: pcb-bcw0's read; fr-keepout-v37 registered if it fixes a target or improves the structure there and breaks none of the 5 clean; then the lead's plateau read (no park before step 6).
- Referee (now): pcb-nc4l steps 1-2 while the e10 job runs (pcb-u6kj deferred this PLAN so the steps aren't spent polling); its code under scoreboard/, not eval/, until its release (step 3), or the e10 tree guard blocks the js-v5 launch.
- REVIEW: when the e10 job ends, undefer pcb-u6kj (in_progress): tests rerun, e10 v34 rows + bar published, then js-v5. If pcb-nc4l is mid-step, its current step finishes first.
- REVIEW: when e10 rows land, Results per band and the bar in the ledger; pcb-bcw0's OFF side becomes the Referee's v34 e10 rows.
- When pcb-bcw0 defers itself, the lead checks pcb-ldt0 got claimed; after its block, undefer pcb-bcw0 with in_progress.
- A version of fr-keepout gets a Referee screen task (one dev-v2 run under e10 vs v34's) the PLAN after it is registered.
- Placement stays parked; its share (1 builder step in 4, blocks of 2) returns when it reopens. Never idle: if every line parks, take up the owner's newest unbudgeted idea.
- Deferred: none left.
