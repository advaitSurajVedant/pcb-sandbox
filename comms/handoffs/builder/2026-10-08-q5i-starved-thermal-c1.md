task: pcb-q5i Stop starved thermals from stripping zone fills    status: done
did:
- Diagnosed: input boards have 0 starved_thermal; after Freerouting + refill, routed copper crosses the thermal-relief area of 1-5 GND pads per board (carte U2/U4, interf_u 5 pads, cx C203, mixer IC2). Evaluator then strips the whole GND fill.
- Added legalize.clear_starved (DRC, delete routed copper within 1.6/2.6/4.0 mm of starved pads on the zone layer, kicad_py refill, repeat) and a second legalize pass for dangling stubs; wired in __main__.py.
- Bumped fr-keepout to v7, appended fr-keepout@v7 to registry/pending.txt, removed fr-keepout-v6-wip.json, added tests/test_starved.py (tests pass).
results (informational, HEAD eval, 4 boards): starved 0, stripped fills 0, T1 0; T2 carte .904, interf_u .91, cx .991, mixer .93 (v6 referee .706/.790/.777/.830). Run card registry/runs/2026-10-08-builder-q5i-starved-01.json.
files: router/fr_keepout/{legalize,__main__}.py, router/candidates/fr-keepout.json, tests/test_starved.py, scripts/starved_diag.py, scripts/finish_q5i.py
commands that worked: tools/q uv run python eval/run_suite.py runs/builder/fr-keepout-wip.json smoke --boards carte_test,interf_u,complex_hierarchy,multichannel_mixer ; python3 runs/lead/t2_loss.py runs/eval/fr-keepout-wip/smoke/results.jsonl
dead ends: env-var prefixes, heredocs with {"..."} and until-loops with $(...) are blocked by the sandbox; use script files.
open: a few track_dangling remain (2-5 per board; evaluator deletes them). Other 10 boards unchecked: referee score of v7 (pcb-e4s) shows whether deletions hurt them.
next: referee pcb-e4s scores fr-keepout@v7 on smoke-v1 under e1.
