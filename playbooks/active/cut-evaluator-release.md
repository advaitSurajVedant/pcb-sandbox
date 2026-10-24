---
name: cut-evaluator-release
description: After the human commits eval/VERSION for a new evaluator: score-neutral release commit, verify tests, canaries, suite hashes and manifest rebuild, then the RELEASES line
roles: [referee]
created: 2026-10-08
verified_by: [pcb-ahp, pcb-7dt]
---
## When to use
- [cut-evaluator-release-1] (+0/-0) The human committed eval/VERSION = eN for an accepted RFC (e1: pcb-m9f, e2: pcb-ahp). Not for scoring: runs count only after the release commit exists and eval/RELEASES names it.

## Steps
- [cut-evaluator-release-2] (+2/-0) Preflight: `git diff --stat <approved commit> HEAD -- eval/` must list only eval/VERSION (the human's commit) and `git status --short eval/` must be empty. Any other eval/ change since approval needs its own RFC.
- [cut-evaluator-release-3] (+1/-0) Score-neutral edits only: `EVALUATOR = "eN"` in eval/metrics.py; eval/PROTOCOL.md header, §1 (approved commit, RFC, what eN adds, previous release kept in RELEASES), §8 evaluator, §4 suites with sha256, §9 known limits; eval/README.md status line. Never touch frozen manifests (smoke.json keeps "evaluator": "e1", make_smoke.py too).
- [cut-evaluator-release-4] (+2/-0) The driver commits the step; that commit is the release commit. The eval/RELEASES line `eN <release commit> <approved commit> <RFC>` goes in a later step (RELEASES is ignored by the tree check). Make that step RELEASES-only, before any scoring step: in pcb-zxo the line plus a scoring job in one step made the job publish "informational", needed a relabel republish and hit max turns.

## Verify
- [cut-evaluator-release-5] (+2/-0) `tools/q uv run pytest -q eval` exit 0 (155 tests, 119 s for e2; 160 tests, 119 s for e3).
- [cut-evaluator-release-6] (+2/-0) `tools/q uv run python -m eval.run_canaries`: evaluator eN, flagged == total (17), false_positives [] (42 s).
- [cut-evaluator-release-7] (+2/-0) `tools/q uv run python -m eval.suites.build <suite>` per suite: exit 0, manifest_sha256 as in the RFC. It checks every source, reference and input hash and rebuilds only cases whose hashes differ.
- [cut-evaluator-release-8] (+1/-0) Manifest reproducibility without overwriting the frozen one: `make_dev.make(out_root=<scratch>, manifest_out=<scratch>/dev.json)` then compare bytes (script runs/referee/e2-release/repro_dev.py, 45 s, identical true).

## Pitfalls
- [cut-evaluator-release-9] (+0/-0) `python -m eval.suites.make_dev` with no arguments rewrites eval/suites/dev.json in place; use make() with manifest_out for checks.
- [cut-evaluator-release-10] (+1/-0) dev sources are git-ignored builder files (data/boards/<id>/). Keep a restore copy: runs/referee/e2-release/copy_dev_sources.py writes runs/referee/dev-v1-sources/<id>/ plus SHA256SUMS; check it from inside that dir with `sha256sum -c --quiet SHA256SUMS`. One board has no .kicad_pro (193 files for 97 boards).
- [cut-evaluator-release-12] (+0/-0) Evaluator names also sit outside the listed sections (§2 "T4 None in ...", §4 teardrops sentence). Find them all with `rg -n '\be[0-9]\b' eval/PROTOCOL.md eval/README.md` before closing; frozen manifests and make_*.py keep their old name.
- [cut-evaluator-release-11] (+0/-0) `;` in a Bash call is refused headless; chain with `&&` and cd back with an absolute path.
- [cut-evaluator-release-13] (+0/-0) Before any of this, the release RFC must contain the words `eval/VERSION` (or "evaluator release"): pcb's release_in/needs_human grep for them. Without them pcb lists it as a lead-handled "decide" request and its Approve never writes eval/VERSION (e12, 10-22..10-23: four owner yes answers, file stayed e11). Check: `tools/pcb requests-json` shows the RFC with kind "release" and human true. Edit the RFC only while no approval is queued (~/.local/state/pcb/decisions/ empty for it: pcb drops an approval when the file's hash changes).
