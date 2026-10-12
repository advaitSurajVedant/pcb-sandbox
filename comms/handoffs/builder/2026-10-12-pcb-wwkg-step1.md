# Handoff builder: pcb-wwkg step 1 (cycle 20261012-023343-c1)

Done: rip-move trial from stored state 0 (route a) on the 8 place-v2 boards, 16 runs (A base, B rule one).
STEP WORD NO-CLOSE: no board's unconnected fell; completed 0; reach 0.0. No run loaded (load1 <= 2.9).
Informational; router/ and eval/ unchanged; no version. Outputs: runs/builder/js-rip-pv2/ (plan_a.tsv,
trial_a.tsv, README.md, runs/). Scripts: scripts/js_pv2_{common,plan,run,batch,table}.py; test
tests/test_js_pv2_word.py passes.

Bead pcb-wwkg stays IN PROGRESS. Next step (step 2, next cycle): same with route b:
  python3 scripts/js_pv2_plan.py b runs/builder/js-rip-pv2
  python3 scripts/js_pv2_batch.py b runs/builder/js-rip-pv2/runs <board>:<A|B> ... (4 per call, background ok)
  python3 scripts/js_pv2_table.py b runs/builder/js-rip-pv2   -> trial_b.tsv + step word
then README block word and `bd close pcb-wwkg`. Whole step 1 took ~25 min of wall time.
Note: runs end well before 300 s (45-140 s each): moves are fast and mostly make unconnected worse.
