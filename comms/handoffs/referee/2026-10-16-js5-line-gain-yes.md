# Referee handoff 2026-10-16 21:16 (cycle 20261016-210220-c1)

## Done
- pcb-3wlk CLOSED: joint-search@v5 **line_gain YES** vs joint-search@v4 (pin v34), place-v2-rs, e9, 3 runs against 1.
  Clean 11/9/1 = 21 in r1, r2, r3 (flips 0) vs 11/7/1 = 19; gained WeatherSpot_Weather_station_unit and
  iCE40-IO_ICE40-IO_Rev_A (both medium), lost 0; T0 fails 0; T1 only NavigationThing (1 short) in every run on both
  sides (added 0); P0 fails 0, censored 0; mean T2 .952882 vs .951851 (+.001031). Layout not deciding (way a).
- r3 job pin34-js5-r3-20261016-202122 ENDED exit 0 (35 rows).
- Reports: scoreboard/reports/e9-place-js5-confirm.md/.json (In short + Inputs added by hand),
  e9-place-js5-confirm-table.md/.json. Tool e9_place_gain.py sha 0e27311b unchanged; cfg runs/referee/pcb-3wlk/gain_cfg.json.
- registry/pending.txt: no id missing from scoreboard/evaluated.txt (joint-search@v5 3361f63 already there).

## Next
1. pcb-vy4g (open, 1 step): on this YES, make joint-search@v5 the provisional place-v2-rs champion with
   runs/referee/pcb-vy4g/write_champion_js5.py modelled on runs/referee/pcb-it1r/write_champions.py (place-v2-rs entry
   only; grid packing stays beside it; pin v34 unchanged); then tools/q uv run pytest scoreboard/ and the pin tests
   pcb-it1r ran. No eval/ edit.
2. Then pcb-mqtg (js-v7 screen) only if joint-search@v7 is registered.

## Open
- Hidden test: October 4 of 4 used; no promote decision runs it before November.
