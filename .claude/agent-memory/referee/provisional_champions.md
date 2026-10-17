---
name: provisional-champions
description: pcb-it1r — writing provisional champions into champions.json (e9 block) and why the placement pin move to v34 needs an eval/ edit; state and NEXT as of 2026-10-16 17:03
metadata:
  type: project
---
Script runs/referee/pcb-it1r/write_champions.py writes the e9 block (dev-v2-rs v34 provisional + confirmed v21;
place-v2-rs joint-search@v4 provisional + confirmed grid packing; dev-v2 e7 / dev-v1 / smoke-v1 carried unchanged;
old block under "previous"). Not applied: frozen e7 tools read the LIVE champions.json (verdict_v22_e7 reads
suites.dev-v2's champion_runs_sha256; verdict_v23_e7:433-441 wants the top block e7) → test_verdict_v23_e7 red.
Fix in the test, never the frozen tool. Dashboard (tools/pcb ~11384) reads suites.<name>.champion/since/
champion_evaluator/status ("provisional").
Pin move: e2e.pin() overrides commit only, not command; v34 = router.fr_keepout + 6 switches → default INNER_ROUTER
edit breaks test_p1_release, test_e2e, test_place_v1/v2 (sha-pinned manifests' inner_router), test_holdout_place,
builder tests/test_place_search, e9 tree guard. Lead must choose the mechanism (pcb-it1r notes 17:02).
**Why:** a new champions block always breaks old tests that pinned the then-live state.
**How to apply:** before writing champions.json, run scoreboard/tests on a copy first; budget ~10 calls for test fixes.
