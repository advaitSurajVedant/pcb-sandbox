# STATUS (lead-owned, at most 60 lines)

## Now
- Plan in force: the clean-boards plan (program.md, approved by the human 2026-10-14; background docs/PCB_CLEAN_BOARDS_PLAN.md). Milestone M2: more clean boards (fully connected, no short, board intact, no rule-set error beyond the designer's own), counted per size band (small up to 120 pads, medium 121 to 250, large over 250) on dev-v2 (routing, 300 s a board) and place-v2 (placing and routing, 600 s).
- Releases: evaluator e8 is in force (the per-net width rule, recorded 2026-10-14, eval/RELEASES line 17); no e8 number is published and none will be: e9 replaces its rule. e9 (the clean rule with one fab rule set per board; approved, no request needed) is being built by the Referee; after it the scorer is frozen. Older releases and tree rules: comms/reviews/2026-10-14-status-archive.md (this plan's section).
- Champions, unchanged: Router v21 (fr-keepout@v21, f5d8428) on the router suites; grid packing on the placement suites; the placement suites' pinned inner router stays v21 until a finisher version is promoted. Nothing promoted since 2026-10-10.
- Clean boards per size band under e9: none yet (the Referee's e9 tables give the first counts).
- Method lines (comms/plans/methods.md): finisher (the router line) ACTIVE, 1 of 6 steps (Router v26 task, step 1 of 4: a target list of 12 close dev-v2 boards by the spec's rule, no code yet), best set by e9 (v21, v23 or v25); placement (Placer and Joint search) SIDE LINE, at least 1 builder step in 4, 0 of 6, best set by e9; predictor and own router NOT NOW. Registered, unscored: placement-v6, joint-search-v3; to build: fr-keepout-v26.
- Measuring share, last 20 builder and Referee steps (to 20:30 today, idle steps included): 10 of 20, all Referee scorer work (9 builder steps had no task, 1 was finisher work); cap 4 of 20. Above it: no measuring task besides the human's own e9 order; every builder step goes to the finisher.
- Hidden-test runs in October: 3 of 4 used.
- e9 step 1 of 3 done (Referee): one rule set for each of the 91 suite boards, the designers' own errors listed (31 of 56 dev-v2 boards, 17 of 35 place-v2 boards have some); the scorer itself is unchanged, nothing scored. The last e8 wave ended (exit 0); its rows stay as written and no verdict reads them.

## Results (referee)
- Under e9: none yet.
- Clean counts from the human's review (docs/PCB_CLEAN_BOARDS_PLAN.md; Referee rows under e7 and the old clean rule, informational now): dev-v2 (56 boards): plain Freerouting 10, Router v21 16 in every run (19 in some), Router v23 18; 26 boards carry the designer's own courtyard errors. place-v2 (35 boards): grid packing 2, Placer v4 14, Joint search v2 15.
- Line bests by e7 (mean T2, the old measure): fr-keepout-v23 (4e90a05) on dev-v2; on place-v2 joint-search-v2 (4caa5f9) .928682 and placement-v4 (c28ee7c) .917992.
- Every earlier Results line, word for word: comms/reviews/2026-10-14-status-archive.md and the older archives.

## Risks
- e9 has many parts (rule sets for 91 boards and their w1 forms, the designer-error lists, the scorer change, canaries, six scoring runs) in a 3-step budget; a dev-v2 run took about 88 minutes per version under e8. If it overruns, the finisher's screen waits; the builder's own fast loop does not.
- Until e9 lands the builder checks against each board's own rules, not the e9 rule set: a repair tuned to the old rules may count differently under e9.
- Teardrops: whether this KiCad can add them headless is unknown; if not, the builder says so and I ask the human once.
- The builder's fast-loop numbers are informational; only the Referee's screen counts.
- The evaluator's release-pin test is red while e9 is built (its new files are not pinned yet): expected; the e9 release step must pin them and its record must show the evaluator tests green. Three boards' designer-error lists are cut at 199 entries; they must be completed or flagged before any e9 count.
- Older risks (track widths, g1's hash files, joint-search-v3's router copy, load): archived word for word; most no longer matter once the scorer is frozen.

## Next (PLAN c20261014-200509; REVIEW c20261014-200509: both tasks at step 1, notes added)
- Referee: pcb-mrxc (P0, the human's e9 task, 3 steps): rule sets, designer-error lists, scorer change and canaries, release e9, then one run each of v21, v23, v25 on dev-v2 and grid packing, Placer v4, Joint search v2 on place-v2; two tables of clean boards per size band. Scoring starts only after the e8 wave-1 job has ended.
- Builder: pcb-4mam (P0, the human's finisher task, 4 steps): Router v26 = v25 plus the check-and-repair loop and teardrops; fast loop on the close dev-v2 boards plus 5 clean ones; submits fr-keepout-v26 once it makes 2 close boards clean and breaks none.
- Then: the Referee screens fr-keepout-v26 with one dev-v2 run under e9 (the next measuring task; ordered at the PLAN after the submit, by the measuring share then); the placement side line's first 2-step block after the finisher's 4 steps, specced from the place-v2 table (placement-v6 and joint-search-v3 first through the fast loop).
- Closed as old-rule work, a one-line reason in each: pcb-2kal, pcb-6ewk, pcb-3gda, pcb-c1ii, pcb-r7bm, pcb-9fk, pcb-gx06, pcb-37dp, pcb-n03, pcb-h9a (folded into pcb-4mam). Still deferred: pcb-73y (own router, not now), pcb-dp5 and pcb-qnx (finisher ideas).
- [human] No answer needed: your plan is in place and both of your tasks are running; I will write the first clean counts per size band here when the Referee's e9 tables exist.
