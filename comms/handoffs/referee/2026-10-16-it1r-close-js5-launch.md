# Referee handoff 2026-10-16 18:33 (cycle 20261016-175957-c1)

## Done
- pcb-it1r CLOSED. Job 1 pin34-js4-20261016-174220 ended exit 0 at 18:28 (job commit 3667dd58). Row 1 published,
  informational: scoreboard/reports/e9-table-place-v2-js4-pin34.md/.json (frozen e9_tables.py) and
  e9-pin34-js4-row1.md. joint-search-v4 under pin v34 is clean on 19 of 35 (11/7/1), mean T2 .9519, censored 0,
  T0/T1 NavigationThing (unchanged). Against its 3 pin-v21 runs (16 every run): +3 boards never clean under v21
  (DasBlinkinput, rgb-strip-controller, wavegen), lost 0 (runs/referee/pcb-it1r/row1_read.py).
- pcb-3wlk CLAIMED; job 2 LAUNCHED 18:29: pin34-js5-screen-20261016-182903 (job commit 42a42d7f) = joint-search@v5
  (registration commit 3361f630, v4 command + `--wide`), run id joint-search-v5-place-v2-rs-e9-pin34-r1, pin v34,
  CPUs 8-15,24-31, 4 at a time. Plan runs/referee/pcb-3wlk/screen.json; gate runs/referee/pcb-3wlk/gate.py (ok).

## Next (pcb-3wlk)
1. `tools/gpu-run --status pin34-js5-screen-20261016-182903` (about 45-50 min: ends about 19:15-19:20).
2. On exit 0: `uv run python scoreboard/tools/e9_tables.py place-v2-rs scoreboard/reports/e9-screen-joint-search-v5-table
   runs/eval/joint-search-v4-place-v2-rs-e9-pin34-r1/place-v2-rs::3667dd58
   runs/eval/joint-search-v5-place-v2-rs-e9-pin34-r1/place-v2-rs::42a42d7f`, then `uv run python
   scoreboard/tools/e9_screen.py scoreboard/reports/e9-screen-joint-search-v5-table.json
   scoreboard/reports/e9-screen-joint-search-v5 joint-search-v4-place-v2-rs-e9-pin34-r1
   joint-search-v5-place-v2-rs-e9-pin34-r1`. First line of the report: bar = js-v4's pin-v34 row (one run).
3. Append `joint-search@v5 3361f630` to scoreboard/evaluated.txt.
4. On PASS: confirm runs r2, r3 (same argv as screen.json, run ids -r2, -r3, one job at a time; gate.py needs the
   run id swapped: copy it). On FAIL: publish the word and close.

## Notes
- js-v6 (pcb-rk4p) is in progress on the builder side; router/search/place_search.py moved at 42a42d7f, so every
  js run pins its own registration commit.
- A foreground wait (runs/referee/wait_job.py <id> 570, timeout 600000) bridged the last 20 min of job 1 so job 2
  launched in this step.
