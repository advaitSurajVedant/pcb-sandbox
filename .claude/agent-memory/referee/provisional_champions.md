---
name: provisional-champions
description: pcb-it1r — e9 champions block APPLIED (v34 + joint-search@v4 provisional, place-v2-rs pin = v34), pin34 RELEASES line recorded, re-score job 1 of 4 running; state and NEXT as of 2026-10-16 17:44
metadata:
  type: project
---
Step A DONE (c20261016-170920, commit 078a9164): champions.json e9 block live; place-v2-rs inner_router = v34 pin
{3d4a87c3, eval_commit ab2f80c, 300 s, seed 0, 6 switches}. --pin-spec FILE on eval/place_suite.py; tree rule form
"e9+h3+pin34". Pin file runs/referee/pcb-it1r/pin_v34.json (sha 68900293; make_pin_spec.py --check).
Step B DONE (c20261016-173116): RELEASES `pin34 078a9164 078a9164 docs/PCB_PROVISIONAL_CHAMPION.md`; one board ok
(runs/eval/referee-pin34-check2, grid source). Job 1 = gpu-run pin34-js4-20261016-174220, run id
joint-search-v4-place-v2-rs-e9-pin34-r1.
NEXT (lead's order, ONE gpu-run job per role per step): poll → publish row 1 → launch (2) js-v5 =
pcb-3wlk screen, bar = row 1 → close pcb-it1r. Jobs 3-4 (placement-v4, grid) DROPPED (plan c20261016-174558).
Job 1 pace: 13 of 35 boards in 15 min (17:57). pcb-x5g5 closed NOT RUN (grouping-model-v1 never registered).
Launch recipe: copy the cmd line from `tools/gpu-run --status <old job id>` and add --pin-spec; launch BEFORE an
eval/RELEASES edit.
**Why:** the reference source is NO pin check on rs boards (P0 fails on the .kicad_pro rule diff, the router never
runs); use --source grid on a board where grid passed P0.
**How to apply:** any eval/ edit after a release = re-pin test_p1_release in place + a named form in the tree rule;
scoreboard tests need `uv run python -m pytest`.
