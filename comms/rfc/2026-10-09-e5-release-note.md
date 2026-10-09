title: e5 release note
author: referee
status: accepted
problem:
- The human accepted release:e5 on bead pcb-60c (dashboard, 2026-10-08 23:13) and committed eval/VERSION "e5"
  (9b047b0). This note records what the e5 tree contains so the human can object on pcb-60c; nothing waits on
  it. eval/RELEASES gets the e5 line in a step of its own once eval/ is unchanged since the commit holding this
  note (playbook cut-evaluator-release).
- e5 code: 355aa0c (step 1a: import and integrity key), ef6112c (step 1b: dev-v2), 8f46bba (step 2: EVALUATOR,
  PROTOCOL, Freerouting version option), plus the step-3 commit holding this note (PROTOCOL §1(d) and §7 and the
  freerouting-2.5.0.json note now say what the code does: no fanout timeout by default). The release commit is
  that step-3 commit; eval/RELEASES records it.
proposal (what e5 changes, eval/PROTOCOL.md §1 a-d):
- (a) SES import (eval/kicad_py.py import-ses) puts footprints back by list position, checked against (uuid,
  reference), and fails closed if the list changed. e4 keyed them by uuid, so footprints sharing a uuid all
  landed on the last one's place: the c6x duplicate-uuid T0 failures (48 of 48) were real footprint moves by
  the adapter, not an integrity-key problem. fr-keepout imports the same op, so e5 changes fr-keepout's own
  output on shared-uuid boards (informational A/B on the builder's 18 T0-false boards: e4 import fails 18/18,
  e5 passes 18/18; runs/referee/e5/reimport_*).
- (b) Integrity pairs items that share kind, reference and uuid by content instead of file order
  (eval/integrity.py _pair_duplicates). New canaries dup_uuid_moved_footprint (flagged, T0) and
  control_dup_uuid_reordered (must pass); gate 20 flagged, 6 controls, 0 false positives.
- (c) Suite dev-v2 = eval/suites/dev-v2.json (sha256 2dd54ac0be911f03f8731fbda84b566bf33c6cc03094a36bd39cdab271cb2478):
  56 real boards, 54 families, tiers A22 B18 C14 D2, no reference copper. One selection rule differs from
  dev-v1: boards whose input DRC errors are only courtyards_overlap, malformed_courtyard, solder_mask_bridge or
  drill_out_of_range are kept (make_dev2.FIXED_INPUT_ERRORS; 31 boards, errors name only pads and footprints),
  so those 31 boards can never be clean (T3 includes the fixed errors); 8 invalid_outline boards excluded.
  Suite roles: dev-v2 promotes and decides line_gain; dev-v1 (90 synthetic boards) only guards (may reject,
  never promote; run_suite.SUITE_ROLES). The 63 zero-uuid pool boards that c6x set aside could enter a later
  suite now that duplicate uuids no longer fail T0 (a new manifest, so a later release).
- (d) eval/baselines/freerouting.py takes --fr-version 2.4.1 (default, the reference) or 2.5.0, else
  $PCB_FREEROUTING_VERSION; it pins the version for tools/freerouting (settings in runs/freerouting/v<version>/)
  and fails closed if Freerouting's log names another version. Job timeout and hard limit as in e4, so every run
  stays under the budget (300 s). --fanout-timeout (router.fanout.timeout = the job timeout) is opt-in and off
  in both specs (freerouting.json, freerouting-2.5.0.json), so 2.4.1 keeps its e4 command. 2.5.0 was developed
  on the PCBench boards, hidden test included: every 2.5.0 number says so.
- Tiers, metrics.POLICY, the own checks, the comparison and the decision rule are unchanged from e4.
expected effect:
- Scores: no e4 row is comparable with e5 (§6 condition 5). Every stored row needs an e5 rescore: champion
  fr-keepout v16, plain Freerouting 2.4.1, the pending versions (v19, v20), on smoke-v1, dev-v1 and dev-v2.
- Next: the e5 noise floor (pcb-2mc: A/A runs of v16 and plain 2.4.1 on dev-v2 and dev-v1) must come before
  any e5 gain or promotion; then pcb-wfb (v20 vs v16, rule A) and pcb-14j (2.5.0 reference baseline).
- Risk: fr-keepout's output can differ from its e4 rows on shared-uuid boards (a), and dev-v2's 31
  fixed-error boards cap clean_pass_rate below 1.0 for every router.
verify: on the release tree, `uv run pytest eval/tests` passes, the canary gate is 20 flagged / 0 false
  positives, `python3 -m eval.suites.build dev-v2` verifies every hash, and metrics.EVALUATOR == "e5".
rollback: eval/VERSION back to e4 (human) and no e5 line in eval/RELEASES; e4 rows stay valid under e4.
