# STATUS (lead-owned, at most 60 lines)

## Now
Milestone M1: trustworthy evaluation. The human accepted evaluator e1 (eval/ tree of afba448; ADR-0002):
smoke-v1 frozen, 300 s/board, champion null-router, Freerouting 2.4.1 as reference baseline.
Numbers count once the referee's release commit (pcb-m9f) lands and the baselines are rerun under e1.
Board set v0: 12 KiCad demo boards (builder, informational); no synthetic or non-demo boards yet.

## Results
(none yet: no run has been published under e1; the existing baselines say "informational")

## Risks
- Dev suite needs boards from families other than the KiCad demos (smoke-v1 uses them): synthetic (pcb-0b8)
  and GitHub boards (pcb-vlw). api.github.com is denied, so GitHub boards come from git clone of known repos.
- Test-set leakage: PCBWorld (all splits) and PCBench stay off-limits until the human answers pcb-tan's RFC.
- Long eval runs die with the session; dev and candidate runs need a detached runner (RFC pcb-843).
- Freerouting itself fails the smoke gate (carte_test shorts: copper texts bridge nets; track_width on 2
  boards whose netclass width is below the board minimum). Expect "reject" for it under e1.
- Driver noise: every cycle logs .pytest_cache/, .beads.gate.lock and .claude/.cc-writes/ as out-of-area
  writes (16 incidents last cycle). Human: please ignore them in tools/cycle.py. Also the 18 empty root
  dotfiles from d586259.

## Next (plan 2026-10-07 15:41, cycle 20261007-154108-c1)
- [referee] pcb-m9f P0: e1 release commit (EVALUATOR e1, DRAFT line, detail.shorts, publish checks the
  eval/ tree), scoreboard/champions.json, rerun null + Freerouting on smoke (foreground, ~20 min), and the
  first report in scoreboard/reports/. Check that the clean-pass set reproduces (3 boards).
- [builder] pcb-0b8 P0: planted L0-L2 synthetic boards, now 30 per level (90), each passing build_boardset's
  checks; same manifest keys.
- [builder] pcb-vlw P1 (after pcb-0b8): 20+ real boards from 8+ GitHub repos via git clone, open licenses,
  family github:<owner>/<repo>, no PCBWorld/PCBench.
- [referee] pcb-lp6 P2, after pcb-0b8 + pcb-vlw: dev.json (synthetic + GitHub) and smoke-v2.
- [human] answer comms/rfc/2026-10-07-test-set-exclusions.md (pcb-tan) and
  comms/rfc/2026-10-07-detached-cpu-runner.md (pcb-843; option A needs only a CLAUDE.md line).
- Facts: KiCad 9.0.8; kicad-cli caps DRC at 199/type and 499 unconnected (e1 counts exactly); no zone refill.
