task: pcb-lhd  status: IN PROGRESS (steps 1-2 done, step 3 partly)

Done
- Step 1: scripts/classify_unconnected.py (run: uv run python -m scripts.classify_unconnected <routed> <input>).
  bms-c1 v16: 57 unconnected = 31 zone-zone, 12 pad-zone, 7 pad-pad, 7 other (36 GND).
  flat_hierarchy v16-e3: 3 = 2 pad-zone, 1 pad-pad (all GND). Table not yet in a run card.
- Step 2: router/fr_keepout/stitch.py: batch() runs before the old loop (BATCH flag, cap 40): a via per zone-zone pair,
  a track per PTH pad-zone pair (SMD skipped), one refill+score, drop items named in DRC errors, rescore, keep via keep_via.
  4 new tests in tests/test_stitch.py pass (no board).
- Step 3: flat_hierarchy (runs/builder/6sx/fh20, informational): batch added 2 tracks, caused 1 short + 1 error,
  pruned score = unchanged (0,3,0), batch not kept; fallback still gave 3->2 unconnected. T2 .984.

Open
- Pad tracks do not check other-net copper in their path (likely cause of the short). Fix or restrict.
- bms-c1 run b20a was running in the background (runs/builder/6sx/b20a/log.json when done): read the "batch" key of
  stitch info for added/dropped/kept/score and the timing against the 300 s budget.
- Still to run, one board per call: bms-c1 again, custom_pads_test, opulo-inc__lumenpnp__pi-interface__548176, synth-L2-1.
  Copy results to runs/builder/v20/. Then the run card (registry/runs/) with the step 1 table, close pcb-lhd.
- Tips: the Bash hook rejects $VAR expansion, heredocs with braces and quotes, and cd/pipe chains; use Write/Edit for files.
