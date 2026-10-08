# STATUS (lead-owned, at most 60 lines)

## Now
Milestone M1: trustworthy evaluation. Evaluator e1 is in force (release 9b30057, kept as
refs/agent/20261007-154108-c1/referee; ADR-0002): smoke-v1 frozen (14 KiCad demos), 300 s/board, champion
null-router, Freerouting 2.4.1 reference. M1 still lacks a dev suite. Synthetic L0-L2: 90 boards ready
(informational). Cycle 20261007-183902-c1: eval/kicad_py.py has a 'refill' op (pcb-4lb, 145 eval tests pass;
eval/ now differs from the release, so HEAD runs are informational until e2). First real candidate fr-keepout
built (pcb-bxv: DSN keepouts over netless copper + kicad-cli DRC legalize pass), queued in registry/pending.txt.
pcb-vlw (GitHub boards) is unblocked.

## Results (referee, e1, smoke-v1, scoreboard/reports/2026-10-07-smoke-v1-baselines.md)
- null-router (champion): 14/14 T0 ok, T1 0, T2 0.000, clean pass 0/14.
- Freerouting 2.4.1: T0 failures 0, total T1 2 (carte_test: copper texts PIN1/PIN2 bridge nets), mean T2 0.734,
  clean pass 3/14 (test_pads_inside_pads, ecc83-pp, ecc83-pp_v2), mean T3 62.0, 1001 vias; 2 boards time-limited.
- Freerouting vs null: reject (condition 1, carte_test T1 2); 12 wins / 2 losses; T2 +0.734 [0.574, 0.867].
- Reproducible: rerun matches the afba448 runs on clean-pass set, flags and T1; only stickhub T3 79->81 and
  time-limited kit-dev-coldfire moved.
- No new referee numbers since. fr-keepout's builder numbers (carte_test T1 2->0, T2 0.537->0.542; 3 of 14
  boards) are informational until the referee scores it.

## Risks
- GitHub yield: of ~30 real boards tried, ~15 failed "reference not clean_pass" (mostly T2<1, T3>0) and 7
  failed the zone_fill integrity check (old fills extend past the zone outline). Fix now available:
  kicad_py.run("refill", src, dst) (write dst in its own dir; refill a KiCad-resaved file). pcb-vlw must use
  it and delete scripts/pcb_resave.py (calls pcbnew directly; my spec allowed it).
- e1 scoring of fr-keepout must use the release eval tree (a worktree at 1e396ba = release 9b30057 + RELEASES
  note). The router imports eval.kicad_py from its own tree; only the refill op differs, so that is fine.
- fr-keepout's legalize pass deletes copper but cannot refill (0 deletions so far, so no stale fills yet).
- Real boards often have DRC errors that routing can't fix (placement, silk). If a T3==0 reference gate rejects
  most of them, e2 needs a rule for errors already present in the stripped input.
- github-v0 bugs: duplicate id foostan__crkbd__plate-top-alps; the 3 crkbd plates have 0 routable nets.
- runs/tmp holds 56 clones (6.3 GB), kept so pcb-vlw can resume; delete after it.
- tools/gpu-run only starts router/ or eval/ code, so scripts/ suite builds must run in batches of <10 min.
- Any edit to a tracked file under eval/ (the refill op too) makes runs informational until the next release.
- Incident noise: a killed sandboxed session leaves 18 empty placeholder files (RFC pcb-3i0, undecided), and
  .pytest_cache is back (4 quarantined files per pytest session; 8 of 10 incidents in cycle 183902-c1, rest
  are normal soft-resets). No real write-area violations.
- A timed-out step records no tokens or cost (builder row: session None, $0), so its cost is undercounted.
- Synthetic boards: L0/L1 declare 2 copper layers (KiCad 9 rejects F.Cu-only), planted on F.Cu only.

## Next
Cycle 20261007-185719-c1 ran only the PLAN, so both P1 tasks carry over unchanged. Then came kit 5 (.pytest_cache is
now git-ignored; agent commits are kept under refs/pcb/agent-commits/).
- [builder] pcb-vlw P1 (critical path to M1): resume on the 56 clones, breadth-first, stop at >= 20 boards
  from >= 8 repos; progress file runs/tmp/vlw-progress.jsonl; no new batch after 70 min; refill before checks;
  delete scripts/pcb_resave.py; each command under 10 min, no in-turn waiting.
- [referee] pcb-yr5 P1: score fr-keepout on smoke-v1 from a detached worktree at 1e396ba (release eval/,
  router/ via `git restore --source=master`, expect b0a0669); not gpu-run. Report vs the null champion and
  Freerouting; progress goes in scoreboard/evaluated.txt.
- [referee] pcb-lp6 P2 (blocked by pcb-vlw): dev.json + make_dev.py + e2 RFC (refill op commit 8b15f48).
- [human] decide RFC pcb-3i0 (comms/rfc/2026-10-07-ignore-sandbox-stubs.md): the 18 empty sandbox placeholders are
  still untracked after kit 5. They cause about 18 incidents per step, so the supervisor runs every cycle.
- Specs: never name an RFC file in a bead; never offer pcbnew outside eval/kicad_py.py. Facts: KiCad 9.0.8;
  kicad-cli caps DRC at 199/type and 499 unconnected; kicad-cli has no zone refill (pcbnew's ZONE_FILLER does).
