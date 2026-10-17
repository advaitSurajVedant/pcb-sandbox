# joint-search-v4 on place-v2 under the v34 router pin: one run (informational)

In short: the placement line's best version (joint-search-v4, which tries other placements of each near board in the
router's unused time) was run once with placement's inner router moved from Router v21 to Router v34, the new
provisional champion. It is clean on 19 of the 35 boards (11 small, 7 medium, 1 large). Under the old v21 router it
was clean on 16 in every one of its 3 runs. The 3 extra boards are DasBlinkinput, rgb-strip-controller and wavegen,
none of them clean in any v21 run, and no board was lost. One board still fails integrity or shorts: NavigationThing,
the same board as under v21. This run is now the bar for the next placement versions (joint-search-v5, v6) under the
v34 pin. It is one run, so it is not a confirmed number, and pin-v21 rows are never compared with it for a verdict.
No answer needed.

- Run: joint-search-v4-place-v2-rs-e9-pin34-r1, gpu-run job pin34-js4-20261016-174220 (exit 0, 17:42-18:28),
  job commit 3667dd58, placer commit f51787f3 (`--budget-s 300 --v4`), pin runs/referee/pcb-it1r/pin_v34.json
  (sha256 68900293..., fr-keepout v34 3d4a87c3, 6 switches), CPUs 8-15,24-31, 4 at a time. Tree e9+h3+pin34.
- Table (frozen scoreboard/tools/e9_tables.py): scoreboard/reports/e9-table-place-v2-js4-pin34.md/.json:
  clean 19 of 35 (11/7/1), mean T2 .9519 (uncensored the same), censored 0, counted errors 43, cap 0; layout on the
  19 clean boards: side_by_side .0501, wasted_mm2 15.0994, via_spots 10.1053, area_per_join_mm2 7.5624.
- Against js-v4's 3 pin-v21 runs (runs/referee/pcb-it1r/row1_read.py, informational, not a verdict): gained 3
  (DasBlinkinput_Das_Blinkinput, rgb-strip-controller__autosave-rgb-strip, wavegen_wavegen-alt), lost 0;
  T0/T1 fail: NavigationThing_NavigationThing (unchanged).
- Next: joint-search-v5's screen (job pin34-js5-screen-20261016-182903, launched 18:29) is compared with this row
  by scoreboard/tools/e9_screen.py.
