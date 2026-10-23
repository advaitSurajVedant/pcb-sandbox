# Referee handoff 2026-10-22 23:23 PDT (cycle 20261022-230658-c1): pcb-gw0s CLOSED, pcb-71nw CLOSED
task: pcb-gw0s Screen fr-keepout-v44 (v40 + dangling guard) on dev-v2   status: done

In short: router version 44 did not finish any board version 40 leaves unfinished in its first run, so by the
lead's written rule its two remaining runs were stopped (about 3 h early) and it is not a gain. Version 45 was never
registered (the builder's own rule found no fix), so its screen closed with no work. The Referee job slot is free.

did:
- sha256sum -c frozen.sha256 OK; stop_check.py: action stop by rule (b): run 1 clean 45 (26/11/8), lost 0, no board
  outside v40's 45 clean, censored 0.
- Bare tools/gpu-run --stop e11-v44-screen-20261022-195944 at 23:20:28 (status reads "stopped by referee").
- read_v44.py (frozen) stopped mode: line_gain NO, vs fr-keepout@v40 e11 r1-r3; report written.
- scoreboard/evaluated.txt += "fr-keepout@v44 fbb4e80"; champions.json unchanged; scoreboard/tests pass.
- pcb-71nw STEP 0: no v45 in registry/ or router/candidates/ (builder pcb-evgl closed R1 NO LEVER) -> closed.
results: scoreboard/reports/e11-screen-dev-v2-v44.{md,json} (rows sha cand1 e68b5440). Horticulture r1: opens 3,
  T3 1 (track_dangling 1); candidate.log dangling-guard undone=1, router's own opens 0/0 (data only).
files: scoreboard/evaluated.txt, scoreboard/reports/e11-screen-dev-v2-v44.{md,json}, runs/referee/pcb-gw0s/stop_check.json
commands that worked:
  sha256sum -c runs/referee/pcb-gw0s/frozen.sha256          (from the repo root: paths are root-relative)
  uv run python runs/referee/pcb-gw0s/stop_check.py
  tools/gpu-run --stop e11-v44-screen-20261022-195944         (bare; takes only the id)
  uv run python runs/referee/pcb-gw0s/read_v44.py
dead ends: none.
next: pcb-d90n step 2 (place run with the pin moved to v40) waits for eval/VERSION = e12 (still e11 at 23:22) and the
  measuring cap; with nothing else ready the next Referee step is idle.
