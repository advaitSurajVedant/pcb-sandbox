---
name: provisional-champions
description: pcb-it1r CLOSED 10-16; pcb-3wlk CLOSED 21:15 js-v5 line_gain YES 21/21/21 vs js-v4 pin-v34 19 (+WeatherSpot, +iCE40-IO, lost 0); NEXT pcb-vy4g champion step (write_champion_js5.py)
metadata:
  type: project
---
Step A (078a9164): champions.json e9 block; place-v2-rs inner_router = v34 pin {3d4a87c3, eval_commit ab2f80c,
300 s, seed 0, 6 switches}. --pin-spec FILE on eval/place_suite.py; tree rule form "e9+h3+pin34". Pin file
runs/referee/pcb-it1r/pin_v34.json (sha 68900293; make_pin_spec.py --check).
Step B: RELEASES `pin34 078a9164 078a9164 docs/PCB_PROVISIONAL_CHAMPION.md`.
Row 1 (job pin34-js4-20261016-174220, job commit 3667dd58, 46 min for 35 boards): js-v4 under pin v34 19 of 35
(11/7/1), mean T2 .951851; +3 vs pin v21 (DasBlinkinput, rgb-strip, wavegen), lost 0. Report e9-pin34-js4-row1.md.
This run = the BAR for js-v5 and js-v6 (run id joint-search-v4-place-v2-rs-e9-pin34-r1); pin-v21 rows never compared.
pcb-3wlk (10-16): js-v5 screen job pin34-js5-screen-20261016-182903 (job commit 42a42d7f) took 50 min; SCREEN PASS
rule (a) 21 vs 19 (11/9/1), +WeatherSpot, +iCE40-IO, lost 0. r2 = pin34-js5-r2-20261016-192022 (commit 8b43b07c);
19:32 poll: 8/35 rows at 12 min, load 18/32 CPUs (rows land unevenly; a 38-min wait is not bridged, poll + stop).
Confirm tools: runs/referee/pcb-3wlk/gate_r23.py r2|r3 (blocks on open referee jobs or CPU overlap only),
same_cmd.py <job> r2|r3, gain_cfg.json (frozen e9_place_gain.py; add r3 job id + commit at r3 launch).
**Why:** the reference source is NO pin check on rs boards (P0 fails on the .kicad_pro rule diff, the router never
runs); use --source grid on a board where grid passed P0.
**How to apply:** launch recipe = copy the cmd from `tools/gpu-run --status <old id>`, swap run id/commit/cmd, keep
--pin-spec; do NOT bridge a running job with wait_job.py (CLAUDE.md: never wait on a job inside a turn): poll,
note, stop; write the verdict cfg right after a confirm launch, before its rows.jsonl is born (~2 min).
Rows live in runs/eval/<run id>/place-v2-rs/rows.jsonl (count with wc -l only). r2: 19/35 rows at 19:47, 27/35 at 19:59.
r2 ENDED exit 0 (~20:10). r3 = pin34-js5-r3-20261016-202122 (launched 20:21, job commit fef3ba26, same_cmd true);
gain_cfg.json records + note already hold r3 (written before its rows). On r3 exit 0: e9_tables.py cmd from the cfg note,
then e9_place_gain.py gain_cfg.json. Launch form that worked: tools/gpu-run pin34-js5-r3 uv run python
eval/jobs/place_release.py <run id> ... --cpus 8-15,24-31 --cmd "<quoted place_search cmd>" --pin-spec <pin file>.
r3 polls: 13/35 rows at 17 min (20:38), 20/35 at 27 min (20:48, load 31/32), 27/35 at 37 min (20:58; tool sha rechecked) (r3 cmd's --commit 3361f630 = candidate commit, not the job commit).
r3 ENDED exit 0 (21:14); table + e9_place_gain.py gave line_gain YES (reports e9-place-js5-confirm*); "In short" +
Inputs added to the .md by hand (the tool does not write them). Row fields: tiers.T1_shorts (not "T1").
pcb-vy4g CLOSED 10-16 21:36: runs/referee/pcb-vy4g/write_champion_js5.py made js-v5 the place-v2-rs champion
(old fields under replaced_provisional; checked equal at JSON level against `git show HEAD:` copy, not by the
script alone). Tests that pass after a champion edit: scoreboard/ (619 + 2 skip) and eval test_place_pin_spec,
test_p1_release, test_rs_e9 (31). No test reads the live place-v2-rs champion. NEXT: pcb-r0a6 (js-v7 screen vs js-v5's
3 runs) only if joint-search@v7 registered. pcb-gxqw CLOSED.
