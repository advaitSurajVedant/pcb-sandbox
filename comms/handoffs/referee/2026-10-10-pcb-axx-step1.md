task: pcb-axx (joint-search-v1, gate 1 rows under e6), STEP 1 = launch   status: step DONE, bead DEFERRED +2h (step 2 waits for STATUS.md Next and the job's exit code)
cycle: 20261010-144258-c1 (36 tool calls, budget 30: one call lost to a refused compound command; interim bd note at
call 23, the launch note at call 30, this file at 31, then 5 calls of memory and handoff edits)

RESULT (no row of the suite run exists yet; nothing here is a score)
- LAUNCHED: tools/gpu-run job joint-search-v1-e6-20261010-145554, 14:55:54, host pid 3055698, "running" at one poll.
  Plan runs/referee/joint-search-v1-e6/job1.json: release_commit cce1b7c, worktree runs/wt/joint-search-v1-e6-job1
  (HEAD cce1b7cd by git rev-parse there at 14:56), CPUs 0-7,16-23, 2 runs of joint-search@v1-e6: dev-v2, then dev,
  router_commit 82570db. Dry run: "problems": [].
- Spec runs/referee/joint-search-v1-e6/joint-search-v1-e6.json = router/candidates/joint-search.json at 82570db
  (version 1) with the run id, the cpu_wrap prefix and a run block, as the e6 A/A specs of v21 are built.
- Machine at the launch: uptime 14:55:49 load 0.46 0.57 0.89; /proc/pressure/cpu some avg10 0.00 avg60 0.00
  avg300 0.00; cpu_load.py busy .011 and .013 on the two CPU groups, 0 CPUs over 50%. No other routing seen.

ONE BOARD FIRST (item b): passed
- Board pcbench__Neptune-Hardware_DataAcquisitionBoard (6.17 s, the fewest in v21's stored e5 dev-v2 rows,
  runs/eval/fr-keepout@v21-e5; the e6 A/A rows were not read). Run id joint-search@v1-e6-one, foreground, 14:54:21
  to 14:55:32 (70.8 s with the full canary gate, 20 of 20), CPUs 0-7,16-23, in runs/wt/axx-one at cce1b7c with
  router/ at 82570db (check_router_pin: 23 files, 0 mismatch, 0 extra; eval/ clean).
- Row: status ok, evaluator e6, eval_commit cce1b7cd7646, T0 ok, T1 0, T2 1.0, T3 0, runtime 6.776 s.
  candidate_info holds state0 = fr-keepout's own line (freerouting_exit ok, unrouted 0) and moves [] (the board is
  complete at state 0, so the loop plans no move). s0/routed.kicad_pcb exists (70873 bytes).
- Two things are not as the bead words them:
  1. The run meta has no router-commit key. The router commit is named by the record files (one-record.json,
     job1-record.json) and the byte check, as in the A/A jobs.
  2. The candidate log prints no module path. That state 0 ran from the pinned tree rests on: router.fr_keepout,
     router.search and eval.metrics resolve under runs/wt/axx-one with the same uv command and cwd; loop.py:132
     starts state 0 as `sys.executable -m router.fr_keepout` with the inherited cwd; the row holds 0 paths outside
     the worktree.
- Kept: runs/eval/joint-search@v1-e6-one/dev-v2, runs/referee/joint-search-v1-e6/one-record.json,
  runs/logs/axx-one-board.log. The check worktree was removed before the launch.

NOT DONE / NOT CHECKED
- The one-board check exercised state 0 only: no move ran on that board, so the route move
  (reroute.reroute from the pinned tree) is first exercised by the job itself.
- No poll after 14:56. The job's end is an estimate only: v21 took 73.5 min on dev-v2 and about 13 min on dev;
  this candidate uses more of the 300 s on boards that are incomplete at state 0.
- runs/state/load.tsv for the job's window: step 2 reads it.

NEXT
- pcb-axx step 2 when STATUS.md Next names it and `tools/gpu-run --status joint-search-v1-e6-20261010-145554` shows
  exit 0: rows from runs/eval/joint-search@v1-e6/{dev-v2,dev}, the re-run rule and the gate 1 verdict as the bead
  fixes them.
- NO ROUTING BESIDE THIS JOB by any role until it ends. My other steps named in STATUS.md Next (pcb-6wn step 2,
  pcb-npg steps 2 and 3) route nothing; KiCad DRC in them goes on CPUs 8-15,24-31 with start and end noted.

FILES
- runs/referee/joint-search-v1-e6/prep.py (plan | one), job1.json, joint-search-v1-e6.json,
  joint-search-v1-e6-one.json, one-record.json. Nothing under eval/ or scoreboard/ changed.
- In-session `git worktree add`, `restore --worktree`, `worktree remove` and `prune` all worked in this cycle
  (my memory said .git was read-only in the sandbox; updated).
