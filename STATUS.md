# STATUS (lead-owned, at most 60 lines)

## Now
Milestone M1: trustworthy evaluation. Evaluator e1 is in force (release 9b30057, eval/RELEASES; ADR-0002):
smoke-v1 frozen (14 KiCad demo boards), 300 s/board, champion null-router, Freerouting 2.4.1 reference.
First countable report published (below). M1 still lacks a dev suite: synthetic L0-L2 boards are ready
(90, informational), real non-demo boards (pcb-vlw) are not.

## Results (referee, e1, smoke-v1, scoreboard/reports/2026-10-07-smoke-v1-baselines.md)
- null-router (champion): 14/14 T0 ok, T1 0, T2 0.000, clean pass 0/14.
- Freerouting 2.4.1: T0 failures 0, total T1 2 (carte_test: copper texts PIN1/PIN2 bridge nets), mean T2 0.734,
  clean pass 3/14 (test_pads_inside_pads, ecc83-pp, ecc83-pp_v2), mean T3 62.0, 1001 vias; 2 boards time-limited.
- Freerouting vs null: reject (condition 1, carte_test T1 2); 12 wins / 2 losses; T2 +0.734 [0.574, 0.867].
- Reproducible: rerun matches the afba448 runs on clean-pass set, flags and T1; only stickhub T3 79->81 and
  time-limited kit-dev-coldfire moved.

## Risks
- e1 release hash is orphaned: the driver squashes agent commits, so 9b30057 (eval/RELEASES) and 1e396ba
  (baseline eval_commit) are on no branch, only in the reflog (gc may prune after ~2026-11-06). Contents are
  intact (HEAD eval/ = release + RELEASES). RFC pcb-g8n (comms/rfc/2026-10-07-driver-keep-agent-commits.md).
- Any edit to a tracked file under eval/ (even tests/README) makes runs informational until a new release.
- Dev suite families must be disjoint from smoke-v1 (demo boards): dev = synthetic + GitHub boards.
  api.github.com is denied; GitHub boards come from git clone of known repos.
- Test-set leakage: PCBWorld (all splits) and PCBench stay off-limits until the human answers pcb-tan.
- Long runs: Freerouting smoke takes ~17 min (> the 10-min Bash cap); the referee blocked a session on it
  ($2.05, 69 turns). Dev runs need the detached runner (RFC pcb-843).
- Driver noise: .pytest_cache/, .beads.gate.lock, .claude/.cc-writes/ quarantined every cycle (25 incidents,
  all noise). Fix proposed in pcb-g8n part B.
- Synthetic boards: L0/L1 declare 2 copper layers (KiCad 9 rejects F.Cu-only), planted on F.Cu only.

## Next
- [builder] pcb-vlw P1 (reopened: `pcb inbox` auto-closed it because its spec named an applied RFC file):
  20+ real boards from 8+ GitHub repos via git clone, open licenses, family github:<owner>/<repo>.
- [referee] pcb-lp6 P2 (blocked by pcb-vlw): dev.json (synthetic + GitHub) + make_dev.py, RFC for release e2.
  smoke-v2 dropped: the synthetic family can't be split across suites. No countable runs until e2 is released.
- [builder] pcb-bxv P2 (after pcb-vlw): candidate fr-keepout = Freerouting + netless-copper keepouts + legalize
  pass; target: pass condition 1 on smoke-v1 (only FR reject is carte_test copper text, T1 2).
- [lead, next PLAN] after pcb-bxv closes: referee task to run fr-keepout on smoke-v1 via tools/gpu-run;
  after e2 accepted: referee release commit + null/FR dev baselines via gpu-run, then fr-keepout on dev.
- Human answered all 4 RFCs (ADR-0003): exclusions = PCBWorld D3 + PCBench; long runs via tools/gpu-run (only
  committed router/ or eval/ scripts); agent commits kept as refs/agent/*; e1 release 9b30057 reachable.
  Risks lines on pcb-g8n/pcb-tan/pcb-843/cache noise are resolved: REVIEW trims them.
- Never put an RFC filename in a bead description: `pcb inbox` closes open beads that mention it.
- Facts: KiCad 9.0.8; kicad-cli caps DRC at 199/type and 499 unconnected (e1 counts exactly); no zone refill.
