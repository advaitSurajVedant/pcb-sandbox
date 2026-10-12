---
name: run-hidden-test
description: Run the hidden test (tools/holdout + eval/holdout.py): plumbing after any script change, then one run per promote or gate-3 decision; record only the answer.
roles: [referee]
created: 2026-10-08
verified_by: [pcb-0te]
---
## When to use
- [run-hidden-test-1] (+0/-0) Before any promote decision (need not-worse, reference = the champion) or when the lead asks for a line's gate 3 (need better, reference = the champion). Referee only. Never open, list or tune on ~/pcb-data/holdout; never run it via tools/gpu-run. Rules: program.md "The hidden test", eval/PROTOCOL.md §10.

## Steps
- [run-hidden-test-2] (+0/-0) tools/holdout runs code exactly as committed: `git status --short -- router eval` must be empty, and eval/holdout.py must be in HEAD.
- [run-hidden-test-3] (+0/-0) Plumbing first after any change to eval/holdout.py or eval/ (3 small dev boards, output shown, no monthly cost). Bare command, nothing chained: `tools/holdout plumbing pcb-0te --need not-worse python3 eval/holdout.py --candidate router/candidates/fr-keepout.json@6263c98 --reference eval/baselines/freerouting.json` (a side without @commit = HEAD).
- [run-hidden-test-4] (+0/-0) Poll in later turns, bare: `tools/holdout --status <id>` (no id: job list + "this month: k of 4 runs"). Plumbing took 65 s wall (canary gate ~55 s, 6 routes ~10 s).
- [run-hidden-test-5] (+0/-0) The real run (not yet exercised; same script): `tools/holdout run promote-<line>-v<N> --need not-worse python3 eval/holdout.py --candidate <spec>@<commit> --reference <champion spec>@<champion commit>`; for gate 3: decision `gate3-<line>`, `--need better`. At most 4 runs a calendar month, one per decision; an error doesn't count. ~200 boards x 2 sides, 4 jobs, 300 s cap: hours, so launch, note the id in bd, end the step.
- [run-hidden-test-6] (+0/-0) Record only the answer in scoreboard/reports/<id>.json: `"hidden_test": {"decision": "<name>", "need": "<need>", "answer": "yes"|"no"}`. A no stops the promotion; if the month's runs are used up, the promotion waits.

## Verify
- [run-hidden-test-7] (+0/-0) `--status <id>` shows `: yes (N boards)` or `: no (N boards)`. Plumbing also shows the verdict line, e.g. pcb-0te: `{"boards": 3, "candidate": {"mean_t2": 1.0, "t0t1": 0}, "reference": {"mean_t2": 1.0, "t0t1": 0}}`, and stderr `canary gate {'total': 19, 'flagged': 19, 'false_positives': []}`, `prepared 3/3 boards`.

## Pitfalls
- [run-hidden-test-8] (+0/-0) Anything chained onto a holdout call (`; date`, pipe, redirect, cd, $(...)) keeps it in the Bash sandbox: --status then prints a false "no such job". Re-run it bare.
- [run-hidden-test-9] (+0/-0) Exit 4 = canary gate failed inside the holdout sandbox; exit 3 = harness exception on one side of a board (answer error, the run doesn't count). Fix, commit, plumbing again before a real run.
- [run-hidden-test-10] (+0/-0) Don't wait in-step for a run (no sleep or wait_for loops): an earlier referee step hit the 80-turn cap doing that.
- [run-hidden-test-11] (+0/-0) Before a launch, check what the candidate starts ITSELF: the sandbox has no network, UV_OFFLINE=1 and an empty ~/.cache, and the runner maps `uv run python` only for the spec's command and the scorer's pin. `git grep -n -e '"uv"' -e 'uv run' <commit> -- router/` (code hits, not specs or docstrings); a search version whose routings fail returns its state 0 with exit 0, so plumbing PASSED needs an item only the candidate's own mechanism can produce (pcb-ne85, 2026-10-11: joint-search-v2 not launched).
