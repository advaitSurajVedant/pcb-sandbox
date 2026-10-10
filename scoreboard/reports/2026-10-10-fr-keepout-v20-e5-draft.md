# DRAFT: fr-keepout@v20 (router f1ef758) under e5 against the champion bar fr-keepout@v16, dev-v2 and dev-v1 (pcb-wfb)

Status: draft, NO verdict. Nothing in this file is a result until the report of the verdict step exists.
The two rule texts below are copied unchanged from the description of bead pcb-wfb (updated 2026-10-10T07:25:40Z) by scoreboard/tools/bar_pairing.py prereg, before any row of the candidate was read. They are not changed afterwards (the tool refuses to rewrite them).

## Pairing (sha256 1c74092aac89)

```text
PAIRING, fixed here before anyone has seen v20's scores. Copy it into the report with the re-run rule.
- v20 is paired with ALL THREE champion runs together, never with one of them: B = the rows of the three files in
  scoreboard/champions.json suites.<suite>.champion_runs (check each against champion_runs_sha256), 3 rows per
  board. The released eval.compare.decide groups rows by board and averages them (board_value: T2 and T3 = mean
  of the rows, clean = share of the rows, T0 true only if every row is), so this is the published bar, and
  PROTOCOL section 6 runs as released, with no change in eval/. Lead check at this PLAN: the five same-condition
  fields (evaluator, suite and sha256, budget, hardware, KiCad) are equal in the three v16 dev-v2 metas and v20's.
- How, with no code change: one merged champion summary per suite, runs/eval/fr-keepout@v16-e5-bar/dev-v2/summary.json
  and .../dev/summary.json = meta of run aa1 plus a merged_from list (the 3 paths and sha256s), rows = the three
  runs' rows one after another (jq -s over the three files; 168 and 291 rows). Then
  scoreboard/tools/report_candidate.py --candidate fr-keepout@v20-e5 --run <v20 summary> --champion
  fr-keepout@v16-e5-bar --eval-root <the 55827e7 worktree> --router-commit f1ef758 reads that file (an id that
  is not champions.json's champion falls through to runs/eval/<id>/<suite>/summary.json, lines 85-88). If you
  would rather teach report_candidate.py to read champion_runs, that is yours to choose (scoreboard/tools/, not
  eval/), as long as B is the same 3 x N rows. Never pair with runs/eval/fr-keepout@v16/ (e2 rows).
- A after the re-run: v20's first-run rows plus the re-run rows of the changed boards (2 rows for those boards),
  merged the same way into runs/eval/fr-keepout@v20-e5-final/<suite>/summary.json.
- Two verdicts, both reported. line_gain: program.md's Gain rules on the values of the re-run rule's "Use" item
  against the bar file. Rule A (promote / reject / inconclusive): decide() as released on A and B above. Where
  they differ, each keeps its own answer: a board clean in 3 of 3 v16 runs and in 1 of v20's 2 runs fails
  section 6 condition 4 (no promote) and is not "became unclean" for line_gain. Say so in the report if it happens.
```

## Re-run rule (sha256 66b1becb6e10)

```text
RE-RUN RULE, fixed here before anyone has seen v20's scores (program.md, Gain: "the Referee may re-run the boards
that changed once, decided before it sees their new scores"). Copy it into the report before you open the rows and
do not change it afterwards. Where program.md's text leaves a choice, this is the lead's reading.
- A board has changed if (a) its v20 T2 differs from the bar by more than max(.03, 3 x its v16 spread), up or down,
  or (b) its clean status differs from v16's: v20 clean where v16 was clean in 0 of 3 runs, or v20 not clean where
  v16 was clean in 3 of 3, or (c) it has a T0 or T1 failure. A board that v16 had clean in 1 or 2 of 3 runs never
  counts as became clean or became unclean. Both suites, real and synthetic boards.
- Every changed board is routed once more by v20 under the first run's conditions: spec
  runs/referee/e5-aa/fr-keepout-v20-e5.json, release 55827e7, seed 0, 300 s, one board at a time, CPUs 0-7,16-23,
  as one gpu-run job with its own run id (fr-keepout@v20-e5-rr; eval/jobs/aa_runs.py has --boards at line 166:
  check the plan with --dry-run). No second re-run, whatever it shows.
- Use: for the mean rule, a changed board's v20 T2 is the mean of its two runs. A board's rise, fall, became clean
  or became unclean counts only if both runs show it. A T0 or T1 failure in either run counts. Unchanged boards
  keep their first run. The verdict is computed once, from these values.
```

<!-- changed-boards:start -->
## Changed boards (first run of the candidate against the bar; no verdict)

Written by scoreboard/tools/bar_pairing.py changed from scoreboard/baselines/fr-keepout-v16-e5-dev-v2.json, scoreboard/baselines/fr-keepout-v16-e5-dev-v1.json and runs/eval/fr-keepout@v20-e5/dev-v2/summary.json, runs/eval/fr-keepout@v20-e5/dev/summary.json. Rule constants: more than max(0.03, 3 x spread); (b) only against 0 of 3 or 3 of 3 clean champion runs; (c) T0 or T1 failure.
Changed: 13 of 153 boards ({"dev-v2": 12, "dev-v1": 1}; by reason {"a": 10, "b": 5, "c": 1}). Worst case of the one re-run: 13 x 300 s = 3900 s.

| suite | board | group | bar T2 | spread | threshold | first-run T2 | delta | champion clean runs | first run clean | T0 ok | T1 | reason |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| dev-v2 | pcbench__4_digit_hex_display_4_digit_display | real | 0.8796 | 0.0185 | 0.0556 | 0.9630 | +0.0833 | 0 | no | yes | 0.0 | a |
| dev-v2 | pcbench__NRC2016_usb_sio | real | 0.5944 | 0.0070 | 0.0300 | 0.0000 | -0.5944 | 0 | no | NO | None | a, c |
| dev-v2 | pcbench__SynthDrumTrigger_Synth_Drum_Trigger | real | 0.9804 | 0.0000 | 0.0300 | 1.0000 | +0.0196 | 0 | yes | yes | 0.0 | b |
| dev-v2 | pcbench__bypass_crossmix_bypass_crossmix | real | 0.8934 | 0.0000 | 0.0300 | 1.0000 | +0.1066 | 0 | no | yes | 0.0 | a |
| dev-v2 | pcbench__cat-trainer_teensy_base_pcb | real | 0.8756 | 0.0086 | 0.0300 | 1.0000 | +0.1244 | 0 | yes | yes | 0.0 | a, b |
| dev-v2 | pcbench__esp-leipa_esp-12 | real | 0.8261 | 0.0000 | 0.0300 | 1.0000 | +0.1739 | 0 | no | yes | 0.0 | a |
| dev-v2 | pcbench__hm-mod-rpi-rtc_hm-mod-rpi-rtc | real | 0.9645 | 0.0123 | 0.0369 | 1.0000 | +0.0355 | 0 | yes | yes | 0.0 | b |
| dev-v2 | pcbench__mearm-base-pcb_ServoPCB | real | 0.5000 | 0.0000 | 0.0300 | 0.6429 | +0.1429 | 0 | no | yes | 0.0 | a |
| dev-v2 | pcbench__mechkeys_isp | real | 0.9677 | 0.0000 | 0.0300 | 1.0000 | +0.0323 | 0 | no | yes | 0.0 | a |
| dev-v2 | pcbench__mini-whip_mini-whip | real | 0.9405 | 0.0206 | 0.0619 | 1.0000 | +0.0595 | 0 | yes | yes | 0.0 | b |
| dev-v2 | pcbench__prog-cc-100mA_prog-cc-100mA | real | 0.8889 | 0.0175 | 0.0525 | 0.9848 | +0.0960 | 0 | no | yes | 0.0 | a |
| dev-v2 | pcbench__wavegen_waveform-generator | real | 0.8447 | 0.0040 | 0.0300 | 0.8904 | +0.0457 | 0 | no | yes | 0.0 | a |
| dev-v1 | opulo-inc__lumenpnp__pi-interface__548176 | real | 0.6000 | 0.0000 | 0.0300 | 1.0000 | +0.4000 | 0 | yes | yes | 0.0 | a, b |
<!-- changed-boards:end -->

## State after step 2 (2026-10-10, cycle 20261010-001934-c1; facts only, no verdict)

- No decide() and no line_gain were computed on the first-run rows: 13 boards changed, so by the re-run rule the
  verdict is computed once, from the values after the one re-run.
- Champion side of the pairing: runs/eval/fr-keepout@v16-e5-bar/dev-v2/summary.json (168 rows, 56 boards, sha256
  c85d0735...) and runs/eval/fr-keepout@v16-e5-bar/dev/summary.json (291 rows, 97 boards, sha256 3a33d938...), built
  by scoreboard/tools/bar_pairing.py merge from the three runs of scoreboard/champions.json (sha256s equal) and
  equal, board by board, to the published bar files under eval.compare.board_value of release 55827e7.
- v20's first-run rows are published with status e5: scoreboard/baselines/fr-keepout@v20-e5-dev-v2.json and
  scoreboard/baselines/fr-keepout@v20-e5-dev-v1.json (one run each, router f1ef758, 0 censored rows).
- The one board with reason (c), pcbench__NRC2016_usb_sio, is an evaluator error row, not an integrity failure:
  "DRCError: legal-completion pruning did not converge", T0_integrity_ok true, 0 integrity diffs, T1, T2 and T3
  not measured. The evaluator's board rule counts it as a T0 failure with T2 = 0. The champion scored this board
  0.594 in each of its 3 runs without the error. Same error as pcb-bmg; its cause is not known.
- All 13 changed boards are real boards; none of the 90 synthetic boards changed. No board is within 2e-6 of its
  threshold.
- The re-run is prepared, not launched (the job slot was busy with e5-fr250-20261009-233323): plan
  runs/referee/e5-aa/job4.json, run id fr-keepout@v20-e5-rr, 12 boards on dev-v2 and 1 on dev, release 55827e7,
  router f1ef758, seed 0, 300 s, CPUs 0-7,16-23. Its summaries will carry meta.subset (a board-subset run).
- Caveat of the first run, unchanged: the dev-v2 run overlapped foreground routing of pcb-n03 on the other CPU
  group (wall 5229 s against 4333 to 4410 s for the champion's three runs).
