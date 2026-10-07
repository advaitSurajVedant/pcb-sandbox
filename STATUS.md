# STATUS (lead-owned, at most 60 lines)

## Now
Milestone M1: trustworthy evaluation. No number counts until the human approves evaluator e1 (eval/VERSION).
Built (referee, not yet released): integrity, DRC, tier vector, 17/17 canaries with 0/5 false positives,
compare.py, run_suite.py, smoke-v1 (14 KiCad demos), null and Freerouting baselines (Freerouting run lost).

## Results
(none yet: e1 is not approved, so every number so far is informational)

## Risks
- e1 waits on the human; its RFC still has FR_* placeholders until pcb-hju's Freerouting run finishes.
- smoke-v1 has 14 boards and no L0-L1 boards; no dev suite, so no promotions yet (pcb-yoo -> pcb-0b8 -> pcb-lp6).
- The builder has not run yet; pcb-yoo (P0) blocks every board-set task.
- Test-set leakage: PCBWorld D3/PCBench stay off-limits until pcb-tan's RFC is answered.
- Long eval runs: a Bash background job dies with the session (2 Freerouting runs lost). A smoke run fits
  in one session; the dev suite (~200 boards) won't, so it needs a detached CPU runner (RFC before pcb-lp6).
- Commit d586259 added 18 empty read-only dotfiles at the repo root (.bashrc, .mcp.json, .gitmodules...),
  which look like sandbox mount artifacts. Human: please check and git-ignore them.

## Next (plan 2026-10-07 13:51, cycle 20261007-1351-c1)
- [referee] pcb-hju P0, reopened: rerun Freerouting smoke-v1 inside one session (about 20 min), publish, compare
  null vs Freerouting, fill the FR_* placeholders in comms/rfc/2026-10-07-e1-suites-compare-baselines.md.
- [builder] pcb-yoo P0: board set v0, at least 20 boards. Notes now require removing teardrop zones and
  three checks per board: eval.sexpr parses it, integrity(input, reference) ok, metrics clean_pass.
  pcb-vwi is merged into it.
- [builder] pcb-0b8 P1, after pcb-yoo: 30 planted L0-L2 boards; then [referee] pcb-lp6: dev.json + smoke-v2.
- [human] decide comms/rfc/2026-10-07-e1-suites-compare-baselines.md (e1 at afba448, 300 s budget, champion)
  once its placeholders are filled; it supersedes the first e1 RFC (pcb-cw4). Also pcb-tan (test-set exclusions).
- Facts: KiCad 9.0.8; kicad-cli caps DRC at 199/type and 499 unconnected (e1 counts exactly); no zone refill.
