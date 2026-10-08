task: pcb-6sh Measure fr-keepout v5 run-to-run spread on coldfire and video (OPEN, job running)
cycle: 20261008-015258-c1
did:
- Bare `tools/gpu-run --status v5-seeds-20261008-014937`: running. At 01:58, coldfire s0 and s1 were done and s2
  was running; video had not started. Load was 1.72/1.56/1.23. Expected end is about 02:25-02:35 (about 214 s per
  coldfire run).
- Partial result: coldfire s0 and s1 are identical: T2 0.8933 (57/534 unconnected), 0 deletions, fr_final 909.79
  with 48 unrouted, 252 vias, wl_ratio 0.7876, runtime 213.7 s vs job_timeout 203 s. Only routed_sha differs
  (uuids).
- Root cause: router/fr_keepout/__main__.py records the seed but never passes it to Freerouting (`-mt 1`, no seed).
  So the seed axis is inert, and the only run-to-run noise is CPU load against the wall-clock job_timeout. I filed
  builder bead pcb-4ba (P3, discovered-from pcb-6sh) and wrote it in the pcb-6sh notes and in my memory.
- Prepared runs/referee/spread_summary.py <results.jsonl> <out.json>, which prints a per-board table and writes the
  JSON. I tested it on the partial results (runs/referee/v5-seeds-spread-partial.json).
next:
- Bare `tools/gpu-run --status v5-seeds-20261008-014937`, as its own call. On exit 0: `uv run python
  runs/referee/spread_summary.py runs/eval/fr-keepout-v5-seeds/smoke/results.jsonl runs/referee/v5-seeds-spread.json`.
  Then write scoreboard/reports/2026-10-08-smoke-v1-fr-keepout-v5-spread.md with the label "fr-keepout v6 code
  (router commit c2bf1ad), informational (HEAD eval)". It needs: the per-seed table; min/median/max; that coldfire
  and video have no power-typed layer (v6 = v5); that seeds are inert (pcb-4ba). Low-load repeatability is not a
  delta threshold. Give the load-sensitivity evidence (v4 coldfire .745 loaded vs .893 idle; builder v3 .566 vs
  referee .770) and recommend a threshold from it, or a load-controlled protocol. Close pcb-6sh.
- Then claim pcb-8tu (score fr-keepout@v6) in the same step if the slot is free (lead PLAN c20261008-015258).
