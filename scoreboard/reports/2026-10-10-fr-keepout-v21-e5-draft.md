# DRAFT: fr-keepout v21 under e5 against the v16 bar

Status: draft, NO verdict. Nothing in this file is a result until the report of the verdict step exists.
The two rule texts below are copied unchanged from the description of bead pcb-pfo (updated 2026-10-10T09:42:09Z) by scoreboard/tools/bar_pairing.py prereg, before any row of the candidate was read. They are not changed afterwards (the tool refuses to rewrite them).

## Pairing (sha256 c8b31d046684)

```text
PAIRING, fixed here before anyone has seen v21's scores. Copy it into the report with the re-run rule.
- v21 is paired with ALL THREE champion runs together, never with one of them: B = the rows of the three files in
  scoreboard/champions.json suites.<suite>.champion_runs (check each against champion_runs_sha256), 3 rows per
  board, as merged in runs/eval/fr-keepout@v16-e5-bar/dev-v2/summary.json and .../dev/summary.json (pcb-wfb; check
  their merged_from sha256s again before pairing). The released eval.compare.decide groups rows by board and
  averages them (board_value: T2 and T3 = mean of the rows, clean = share of the rows, T0 true only if every row
  is), so this is the published bar, and PROTOCOL section 6 runs as released, with no change in eval/.
- A after the re-run: v21's first-run rows (runs/eval/fr-keepout@v21-e5/dev-v2 and /dev) plus the re-run rows of
  the changed boards (2 rows for those boards), merged the same way into
  runs/eval/fr-keepout@v21-e5-final/<suite>/summary.json. The re-run alone (meta.subset) is never published as a
  baseline and never paired on its own; the report names the run id and job id of every second row.
- Never pair with runs/eval/fr-keepout@v16/ (e2 rows), with one A/A run, or with v20's rows. v20 has its verdict
  (no gain, rule A reject); it is no reference here.
- Two verdicts, both reported. line_gain: program.md's Gain rules on the values of the re-run rule's "Use" item
  against the bar file. Rule A (promote / reject / inconclusive): decide() as released on A and B above. Where
  they differ, each keeps its own answer: a board clean in 3 of 3 v16 runs and in 1 of v21's 2 runs fails
  section 6 condition 4 (no promote) and is not "became unclean" for line_gain. Say so in the report if it happens.
```

## Re-run rule (sha256 67c28aab8869)

```text
RE-RUN RULE, fixed here before anyone has seen v21's scores (program.md, Gain: "the Referee may re-run the boards
that changed once, decided before it sees their new scores"). Copy it into the report before you open the rows and
do not change it afterwards. Where program.md's text leaves a choice, this is the lead's reading.
- A board has changed if (a) its v21 T2 differs from the bar by more than max(.03, 3 x its v16 spread), up or down,
  or (b) its clean status differs from v16's: v21 clean where v16 was clean in 0 of 3 runs, or v21 not clean where
  v16 was clean in 3 of 3, or (c) it has a T0 or T1 failure. A board that v16 had clean in 1 or 2 of 3 runs never
  counts as became clean or became unclean. Both suites, real and synthetic boards.
- Every changed board is routed once more by v21 under the first run's conditions: spec
  runs/referee/e5-aa/fr-keepout-v21-e5.json, release 55827e7, seed 0, 300 s, one board at a time, CPUs 0-7,16-23,
  as one gpu-run job with its own run id (fr-keepout@v21-e5-rr; the "boards" key of eval/jobs/aa_runs.py; check
  the plan with --dry-run). No second re-run, whatever it shows.
- Use: for the mean rule, a changed board's v21 T2 is the mean of its two runs. A board's rise, fall, became clean
  or became unclean counts only if both runs show it. A T0 or T1 failure in either run counts. Unchanged boards
  keep their first run. The verdict is computed once, from these values.
- Evaluator error rows, as a class, named before any row: a row whose error is the evaluator's own ("legal-
  completion pruning did not converge", the 30-round cap of e5; pcb-bmg) counts as e5 counts it: a T0 failure, and
  decide() takes the board as it takes any row with an error. Such a board is changed by (c) and gets its one
  re-run; a T0 failure in either run counts whatever the other run shows. No row is repaired, dropped or
  re-scored. The report prints the prune rounds of EVERY row of both runs (max, and the rows above 20), each error
  board's two rows side by side, and one line "without every board that has an evaluator error row in either run:
  line_gain .., rule A ..", marked "arithmetic only, not a verdict". No board is named for that line before the
  rows; the tool's CFG error_board is derived from the rows, not typed in. How such a row should count is the
  human's decision (RFC pcb-g5x), not this report's.
- Load: if anything else routed on this PC during a run (the job record's load at start and end; `uptime` at your
  status checks), the report says so as a caveat. It changes no rule above.
```
