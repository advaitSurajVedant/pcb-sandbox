# Report: fr-keepout on smoke-v1 under evaluator e1 (2026-10-07, pcb-yr5)

Decision against the champion null-router: **inconclusive**, because smoke can only reject or be inconclusive
and promotion needs the dev suite (PROTOCOL §6). champions.json is unchanged.
Against the reference Freerouting 2.4.1 the same rule gives **reject**: mean T2 is significantly lower. The
whole T2 loss comes from one candidate bug: on 6 of 14 boards Freerouting could not load the patched DSN.

| | |
|---|---|
| status | **e1** (eval.baselines.publish: eval/ tree = release 9b30057, clean, full canary gate, no subset) |
| results | scoreboard/baselines/fr-keepout-smoke-v1.json (summary sha256 5070802c...) and report scoreboard/reports/2026-10-07-smoke-v1-fr-keepout.json |
| run tree | detached worktree at 1e396ba (release + eval/RELEASES), router/ restored from master b0a0669 (`git restore --source=master`); eval imported from the worktree |
| run | 2026-10-07 20:33:04 to 20:42:43; spec router/candidates/fr-keepout.json, seed 0 |
| canary gate | 17/17 flagged, 0 false positives |
| conditions | smoke-v1 (sha256 cd725e12...), 14 boards, 300 s/board, KiCad 9.0.8, AMD Ryzen 9 7950X; same as both baselines (condition 5 holds) |

## Per board (fr-keepout, Freerouting 2.4.1 in parentheses)

keepouts = netless copper items turned into DSN keepouts; deleted = routed items removed by the legalize pass;
"-" = no session, so the input was resaved unrouted.

| board | req | T1 | T2 | T3 | vias | s | keepouts | deleted | flags | vs FR |
|---|---|---|---|---|---|---|---|---|---|---|
| test_pads_inside_pads | 2 | 0 (0) | 1.000 (1.000) | 0 (0) | 0 (0) | 4 (3) | 0 | 0 | - | loss T5 runtime |
| custom_pads_test | 3 | 0 (0) | 0.667 (0.667) | 0 (0) | 2 (2) | 4 (4) | 1 | 0 | T2 | loss T5 runtime |
| ecc83-pp | 20 | 0 (0) | 1.000 (1.000) | 0 (0) | 0 (0) | 4 (4) | 0 | 0 | - | loss T5 runtime |
| ecc83-pp_v2 | 20 | 0 (0) | 1.000 (1.000) | 0 (0) | 0 (0) | 4 (4) | 0 | 0 | - | loss T5 runtime |
| sonde_xilinx | 66 | 0 (0) | **0.000** (0.955) | 0 (2) | 0 (1) | 2 (8) | 8 | - | T2 | loss T2 (DSN load failed) |
| pic_programmer | 125 | 0 (0) | **0.000** (0.936) | 0 (3) | 0 (0) | 2 (7) | 19 | - | T2 | loss T2 (DSN load failed) |
| flat_hierarchy | 127 | 0 (0) | **0.000** (0.953) | 0 (5) | 0 (0) | 2 (5) | 19 | - | T2 | loss T2 (DSN load failed) |
| stickhub | 226 | 0 (0) | 0.748 (0.748) | 76 (81) | 39 (42) | 55 (52) | 0 | 5 | T2 T3 | win T3 |
| complex_hierarchy | 112 | 0 (0) | **0.000** (0.688) | 0 (4) | 0 (0) | 2 (11) | 2 | - | T2 | loss T2 (DSN load failed) |
| multichannel_mixer | 200 | 0 (0) | 0.000 (0.000) | 32 (42) | 0 (0) | 91 (88) | 0 | 6 | T2 T3 | win T3 |
| carte_test | 177 | **0** (2) | 0.542 (0.537) | 96 (101) | 2 (3) | 14 (9) | 18 | 0 | T2 T3 | win T1 |
| interf_u | 200 | 0 (0) | **0.000** (0.795) | 0 (5) | 0 (46) | 2 (155) | 6 | - | T2 | loss T2 (DSN load failed) |
| kit-dev-coldfire | 534 | 0 (0) | **0.000** (0.669) | 0 (202) | 0 (228) | 2 (212) | 5 | - | T2 | loss T2 (DSN load failed) |
| video | 1458 | 0 (0) | 0.329 (0.329) | 398 (423) | 156 (679) | 225 (219) | 1 | 931 | T2 T3 | win T3 |

## Aggregate

| | n | clean pass | mean T2 | total T1 | T0 failures | mean T3 | median wl_ratio | vias |
|---|---|---|---|---|---|---|---|---|
| null-router (champion) | 14 | 0/14 | 0.000 | 0 | 0 | 0.0 | 0.0 | 0 |
| freerouting-2.4.1 (reference) | 14 | 3/14 (0.214) | 0.734 | 2 | 0 | 62.0 | 0.907 | 1001 |
| **fr-keepout** | 14 | 3/14 (0.214) | 0.378 | **0** | 0 | 43.0 | 0.067 | 199 |

## fr-keepout (A) against the champion null-router (B): inconclusive

eval.compare.decide, paired over 14 boards, bootstrap 10,000 resamples, seed 0, 95% intervals:
- per board: 7 wins (all on T2), 7 losses (6 on T5 runtime: the boards where A produced nothing, so it ties
  null on T0..T3 but takes about 2 s; multichannel_mixer on T3 with T2 tied at 0), 0 ties.
- A - B: T2 +0.378 [0.172, 0.601]; clean pass +0.214 [0.000, 0.429]; T3 +43.0 [4.6, 104.4].
- conditions 1 to 5 all hold. This is the first candidate on smoke-v1 with T0 true and T1 = 0 on every board.
- decision: **inconclusive** ("gate holds on smoke; promotion needs the dev suite").

## Deltas against Freerouting 2.4.1 (reference, same rule, informational for the decision)

- per board: 4 wins (carte_test on T1; stickhub, multichannel_mixer, video on T3), 10 losses (6 on T2, 4 on
  T5 runtime of about 0.5 s on the small boards), 0 ties. Decision by the same rule: reject (T2 interval
  entirely below 0).
- A - B: T2 -0.356 [-0.579, -0.144]; clean pass 0.000 [0.000, 0.000], with the same 3 clean boards; T3 -19.0
  [-48.6, -2.6]. Part of the T3 gain is the 6 unrouted boards, which score T3 0.
- carte_test: T1 2 -> **0**. The keepouts over the netless PIN1/PIN2 copper texts removed both netless bridges.
  T2 0.537 -> 0.542, T3 101 -> 96, legalize deleted nothing.
- clean pass: unchanged (test_pads_inside_pads, ecc83-pp, ecc83-pp_v2).
- time-limited boards (runtime >= Freerouting's job_timeout of 203 s): video in both runs (225 s vs 219 s).
  kit-dev-coldfire was time-limited for Freerouting (212 s) but took 2 s here because the DSN failed to load.
- legalize deletions: stickhub 5 (T3 81 -> 76), multichannel_mixer 6 (42 -> 32), video 931 (423 -> 398, T2
  unchanged at 0.329; vias 679 -> 156). Its DRC error count went 423 -> 583 -> 522 over the 3 passes, so the
  deletions also create dangling items.

## Finding: the DSN keepout patch breaks Freerouting on boards with renamed copper layers

On sonde_xilinx, pic_programmer, flat_hierarchy, complex_hierarchy, interf_u and kit-dev-coldfire, the KiCad DSN
export names the copper layers `top_layer` / `bottom_layer`, but router/fr_keepout/keepout.py writes
`(keepout "" (polygon F.Cu ...))`. Freerouting logs "layer name 'F.Cu' not found in layer structure", then
"Couldn't load the input file" (java.lang.NullPointerException in Structure.insertKeepout). It exits with code 0
and writes no session, so the candidate resaves the input and reports output "unrouted (no session)" with row
status ok. The harness scored this correctly (fail closed: T2 0). Logs:
runs/eval/fr-keepout/smoke/<board>/s0/fr-work/freerouting.log. Builder bead filed (discovered-from pcb-yr5).
