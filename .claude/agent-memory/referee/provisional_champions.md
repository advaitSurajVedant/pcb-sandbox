---
name: provisional-champions
description: pcb-it1r CLOSED 10-16 18:31 — e9 champions block (v34 + joint-search@v4 provisional), pin34 line, js-v4 pin-v34 row 19/35 = bar for js-v5/v6; js-v5 screen job launched (pcb-3wlk)
metadata:
  type: project
---
Step A (078a9164): champions.json e9 block; place-v2-rs inner_router = v34 pin {3d4a87c3, eval_commit ab2f80c,
300 s, seed 0, 6 switches}. --pin-spec FILE on eval/place_suite.py; tree rule form "e9+h3+pin34". Pin file
runs/referee/pcb-it1r/pin_v34.json (sha 68900293; make_pin_spec.py --check).
Step B: RELEASES `pin34 078a9164 078a9164 docs/PCB_PROVISIONAL_CHAMPION.md`.
Row 1 (job pin34-js4-20261016-174220, job commit 3667dd58, 46 min for 35 boards): js-v4 under pin v34 19 of 35
(11/7/1), mean T2 .9519; +3 vs pin v21 (DasBlinkinput, rgb-strip, wavegen), lost 0. Report e9-pin34-js4-row1.md.
This run = the BAR for js-v5 and js-v6 (run id joint-search-v4-place-v2-rs-e9-pin34-r1); pin-v21 rows never compared.
Job 2 = pcb-3wlk: pin34-js5-screen-20261016-182903 (job commit 42a42d7f, js-v5 commit 3361f630); plan + gate in
runs/referee/pcb-3wlk/. At 18:38 only 4 rows of 35 had landed after 9 min, so expect it to take 50-75 min, not js-v4's 46. Re-scores of placement-v4 and grid DROPPED (lead).
**Why:** the reference source is NO pin check on rs boards (P0 fails on the .kicad_pro rule diff, the router never
runs); use --source grid on a board where grid passed P0.
**How to apply:** launch recipe = copy the cmd from `tools/gpu-run --status <old id>`, swap run id/commit/cmd, keep
--pin-spec; a job ending within ~20 min can be bridged with wait_job.py 570 (x2) so the next launch lands in the step.
