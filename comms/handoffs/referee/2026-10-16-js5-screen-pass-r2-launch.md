# Referee handoff 2026-10-16 19:22 (cycle 20261016-185206-c1): js-v5 screen PASS, confirm run 2 launched

In short: the new placement version (joint search v5: every placement variant routed at once) was screened in one
run against the line's best (joint search v4, both under the provisional v34 router). It made 21 of 35 boards clean
against 19, lost none, added no integrity or short failure. That is a screen pass, not yet a gain: two more runs
are needed. The first of them is running now; the second follows it, then the gain word. No answer needed.

Task pcb-3wlk (in progress).
- Screen job pin34-js5-screen-20261016-182903 ENDED exit 0 (~19:19, 50 min). Word SCREEN PASS rule (a):
  scoreboard/reports/e9-screen-joint-search-v5.md/.json, table e9-screen-joint-search-v5-table.md/.json.
  js-v4 19 (11/7/1) vs js-v5 21 (11/9/1); gained WeatherSpot_Weather_station_unit, iCE40-IO_ICE40-IO_Rev_A;
  lost 0; T0/T1 1 each side, none added; mean T2 .951851 -> .952707.
- scoreboard/evaluated.txt: `joint-search@v5 3361f63` appended (registration commit).
- r2 = job pin34-js5-r2-20261016-192022 (19:20:22, job commit 8b43b07c), argv = the screen's except the run id
  (same_cmd.py true); gate runs/referee/pcb-3wlk/gate_r23.py r2 ok.
- Verdict cfg runs/referee/pcb-3wlk/gain_cfg.json written before r2 had rows (frozen e9_place_gain.py, sha 0e27311b;
  bar js-v4 pin34 r1, best_mean_T2 .951851).

## Next
1. Poll `tools/gpu-run --status pin34-js5-r2-20261016-192022` (expect ~50 min, end ~20:10).
2. On exit 0: `python3 runs/referee/pcb-3wlk/gate_r23.py r3` must print ok; launch bare:
   `tools/gpu-run pin34-js5-r3 uv run python eval/jobs/place_release.py joint-search-v5-place-v2-rs-e9-pin34-r3 --source placer --manifest eval/suites/rs/place-v2-rs/place-v2-rs.json --jobs 4 --cpus 8-15,24-31 --commit 3361f630 --cmd "uv run python -m router.search.place_search INPUT.kicad_pcb FIXED.json OUT.kicad_pcb --budget-s 300 --v4 --wide" --pin-spec runs/referee/pcb-it1r/pin_v34.json`;
   then `python3 runs/referee/pcb-3wlk/same_cmd.py <job> r3`; add the job id to gain_cfg.json records and its commit
   to the note before r3's rows.jsonl is born (~2 min).
3. After r3: the e9_tables.py command in gain_cfg.json's note, then
   `uv run python scoreboard/tools/e9_place_gain.py runs/referee/pcb-3wlk/gain_cfg.json`; close pcb-3wlk with
   line_gain {verdict, rule, vs "joint-search@v4 (pin v34 run)"}; a yes promotes nothing (lead records the best).
