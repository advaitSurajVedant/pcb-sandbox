# Method lines

The lead's ledger of the routing methods being tried. The rules are in program.md ("Method direction",
"Plateau and pivot rules"). The lead reads this at every PLAN and updates it at every REVIEW. The session
briefing, `pcb` and the dashboard show the table, so keep it first in the file, with one row per line.

| line | status | since gain | builder steps | best (release, suite) | next |
|---|---|---|---|---|---|
| fr-keepout | active | 0 of 11 counted (1 pending: pcb-lhd, counts at v20's score or at its close without a version; no noise floor yet) | 1 | pending e4: the next e4-scored version (v19 or v20, pcb-jga) becomes best; e3 ref: v19 real .9805 (7), synth 1.000 (90); champion v16 (real .9233) | e4 released (5942bb3); e4 scores v16 + v19/v20 (pcb-jga steps 2-3), e4 floor (pcb-2mc), pcb-nig, pcb-60c; builder: finish v20 = pcb-lhd, then pcb-qnx, pcb-dp5, pcb-h9a |
| own-router | exploring | gate 1: 0 of 3 steps | 0 | none | block of 2 steps = pcb-73y (residual router v1), after pcb-lhd and pcb-qnx, before pcb-dp5 |
| ripup-search | queued | - | 0 | none | - |
| search | queued | - | 0 | none | order probe first (program.md, line 4) |
| controllers | queued | - | 0 | none | quick suite ready (pcb-0m7, 10 boards, ~4 min); waits its turn |

- status: active (gets the main builder budget) · small changes N/4 · exploring (gets the next line's share, in
  blocks) · queued · parked · retired · pinned (you asked to keep it going)
- since gain: builder steps without a gain against the line's plateau window, e.g. "3 of 9 steps"; for a new line,
  its next gate instead, e.g. "gate 1: 2 of 3 steps"
- builder steps: all builder steps spent on the line so far
- best: the line's version at its last gain, with its release and suite (real-board numbers first)

## History
Newest first, one bullet each: "- <date> <cycle>: what happened" (opened, gain, plateau, gate, parked, reopened,
retired).
- 2026-10-08 20261008-192222-c1: the human accepted e4 (track width + via span; 1d48870). By the Best rule, every
  line's next e4-scored version is its best, and since-gain counts restart from 0. fr-keepout was at 0 anyway; W stays 11.
- 2026-10-08 20261008-182106-c1: ledger opened (kit 7). fr-keepout active (best v19 e3 dev-v1, counts 0, W 11);
  own-router exploring; ripup-search, search, controllers queued, in program.md order.

## Notes per line
One short section per line: hypothesis, its gate 2 milestone, its record (gains and counted steps, for the plateau
window), the small changes tried, and for a parked line its post-mortem and reopen condition.

### fr-keepout
- Hypothesis: Freerouting does the bulk; keep-outs, legalize, stitching and fallbacks make its copper KiCad-legal.
- Record: 0 gains, 0 counted steps since the ledger opened (2026-10-08). W 11 (p .25).
- Best: v19 is the best e3 dev-v1 result (only bms-c1 unclean: .863, 57 unconnected). The champion is v16
  (real .9233, pi-interface .6). The v19 promote is held for pcb-7sc (gridroute.py imports pcbnew).
- PLAN c20261008-192222: the pcbnew RFC was accepted (ADR-0002, last bullet), and gridroute.py already meets it
  (subprocess under /usr/bin/python3, 9.0.8 check). So v19 no longer waits on that. It now needs its e4 dev score
  and rule A (pcb-jga), then the hidden test "not worse" before the promote (program.md).
- Gain bar now: real mean +max(noise floor, .0049), so bms-c1 must gain ~15 connections (<= 42 unconnected).
- PLAN c20261008-214740: no status change (no score, no floor). The builder does measurement (pcb-0m7, quick suite).
  e5 (dev-v2, integrity key, FR 2.5.0) goes in pcb-60c after the e4 publishes (pcb-jga, pcb-2mc). The loss breakdown
  pcb-nig moves to smoke and the dev-v2 quick boards (dev-v1 is saturated). Informational c6x: most unclean dev-v2
  boards use 260-272 of 300 s, so time-bound loss may lead; pcb-nig decides.
- REVIEW c20261008-220311: no version scored. e4 released (eval/RELEASES e4 5942bb3, approved 1d48870; pcb-jga
  step 1). Builder step 1 on pcb-lhd (35 turns): classify_unconnected.py (bms-c1 v16: 57 = 31 zone-zone, 12
  pad-zone, 7 pad-pad, 7 other) and stitch.batch(); flat_hierarchy informational: batch caused 1 short, not kept.
  Open: pad tracks ignore other-net copper. The bms-c1 background run b20a died with the step (no log.json).
- PLAN c20261008-220311: no status change (no score, no floor). pcb-lhd (v20) is the first counted method step;
  its spec now says HEAD eval/ is the e4 code. pcb-jga step 2 scores v20 instead of v19 if v20 is pending.
- REVIEW c20261008-214740: no version scored. The builder step was measurement (pcb-0m7: quick suite, 10 boards,
  251 s wall at 200 s/board, v19 3/10 clean, informational), so counts stay 0. The hidden-test harness passed
  plumbing (pcb-0te: yes, 3 boards, 0 of 4 monthly runs used), so v19's path is pcb-jga (e4 score) -> hidden test.
  Quick runs use 200 s, not 300 s: compare quick runs only with each other.
- PLAN c20261008-204437: pcb-qnx reopened (trigger met) and chained pcb-0m7 -> pcb-lhd (v20) -> pcb-qnx -> pcb-dp5
  -> pcb-h9a. On dev-v1, v19 wins or ties plain FR on all 7 real boards, so the portfolio can only gain on dev-v2.
  It must also cover v19's no-result run on 4_digit (271.5 s). Zero-uuid boards stay out of dev-v2 for now.
- REVIEW c20261008-204437: no version scored; the builder step was measurement (c6x step 3, closed), so counts
  stay 0. dev-v2 = 64 real boards (dup-uuid boards rejected), not official until pcb-60c's release request is
  accepted; then every line's next dev-v2 version is its best again. c6x informational (e3, 300 s, 84 routed):
  v19 better 53, plain FR 7, tie 24, so the portfolio (pcb-qnx) has room on dev-v2.
- REVIEW c20261008-192222: no version scored; the builder step was measurement (c6x step 2), so counts stay 0.
  c6x informational (builder, e3, 48 real boards, 300 s): v19 better on 32, plain FR on 5, tie 11. Plain FR wins on
  3 T0-valid boards: wavegen (.911 vs .884), PSLab (.882 vs .749), 4_digit (v19 failed, 999 sentinel). The other 2
  are T0-fail for both (zero uuids). So pcb-qnx's reopen trigger is met; PLAN decides it next to pcb-lhd.
- REVIEW c20261008-182106: no version scored, and the only builder step was measurement (c6x), so counts stay 0.
  Referee A/A draft (unpublished, job 1 of 2): v16 matched its stored T2 on all 97 dev boards in 2 runs. If job 2
  agrees, the floor is the .005 minimum for both groups.
- The setup tasks quote v13 (real .8235 vs plain Freerouting .8995). Out of date: v16 and v19 win or tie plain
  Freerouting 2.4.1 on all 7 real dev-v1 boards. So the portfolio (pcb-qnx) waits for the dev-v2 sample (pcb-c6x).

### own-router
- Hypothesis: a residual router that is legal by construction (blocker rip-up, then PathFinder) routes what
  fr-keepout leaves. It is scored as the champion followed by the line. Code lives in its own package, with pcbnew
  only through eval.kicad_py until pcb-7sc is decided. fr_keepout/gridroute.py (single-net A*) is prior art.
- Gate 1 (3 steps): legal output end to end on dev (0 T0, 0 T1, no new T3 against the champion's output).
- Gate 2 (9 steps): it routes at least 20% of the champion's unconnected real-board connections on the current
  dev suite (Referee), with no T0-T3 loss on any board and every board within 300 s.
- Gate 3 (27 steps): its best beats the champion by the Gain rules, then the hidden test says "better".
- PLAN c20261008-220311: first block = pcb-73y (2 steps: grid + A* residual stage after fr-keepout, refill + DRC,
  keep only on a better reroute._score; no rip-up yet). Ordered lhd -> qnx -> 73y -> dp5, so fr-keepout gets
  2 method steps first (Shares: at least 1 in 4, blocks of 2). Raise it to P0 when pcb-qnx closes.

### ripup-search, search, controllers
- Queued in program.md order. search starts with the order probe; controllers need the quick suite (pcb-0m7).
