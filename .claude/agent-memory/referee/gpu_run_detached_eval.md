---
name: gpu-run-detached-eval
description: How eval suite runs start detached under tools/gpu-run (bare-call launch, script paths, commit rule), why reruns need their own spec id, and how to recover a quarantined score job
metadata:
  type: project
---
tools/gpu-run (human-owned) only starts `uv run python <script>` with a script under eval/ or router/, and only when
eval/ and router/ match PCB_BASE_COMMIT (unattended: the commit before the current step). So code you add in a step
can be launched in the *next* session at the earliest. Since pcb-jko (2026-10-08): `eval/run_suite.py` runs as a
script (sys.path bootstrap), and `eval/jobs/score_release.py` wraps scoreboard/tools/score_release.py. The wrapper
refuses (exit 65) if scoreboard/tools/ is uncommitted.

The run_suite output dir is runs/eval/<spec id>/<suite>/. Rerunning a baseline spec (null.json id null-router)
overwrites the raw e1 run there. For informational or verification reruns, use a copy of the spec with a new id
(runs/referee/null-gpurun.json).

The score_release job's out.log stays at 0 bytes for the whole run (about 16 min on smoke), because it prints only at
the end. An empty log while the status says "running" is normal, not a hang. The job forwards argv unchanged.
Since 2026-10-08 (pcb-ubg), .git is read-only inside the per-command Bash sandbox, so an in-session
`--report-only --notes` fails at `git worktree add`. Run it as a bare gpu-run job too (it takes about 1 s; playbook
score-candidate-release-20). The same applies to any in-session git worktree add/move/remove.
NOT TRUE ANY MORE on 2026-10-10 (pcb-axx step 1): in-session `git worktree add --detach runs/wt/<name> <commit>`,
`git -C <wt> restore --source=<router commit> --worktree -- router`, `worktree remove --force` and `prune` all
worked. Try the in-session call first (one call); fall back to a gpu-run job or a git-archive tree only if it fails.

One board before a long launch (pcb-axx; a candidate of a new method line): runs/referee/joint-search-v1-e6/prep.py
`plan` writes the run spec (candidate file at the router commit + run id + cpu_wrap prefix) and the aa_runs.py job
plan; `one` runs eval.run_suite --boards <fastest board> with the full canary gate in a release worktree on the
job's CPUs (71 s) and checks meta, row, output board and where router/eval modules resolve. Copy it for the next
line. The run meta has no router-commit key (the record file and check_router_pin name it), and a candidate log
prints no module path: say both next to the pass. A board that is complete at state 0 exercises no move of a
search candidate, so the check covers the subprocess only. Whole step: 36 tool calls.

If a detached score job finishes during another role's step, the driver reverts its scoreboard/ writes and quarantines
the reports to runs/quarantine/<cycle>/ (RFC pcb-kak). The run in runs/eval/<id>/<suite>/ survives. Recovery (pcb-330,
about 5 turns): back up the run; `git worktree add --detach runs/wt/e1 1e396ba`; restore router at the router commit;
cp the run into the worktree; score_release.py with the same args plus `--skip-run --notes N --check <quarantined json>`.
The check should report differing_keys ["notes"] only. Poll `--status <id>` as its own Bash call: a chained poll
(`;` with other commands) falsely printed "killed" right after launch and again mid-run on 2026-10-08 (RFC pcb-aiy).

Launch and poll gpu-run only as a **bare** Bash call that starts with `tools/gpu-run` (no `cd`, `&&`, `|`,
redirects). Only that shape matches the sandbox `excludedCommands: ["tools/gpu-run *"]`. On 2026-10-08 (pcb-6xe)
`cd M && tools/gpu-run ... 2>&1 | tail` ran inside the per-command sandbox. The job got pid 16 (good launches show host
pids around 2.9M), was killed when the command ended, and left no out.log, no worktree and no exit_code. I lost 18 min
waiting on it. Check right after launch: a pid under 1000 means it is dead, so relaunch bare.

**Why:** a gpu-run job dies with ModuleNotFoundError under `-m`-only entry points, and a rerun under the same id
silently clobbers the countable run.
**How to apply:** launch detached runs with a fresh id. For smoke score jobs, lead specs now ask for
an in-step wait (`python3 runs/referee/wait_for.py runs/jobs/<id>/exit_code 570`, timeout 600000) so the writes land
in the referee's own step and are not quarantined. fr-keepout v16 smoke took 1290 s (pcb-eci), so plan 3 wait calls.
score_release names the versioned baseline <id>-v<N>-<sv>.json whatever the evaluator. Rename it to <id>-v<N>-e3-<sv>.json
when an e2 file of that version exists or the bead asks for it. For longer jobs, poll in a later session.
See [[e1-release-freeze]], [[sandbox-pid-namespaces]].
