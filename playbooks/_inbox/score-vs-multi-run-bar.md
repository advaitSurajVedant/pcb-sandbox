---
name: score-vs-multi-run-bar
description: Score a candidate against a champion bar that is the mean of several A/A runs, with the one re-run of changed boards, and write line_gain plus the rule A decision (bar_pairing.py, verdict_rerun.py).
roles: [referee]
created: 2026-10-10
verified_by: [pcb-wfb]
---
## When to use
- [score-vs-multi-run-bar-1] (+0/-0) A method-line version needs its verdict on a release whose champion bar is a 3-run mean (scoreboard/champions.json has champion_runs and no champion_run), e.g. e5 on dev-v2 and dev-v1. For a single-run champion use score-candidate-release.

## Steps
- [score-vs-multi-run-bar-2] (+1/-0) Rules before rows. The bead must hold the PAIRING and RE-RUN RULE texts. `bd show <id> --json` to a file (alone in its Bash call), then `uv run python scoreboard/tools/bar_pairing.py prereg --bead-json <file> --out scoreboard/reports/<date>-<cand>-<release>-draft.md --title "..."`. publish and changed refuse to run without it.
- [score-vs-multi-run-bar-3] (+0/-0) Champion side: `bar_pairing.py merge --suite-version <sv> --out-id <champ>-<release>-bar --bar scoreboard/baselines/<bar file> --eval-root <release worktree>` per suite (sha256-checked against champions.json, equal to the bar file board by board).
- [score-vs-multi-run-bar-4] (+0/-0) Candidate first run: a run of eval/jobs/aa_runs.py under the release (same CPUs, budget, seed as the champion's A/A runs). `bar_pairing.py publish --run <summary> --draft <draft> --eval-root <wt>`, then `bar_pairing.py changed --item <sv> <bar file> <summary> ... --draft <draft> --out runs/referee/<dir>/<cand>-changed.json`. Compute no decide() and no line_gain yet.
- [score-vs-multi-run-bar-5] (+0/-0) The one re-run: an aa_runs.py plan whose runs carry "boards" (the changed boards per suite) and a new run id (<cand>-rr); `--dry-run` first, then bare `tools/gpu-run <name> uv run python eval/jobs/aa_runs.py <plan>`. Edit nothing under eval/ or router/ in the launch step (tools/gpu-run refuses a launch with changes there, and needs the job script at the last commit); a plan and spec under runs/ are untracked and need no commit, so plan and launch fit in one step. Open no re-run row until the job has an exit code (bare `tools/gpu-run --status <id>`, once per step).
- [score-vs-multi-run-bar-6] (+0/-0) Verdict step: `git worktree add --detach runs/wt/<name> <release commit>` works from the Bash sandbox (2026-10-10); remove it at the end with `git worktree remove --force`. Edit the CFG block of scoreboard/tools/verdict_rerun.py (ids, job ids, record files, draft and report paths, the known error board) and reset READING to a placeholder BEFORE the first run; its docstring holds the Gain-rule definitions.
- [score-vs-multi-run-bar-7] (+0/-0) `uv run python scoreboard/tools/verdict_rerun.py --eval-root runs/wt/<name> --check` (all checks, no score printed), then without --check, stdout to a file under runs/ (each as a simple command: a chain with && and redirects is refused). It writes runs/eval/<final id>/<suite>/summary.json (A), the report json and md (draft texts copied unchanged, draft removed), the per-board file and the evaluated.txt line. Then fill READING from the numbers and run it once more (same numbers; only the reading changes).
- [score-vs-multi-run-bar-8] (+0/-0) A promote is never applied here: rule A "promote, pending hidden test" means create the hidden-test task (playbook run-hidden-test, need not-worse); champions.json changes only after its yes.

## Verify
- [score-vs-multi-run-bar-9] (+0/-0) --check prints `"check": "ok", "problems": []` and the re-run board counts equal the changed list's (pcb-wfb: dev-v2 12, dev-v1 1). The report json has "line_gain" with exactly verdict, rule, vs; "hidden_test" null with a note unless a run was made. `tools/q uv run pytest -q scoreboard/tests/test_verdict_rerun.py scoreboard/tests/test_bar_pairing.py` (17 pass).

## Pitfalls
- [score-vs-multi-run-bar-10] (+0/-0) An evaluator error row ("legal-completion pruning did not converge", more than MAX_PRUNE_ROUNDS = 30 rounds) counts as a T0 failure with T2 = 0 and can move between boards from run to run (pcb-wfb: NRC2016 in the first run, 4_digit_hex_display in the re-run). "A T0 failure in either run counts", so read the report's prune-rounds section and the "without the error-row boards" arithmetic before telling the lead what decided the verdict. How such a row counts is the human's decision (pcb-bmg), never the report's.
- [score-vs-multi-run-bar-11] (+0/-0) decide() takes a board with one error row as T2 = 0 (mean of rows with a None); line_gain's mean takes the mean of the two rows. The two verdicts can differ; each keeps its own answer.
- [score-vs-multi-run-bar-12] (+0/-0) scoreboard/tools/compare_reports.py imports eval from the main tree: import it only after bar_pairing.release_eval, or release_eval stops with "eval.compare was imported from .../eval/compare.py".
- [score-vs-multi-run-bar-13] (+0/-0) The re-run summary carries meta.subset; never publish it as a baseline and never pair it on its own. The report names the run id and job id of every second row.
