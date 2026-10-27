# Evaluation protocol: evaluator e7

Owner: referee. Changes only by RFC in comms/rfc/ approved by the human; every change bumps the version (e6, ...)
and triggers re-scoring of all champions (docs/PCB_SANDBOX_AGENT_ARCHITECTURE.md §11.5).
Only reports produced under this protocol count as results.
Placement results (suite place-v1, the end-to-end score) are scored by placement scorer p1, released beside e6: §11.
Evaluator e7 = e6 + one change, the pad model with a drill offset (§1, the Code item). Where a section below says e6
for a rule, a suite, a limit or the evaluator field of a row or report, the same holds for a run made under e7, with
e7 in that field. Rows, bars and noise files made under e6 stay e6's and are not edited.

## 1. What e7 fixes
- Tools: `tools/kicad-cli` (KiCad 9.0.8; a different version is a protocol change), Python stdlib only.
- KiCad's Python (`/usr/bin/python3` with pcbnew 9.0.8) only to build suite cases and in the baseline adapter.
- Code: eval/{sexpr,drc,integrity,geom,metrics,compare,run_suite,kicad_py,holdout}.py, eval/suites/, eval/canaries/,
  eval/run_canaries.py, eval/baselines/, eval/jobs/, as of the release commit recorded in eval/RELEASES.
  eval/VERSION (human-owned) names the evaluator in force. e7 = e6 + one change (the human accepted RFC
  comms/rfc/2026-10-11-pad-model-drill-offset.md with its default, option A, and committed eval/VERSION "e7"
  in 7195ef5; the change itself is in the release commit, the referee's): a pad's copper shape is centred on
  `geom.Pad.centre()`, the hole plus the pad's `(drill ... (offset dx dy))` turned by the pad angle (KiCad's
  PAD::ShapePos), where e6 and every release before it centred it on the hole. `Pad.x` and `Pad.y` stay the
  hole, so HPWL is unchanged, and a pad without an offset is scored exactly as before. What it corrects: the
  own check eval_net_mismatch flagged a track end of another net in the strip the old box covered and the
  copper does not (T3 +1 per item, the copper deleted before T2), and missed one in the strip the copper covers
  and the old box did not. Boards with such pads: prog-cc-100mA (16 pads) and badge2016 (4) on dev-v2, PWRmeter
  (1) on place-v1, none on dev-v1. Tests: eval/tests/test_pad_offset.py; canary offset_pad_foreign_track
  (flagged: T3 with `expect_types` eval_net_mismatch) and control_offset_pad (must pass), 21 flagged canaries
  and 7 controls in all. `metrics.EVALUATOR` is "e7" (the name written into rows and reports; no tier reads
  it). Tiers, `metrics.POLICY`, the other own checks, the prune cap, the suites, the comparison and the decision
  are unchanged from e6. What stands in for the 3 A/A runs after an evaluator change (option A as accepted):
  the stored boards of the champion's three e6 runs and of the place-v1 runs are scored again under e7 without
  routing, E0 kept; prog-cc-100mA and badge2016 are run fresh (the router reads eval.geom and
  `metrics.own_checks` from the tree it runs in, so a stored board is not what would have been routed under
  e7); bars and floors are then computed and published under e7. Rows, bars and noise files of e6 and the p1
  rows made before this release are not edited. The pinned inner router of §11 stays as it is (router f5d8428
  with its own eval/ tree at cce1b7c). The placement set of p1 keeps its bytes; eval/tests/test_p1_release.py
  now pins the 5 files e7 changed or added outside that set (eval/geom.py, eval/metrics.py,
  eval/canaries/make.py, eval/canaries/expected.json, eval/tests/test_pad_offset.py) to e7's content by git
  blob id and keeps every other file at e6's bytes.
  e6 = e5 + one change (the human accepted RFC
  comms/rfc/2026-10-10-prune-cap.md, option b, and committed eval/VERSION "e6" in da0d817 together with the
  change): legal-completion pruning runs at most `metrics.MAX_PRUNE_ROUNDS` = 200 rounds instead of 30 (below;
  eval/tests/test_prune_cap_e6.py), so a board that needs 31 to 200 rounds gets its T1, T2 and T3 instead of
  an error row. The release commit differs from da0d817 only in the text of this file and of eval/README.md.
  Tiers, `metrics.POLICY`, the own checks, the suites, the canaries, the comparison and the decision are
  unchanged from e5. e5 = e4 + four changes (the human approved release
  e5 on bead pcb-60c and committed eval/VERSION "e5" in 9b047b0; release note
  comms/rfc/2026-10-09-e5-release-note.md): (a) the SES import op in eval/kicad_py.py puts footprints back by
  list position, checked against (uuid, reference), and fails closed if the list changed (e4 keyed them by uuid,
  so footprints sharing a uuid all landed on the last one's place; fr-keepout imports the same op);
  (b) integrity pairs items that share kind, reference and uuid by content instead of file order
  (`integrity._pair_duplicates`), with canaries dup_uuid_moved_footprint (flagged, T0) and
  control_dup_uuid_reordered (must pass), 20 flagged canaries in all; (c) the real-board dev suite dev-v2 and
  suite roles (§4: dev-v2 promotes and decides line_gain, dev-v1 only guards); (d) the Freerouting adapter
  takes `--fr-version` 2.4.1 (default) or 2.5.0, pins it for tools/freerouting, checks the version in its log,
  and can give the fanout stage the job timeout on request (`--fanout-timeout`, off in both baselines, §7).
  Tiers, `metrics.POLICY`, the own checks, the comparison and the decision are unchanged from e4.
  e4 = e3 + two own checks (eval/README.md
  "eval/metrics.py"): (a) `eval_track_width`: a track segment or arc that is not in the input board and is
  narrower than max(the input project's `min_track_width`, `metrics.MIN_TRACK_MM` = 0.1 mm) is a T3 error and
  its copper is pruned before T2 is measured; (b) blind, buried and micro vias count only on the copper layers
  of their (layers a b) span in the pad check and the end-point check (through vias stay on every copper layer;
  e3 treated every via as through, bead pcb-a69). Two canaries (zero_width_track, narrow_track) must be flagged
  with that error type (`expect_types`), 19 in all. Tiers, `metrics.POLICY`, the suites, the comparison, the
  decision and the smoke reject rule are unchanged from e3. e3 = e2 + ADR-0006 rule A in the §6 decision
  (`dominates_t0_t3`); e2 = e1 + the dev suite dev-v1 + the zone refill op (eval/kicad_py.py) + script entry
  points. The human accepted RFC comms/rfc/2026-10-08-evaluator-track-width-check.md (option 1 plus the lead
  addendum pcb-a69) and committed eval/VERSION "e4" in 1d48870; the e4 tree is the referee's implementation of
  that RFC plus the hidden-test harness (pcb-0te), and its release commit is recorded in eval/RELEASES.
  e1 (approved afba448, release 9b30057), e2 (approved ec94c66, release 69e40e9), e3 (approved 10afaed,
  release ece601a, RFC comms/rfc/2026-10-08-evaluator-e3-rule-a.md), e4 (approved 1d48870, release 5942bb3),
  e5 (approved 9b047b0, release 716d345) and e6 (approved da0d817, release cce1b7c) stay recorded in eval/RELEASES; results of different evaluators are never compared with each other (§6
  condition 5), so every champion and baseline is scored again under e7 (in the way named above). A result counts as e7 only if its run's
  eval/ tree equals the release commit's, apart
  from VERSION and RELEASES (`eval/baselines/publish.py` status); any other change to eval/ needs a new release
  by RFC. Every report records the run's commit and the sha256 of each scored file.
- DRC: `kicad-cli pcb drc --format json --severity-all --severity-exclusions --all-track-errors --units mm`,
  always under the input's project files (`rules_from=input`) plus the severity policy `metrics.POLICY`.
- Tier definitions, policy, own checks, cap handling and the copy check: eval/README.md "eval/metrics.py".
  Constants: `ENV_TYPES` (lib_footprint_issues, lib_footprint_mismatch) never counted; `COPY_THRESHOLD` 0.5;
  unconnected partition load 300.
  Legal-completion pruning runs at most `metrics.MAX_PRUNE_ROUNDS` = 200 rounds (30 up to e5; RFC
  comms/rfc/2026-10-10-prune-cap.md, option b), and a board that needs more fails closed as in §2: flag `error`,
  no T1, T2 or T3, counted as a T0 failure with T2 = 0.

## 2. Per-board result (`metrics.tiers`)
T0 integrity_ok, T1 shorts, T2 legal_completion, T3 drc_errors, T4 constraint_violations (None in e1 to e6),
T5 wl_ratio, vias, runtime_s; `clean_pass` = T0 and T1 = 0 and T2 = 1.0 and T3 = 0.
T1 counts contacts between copper of two different nets, including through one netless item (copper text,
graphic, pad without net) touching two or more nets; a single net touching netless copper is a T3 error only,
because KiCad 9.0.8 labels that contact `shorting_items` or `clearance` depending on item visiting order
(eval/README.md, metrics.count_shorts).
Fail closed: an `error` flag (unparseable output, missing output, DRC failure, time budget exceeded) scores
the board as T0 false and T1..T5 None, which ranks below every real result.

## 3. Gate before every evaluation
`uv run python -m eval.run_canaries` must print `flagged == total` (>= 10) and `false_positives: []`.
If not, no report is issued, all promotions stop, and the referee files a bead and an RFC for the fix.

## 4. Running a candidate (eval/run_suite.py, eval/suites/)
- Suites are manifests eval/suites/<name>.json. Per board: id, level, family, source path and the sha256 of the
  source board and its project files, the sha256 of the built reference and input. `eval/suites/build.py`
  builds each case: KiCad 9.0.8 loads and saves the source (pcbnew, `eval/kicad_py.py`) = the reference
  solution; stripping its tracks, vias, zone fills and teardrop zones (routing copper KiCad stores as zones)
  = the input. Routers may not add teardrops in e1 to e6. The resave normalizes the files so that a
  router which itself loads and saves with KiCad does not fail T0 on KiCad's own rewrites. Every run rebuilds
  or verifies the cases and stops on any hash mismatch. A manifest is frozen once used in a report; a new or
  changed manifest is announced by RFC with its sha256. Selection rule per manifest (in its `selection` field):
  inputs whose stripped board has 0 DRC errors under `metrics.POLICY` (dev-v2: or only errors of the fixed
  footprint/pad types below), no test-set board, no family split across suites. Smoke for every candidate (it
  may only reject), dev-v2 for promotion decisions, dev-v1 as a regression guard (below). The hidden test is
  run only through tools/holdout (§10).
- Suites of e6 (the e2 manifests, unchanged and frozen; their own `evaluator` field names the release that
  froze them; budget 300 s/board, 3 seeds if the router is stochastic, same for both sides):
  smoke-v1 = eval/suites/smoke.json (sha256 cd725e12eca2c9f453d8c64cc3417a3e4eacd73ca9dbe90df16c81263d3d69ad;
  14 KiCad demo boards; eval/suites/make_smoke.py); dev-v1 = eval/suites/dev.json (sha256
  47165fa1a8b1dbde336e5ff46840f6aeda6ed6e697cbe6e5160bb21081ee605f; 97 boards: synth-planted-v0 90 and 7 GitHub
  boards from 4 repos; selection rule and build in the eval/suites/make_dev.py docstring). dev-v1 sources are
  the builder's git-ignored data/boards/<id>/ files, named by absolute path in the manifest and checked by
  sha256 on every run: a changed or missing source stops the run (fail closed). Limits: §9.
- Since e5 (unchanged in e6): dev-v2 = eval/suites/dev-v2.json (sha256
  2dd54ac0be911f03f8731fbda84b566bf33c6cc03094a36bd39cdab271cb2478; built by eval/suites/make_dev2.py, selection
  and build in its docstring): 56 real boards from 54 author repositories (family `github:<owner>/<repo>`; tiers
  A 22, B 18, C 14, D 2; 10 marked `pool_role: guard` by the builder, informational) out of the 64 of the
  builder's list data/manifests/dev-v2.json (pcb-c6x), taken from the approved dev pool ~/pcb-data/pcbench. The
  sources are unrouted (the pool has no routed copper), so every board has `"reference": false`: no copy check
  and no reference tiers on dev-v2. 8 boards are excluded for `invalid_outline` (KiCad cannot check copper
  against a broken edge). 31 kept boards carry input DRC errors of the fixed types `courtyards_overlap`,
  `malformed_courtyard`, `solder_mask_bridge`, `drill_out_of_range` (make_dev2.FIXED_INPUT_ERRORS), recorded
  per board in `stats.input_errors` / `stats.input_error_types`: on the stripped input they name only pads and
  footprints (checked on all 31: runs/referee/e5/check_dev2_input_errors.py), which T0 keeps identical and
  legal completion never prunes, so they add the same count to T3 on both sides of a comparison; T3 includes
  them and `clean_pass` is out of reach on those boards for every router.
- Suite roles since e5 (`run_suite.SUITE_ROLES`, recorded as `suite_role` in every run's meta): dev-v2 is the
  dev suite, the only one on which §6 may promote, and the suite of line_gain verdicts (program.md "Real boards
  decide"; all its boards are real). dev-v1 keeps its frozen manifest (role "dev" inside it) but runs with
  role `guard`: like smoke it may reject or be inconclusive, never promote. Its 90 synthetic boards are the
  synthetic group of the Gain rules: a version whose dev-v1 synthetic mean T2 falls by more than the e6
  synthetic noise floor is never a gain; its 7 GitHub boards are reported, and do not decide. A promotion
  needs promote on dev-v2 and no reject on smoke-v1 or dev-v1.
- Candidate spec (JSON): `{id, command: [... "{input}" "{output}" "{budget_s}" "{seed}" ...], seeds, cwd}`.
  The harness copies the frozen input and its project files to runs/eval/<id>/<suite>/<board>/s<seed>/, runs the
  command in its own process group with the manifest's wall-clock budget per board (`budget.wall_s_per_board`,
  same for champion and candidate) and kills the group at the limit. Wall-clock is measured by the harness.
  Exceeding the budget, a non-zero exit or no output board = `error`. If the candidate writes no
  .kicad_pro/.kicad_dru next to its output, the input's are placed there; any it writes are compared by
  integrity like the board (editing the rules fails T0).
- The canary gate (§3) runs at the start of every suite run; a run without it is labelled
  `canary_gate: "skipped (not a countable result)"` and never goes into a report.
- Stochastic candidates: >= 3 seeds; per-board values are averaged over seeds before any statistic. A board's
  T0 is true only if it is true for every seed; one error seed makes the board an error.

## 5. Comparing candidate A with champion B (eval/compare.py)
Per board, lexicographic over tiers (§1.2 of the architecture doc): T0 (false loses; the `copy` flag counts as
T0 false here), T1 (fewer shorts wins; an error board ranks below any measured value), T2 (higher wins if the
difference > 0.005), T3 (fewer wins), T4 (when defined), then T5: wl_ratio, then vias (each needs a > 2%
relative difference), then runtime (needs > 10%). Results: win / loss / tie per board, with the deciding tier.
Suite level, paired over boards: differences A - B in clean-pass, T2 and T3 (an unmeasured T2 counts as 0, an
unmeasured T3 is left out), bootstrap 10,000 resamples over boards (`random.Random(0)`), 95% percentile
intervals; plus win/loss/tie counts per tier, and for condition 2 of §6 the clean-pass interval over the
boards whose clean flag is the same in every row of B (`clean_pass_steady`). Both runs must cover the same
boards.

## 6. Decision (one of promote / reject / inconclusive), §11.3
Checked conditions (all reported):
1. T0 true and T1 = 0 on every board for A;
2. lower 95% bound of (A - B) in mean T2 >= -0.005 over every board, and in clean-pass rate >= -0.005 over
   the boards whose clean flag is the same in every row of B (comparison release g1,
   comms/rfc/2026-10-11-promote-comparison-release.md: a board clean in some of B's rows and
   not in others is left out of this half only and listed as `clean_left_out`; with one row a board in B
   none is left out and the test is the earlier one; with no board left the half fails);
3. the interval for T2 or clean-pass lies above 0, or the interval for T3 lies below 0; or A and B tie on
   T0..T3 on every board and A wins more boards than it loses (on T4/T5); or A loses no board on T0..T3 and
   wins at least one board on T0..T3 (ADR-0006; reported as `dominates_t0_t3`);
4. no board that B passes clean on every seed (this suite and the regression list) is not clean for A;
5. same evaluator, suite (name and sha256), budget, hardware and KiCad version for A and B.
Decision: condition 5 fails -> inconclusive ("not comparable", rerun). All hold on a `dev` suite -> promote;
on any other suite -> inconclusive ("promotion needs the dev suite"). Condition 1 or 4 fails, or A is worse
(clean-pass or T2 interval entirely below 0, or T3 interval entirely above 0 without a T2/clean-pass gain)
-> reject. Otherwise inconclusive (more seeds or boards).

## 7. Baselines
- `eval/baselines/null.json`: copies the input (T2 = 0 everywhere); the floor every candidate must beat.
- `eval/baselines/freerouting.json`: Freerouting 2.4.1 via `tools/freerouting`, one thread, KiCad 9.0.8 DSN
  export and SES import with zone refill, inside the same budget (eval/baselines/freerouting.py). Deterministic
  when it finishes before its own timeout; on boards where it times out the result depends on machine speed.
- `eval/baselines/freerouting-2.5.0.json` (since e5): the same adapter with Freerouting 2.5.0 (`--fr-version 2.5.0`;
  2.4.1 stays the default and the reference). The adapter pins the version for tools/freerouting (each
  version keeps its own settings folder runs/freerouting/v<version>/), records `freerouting_version_seen`
  from Freerouting's log and fails the run if it names another version. Both versions get
  `--router.job_timeout` = `plan()`'s job timeout (about 203 s at a 300 s budget) and are killed at `plan()`'s
  hard limit (the budget minus the import reserve), so neither can run past the budget; a killed run leaves no
  session and returns the unrouted input. `--fanout-timeout` also passes `--router.fanout.timeout` = the job
  timeout; it is off by default and neither baseline spec uses it, so 2.4.1 keeps its e4 command and the two
  specs differ only in the version. 2.5.0 was developed on the PCBench boards, hidden test included: say so
  next to any 2.5.0 number.
Baseline numbers are produced by the harness like any candidate and stored in scoreboard/baselines/.

## 8. Report: scoreboard/reports/<id>.json
`{id, evaluator: "e6", eval_commit, kicad_version, suite, suite_version, suite_sha256, canary_gate: {total,
flagged, false_positives}, budget, hardware, seeds, boards: [{board, seed, status, runtime_s, input_sha256,
routed_sha256, tiers...}], aggregate: {n, clean_pass_rate, mean_T2, total_T1, T1_unmeasured, T0_failures,
mean_T3, T3_unmeasured, median_wl_ratio, total_vias}, comparison: the output of `compare.decide` against the
champion (per_tier, bootstrap, conditions, wins/losses/ties, per_board), decision, notes}`. Then the id is appended to
scoreboard/evaluated.txt; scoreboard/champions.json changes only on promote.

## 9. Known limits of e6 (see eval/README.md "Known behaviour")
T1/T3 are lower bounds when a violation type reaches KiCad's 199-per-type cap; zone fills are checked for
containment, not for matching a refill; copy detection needs a registered reference; T4 is not measured;
statistics are means with bootstrap intervals (no interquartile means yet, §11.4); smoke-v1 has 14 boards, below
the ~20 the architecture asks for, until builder boards for L0-L2 and L5-L6 exist.
`eval_track_width` reads only the input's `min_track_width` (board setup), not net class widths or .kicad_dru
rules, and a new track under the board minimum is counted twice in T3 (KiCad `track_width` plus
`eval_track_width`); input tracks are matched on kind, layer, end points and width, so an input track that a router
moves or widens counts as new.
Pruning removes only the copper a DRC error names and then runs DRC again, so a dangling run comes off round by
round (the three e5 error boards needed 32, 69 and 46 rounds in the replay of RFC
comms/rfc/2026-10-10-prune-cap.md); a board that needs more than `metrics.MAX_PRUNE_ROUNDS` = 200 rounds is still
an error row (T0 failure, T2 = 0).
Rule A (§6 condition 3) counts board wins, not effect size: one board won on T2 by just over 0.005 with no
T0..T3 loss satisfies condition 3, so a promote by `dominates_t0_t3` alone can rest on a noise-sized win.
The smoke reject rule does not use rule A (RFC option C not included): a candidate that dominates on dev but whose
smoke T3 interval lies entirely above 0 without a T2/clean-pass gain is still rejected on smoke.
dev-v1: 90 of its 97 boards come from one synthetic family (synth-planted-v0, L0/L1/L2 30 each) and only 7 from
GitHub (4 repos; L2 4, L3 2, L4 1), so the bootstrap over boards, and with it a promotion, rests mostly on
planted synthetic boards. Its sources are not tracked in git: if the builder regenerates or deletes one, every
dev run fails closed until the source is restored (referee restore copy: runs/referee/dev-v1-sources/, with a
sha256 list).
dev-v2: no reference solution exists, so a router that reproduced the original routing could not be caught by the
copy check (the original copper is not in the pool files agents read); 31 of 56 boards can never pass clean, so
the "2 or more real boards become clean" gain and §6 condition 4 rest on the other 25; tier D has 2 boards.
Its sources are builder-owned git-ignored files under data/boards/pcbench__*/ (checked like dev-v1's; referee
restore copy: runs/referee/dev-v2-sources/, with a sha256 list).

## 10. The hidden test (eval/holdout.py, tools/holdout)
program.md "The hidden test": about 200 real boards (~/pcb-data/holdout) that no agent reads. Only the referee runs
them, only as `tools/holdout run <decision> --need better|not-worse python3 eval/holdout.py --candidate
<spec>@<commit> --reference <spec>@<commit>` (a plain command; `tools/holdout plumbing` runs the same on 3 small
dev-pool boards and shows the output, so it comes first after any change to the script). Before a promote decision
the reference is the champion and the need is `not-worse` (decision `promote-<candidate id>`); at a line's gate 3 it
is the line's best against the champion with `better` (decision `gate3-<line>`). The script uses this harness:
the canary gate (§3) first, inside tools/holdout's sandbox (a failure ends the run without a verdict); each side's code = router/ at its commit + eval/ at HEAD; each board's unrouted.kicad_pcb saved twice with pcbnew
9.0.8 (as dev-v2's inputs; a board that fails this is an error for both sides); `run_suite.run_one` per board and
side with the dev suite's wall-clock budget (300 s), one seed, 4 runs at a time on the referee cores, a board's two
runs back to back in alternating order; `metrics.tiers` against the prepared input without reference copper. Its
last output line is `{"boards": N, "candidate": {"mean_t2": x, "t0t1": k}, "reference": {"mean_t2": y, "t0t1": m}}`:
mean_t2 = `compare.aggregate` mean_T2 over all N boards (errors count 0), t0t1 = boards whose `compare.board_value`
has T0 false or T1 > 0. tools/holdout answers yes when k <= m and x >= y + 0.005 (better) or x >= y - 0.005
(not-worse). Per-board results stay private; the report records only `"hidden_test": {"decision", "need",
"answer"}`. A no stops the promotion (or misses gate 3); at most 4 runs a calendar month, one per decision. A
harness exception on one side of a board ends the run without a verdict (tools/holdout: error, the run doesn't
count). Freerouting 2.5.0 was developed on these boards, so a yes for a switch to it proves less (say so in the
report).

Clean rule on the hidden boards (release h3; the human's answer A to comms/rfc/2026-10-15-holdout-clean-rule.md).
After the two saves, each hidden board gets its e9 rule set with the suites' own calls (§13): the designer's own rule
keys from its unrouted file (`rulesets.designer_sets`), `rulesets.make` (input.kicad_pro, input.kicad_dru,
input.rules.json), `rulesets.designer_list` on a copy of the prepared board (input.designer.json), and, since a
hidden board has no designer's routed copy, its required list from its own nets (`holdout.own_nets_list`: every pad
of a net in one group). A board whose rule-set step fails is a preparation failure (an error for both sides, a tie).
Every case is scored as a rule-set case (`run_one` refuses one without its lists); width form e9: the limit is the
rule set's ("rule set"), the neck check off, and a neck file or another limit ends the run with exit 6 before the
verdict line. The verdict line and tools/holdout's answer are unchanged; the summary line before it adds each side's
clean count (boards whose rows all read `clean_pass`). tools/holdout does not read those counts; program.md's
promotion rule ("no fewer clean boards") is read from them beside its answer, as the promotion rule written in the
task before the run says. The placement path below keeps form C (no rule set on its boards).

Placement path (eval/holdout_place.py; program.md, Plateau and pivot rules). A placement or joint-search version
runs as `tools/holdout run gate3-<line> --need better python3 eval/holdout_place.py --candidate
<spec>@<commit> --reference grid` (the reference is the placement suite's champion pipeline: `grid` until a
placer is promoted, then `<spec>@<commit>`). The script holds no scoring code: each hidden board goes through
the suite's frozen conversion (eval/place_v1_make_input.py), the two finishing saves of the suite's build
(`finish`: input and reference saved once more, the raw board's project file) and place-v1's filters (the
conversion works; 2 or
4 copper layers, 20 to 300 footprints, at least 3 free parts, no all-zero uuid; no copper-type DRC error on the
human placement; the keep rule of eval/make_place_v1.py, which routes the human placement with the pin once or
twice; one board per source repository), the kept boards are put in a fixed seeded order and the first 40 are
scored. A side is one p1 row per board (§11: placer or grid packing, P0, the pin for 300 s, e6's tiers against
the placed board); a P0 failure is T2 = 0 and a T0 failure. A dropped board is in neither side's rows. The
last line and tools/holdout's answer are as above (`eval.holdout.verdict`). The run ends without a verdict
when the canary gate fails, when a scorer error or a grid-packing error is on one side of a board only, or
when no board is kept. The pin and the placer run under the repository's .venv from trees built in the run's
private folder; the run refuses to start when their uv.lock pins a package that HEAD's does not pin the same.
What a candidate starts itself goes the same way (release h2): after the lock check a stand-in named uv is first
on PATH for every process of the run; `uv run python <args>` runs <args> under the same .venv, and every other
uv call is refused with a non-zero exit, so no package can enter this way. The summary line counts the
stand-in's calls and those that did not end with exit 0. Before the run of a version that starts its own
routings, a plumbing must show calls above failed (at least one of its own starts ended with exit 0).

## 11. Placement: scorer p1 and suite place-v1 (eval/placement.py, e2e.py, place_suite.py, grid_pack.py)
Release. The human accepted the release request comms/rfc/2026-10-10-place-v1-release.md with every default (1A 2A
3A 4A 5A 6A) in 77c5561 and confirmed the letter 6A in f2afd0b (comms/rfc/2026-10-10-release-name-letter.md;
eval/VERSION reads "e6" again): the evaluator stays e6 and the placement side has its own name, scorer p1. The p1
release commit is the commit that added this section and set `e2e.SCORER` to "p1"; the p1 line of eval/RELEASES
records it, and no place-v1 result counts before that line exists.
- What p1 is: the placement set, 15 files: eval/placement.py, e2e.py, e2e_kinds.py, place_suite.py, grid_pack.py,
  make_place_v1.py, place_v1_make_input.py, suites/place-v1.json and eval/tests/{p0_fixtures, test_placement,
  test_e2e, test_e2e_kinds, test_grid_pack, test_place_v1, test_p1_release}.py. Every other file under eval/ (this
  file, README.md, RELEASES and VERSION apart) is byte-equal to its content at e6's release commit cce1b7c
  (eval/tests/test_p1_release.py lists the set by name and checks it). Since e7: except the 5 files e7 changed
  or added (§1), which the same test pins to e7's content. A place-v1 row made from a tree with e7 says
  `evaluator` "e7" beside `scorer` "p1" and its tiers are e7's (PWRmeter is the one place-v1 board with an
  offset pad); p1 rows made before e7 say "e6" and are not edited.
- smoke-v1, dev-v1 and dev-v2 stay e6. They are scored from a tree at cce1b7c, as before this release (a run from
  the main tree is labelled informational by `publish.status`, whose tree comparison exempts VERSION and RELEASES
  only). No e6 row, bar or noise file is changed or run again by this release.
- P0 (`placement.check`, docs/PCB_END_TO_END.md §3) comes before T0. All three parts must pass: (1) parsed: the
  placed board equals the input except the free parts' positions and rotations (free = every footprint whose uuid
  is not in fixed.json); (2) geometry: every free part's extent lies inside the board area (outline minus internal
  cutouts) and outside every rule area that forbids footprints on its side; (3) overlap: no courtyard overlap that
  involves a free part (KiCad DRC under the input's rules with `courtyards_overlap` forced to error; a report at
  the per-type cap fails closed). A part's extent is its courtyard on its own side. A part without a courtyard
  counts by the bounding box of its pads (docs/decisions/ADR-0007; option 2A), taken in the part's own frame, and
  pairs with such a part are compared by those boxes; a footprint with neither has no extent and is named under
  `no_extent`. There is no pad rule beside P0 (option 4A).
- One board (eval/e2e.py). P0 fail: the result is void (`P0_ok` false with the reasons, T2 = 0, a T0 failure) and
  the inner router is not run. P0 pass: the pinned inner router routes a copy of the placed board, then
  `metrics.tiers` (e6's) gives T0..T5 with the placed board as the router's input. Comparisons put P0 first, then
  T0..T5 as in §5.
- The pin (`e2e.INNER_ROUTER`; the suite file's `inner_router` has the same values): fr-keepout v21, router commit
  f5d8428, evaluator commit cce1b7c for the router's own imports, 300 s a board, seed 0. The router never runs from
  the main tree: `e2e.tree` extracts router/ at f5d8428 and eval/, tools/, pyproject.toml, uv.lock at cce1b7c with
  git archive and checks every file against the commits' blobs. A row whose `inner_router` is not the pin is not a
  p1 result.
- Pin move (pin release pin34; program.md, Promotion, approved by the human 2026-10-16; the lead's ruling, option b,
  REVIEW c20261016-164638): the pin of a placement suite is the `inner_router` of that suite's entry in
  scoreboard/champions.json; where the entry has none, the default above. `--pin-spec FILE` of eval.place_suite
  replaces the whole default pin (name, commit, evaluator commit, budget, seed and the full command, switches
  included) with the file's; `e2e.INNER_ROUTER`, the suite files and every earlier row stay as they are. From the
  e9 champions block, place-v2-rs's pin is fr-keepout v34: router commit 3d4a87c3, evaluator commit ab2f80c (e9's
  release commit, the eval/ its dev-v2-rs runs imported), 300 s a board, seed 0, its registered command with its six
  switches. Rows carry the pin they ran with (`inner_router`); a gain or comparison reads rows under one pin only.
  Rollback: the champions entry back to the default pin, the flag left out.
- Suite place-v1 = eval/suites/place-v1.json (sha256
  90f48f358a24ecad2a85ca57a930c784f872306c770949bcb34755c32402b678): 34 boards, five files a board under
  data/boards/placement, their sha256 in the suite file; `place_suite.run` stops before any board is scored when a
  board file differs. Frozen input conversion: eval/place_v1_make_input.py (sha256
  4497a49f6f7ec71bcd00774f3496c9cf7b70516149d50dfcaa6b9148d6c0858a; below its header it is
  router/place/make_input.py at 4e8428f). Both files are generated by eval/make_place_v1.py and never edited by
  hand (`uv run python -m eval.make_place_v1 --check`: a rebuild changes nothing; option 5A). A changed suite file
  or conversion is a new release by RFC with the new sha256.
- Keep rule (suite file `keep_rule`, fixed before any row was read): a board stays when its reference placement
  passes P0 and the pinned router gives T0 ok, T1 = 0 and T2 = 1 on it; a board that fails is run once more, and
  failing both runs drops it. Dropped: anima_MotorDrive (T2 0.992126 = 126 of 127 connections in 2 of 2 runs). Kept
  on one pass of two: none.
- Clean ceiling 23 of 34 (option 1A: the 34 stay). 11 boards carry DRC error items in their input (suite file
  `input_t3`: 234 items, 217 inside one footprint, 17 between fixed parts, 0 with a free part), so no placement
  makes them clean. Every report gives clean over the 34 and over the 23 (the boards whose `input_t3.n` is 0);
  `place_suite.summarize` counts clean over the rows it has, the report adds the count over the 23.
- First champion: the grid floor (eval/grid_pack.py, first fit as implemented, option 3A) with the pinned router. A
  board on which the rows do not fit has no placement: it fails P0 and scores T2 = 0. Its bar and the suite's noise
  file (scoreboard/noise/p1-place-v1.json) come from 3 A/A runs made after the release.
- What counts. A place-v1 result counts as p1 only when it was scored from the p1 release commit's eval/ tree,
  VERSION and RELEASES apart (`publish.same_eval_tree` against the commit of the p1 line). A place-v1 row says
  `scorer` "p1", `evaluator` "e6" and `inner_router` (the pin). Rows with another scorer name (the "e6-draft" runs
  made before the release) stay informational and are never compared with p1 rows.
- Limits of p1. The runner's meta.json records the suite file's sha256, the source, the placer's commit and
  command, the pin and the scorer name, but not the commit of the tree that scored the rows. So the Referee starts
  a place-v1 run only from a tree whose eval/ equals the p1 commit's with nothing uncommitted under eval/, and
  writes that tree's commit and the output of `git status --porcelain -- eval` into the run folder and the report;
  a run without that record cannot be shown to be p1 and stays informational. eval/holdout.py does not import the
  placement scorer: p1 has no end-to-end hidden test. The frozen conversion's test converts 3 of the 35 pool
  boards again, not all of them.
- Second suite place-v2 = eval/suites/place-v2.json (sha256
  de7d9abe620190cd286b9f4b40f2ee9d20c14a67a01a0c83e31b07f0448eb75b): 35 boards beside place-v1's 34, none shared (the
  human's letter B on comms/rfc/2026-10-11-second-placement-suite.md). The scorer stays p1 with the same pin: p1's
  files and suites/place-v1.json are byte-equal, and no place-v1 or dev row moves. The suite's three files
  (eval/make_place_v2.py, the suite file, eval/tests/test_place_v2.py) are not among p1's 15;
  eval/tests/test_p1_release.py names them (`PLACE_V2`). No place-v2 result counts before the place-v2 line of
  eval/RELEASES exists. A changed suite file is a new release by RFC with the new sha256.
- place-v2's rule B (suite file `rule`; the file is generated by eval/make_place_v2.py and never edited by hand,
  `uv run python -m eval.make_place_v2 --check`: a rebuild changes nothing). A board of the builder's pool of 36
  (one board per repository, no repository of place-v1) stays when (1) pcbnew builds a board area from the input's
  outline, (2) at least 3 parts are free, (3) KiCad's DRC on the input under `metrics.POLICY` has no error item
  that every placement keeps (suite file `input_split`: an item inside one footprint, between fixed parts, or on
  the board alone; a type with error items at the cap of 199 fails closed, a type at the cap with warnings only is
  flagged), and (4) P0 passes on one placement known from files: the human placement (9 boards) or else the
  builder's stored placed board (26 boards; an informational file under runs/, named in the suite file with its
  sha256). Dropped: bikedar_bikedar (one invalid_outline error, a zero-length outline segment of the board, in the
  input and on the placed board). Every kept board has 0 such items, so the clean ceiling is 35 of 35. Under 30
  kept boards the build stops.
- place-v2's files: five a board under data/boards/placement, byte copies of the builder's stored conversion
  output, pinned by sha256 in the suite file as place-v1's are; not a fresh run of the frozen conversion (pcbnew
  gives every item without an id a new random one). `place_suite --manifest eval/suites/place-v2.json` stops before
  any board is scored when a file differs. The measure file behind the suite file
  (runs/referee/place-v2-release/measure.json, its sha256 in the suite file) keeps KiCad's DRC JSON of every board
  beside it; runs/ is not in git, so the rebuild test skips where those files are missing.

## 12. Track-width limit and neck check (e8; eval/widths.py)

Source: comms/rfc/2026-10-13-track-width-rule.md, accepted 2026-10-13 with 2A, 3C, 4C and letter 1 as a switch.

- **Rule file (4C).** Each suite board's input.kicad_pro is written once by `eval.widths.generate` from the designer's
  routed board, which no candidate and no scorer call reads: for every net with a pad key, the designer's narrowest
  track on the net joined by pad (no designer track on it, or no join: the board's narrowest), as a class
  `eval-width-<mm>` named by one pattern per net; `rules.min_track_width` = the designer's narrowest track on the
  board. Raising and lowering. A net whose effective width already equals its limit gets nothing; a board with
  nothing to write keeps its file byte for byte. "Effective width" is KiCad 9.0.8's reading, checked against the DSN
  it exports (the router's real input): classes ordered by `priority`, lower first, Default with its own stored
  priority, a named class before Default at a tie; the first with a track_width. A file that gets a class has its
  classes list in the order a pcbnew save gives (Default first, the others by name), checked by saving every
  changed suite board with pcbnew: T0 compares that list position by position.
- **Width limit (2A, letter 1).** A new track narrower than its limit is `eval_track_width`: a T3 error and illegal
  copper, deleted before connections are counted. `metrics.WIDTH_LIMIT` picks the limit: `"1A"` = the board limit,
  `max(input min_track_width, 0.1 mm)`; `"1B"` = the larger of that and the effective class width of the track's
  net in the INPUT project file. The value is read in `tiers()` only; a row's `detail.track_width_limit` names it.
  The limit never comes from a file beside a candidate's output; a candidate that edits its copy fails T0.
- **Neck (3C).** A group of new tracks of one width on one net, joined through shared end points, that meets wider
  tracks of the net at two or more different end points is `eval_track_neck` (T3, illegal copper as above), except
  on the nets listed in `<input stem>.necks.json` (`{"neck_nets": [...]}`): the input's nets whose designer net has
  a neck on the designer's board. Without that file the check is off for the board and `detail.neck_check` is
  false; a suite of this release carries the file for every board and hashes it in its manifest. Not seen: a track
  that ends in the middle of another; tracks that meet only through a pad; a blind via counts as a through via.
  Tracks that came with the input are never flagged.
- **Canaries.** Every case's rule file and necks file are generated from its source the same way. New: under the
  board limit, under the net limit (a canary under 1B, a must-stay-clean case under 1A), a neck, a rule file the
  candidate edited; controls: a net the designer drew thinner, a neck the designer has. `eval/tests/test_widths.py`
  runs the whole set under both letters.

## 13. Clean beyond the designer's own board: one rule set a board (e9; eval/rulesets.py)

Source: program.md, Goal contract "Clean" and "Rule sets" (approved by the human 2026-10-14; task pcb-mrxc); the
lead's rulings R1 to R14 (comms/reviews/2026-10-14-review-c1-223635.md to 2026-10-15-review-c1-040054.md). e9
replaces e8's per-net width rule; no e8 number is published.

- **Suites.** The rs form of dev-v2 and place-v2 (`eval/suites/rs/<suite>-rs/`, read by `eval/rs_cases.py`, checked
  before w1): the old case plus six files a board, each hashed (sha256) in the rs manifest: input.kicad_pro and
  input.kicad_dru (the rule set), input.rules.json (each value with its reason), input.designer.json (the
  designer's own errors), input.required.json (required joins), input.layout.json (the designer's layout numbers).
  Written once by `python -m eval.rulesets freeze <suite>`; 2 manifests + 546 files, pinned in
  eval/tests/test_p1_release.py. Rule table and fab limits with sources: scoreboard/reports/e9-rulesets.md.
- **Rule set.** eval/rulesets.py's docstring holds every rule: fab standard (track and gap 0.15, via 0.3/0.6, ring
  0.13, edge 0.3 mm) or the board's own stricter value (only what the designer's file sets, R1); the designer's net
  classes raised to those minimums; one width rule per class width, keyed on net names; part rules at a part's own
  pads only (R8), never below the advanced 0.10 mm, and the advanced gap at every pin of a part with pitch at most
  0.65 mm (R6).
- **Designer list and T3.** The scorer's own DRC of the suite's reference board under its rule set and the routed
  board's severities, its zones refilled; types at KiCad's report limit completed on tiles (R9). An error of a scored
  board is left out of T3 only when the list has one of the same type on the same item uuids (each entry used once),
  none of its items is copper the router drew (track, arc, via, teardrop) and every footprint it names stands where
  it stood on the reference board. T3_all keeps every error; detail["left_out"] holds the left-out ones; clean_pass
  reads T3. A routed track too close to a pad is always counted; a placed part's courtyard overlap still fails P0.
- **Zones.** Before every DRC a rule-set board's zones are refilled under its rule set on the scorer's copy
  (eval/refill.py through pcbnew 9.0.8, the same build as kicad-cli; only fills move, by zone uuid);
  detail["zone_refill"] records it.
- **Report limit (R10, R11).** KiCad stops a type at a soft limit (199; clearance 499: metrics.TYPE_CAPS) and returns a
  thread-dependent subset there. A type at its limit is completed on copper tiles and merged (rulesets.complete_types;
  the list only grows, sorted); connectivity types are never tiled: a counted one at its limit sets cap_counted and
  flag "cap". Row fields: cap_rerun, cap_unknown, cap_counted.
- **T2 (eval/connectivity.py).** Legal completion over the designer's required joins (input.required.json, frozen:
  13099 joins on 91 boards); a pad the designer left open counts neither way.
- **Layout numbers (eval/layout.py).** Wires side by side, wasted gaps, via spots and area per join, on the legal copper,
  in detail["layout"] beside the designer's frozen numbers. Reported only: no tier and no comparison rule reads them
  under e9 (eval/compare.py stays g1's).
- **Teardrops.** Joints without a teardrop are counted in detail["teardrops"], never in T3.
- **Placement path.** eval.e2e carries the rule set, the designer list, the required joins and the layout file to the
  placed board (CARRY_EXTS); P0 is unchanged. Detached runs start through eval/jobs/place_release.py (R14: --cmd is
  the candidate's registered command inside its commit's tree, never a shell or an outside path; grid takes none).
- **Checks.** Designer-copper control: the designers' own wiring through the full scorer, every failure on 7 boards
  explained, none in the copy or the scorer (R7); designers' own boards clean with added zones excused: 10 of 91, all
  small. Tests: eval/tests/test_rulesets.py, test_rs_e9.py (the designer's own board scores clean of its own errors;
  a moved part's or a drawn item's error counts), test_connectivity.py, test_layout.py, test_refill.py,
  test_caps_e9.py; P0 overlap cases stay in test_placement.py.
- **Known limits.** KiCad 9 can test "item touches a courtyard", not "spot inside it": tracks between fine-pitch pins
  keep the board's gap from each other. The designer list is the reference board's (no designer copper in either
  suite), so a board with designer copper is not a same-rules control.

## 14. 600 s on the routing boards and the designers' wide wires (e10; eval/wide.py)

Source: the owner's answers (a) and (c) of 2026-10-20; request comms/rfc/2026-10-20-e10-release.md (accepted
2026-10-20); release commit 6be720d5 (eval/VERSION = e10; its RELEASES lines name e10, dev-v2-rs2 and place-v2-rs2).
e9's rules (section 13) hold except the changes below. Written here with e11 (pcb-mxj1): e10's release changed no
section of this file.

- **Budget.** dev-v2-rs2's manifest carries `budget.wall_s_per_board` 600; eval/run_suite.py `budget_of` reads a
  rule-set suite's own budget first. place-v2-rs2's manifest sets none: the placement path's budget is e9's. The hidden
  test is unchanged: 300 s a board, no wide widths (rule h3; its record carries the label e10).
- **Wide widths (eval/wide.py, RULES in its docstring).** Per suite net: the narrowest piece of the designer's copper on
  that net (eval.widths on the raw board), leaving out pieces at parts that already have an e9 neck rule (fine-pitch
  pins), rounded down to 0.01 mm; written when it is at least 1.5 x the e9 class width and at least 0.3 mm. Clearance
  stays the class's. Written into the board's .kicad_dru (rules "e10 wide <w>", after e9's width rules and before the
  part rules, so neck rules still win at the pins; the scorer reads these), its .kicad_pro (a net class of that width:
  what reaches a router through the DSN export) and input.rules.json "wide". A wire narrower than its net's width is a
  counted track-width error (T3).
- **Skipped nets.** KiCad 9.0.8 reads * and ? in a string literal as wildcards and compares names ignoring case
  (wide.kicad_eq), so a net whose rule `A.NetName == '<name>'` would also catch another net of its board gets no width
  (listed in input.rules.json "wide.skipped"): 2 nets, both on dev-v2 Aleste-520EX (`/Periphery/DSR*`,
  `/Periphery/DTR*`).
- **Suites.** eval/suites/rs/dev-v2-rs2 and place-v2-rs2: e9's rule-set files, rewritten only on boards with a wide net
  (dev-v2: 192 nets on 21 of 56 boards; place-v2: 134 nets on 10 of 35; widths 0.38 to 2.0 mm); pinned in
  eval/tests/test_p1_release.py (E10_FILES, the rs2 manifests by blob id, 1096 rule-set files).
- **Checks.** The designers' own wiring through the full scorer on the 31 changed boards, e9 against e10 rule set: no
  counted error type rises on any board (31 of 31). Router v34's stored 300 s output reads width errors only on wide
  nets. Tests: eval/tests/test_wide.py.
- **Known limits.** e9's class-width rules use the same `==` form: on a board whose class net names hold * or ?, a class
  rule may also land on a like-named net (harmless where both nets share the class width; not checked net by net).

## 15. The structure score: shown in every row, counting for nothing (e11; eval/structure.py)

Source: program.md "Plateau and pivot rules" (structure score); docs/PCB_STRUCTURE_FIRST_PLAN.md; task pcb-nc4l; the
two stored-runs checks scoreboard/reports/structure-check-e9.md and structure-check-e10.md (both NO); the owner's
answer (a) of 2026-10-21 20:18 to comms/rfc/2026-10-21-structure-score-second-no.md: the score stays shown for every
board and decides nothing; clean boards decide everything. Staging report: scoreboard/reports/e11-stage-structure.md.

- **Five numbers** per board, RULES in eval/structure.py's docstring (VERSION 3, fixed before the first number was
  read): open spaces (separate regions that can still hold a wire of the rule set's minimum width w at its gap c,
  summed over copper layers), wires side by side, wasted gaps and via spots (eval/layout.py's e9 numbers), bundle
  breaks (crossings + splits inside groups of two-pad nets that join the same two parts with pads close together at
  both ends; a member stays beside its group when no wire fits between, gap under w + 2c). Open spaces, wasted gaps
  and via spots are divided by the connections drawn on that board (the designer's and the version's alike).
  Zones and fills are not copper here.
- **Designer side.** Frozen once per suite board by `python -m eval.structure freeze <rs suite>` into
  eval/structure_records/<suite>.json (dev-v2-rs2: 56 boards; place-v2-rs2: 35) from the suite's input board and
  KiCad 9.0.8's resave of the designer's board: c, w, KiCad's board polygon, the groups, the designer's open spaces,
  bundle breaks and connections drawn. The other three designer numbers are input.layout.json's. A record's key is the
  sha256 of the board's input.layout.json, which already sits beside every board tiers() scores (placed boards too):
  no new suite, no new file beside a board (91 boards, 91 keys).
- **Score S.** Per number with a designer value above 0: the version's value over the designer's (designer over version
  for side by side), clipped to [1/8, 8]; S = the mean of log2 of those, equal weights; 0 = like the designer, lower =
  tidier.
- **Row.** detail["structure"]: the version's five numbers on the legal copper (the board T2 reads), the designer's,
  the ratios, S, both connection counts and "counts": false. No key on a board without a layout file or record (smoke
  boards, hidden-test boards). A failure inside it is written there as "error" and changes nothing else.
- **Counts for nothing.** No tier, clean_pass, flag, comparison rule or plateau step reads detail["structure"]. A
  change to that needs the owner and a new release.
- **Checks.** Stored e10 rows re-scored without routing (router v34 dev-v2-rs2 r1, joint-search-v5 place-v2-rs2 r1):
  91 of 91 rows equal in every tier and every stored detail key; the designer numbers equal the step-2 tool's on 91 of
  91. Tests: eval/tests/test_structure.py.

## 16. Pours the router adds (e11; eval/pours.py)

Source: comms/rfc/2026-10-21-pour-zone-integrity.md, the owner's answer (A) of 2026-10-21 20:18; staging report
scoreboard/reports/e11-stage-structure.md, "Part 4".

- **Rule.** A zone in the routed board that the input lacks (an added zone) passes T0 only if (a) its net is a net of
  the input board and not the empty net; (b) it is plain copper: every layer it names is a copper layer of the board,
  it is no keep-out or rule area, it has a uuid the input does not use and a straight-sided outline; (c) its outline
  lies inside the board outline (KiCad's board polygon, the call P0 makes; the outline must close) and clear of every
  keep-out / rule area of the input board (board-level and inside footprints) on any layer the zone is on. Slack: 1e-4
  mm2 (AREA_TOL). Geometry from KiCad 9.0.8's pcbnew, areas by shapely; if that process fails, every added zone fails.
  eval/integrity.py `compare()` calls `pours.check()` and turns every failure into one T0 diff with its reason. Any
  other added zone voids the board as before.
- **Fill.** The scorer drops the candidate's own fill of every added zone and fills it itself before connectivity and
  DRC: a rule-set board refills all its zones as under e9 (section 13, "Zones"); any other board refills its passing
  added zones only (eval/refill.py `refill_tree(..., only=uuids)`). The copper scored is KiCad's fill, never the
  candidate's polygons. Connectivity (T2) and DRC (T1, T3) then read that filled copper like any other.
- **Row.** detail["added_zones"] (uuid, net, layers, ok, why), only on boards with an added zone. A board without one
  never reaches eval/pours.py and scores exactly as under e10.
- **Canaries.** pour_foreign_net, pour_outside_outline, pour_in_keepout, pour_added_keepout: each flagged T0 with its
  own reason. Controls: control_legal_pour (a legal unfilled pour: T0 passes, the scorer fills it, the board scores
  clean) and control_keepout_prep. Under e11: 29 of 29 canaries flagged, 11 controls clean. Tests:
  eval/tests/test_pours.py.
- **Open point.** The copy check (detail.copy_similarity) reads tracks only, so a pour copied from the designer's board
  is not caught by it; routers have no reference boards during a run.

## 17. Tidiness numbers and the tidy gain (e12; eval/tidy.py)

The owner's answer (A) of 2026-10-22 06:34 (comms/rfc/2026-10-21-small-board-tidiness.md): a router version that loses
no clean board and is closer to the designers on at least 2 of the chosen tidiness numbers, and worse on none, is kept.
No tier changes; every stored e10 and e11 row scores the same under e12 (182 of 182 rows re-scored, every tier and
detail key equal, a refill timing echo aside: scoreboard/reports/e12-stage-tidiness.md). The hidden test is unchanged
except that its rows carry the shown block too.
- **Shown on every row.** detail.tidy (counts false; no tier, flag or rule of tiers() reads it): the seven numbers m1-m7
  on the legal copper, the designer's (frozen once in eval/tidy_records/<suite>.json, keyed by the sha256 of the
  board's input.layout.json, from the KiCad 9.0.8 resave the e11 structure record names), and each distance to the
  designer. m1 vias per net, m2 detour, m3 bends per 10 mm, m4 main-axis share, m5 side by side, m6 nets in bundles of
  3+, m7 one-layer nets; definitions in eval/tidy.py. A board without a record has no block.
- **Chosen numbers** (pcb-932l step 1 pick rule, written before any value was read, and the lead's ruling of REVIEW
  c20261022-082316-c1): m5 side by side, m3 bends, m6 bundles, each two-sided (distance |x - designer|). m1 and m4 are
  one-sided (fewer vias, or more wire along the axes, than the designer is never worse) and shown only.
- **Floors** per chosen number and size band: the 90th percentile of per-board run-to-run |change| over v37's three
  e10 runs, boards clean in all three in that band (small/medium/large: m5 0/.0042/0, m3 .0012/.0683/.0028, m6
  0/.0286/0).
- **tidy_gain** (eval.tidy.decide, read by scoreboard/tools/tidy_gain.py from stored run folders, each routed board
  checked against its row): per band, over the boards clean in every run on both sides, per chosen number the median
  over boards of (bar distance - candidate distance), each side's value the median of its runs; closer when above the
  band's floor, worse when below minus it. yes iff no board clean in every bar run is lost, no T0/T1 failure is added,
  mean T2 is down by at most .005, some band is closer on >= 2 chosen numbers, and no band is worse on any chosen
  number. A clean-board gain stays a gain by line_gain as before; tidy_gain is a second way to gain, never a way to
  lose one. Screen = 1 candidate run, confirm = 3; the bar = the line's best's stored runs. The verdict is recorded as
  "tidy_gain": {"verdict", "rule", "vs"} beside line_gain.
- **Canaries.** Copies of v37's 44 clean routes with zigzags (m3 and m2 up on every board; the rule reads m3 worse in
  every band, no) and with a via added to every net (m1 up, m7 not up); the designer's own numbers as a candidate read
  yes; A/A reads no (runs/referee/pcb-932l/s2/canaries.py). Tests: eval/tests/test_tidy.py.

## 18. Each board's time budget (e13; eval/budget.py)

Released with e13 (comms/rfc/2026-10-25-e13-release.md; the owner's time plan, program.md Goal contract "Time per board").
e13 = e12 plus one change; no tier, flag or rule of tiers() changes, so a stored e12 row scores the same under e13.
- **Routing budget** of a board = 3 s per required connection, at least 600 s and at most 7200 s, computed once from the
  board's required connections and frozen per suite in eval/budget_records/<suite>.json (dev-v2-rs2, place-v2-rs2); a row
  carries it as budget_s. Placing and routing together get twice that (a placer `route` seconds, the pinned inner router
  `route` seconds).
- **Scorer timeout** is the board's budget (no margin was ever added); it reaches the router as {budget_s}.
- **Hidden test** applies the same rule, computed inside the holdout run from the board's required connections.
- **Live** only when metrics.EVALUATOR is e13 or later (budget.live()); under e12 every number is the old one.
- Runs made under e12 keep their numbers; promotions after e13 compare under e13 only (champions are re-run:
  scoreboard/reports/e13-champion.md). Tests: eval/tests/test_budget.py.

## 19. Longer time per connection (e14; eval/budget.py)

Released with e14 (comms/rfc/2026-10-27-e14-release.md; accepted by the owner 2026-10-27, eval/VERSION = e14).
e14 = e13 plus one change; no tier, flag or rule of tiers() changes.
- **Routing budget** of a board = 6 s per required connection, at least 600 s and at most 14400 s (4 h); placing and routing
  together stay twice that. Frozen per suite in eval/budget_records/<suite>-e14.json (dev-v2-rs2, place-v2-rs2); the e13
  records keep their bytes.
- Reason: under e13, Aleste and 120-channel ended at their ceiling with free-path opens in all 3 v40 runs.
- Runs made under e13 keep their numbers; promotions after e14 compare under e14 only (champion v40 is re-run 3 times).
  Tests: eval/tests/test_budget.py.
