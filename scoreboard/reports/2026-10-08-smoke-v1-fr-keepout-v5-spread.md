# Report: fr-keepout run-to-run spread on kit-dev-coldfire and video (2026-10-08, pcb-6sh)

**Label: fr-keepout v6 code (router commit c2bf1ad; code 6a9af45). Informational: this ran on the HEAD eval/ tree, not
the e1 release.** The absolute scores do not count. The result is the spread.

| | |
|---|---|
| spec | runs/referee/fr-keepout-v5-seeds.json (sha256 d05734de...): copy of router/candidates/fr-keepout.json v6, id fr-keepout-v5-seeds, seeds [0,1,2,3,4], router_commit c2bf1ad |
| run | `tools/gpu-run v5-seeds uv run python eval/run_suite.py runs/referee/fr-keepout-v5-seeds.json smoke --boards kit-dev-coldfire,video`, job v5-seeds-20261008-014937, 01:49 to 02:27, exit 0 |
| results | runs/eval/fr-keepout-v5-seeds/smoke/results.jsonl (sha256 6eb6decf...), 10 rows; summary scoreboard/reports/2026-10-08-smoke-v1-fr-keepout-v5-spread.json (runs/referee/spread_summary.py) |
| conditions | smoke-v1 boards, 300 s/board, Freerouting job_timeout 203 s, threads 1, no_fanout true; AMD Ryzen 9 7950X, 32 threads |
| load (uptime 1/5/15 min) | launch 0.10/0.29/0.82; 01:58 1.72/1.56/1.23; 02:05 1.49/1.46/1.30; 02:14 1.23/1.42/1.33; 02:24 1.35/1.32/1.32. No other gpu-run job in the window. Low load on a 32-thread machine. |

## v6 = v5 on these boards

All copper layers on both boards are typed signal (F.Cu, In1.Cu, In2.Cu, B.Cu). Every row has power_layers_to_signal 0,
so the v6 change (pcb-xks) does nothing here, and the spread applies to v5 and v6 alike.

Mid-run code change: builder commit 4b9643e (02:04) edited router/fr_keepout/__main__.py during the job. The edit only
adds the info key `seed_inert: true` and changes no routing. coldfire s4 and all video rows ran with the edited file
(their candidate_info has the key). coldfire s4 equals s0 to s2 exactly, which supports this.

## Seeds are inert

router/fr_keepout records the seed but does not pass it to Freerouting, which runs `-de -do -mt 1
--router.job_timeout 203`. So the 5 "seeds" are 5 repeats of the same command on the same input (bead pcb-4ba; since
4b9643e, candidate_info records `seed_inert`). The spread below is repeat noise, not seed variation. Every run ends at
the Freerouting job_timeout: total runtime is 212.7 to 214.4 s against job_timeout 203 s, plus about 10 s of export,
import and DRC. Freerouting stops wherever its search is at that moment. The likely source of the noise is this
wall-clock cutoff. Java iteration order may add to it. Neither cause is confirmed.

## Per run

| board | seed | T0 | T1 | T2 | unconnected / required | T3 | legalize deletions | vias | wl_ratio | runtime s | job_timeout s | Freerouting final (score / unrouted / violations) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| kit-dev-coldfire | 0 | ok | 0 | 0.8933 | 57 / 534 | 0 | 0 | 252 | 0.788 | 213.7 | 203 | 909.79 / 48 / 4 |
| kit-dev-coldfire | 1 | ok | 0 | 0.8933 | 57 / 534 | 0 | 0 | 252 | 0.788 | 213.7 | 203 | 909.79 / 48 / 4 |
| kit-dev-coldfire | 2 | ok | 0 | 0.8933 | 57 / 534 | 0 | 0 | 252 | 0.788 | 213.8 | 203 | 909.79 / 48 / 4 |
| kit-dev-coldfire | 3 | ok | 0 | 0.8895 | 59 / 534 | 0 | 0 | 249 | 0.780 | 212.7 | 203 | 906.09 / 50 / 4 |
| kit-dev-coldfire | 4 | ok | 0 | 0.8933 | 57 / 534 | 0 | 0 | 252 | 0.788 | 213.7 | 203 | 909.79 / 48 / 4 |
| video | 0 | ok | 0 | 0.5933 | 593 / 1458 | 0 | 0 | 298 | 0.366 | 214.4 | 203 | 598.21 / 585 / 8 |
| video | 1 | ok | 0 | 0.5940 | 592 / 1458 | 0 | 0 | 300 | 0.359 | 214.1 | 203 | 599.58 / 583 / 8 |
| video | 2 | ok | 0 | 0.5919 | 595 / 1458 | 0 | 0 | 294 | 0.358 | 214.2 | 203 | 596.84 / 587 / 8 |
| video | 3 | ok | 0 | 0.5933 | 593 / 1458 | 0 | 0 | 298 | 0.366 | 214.2 | 203 | 598.21 / 585 / 8 |
| video | 4 | ok | 0 | 0.5953 | 590 / 1458 | 0 | 0 | 302 | 0.366 | 214.1 | 203 | 600.27 / 582 / 8 |

## Per board

| board | n | T2 min | T2 median | T2 max | range | range in connections | distinct Freerouting finals |
|---|---|---|---|---|---|---|---|
| kit-dev-coldfire | 5 | 0.8895 | 0.8933 | 0.8933 | 0.0037 | 2 of 534 | 2 (4 x 909.79, 1 x 906.09) |
| video | 5 | 0.5919 | 0.5933 | 0.5953 | 0.0034 | 5 of 1458 | 4 |

T0, T1, T3 and legalize deletions are identical on all 10 runs (ok, 0, 0, 0). Only T2, vias and wirelength vary.

The e1 v5 single-seed numbers (report 2026-10-08-smoke-v1-fr-keepout-v5) fall inside these ranges: coldfire 0.893
(the mode) and video 0.595. The e1 coldfire row overlapped a builder Freerouting run for about 50 s of its 214 s and was
flagged LOAD-PERTURBED. It still landed on the mode, so that overlap did not move it.

## Load sensitivity: what the history shows

Earlier gaps between same-code runs were much larger than this spread:
- v3: builder 0.566 (HEAD eval, Freerouting 230 unrouted) vs referee e1 0.770 (114 unrouted). Gap 0.204. Load was not
  recorded for either run.
- v4: referee e1 0.745 (157 legalize deletions) vs builder pcb-sn6 0.766 to 0.770 (n=3). Gap of at least 0.021. Load
  was not recorded.

Both versions ran Freerouting's fanout phase, which took 100 to 150 s of the budget on these boards. According to the
spec note (pcb-260), no routing pass finished, so the result depended on where the timeout fell. v5 and later skip fanout
(no_fanout true), and the spread here is about 0.004 on both boards. Correction to the previous handoff: v4 coldfire
0.745 vs v5 0.893 is a code change (fanout skipped, 157 to 0 deletions), not load evidence. The only v5-class load
evidence is the single e1 row above, which overlapped one other single-thread job on a 32-thread machine. A
heavy-load run (several concurrent Freerouting or KiCad jobs) has not been measured for v5/v6.

## Noise threshold for deltas on these two boards

1. For fr-keepout v5/v6-class candidates (no_fanout, job_timeout 203 s, threads 1), single-run T2 deltas on
   kit-dev-coldfire or video smaller than **0.01** are noise. A single run sits within about 0.004 of the mode, so a
   difference of two single runs can reach about 0.008. 0.01 is 2 to 3 times the measured range (about 5 connections on
   coldfire, 15 on video). Call such deltas "within spread", not wins or losses.
2. The 0.01 threshold holds only for load-controlled runs: launch through tools/gpu-run with nothing else in the slot,
   record `uptime` at launch and end, and check `ls -lt runs/jobs/` and the logbook for overlapping Freerouting or KiCad
   runs. Flag any row that overlaps another such run.
3. Use **0.03** instead (the v4-era bound of 0.025, rounded up) for flagged rows and for candidates that change how
   Freerouting spends its time: fanout back on, a different job_timeout or budget, or more threads. Keep 0.03 until a
   repeat run of that candidate measures its spread.
4. Repeating a run is the only way to measure more, because seeds are inert. Spec `seeds` lists act as repeat counts
   until pcb-4ba passes a seed to Freerouting or removes the field.

This threshold is a referee reading guideline for these two boards. It does not change eval/compare.py or the
protocol's decision rule. Adding it to the protocol would need a new evaluator version via RFC.
