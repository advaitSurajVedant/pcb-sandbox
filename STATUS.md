# STATUS (lead-owned, at most 60 lines)

## Now
Milestone M1: trustworthy evaluation. Evaluator e1 is in force (release 9b30057, kept as
refs/agent/20261007-154108-c1/referee; ADR-0002): smoke-v1 frozen (14 KiCad demos), 300 s/board, champion
null-router, Freerouting 2.4.1 reference. M1 still lacks a dev suite. Synthetic L0-L2: 90 boards ready
(informational). GitHub boards (pcb-vlw): the builder hit the 90-min wall clock with no handoff; 7 rows from
3 repos, only 4 usable. Findings are in the bead notes.

## Results (referee, e1, smoke-v1, scoreboard/reports/2026-10-07-smoke-v1-baselines.md)
- null-router (champion): 14/14 T0 ok, T1 0, T2 0.000, clean pass 0/14.
- Freerouting 2.4.1: T0 failures 0, total T1 2 (carte_test: copper texts PIN1/PIN2 bridge nets), mean T2 0.734,
  clean pass 3/14 (test_pads_inside_pads, ecc83-pp, ecc83-pp_v2), mean T3 62.0, 1001 vias; 2 boards time-limited.
- Freerouting vs null: reject (condition 1, carte_test T1 2); 12 wins / 2 losses; T2 +0.734 [0.574, 0.867].
- Reproducible: rerun matches the afba448 runs on clean-pass set, flags and T1; only stickhub T3 79->81 and
  time-limited kit-dev-coldfire moved.
- No new referee numbers in cycle 20261007-165529-c1 (the referee had no ready task).

## Risks
- GitHub yield: of ~30 real boards tried, ~15 failed "reference not clean_pass" (mostly T2<1, T3>0) and 7
  failed the zone_fill integrity check (old fills extend past the zone outline). kicad-cli 9.0.8 can't refill
  zones. pcbnew can, but ADR-0002 allows pcbnew only inside eval/kicad_py.py, which has no refill op yet.
  scripts/pcb_resave.py calls pcbnew directly because my spec allowed it (lead error). It must go.
- Real boards often have DRC errors that routing can't fix (placement, silk). If a T3==0 reference gate rejects
  most of them, e2 needs a rule for errors already present in the stripped input.
- github-v0 bugs: duplicate id foostan__crkbd__plate-top-alps; the 3 crkbd plates have 0 routable nets.
- runs/tmp holds 56 clones (6.3 GB), kept so pcb-vlw can resume; delete after it.
- tools/gpu-run only starts router/ or eval/ code, so scripts/ suite builds must run in batches of <10 min.
- Any edit to a tracked file under eval/ (the refill op too) makes runs informational until the next release.
- Every sandboxed session now leaves 18 empty placeholder files (.bashrc, .gitconfig, .claude/loop.md ...) in
  the repo root, and the driver quarantines them as incidents (18 this cycle, all noise). RFC pcb-3i0.
  The .pytest_cache noise has stopped.
- A timed-out step records no tokens or cost (builder row: session None, $0), so its cost is undercounted.
- Synthetic boards: L0/L1 declare 2 copper layers (KiCad 9 rejects F.Cu-only), planted on F.Cu only.

## Next
- [referee, new P1, next PLAN] add a refill op to eval/kicad_py.py (load, fill all zones, save, same 9.0.8
  check) with a test on one demo board. It ships in e2. There are no countable runs before e2 anyway.
- [builder] pcb-vlw P1: PLAN resets it to open (lease expired) and makes it blocked by the refill task. Resume
  from the committed --source code and the clones: unique ids, routable_nets >= 2, eval.kicad_py instead of
  pcb_resave.py, a few repos per command with a per-board timeout.
- [builder] pcb-bxv P2 is ready now: the builder's task next cycle while pcb-vlw waits (fr-keepout, smoke-v1).
- [referee] pcb-lp6 P2 (blocked by pcb-vlw): dev.json + make_dev.py + e2 RFC. The RFC covers the refill op and
  the reference-gate question (T3 errors already present in the input).
- [lead, PLAN] after pcb-bxv: a referee run of fr-keepout on smoke-v1 via tools/gpu-run (informational if eval/
  changed; countable under e2).
- Specs: never name an RFC file in a bead; never offer pcbnew outside eval/kicad_py.py.
- Facts: KiCad 9.0.8; kicad-cli caps DRC at 199/type and 499 unconnected (e1 counts exactly); kicad-cli has no
  zone refill (pcbnew's ZONE_FILLER works).
