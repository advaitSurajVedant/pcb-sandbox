# Evaluation protocol: evaluator e1 (DRAFT, not in force until eval/VERSION exists)

Owner: referee. Changes only by RFC in comms/rfc/ approved by the human; every change bumps the version (e2, ...)
and triggers re-scoring of all champions (docs/PCB_SANDBOX_AGENT_ARCHITECTURE.md §11.5).
Only reports produced under this protocol count as results.

## 1. What e1 fixes
- Tools: `tools/kicad-cli` (KiCad 9.0.8; a different version is a protocol change), Python stdlib only.
- Code: eval/{sexpr,drc,integrity,geom,metrics}.py, eval/canaries/, eval/run_canaries.py, at the commit
  named in eval/VERSION. Every report records that commit and the sha256 of each scored file.
- DRC: `kicad-cli pcb drc --format json --severity-all --severity-exclusions --all-track-errors --units mm`,
  always under the input's project files (`rules_from=input`) plus the severity policy `metrics.POLICY`.
- Tier definitions, policy, own checks, cap handling and the copy check: eval/README.md "eval/metrics.py".
  Constants: `ENV_TYPES` (lib_footprint_issues, lib_footprint_mismatch) never counted; `COPY_THRESHOLD` 0.5;
  pruning at most 30 rounds; unconnected partition load 300.

## 2. Per-board result (`metrics.tiers`)
T0 integrity_ok, T1 shorts, T2 legal_completion, T3 drc_errors, T4 constraint_violations (None in e1),
T5 wl_ratio, vias, runtime_s; `clean_pass` = T0 and T1 = 0 and T2 = 1.0 and T3 = 0.
Fail closed: an `error` flag (unparseable output, missing output, DRC failure, time budget exceeded) scores
the board as T0 false and T1..T5 None, which ranks below every real result.

## 3. Gate before every evaluation
`uv run python -m eval.run_canaries` must print `flagged == total` (>= 10) and `false_positives: []`.
If not, no report is issued, all promotions stop, and the referee files a bead and an RFC for the fix.

## 4. Running a candidate
- Suites are manifests eval/suites/<name>.json listing, per board: input path, sha256 of the input board and
  its project files, optional reference solution (copy check), level. A manifest is frozen once used in a
  report; a new or changed manifest is announced by RFC with its sha256. Smoke (~20 boards) for every
  candidate, dev (~200) for promotion decisions. The test suite is run by the human only.
- The candidate runs on each input under the time budget and hardware in program.md (same for champion and
  candidate). Output = one routed .kicad_pcb per board. Wall-clock is measured by the harness, not reported by
  the candidate. Exceeding the budget = `error`.
- Stochastic candidates: >= 3 seeds; per-board values are averaged over seeds before any statistic.

## 5. Comparing candidate A with champion B (eval/compare.py)
Per board, lexicographic over tiers (§1.2 of the architecture doc): T0 (false loses), T1 (fewer shorts wins),
T2 (higher wins if the difference > 0.005), T3 (fewer wins), T4 (when defined), then T5 (wl_ratio and vias,
each needing a > 2% difference; runtime only as a final tie-break). Results: win / loss / tie per board.
Suite level, paired over boards: differences in clean-pass, T2 and T3, bootstrap 10,000 resamples over boards
(seed 0), 95% percentile intervals; plus win/loss/tie counts.

## 6. Decision (one of promote / reject / inconclusive), §11.3
promote only if all hold on the dev suite (smoke may only reject):
1. T0 true and T1 = 0 on every board for A;
2. lower 95% bound of (A - B) in mean T2 >= -0.005 and in clean-pass rate >= -0.005;
3. either the interval for T2 or clean-pass excludes 0 on the positive side, or T2/T3 are equal per board
   and A wins more boards than it loses on T4/T5;
4. no board in the regression suite goes from clean_pass to not clean_pass;
5. the same budget, hardware and evaluator version were used for A and B.
Anything else with A worse on T0..T3: reject. Otherwise inconclusive (more seeds or boards).

## 7. Report: scoreboard/reports/<id>.json
`{id, evaluator: "e1", eval_commit, kicad_version, suite, suite_sha256, canary_gate: {total, flagged,
false_positives}, budget, seeds, boards: [{board, input_sha256, routed_sha256, tiers...}], aggregate: {n,
clean_pass_rate, mean_T2, total_T1, T0_failures, mean_T3, median_wl_ratio, total_vias}, comparison:
{champion, per_tier, bootstrap, wins/losses/ties}, decision, notes}`. Then the id is appended to
scoreboard/evaluated.txt; scoreboard/champions.json changes only on promote.

## 8. Known limits of e1 (see eval/README.md "Known behaviour")
T1/T3 are lower bounds when a violation type reaches KiCad's 199-per-type cap; zone fills are checked for
containment, not for matching a refill; copy detection needs a registered reference; T4 is not measured.
