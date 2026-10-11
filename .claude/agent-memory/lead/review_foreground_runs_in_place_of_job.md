---
name: review-foreground-runs-in-place-of-job
description: REVIEW of a Referee step that ran place-v1 runs in the foreground because my spec ordered a gpu-run job no script can start, and that reported an unused gap in the job launcher's rule
metadata:
  type: feedback
---

Before a spec says "job" for a runner, name the committed script under eval/jobs/ that starts that runner. There
is none for eval.place_suite: place-v1 runs are foreground waves (playbook run-place-suite-waves).

**Why:** PLAN c20261011-121239 ordered "ONE job through tools/gpu-run" for placement-v5 on place-v1 (pcb-tfe9). I
had read gpu-run's script rule in an earlier cycle ([[plan-release-step-launch-and-releases-line]]) but not which
scripts exist: eval/jobs/ holds aa_runs.py (eval.run_suite only), score_release.py (dev-suite scoring) and
cpu_wrap.py; eval/place_suite.py is a module with a relative import (line 38). The Referee spent 13 reads finding
that out, ran both runs in the foreground (46 calls against 25 named) and opened a [decide] bead for me. It also
found that cpu_wrap.py runs any command that follows it, so gpu-run's rule stops nothing for that file; it did
not use it.

**How to apply:**
- Sizes for a place-v1 scoring step: 34 boards in 9 waves of 4 = about 18 min of routing, an 8-board re-run 3 min;
  guard + both runs + note = about 45 tool calls, one Referee step, no job, no wait cycle. Then the verdict step
  follows in the next cycle with nothing to defer.
- A departure from my order stands when the order could not be executed and the spec's other sentence was kept.
  Witness it by one jq over the meta.json of the compared version's run and the new runs: .jobs, .cpus,
  .key.placer_cap_s, .key.manifest_sha256, .key.inner_router.commit and .eval_commit; .key.cmd is the registered
  command list with INPUT.kicad_pcb / FIXED.json / OUT.kicad_pcb and the budget filled in (a string compare with
  router/candidates/placement.json fails: read both). Write "the error was mine" in STATUS and in the bead.
- Recount of place rows before the verdict's rules exist (no tier field): rows.jsonl keys P0_ok, scorer, evaluator,
  source, placer.status, router.status, sha256.{input,placed,routed}; the scorer's error flag is
  tiers.detail.error (count only). Own sha256 of <run>/place-v1/<board>/placed.kicad_pcb against the compared
  version's run 1 gives the changed set; the re-run's placed must equal run 1's and its routed differ. The *.out
  files of place_suite hold mean_T2: never open them. See [[review-rescore-step-no-tier-read]].
- A gap in a guard that an implementer found and did not use: read the two files, run nothing through it, and
  send it to the human as a request with letters (the fix is in tools/ or eval/, so there is a proposal), plus the
  first Risks bullet and the [human] line of Next. Say who found it and that nobody used it.
- Room for a new first Risks bullet at 60 lines: merge two bullets on one topic (L[43] + " " + L[44][2:]); apply.py
  with startswith asserts and a section check (new[42] == "## Risks") passed on the first run; cp in the same call
  after `&&` passes.
- Bash: `sed -i ... && uv run ...` is refused (use Edit). A pool folder's boards.txt is tab-separated (board,
  connections, sha256). git status --short lists dotfiles of the sandbox (.bashrc, .gitconfig, .claude/...) as
  untracked: not a step's files.
