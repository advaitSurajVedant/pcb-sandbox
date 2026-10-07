# Report: smoke-v1 baselines under evaluator e1 (2026-10-07)

First countable numbers. Both runs are status **e1** (eval/baselines/publish.py: eval/VERSION = e1, eval/ tree
equals release commit 9b30057 recorded in eval/RELEASES, clean, canary gate on the whole suite).
This is a baseline report, not a candidate evaluation (PROTOCOL §8), so nothing is appended to
scoreboard/evaluated.txt and scoreboard/champions.json records the initial champion from the accepted RFC.

| | null-router (champion) | freerouting-2.4.1 (reference baseline) |
|---|---|---|
| results | scoreboard/baselines/null-router-smoke-v1.json (sha256 71dc11d5...) | scoreboard/baselines/freerouting-2.4.1-smoke-v1.json (sha256 ae6aac6c...) |
| eval_commit | 1e396ba (eval/ = release 9b30057 + RELEASES) | 1e396ba |
| run | 15:58:59 to 16:00:12 | 16:00:30 to 16:16:58 |
| canary gate | 17/17 flagged, 0 false positives | 17/17 flagged, 0 false positives |

Common conditions: suite smoke (smoke-v1, sha256 cd725e12...), 14 boards, 1 seed, 300 s wall clock per board,
KiCad 9.0.8, AMD Ryzen 9 7950X (32 threads, 61 GiB, Linux 6.1). compare condition 5 (same conditions): holds.

## Per board

null-router: every board T0 ok, T1 0, T2 0.000, T3 0, 0 vias, flags [T2] (nothing routed), no errors.

Freerouting 2.4.1 (req = required connections; KiCad shorts = raw count of `shorting_items`/`tracks_crossing`,
kept in detail.shorts since e1, vs T1 from metrics.count_shorts):

| board | req | T1 | KiCad shorts | T2 | T3 | vias | s | flags | note |
|---|---|---|---|---|---|---|---|---|---|
| test_pads_inside_pads | 2 | 0 | 0 | 1.000 | 0 | 0 | 3 | - | clean pass |
| custom_pads_test | 3 | 0 | 0 | 0.667 | 0 | 2 | 4 | T2 | |
| ecc83-pp | 20 | 0 | 0 | 1.000 | 0 | 0 | 4 | - | clean pass |
| ecc83-pp_v2 | 20 | 0 | 0 | 1.000 | 0 | 0 | 4 | - | clean pass |
| sonde_xilinx | 66 | 0 | 2 | 0.955 | 2 | 1 | 8 | T2 T3 | KiCad shorts are net-vs-netless contacts (T3 only) |
| pic_programmer | 125 | 0 | 0 | 0.936 | 3 | 0 | 7 | T2 T3 | |
| flat_hierarchy | 127 | 0 | 2 | 0.953 | 5 | 0 | 5 | T2 T3 | KiCad shorts are net-vs-netless contacts (T3 only) |
| stickhub | 226 | 0 | 0 | 0.748 | 81 | 42 | 52 | T2 T3 | |
| complex_hierarchy | 112 | 0 | 0 | 0.688 | 4 | 0 | 11 | T2 T3 | |
| multichannel_mixer | 200 | 0 | 0 | 0.000 | 42 | 0 | 88 | T2 T3 | |
| carte_test | 177 | **2** | 1 | 0.537 | 101 | 3 | 9 | T1 T2 T3 | 2 netless bridges (copper texts PIN1, PIN2) |
| interf_u | 200 | 0 | 0 | 0.795 | 5 | 46 | 155 | T2 T3 | |
| kit-dev-coldfire | 534 | 0 | 1 | 0.669 | 202 | 228 | 212 | T2 T3 | time-limited |
| video | 1458 | 0 | 0 | 0.329 | >= 423 | 679 | 219 | T2 T3 | time-limited; T3 capped (track_width, via_dangling) |

## Aggregate

| | n | clean pass | mean T2 | total T1 | T0 failures | mean T3 | median wl_ratio | vias |
|---|---|---|---|---|---|---|---|---|
| null-router | 14 | 0/14 | 0.000 | 0 | 0 | 0.0 | 0.0 | 0 |
| freerouting-2.4.1 | 14 | 3/14 (0.214) | 0.734 | 2 | 0 | 62.0 | 0.907 | 1001 |

## Freerouting (A) against the champion null-router (B): reject

eval.compare, paired over 14 boards, bootstrap 10,000 resamples, seed 0, 95% intervals
(scoreboard/reports/2026-10-07-smoke-v1-fr-vs-null.json):
- per board: 12 wins (all decided on T2), 2 losses (carte_test on T1; multichannel_mixer on T3 with T2 tied at 0), 0 ties.
- A - B: T2 +0.734 [0.574, 0.867]; clean pass +0.214 [0.000, 0.429]; T3 +62.0 [13.4, 130.6].
- conditions: 1 integrity and no shorts **fails** (carte_test T1 2); 2 not worse, 3 improves, 4 no regression,
  5 same conditions hold.
- decision: **reject** ("failed 1_integrity_and_no_shorts"). Expected per the RFC. On smoke a decision can
  only be reject or inconclusive in any case.

## Reproducibility check (RFC verify step)

Against the afba448 runs in the RFC (informational at the time; eval/ tree then = approved tree):
- null-router: all 14 boards identical on every tier and flag; input sha256 identical.
- Freerouting: clean-pass set identical (test_pads_inside_pads, ecc83-pp, ecc83-pp_v2); per-board flags
  identical on all 14 boards; T1 identical (carte_test 2). Differences: stickhub T3 79 -> 81 (the
  non-repeatable copper the RFC describes) and kit-dev-coldfire, which Freerouting stops on its own
  job_timeout (T2 0.6648 -> 0.6685, T3 205 -> 202, vias 230 -> 228, wl_ratio 0.483 -> 0.476).
  Aggregates: mean T2 0.7339 (RFC 0.734), total T1 2, clean pass 3/14, mean T3 62.0 (RFC 62.1).
- Release changed no score: the release commit only renames the evaluator, removes the DRAFT line, keeps
  detail.shorts in rows and adds the publish release check (git diff afba448 9b30057 -- eval).
