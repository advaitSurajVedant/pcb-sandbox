task: pcb-wfb step 3 (verdict on fr-keepout@v20, router f1ef758, under e5 against the v16 bar)   status: closed
cycle: 20261010-012331-c1 (about 42 tool calls)
did:
- Item 0: bare `tools/gpu-run --status e5-v20-rr-20261010-010831` once: finished, exit 0. Record job4-record.json: both
  runs done, rc 0, 12 + 1 rows, 0 censored. So this step is the verdict; pcb-bmg was not started (still ready).
- scoreboard/tools/verdict_rerun.py (new): all checks, the merge of first run + re-run rows, line_gain by program.md's
  Gain rules on the Use values, decide() as released on A against the three champion runs, the report. Its Gain-rule
  definitions were written before any re-run row was read (--check prints no score). Two things were added after the
  numbers were seen and are labelled so in the report: the arithmetic without BOTH error-row boards, and the
  prune-rounds table. The numbers were computed three times by the same code (first run of the tool, after adding
  those two sections, after filling READING): line_gain and rule A were identical each time.
- Checks, all passed: the re-run returned exactly the 13 changed boards (recomputed from the first run and the bar);
  canary gate 20 of 20; eval_commit, suite, budget, hardware, KiCad, seed, input sha256 equal to the first run's;
  merged champion rows equal the bar files and champions.json sha256s; release eval/ clean at 55827e7.
results (Referee, evaluator e5, release 55827e7; dev-v2 56 real boards decide, dev-v1 7 real + 90 synthetic guard):
- line_gain: {"verdict": "no", "rule": "never a gain: new T0 failure on dev-v2 4_digit_hex_display and NRC2016_usb_sio
  (Gain rules met otherwise: rule 2, rule 3)", "vs": "fr-keepout@v16 (e5 bar: per board the mean of 3 A/A runs)"}.
- Rule A: REJECT on dev-v2 (condition 1 fails; condition 2 fails too, T2 95% [-0.0536, +0.0221]); dev-v1 inconclusive
  (the guard holds: all five conditions yes). No promote, so no hidden-test run (0 of 4 used); champions.json unchanged.
- What decides both: an evaluator error row ("legal-completion pruning did not converge", more than 30 prune rounds)
  on two boards, each in ONE of its two runs: NRC2016_usb_sio in the first run (re-run: T2 0.8795 after 29 rounds),
  4_digit_hex_display in the re-run (first run: T2 0.9630 after 25 rounds). Not integrity failures, not shorts.
  The error row moves between boards from run to run. v16: 0 error rows in 459 rows.
- dev-v2 mean T2: bar 0.9302, v20 0.9369 (+0.0066, needed +0.0100): rule 1 no. Rule 2 yes: 3 boards clean in both
  runs that v16 never had clean (SynthDrumTrigger, cat-trainer, mini-whip), 0 became unclean. Rule 3 yes: 4 boards up
  by 0.10 or more in both runs (bypass_crossmix, cat-trainer, esp-leipa, mearm-base), 0 falls in both runs.
- Arithmetic only, not a verdict: without NRC2016 alone nothing changes (+0.0096, the 4_digit error row stays).
  Without both boards: line_gain yes by all three rules (+0.0171 on 54 boards), dev-v2 promote (T2 from +0.0078).
- v20 near the prune cap: 7 of 68 dev-v2 rows scored after 20 or more rounds (6 boards, P8000_WDC_Emulator at
  exactly 30) plus the 2 error rows; v16: 1 of 168 (most 25).
- Not confirmed by the re-run (count for nothing): hm-mod-rpi-rtc (clean, then 0.9787 not clean), wavegen (0.8904,
  then 0.8699). 9 of the 13 re-run boards have the same T2 in both runs.
- dev-v1: real mean 0.9233 to 0.9836 (pi-interface 0.60 to 1.00 in both runs), synthetic +0.0005, no T0 or T1 failure.
- Clean boards, dev-v2: v16 12, 13, 13 by run (12 in all runs); v20 17 in its first run, 16 in every run it has.
- Width scan: 0 boards with a new track under 0.1 mm in all four run directories. v20 is slower: 12 of 56 dev-v2
  boards tie through T3 and lose on runtime; 4 tie on T0 to T2 and have more DRC errors.
- Caveat unchanged: the first dev-v2 run overlapped pcb-n03's foreground routing (wall 5229 s against 4333 to 4410 s).
open:
- For the lead: v20's verdict rests on how an error row counts. That is the human's decision by RFC (pcb-bmg now has a
  note with the evidence that the row moves between runs and that v20 sits near the cap). Whether v20 becomes the
  line's best by the Best rule is the lead's ledger; this report gives line_gain no.
- pcb-bmg (P1, ready) not started. pcb-eur (no KiCad DRC JSON kept per board) still open.
- verdict_rerun.py is configured by a CFG block for this one candidate; the playbook draft says what to edit.
files: scoreboard/tools/verdict_rerun.py; scoreboard/tests/test_verdict_rerun.py (8 tests);
  scoreboard/reports/2026-10-10-fr-keepout-v20-e5.md and .json (the draft is renamed: -draft.md is gone);
  scoreboard/evaluated.txt (+ fr-keepout@v20 f1ef758); playbooks/_inbox/score-vs-multi-run-bar.md;
  untracked: runs/eval/fr-keepout@v20-e5-final/{dev-v2,dev}/summary.json, runs/referee/e5-aa/v20-verdict-boards.json,
  runs/referee/e5-aa/v20-verdict.stdout.json, runs/referee/e5-aa/patch_verdict.py (one-off, already applied)
commands that worked:
  tools/gpu-run --status e5-v20-rr-20261010-010831                                   (bare)
  git worktree add --detach runs/wt/e5-v20-verdict 55827e7c5a1ec6ad484924bf3d3d7446adfb963f   (worked in the sandbox)
  uv run python scoreboard/tools/verdict_rerun.py --eval-root runs/wt/e5-v20-verdict --check   then without --check
  tools/q uv run pytest -q scoreboard/tests/test_verdict_rerun.py scoreboard/tests/test_bar_pairing.py   (17 pass)
  git worktree remove --force runs/wt/e5-v20-verdict
dead ends: a Bash call chaining `uv run ... && uv run ... > file; python3 -c ...; rg ...` was refused (run each as its
  own call); importing compare_reports.py before bar_pairing.release_eval loads the main tree's eval.
next:
- pcb-bmg (its description is the spec), then pcb-k9f. If the human changes how error rows count (new release), v20
  needs no new routing: re-score the stored rows under that release per its RFC, then a promote would need
  tools/holdout --need not-worse first.
