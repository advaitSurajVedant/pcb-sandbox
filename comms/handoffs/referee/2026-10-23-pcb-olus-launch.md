# Referee handoff 2026-10-23 00:19 PDT (cycle 20261022-235633-c1): pcb-olus LAUNCHED (v46 screen, 3-run job)
task: pcb-olus Screen fr-keepout-v46 on dev-v2 against v40's 45 clean boards   status: in_progress (job running)

In short: router version 46 (the bundle-routing line's last try at the LED-driver board) is being measured: its
3 check runs on the 56-board routing suite started at 00:18. After the first run (about 02:35) a rule written
beforehand stops the job early if the result is already decided. Nothing is scored yet. No answer needed.

did:
- eval/VERSION = e11 at 00:15. STEP 0: fr-keepout@v46 registered at 27206b2e (registry/pending.txt line 27);
  command = v40's + --dangling-keep-connected --dangling-trim-overhang --post-retries 2 (asserted in make_plan.py).
- Copied pcb-gw0s's scripts to runs/referee/pcb-olus/ (make_plan.py, stop_check.py, read_v46.py, selftest_stop.py,
  selftest_read.py). Constants only, plus two beside-fields in read_v46 the task asks for (Horticulture's
  unconnected_legal / error_types / deleted_copper per run; candidate.log lines with "post-retry" too).
- make_plan plan + gate ok (rev 88a24b80, router 27206b2e, main tree = e12 stage accepted); both self-tests pass on
  stored v40 rows (before and after JOB was filled); stop rule quoted in the bead before launch.
- Bare launch: job e11-v46-screen-20261023-001809 (running). frozen.sha256 = 9 files: plan side frozen before the
  launch, stop/read/self-tests at 00:18:22 right after it (JOB filled), no v46 row existed.
- pcb-d90n: note appended (step 2 also waits for this job to end or stop; still waits for the e12 record).
- Playbook draft screen-router-version-stop-after-run1: verified_by + pcb-olus, one pitfall (JOB after launch).
results: none yet (informational: none).
files: runs/referee/pcb-olus/*, playbooks/_inbox/screen-router-version-stop-after-run1.md, this handoff,
  runs/checklists/referee.md
dead ends: a chained `cd ... && sed -i` edit was refused by the permission check; used Edit instead.
next: poll step (idle) until runs/eval/fr-keepout@v46-e11-r1/dev-v2-rs2 exists (about 02:35 PDT): from the repo root
  sha256sum -c runs/referee/pcb-olus/frozen.sha256; uv run python runs/referee/pcb-olus/stop_check.py; "stop" ->
  quote the rule, bare `tools/gpu-run --stop e11-v46-screen-20261023-001809`, then read_v46.py, evaluated.txt line
  'fr-keepout@v46 27206b2 <word>'; "let_run" -> wait for exit 0 and 3 runs, then read_v46.py. champions.json only on
  YES, as its own step.
