# Referee handoff 2026-10-23 04:50 PDT (cycle 20261023-035804-c1): pcb-yca1 bundle-core v1 screen launched
task: pcb-yca1 Score bundle-core versions on dev-v2 like router versions   status: partial (screen running; in_progress)

In short: the first version of our own bundle router is now being scored on the 56-board routing suite (three runs,
with the lead's stop rule after the first). Two things had to be settled before the start, both written down: a
one-line bug in my own planning script (it looked for the wrong file at the champion's commit), and the builder's
missing line in the waiting list, which I waived because no number depends on that list. No result yet.

did:
- STEP 0 met: router/candidates/bundle-core.json reads bundle-core-v1 at a43e6a07; eval/VERSION e11.
- make_plan.py plan 1 a43e6a07 -> cfg.json, specs r1-r3, plan.json (release 88a24b80, CPUs 8-15,24-31, 600 s).
- FIX 1 (runs/referee/pcb-yca1/FIXES.md): expected_spec() read v40's command from bundle-core.json at da9944fc;
  now V40_FILE = fr-keepout.json. Old file make_plan.frozen-0354.py.txt. selftest_plan.py passes (it had hidden the
  bug by swapping CAND_FILE).
- WAIVER 1: frozen gate's only problem "bundle-core@v1 not in registry/pending.txt"; gate_waiver1.py passes on exactly
  that (waiver1.json). Builder bead pcb-7b3r appends the line (ADR-0004: builder appends; no number reads it).
- Launched bare: job e11-bc1-screen-20261023-044108; make_plan.py job recorded job.txt.
- req_list.py (lead's 035804 add-on: small/medium boards whose summary says req "proxy" or has no req), self-test
  passes; frozen before any row. frozen.sha256 = 16 files, all OK.
- First board (4_digit_hex_display) done at 04:43 (plumbing only, score not read): its BUNDLE_CORE_SUMMARY line is
  present with req "list" (the harness lookup works), no traceback, no handoff_failed. The line prints only after
  the hand-off (router/bundle_core/__main__.py:68).
next:
- Poll step after runs/eval/bundle-core@v1-e11-r1/dev-v2-rs2 exists in the MAIN tree (about 07:00 PDT; aa_runs copies
  a run only when it is done): from the root `sha256sum -c runs/referee/pcb-yca1/frozen.sha256`, then
  `uv run python runs/referee/pcb-yca1/stop_check.py`; action stop -> quote the rule, bare `tools/gpu-run --stop
  e11-bc1-screen-20261023-044108`; let_run -> wait for exit 0.
- Read: read_core.py (stopped or full) + req_list.py; append "bundle-core@v1 a43e6a07" to scoreboard/evaluated.txt
  only once pcb-7b3r's pending line exists; champions.json only on YES, as a separate step.
- pcb-d90n step 2 waits for this job AND the e12 record.
commands that worked: uv run python runs/referee/pcb-yca1/make_plan.py plan 1 a43e6a07; gate_waiver1.py;
  tools/gpu-run e11-bc1-screen uv run python eval/jobs/aa_runs.py runs/referee/pcb-yca1/plan.json (bare);
  make_plan.py job <id>; req_list.py --selftest.
dead ends: `uv run python -c` with a multi-statement string needed approval (Read the spec instead); awk refused.
