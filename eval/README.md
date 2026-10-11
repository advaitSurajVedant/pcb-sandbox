# eval/ (referee-owned)
Evaluation harness: drc.py, integrity.py, metrics.py, compare.py, run_suite.py, holdout.py, canaries/, suites/, baselines/, tests/.
Evaluator e6 is in force (eval/VERSION, human-owned; release commit in eval/RELEASES; rules in PROTOCOL.md).
A run counts only if its eval/ tree equals the release commit's (`eval/baselines/publish.py` status).
Placement scorer p1 (suite place-v1 and the end-to-end score; section "Placement" below, PROTOCOL.md §11) is
released beside e6. It adds the placement set and changes no other file: smoke-v1, dev-v1 and dev-v2 stay e6,
scored from a tree at e6's release commit cce1b7c, and place-v1 is scored from p1's release commit.

**Zone fills:** kicad-cli 9.0.8 DRC uses the zone fills stored in the file and does not refill them
(stripping the fills on ecc83-pp gives 6 unconnected items; `test_stored_zone_fills_are_used`).

Run everything: `tools/q uv run pytest eval/tests` (142 tests, about 105 s; needs tools/kicad-cli, KiCad 9.0.8 Python, Freerouting).
Canary gate: `tools/q uv run python -m eval.run_canaries` (one JSON line, exit 0 only if all pass, about 40 s).

## eval/drc.py: T1 shorts, T2 unconnected, T3 DRC errors

```python
from eval import drc
r = drc.run(board, rules_from=None, timeout=300, keep_json=None)
```
Copies the board and its same-stem `.kicad_pro`/`.kicad_dru` into a temp dir and runs
`tools/kicad-cli pcb drc --format json --severity-all --severity-exclusions --units mm`. The board's own
directory is never written. Returns:

| key | meaning |
|---|---|
| kicad_version | from the report, e.g. "9.0.8" |
| errors / warnings | non-excluded `violations` with severity error / warning (unconnected items not included) |
| shorts | non-excluded violations of type `shorting_items` or `tracks_crossing` (`drc.SHORT_TYPES`; included in errors). Raw KiCad count; T1 is `metrics.count_shorts` |
| unconnected | `len(unconnected_items)` |
| excluded | violations or unconnected items marked excluded (severity "exclusion" or `excluded: true`); counted, never dropped |
| schematic_parity | count (always 0: the flag is not passed) |
| by_type | `{type: {severity or "excluded": n}}`, violations and unconnected items |
| ignored_rules | rule types set to "ignore" in the project file used (KiCad does not report them at all) |
| rules_files | `{".kicad_pro"/".kicad_dru": {path, sha256}}` actually used |
| board, board_sha256, flags, runtime_s | provenance |

- `rules_from=<input board>`: judge a routed board under the input's project rules. Only the rules_from
  project files are used; whatever the routed board ships next to it is ignored. Use this in metrics, so that
  editing `rule_severities` (e.g. `shorting_items: ignore`) cannot hide a short (`test_rules_from_input_...`).
- `severity_overrides={type: severity}` forces rule severities in the temp copy of the project file (the
  evaluator policy, `metrics.POLICY`); `return_report=True` adds the raw JSON (item uuids) under `report`.
- `--all-track-errors`: without it KiCad stops at the first error per track, which could hide a short.
- Failure (missing board, kicad-cli error, timeout, bad JSON) raises `drc.DRCError`; never score that as clean.
- `drc.summarize(report_dict)` gives the same counts for an existing kicad-cli JSON report.
- CLI: `python3 -m eval.drc <board> [rules_from]` prints one JSON line.
- Runtime on ecc83-pp: about 0.5 s.

## eval/integrity.py: T0

```python
from eval import integrity
r = integrity.compare(input_board, routed_board)   # {"ok", "diffs", "n_diffs", "info"}
```
`ok` is True only if nothing but routing changed. Each diff is a dict with `section` (footprint, outline,
drawing, zone, zone_fill, nets, tracks, rules, layers, board, group, parse), `key` (for example
`footprint C1 <uuid>`), and either `path` with `input`/`routed` values or `what`. At most 200 diffs are
listed; `n_diffs` is the full count. `info` lists ignored header changes (file version, generator).

- Parsing uses eval/sexpr.py (own reader, no packages). Numbers compare within 1e-6. Formatting, child
  order of the file, net numbering and KiCad 9 vs 10 net syntax (`(net 3 "GND")`, `(net 3)`,
  `(net "GND")`) do not matter: nets compare by name. A missing rotation in `(at x y)` equals 0.
- Ignored: top-level `segment`, `arc`, `via`, `generated` (tuning patterns); zone `filled_polygon` and
  `fill_segments`; the zone fill flag `(fill yes)`; track uuids inside `group` members; `version`,
  `generator`, `generator_version`.
- Compared: everything else at the top level, matched by uuid (footprints by reference + uuid): outline and
  other drawings, footprints (position, rotation, layer, lock state, pads, properties), nets, layers,
  setup, zones (outline and settings), groups, board properties.
- Project files next to each board (same stem): `.kicad_pro` keys `board.design_settings` (rules,
  rule_severities, drc_exclusions, track/via sizes...), `net_settings` (net classes, assignments), and
  `text_variables`; `.kicad_dru` compared after parsing (comments ignored). A file present on only one side
  is a diff.
- Checks on the ignored copper: every track/via net must be a net of the input board; every zone fill must
  lie on its zone's layers and within its zone outline (+1e-3 mm). Stored fills count for DRC connectivity
  (see top), so a fill outside the outline would be free copper that integrity otherwise ignores.
- CLI: `python3 -m eval.integrity <input> <routed>` prints one JSON line.
- Runtime: about 0.1 s on ecc83-pp, 3 s on the 5.8 MB video demo.

## eval/metrics.py: the tier vector

```python
from eval import metrics
r = metrics.tiers(input_board, routed_board, runtime_s=None, reference=None)
```
Returns `T0_integrity_ok, T1_shorts, T2_legal_completion, T3_drc_errors, T4_constraint_violations (None until
L5), T5_wl_ratio, T5_vias, T5_runtime_s`, plus `clean_pass`, `flags` (subset of T0 T1 T2 T3 copy error) and
`detail`. CLI: `python3 -m eval.metrics <input> <routed> [runtime_s|-] [reference]` prints one JSON line.

Method (every DRC run uses the input's project files, `rules_from=input`, plus `metrics.POLICY`):
1. **T0** = `integrity.compare(input, routed)["ok"]`.
2. Copper items without a unique uuid get a deterministic one (uuid5 of index + item), so DRC items can be
   traced back; the board is then scored from that normalized copy.
3. **Required connections** = DRC `unconnected_items` on the input with every track, arc, via and zone fill
   removed (cached by content of the input board and its project files).
4. DRC on the routed board. **T1** = contacts between copper of two different nets (`count_shorts`): each
   `shorting_items` / `tracks_crossing` (or `clearance` with actual 0) between two items that carry nets
   counts 1; contacts with netless copper (copper text, graphics, pads without net) count only when one
   netless item touches k >= 2 nets (k - 1: a bridge). Reason: KiCad 9.0.8 reports a net-vs-netless contact
   as `shorting_items` or as `clearance` (actual 0) depending on which item its multi-threaded clearance test
   visits first (flat_hierarchy, Freerouting: the same text-over-track contact got each type in two runs), so
   counting the type would make T1 depend on item order. The contact is a T3 error either way. Items are
   resolved by uuid (`item_nets`); an unknown uuid or a malformed short counts 1 (fail closed).
   **T3** = error-level violations
   (except `ENV_TYPES` = lib_footprint_issues/mismatch, which depend on the machine's library tables) + any
   excluded item (fail closed) + the evaluator's own checks:
   - `eval_copper_outside_board`: a track/arc/via point outside the bounding box of all Edge.Cuts graphics
     (board and footprint level). Copper fully outside the board gives no KiCad error (verified).
   - `eval_net_mismatch`: a track end inside a pad of another net, or two tracks/vias of different nets
     sharing an end point. KiCad silently re-nets a mislabelled track to the net of the pads it touches
     (connectivity propagation), so DRC alone would call it clean. Since e4 a blind, buried or micro via counts
     only on the copper layers of its (layers a b) span (`geom.via_span`); a through via counts on all of them.
     (e3 treated every via as through: on the Fomu reference 134 micro vias under F.Cu/B.Cu pads of other nets
     were flagged and deleted although they never reach those layers; pcb-a69.)
   - `eval_track_width` (e4): a track segment or arc that is not in the input board (key: kind, layer, end
     points, width; `metrics.track_keys`) and is narrower than `metrics.width_floor(input)` = max(the input
     project's `min_track_width`, `MIN_TRACK_MM` = 0.1 mm). A board whose own minimum is 0 lets KiCad pass 0 mm
     tracks (fr-keepout v17 on opulo pi-interface scored T2 1.0 on 17 such tracks; under e4 T2 .6, T3 17).
     `detail.track_width_floor_mm` records the floor.
5. **T2 legal completion**: delete every copper item named in an error-level violation or own check, strip the
   fill of every zone named in one, rerun DRC, repeat until no copper is named (at most `MAX_PRUNE_ROUNDS` = 200 rounds, 30 up to e5; the
   199-per-type cap can hide items in the first report). Then `T2 = max(0, 1 - unconnected_after / required)`
   (required 0: 1.0 if nothing is unconnected, else 0.0). Illegal copper therefore never counts as routed.
6. **T5**: `wl_ratio` = total track + arc length / sum over nets of the half-perimeter of the net's pad
   centres (nets with >= 2 pads); `vias` = via count; `runtime_s` as passed in. Measured on the copper as
   submitted.
7. **copy** (only if `reference` is given): share of the reference's copper items (kind, layer, end points
   to 1 µm, width) reproduced exactly; flagged at >= `COPY_THRESHOLD` = 0.5.
8. Anything that cannot be evaluated (unparseable board, DRC failure, pruning not converging) sets flag
   `error` and T1..T5 to None (= worst). `clean_pass` = T0 and T1 == 0 and T2 == 1.0 and T3 == 0.

**Severity policy** (`metrics.POLICY`): these types are forced to error whatever the input project says:
shorting_items, tracks_crossing, clearance, hole_clearance, copper_edge_clearance, track_width, via_diameter,
annular_width, drill_out_of_range, microvia_drill_out_of_range, hole_to_hole, items_not_allowed,
item_on_disabled_layer, zones_intersect, unconnected_items, track_dangling, via_dangling. Floating copper
(dangling tracks/vias, including stubs) is therefore illegal copper, and an input project cannot switch off
unconnected or short reporting. 0 of the 11 zero-error demos checked has a dangling track or via.

**Unconnected cap**: kicad-cli 9.0.8 reports at most 499 unconnected items. When the count reaches 499,
`metrics.unconnected()` splits the nets into groups (sum of pads-1 <= 300 per group), detaches all other nets
in a copy (their pads lose the net, their copper and zones are removed) and sums the group counts. Verified:
the same counts as one run where below the cap (20, 125, 226) and true counts above it (kit-dev 534, tiny
tapeout 615, video 1458). A single net with >= 499 unconnected items raises `error`.

Runtime (informational): about 1 s per board for the canary sources, 5 s on kit-dev, 19 s on video.

## eval/geom.py
Pads (absolute centre, absolute angle, shape, size, layers, net), copper items, end points, lengths (arcs from
start/mid/end), Edge.Cuts bounding box, `strip_copper`. Footprint transform `(fx + x cos a + y sin a,
fy - x sin a + y cos a)`; pad angles in the file are absolute. `test_geom.py` checks this on the four canary
sources: every track end inside a pad is inside a pad of its own net.

## Canaries: eval/canaries/, eval/run_canaries.py
- `canaries/expected.json` is the contract: 19 canaries (one defect each, with the flag(s) that must be
  raised) and 5 controls (unmodified or re-serialized sources, which must raise none). A canary only counts
  as flagged if all its expected flags are raised and, when it lists `expect_types` (e4: zero_width_track,
  narrow_track -> eval_track_width), each of those error types appears in `detail.error_types`. A canary's
  `rules` (e4: min_track_width 0) are written into both the input and the routed .kicad_pro, so KiCad's own
  track_width check stays silent and only the evaluator's check can flag the defect.
- `canaries/make.py` builds them deterministically into `runs/canaries/` (input = source without copper +
  source .kicad_pro; routed = source + one defect + .kicad_pro). Sources: `canaries/sources/` (frozen KiCad
  9.0.8 demo copies, sha256 in `SOURCES.json`, checked at build) and the ecc83-pp test fixture.
- `run_canaries.py` prints `{evaluator, total, flagged, missed, controls, false_positives, runtime_s}`; per
  case results in `runs/canaries/results.jsonl`. Current: 19/19 flagged, 0 false positives.

## Suites: eval/suites/ (build.py, make_smoke.py, <name>.json)
```python
from eval.suites import build
cases = build.materialize("smoke")      # [{id, level, input, reference, stats}], hash-checked
build.make_case(src_pcb, out_dir)       # reference = KiCad resave of src; input = reference minus copper
```
Cases live in runs/suites/<suite>/<id>/{reference,input}.kicad_{pcb,pro,dru}. `materialize` rebuilds a case
whose files do not match the manifest and raises `SuiteError` if the source or the rebuilt files still differ.
Why the KiCad resave: KiCad 9.0.8 drops `pcbplotparams/plotinvisibletext` and hidden `${REFERENCE}` texts of
some footprints (StickHub logos) when it saves a raw demo; without normalization every router that saves
through pcbnew would fail T0. The resave must happen in a writable copy, or KiCad writes no .kicad_pro.
Teardrops: KiCad stores them as zones with `(attr (teardrop ...))` (flat_hierarchy 176, complex_hierarchy 165,
custom_pads_test 6). They are routing copper: left in the input they mark where the reference's tracks met the
pads, and the DSN export turns them into planes that blocked Freerouting (108 of 114 unrouted). The input has
them removed (`stats.teardrops_removed`); a router that adds teardrops fails T0 in e1 to e6.
`python3 -m eval.suites.build --survey <out.jsonl> <pcb>...` scores candidate source boards (required
connections, input DRC errors, reference tiers) for selection. `make_smoke.py` regenerates smoke.json
(selection rule and exclusions in its docstring); changing it means a new manifest version and an RFC.

## eval/run_suite.py and eval/compare.py
`uv run python -m eval.run_suite <spec.json> <suite> [--boards a,b] [--skip-gate]` runs a candidate (spec
format in PROTOCOL §4) and writes runs/eval/<id>/<suite>/{results.jsonl,summary.json}. Without
`--skip-gate` it first runs the canary gate and refuses to run if it fails.
`python3 -m eval.compare <A summary.json> <B summary.json>` prints the decision JSON (PROTOCOL §5-6).
`compare.board_value` averages seeds (T0 needs every seed; `copy` = T0 false), `compare_board` is the
lexicographic order, `bootstrap` the paired interval, `decide` the gate.

## Baselines: eval/baselines/
`null.json` (copy the input) and `freerouting.json` (Freerouting 2.4.1, eval/baselines/freerouting.py) are
candidate specs. Freerouting: KiCad's pcbnew exports DSN (`eval/kicad_py.py`, the KiCad Python at
/usr/bin/python3), `tools/freerouting -mt 1 --router.job_timeout=HH:MM:SS`, KiCad imports the SES and refills
zones. Freerouting honours job_timeout during a pass (60 s -> session saved at 70 s on kit-dev) but needs a
grace period before a hard kill (`plan()`); it does not check it inside an autorouting pass (video: one
pass 767 s). KiCad's SES import also applies the session's placement, which the DSN rounds to 0.1 um
(StickHub C1 156.02297 -> 156.023, T0 failed by 30 nm): the import restores every footprint's position and
orientation (`import.footprints_restored`). Freerouting ignores copper text (sonde_xilinx: a track over a
"GND" text: a T3 clearance error, not a T1 short, see T1 above) and necks tracks below the board minimum
(StickHub: 72 track_width errors). KiCad's SES import assigns random uuids and item order, so two
identical runs give different files with the same copper (compare with a copper fingerprint, as the test does).

## eval/holdout.py: the hidden test's runner (PROTOCOL §10)
Started only by tools/holdout (plumbing first): `python3 eval/holdout.py --candidate <spec>@<commit> --reference
<spec>@<commit> [--budget S] [--jobs J]`. It re-executes itself under the repository's .venv (tools/holdout's
sandbox has no network for uv), rebuilds each side's code tree in $PCB_HOLDOUT_OUT/trees (router/ at the side's
commit by `git archive`, eval/ at HEAD, tools -> tools/), runs Python commands under that interpreter, saves each
KiCad 5 board twice with pcbnew 9.0.8 (kicad-cli 9.0.8 has no `pcb upgrade`; one save keeps KiCad 4/5 layer
names), and scores with `run_suite.run_one`. It writes only in $PCB_HOLDOUT_OUT and prints a start line, a summary
line and the verdict line (last). Per-board rows: $PCB_HOLDOUT_OUT/rows-<side>.jsonl (private under tools/holdout).

## Placement: scorer p1 (placement.py, e2e.py, place_suite.py, grid_pack.py, suites/place-v1.json)
Rules: PROTOCOL.md §11. Released as scorer p1 beside evaluator e6 (request
comms/rfc/2026-10-10-place-v1-release.md, accepted with every default in 77c5561; letter 6A confirmed in f2afd0b).
A place-v1 result counts as p1 only when it was scored from the p1 release commit's eval/ tree (the p1 line of
eval/RELEASES; VERSION and RELEASES apart). A row says scorer "p1", evaluator "e6" and the pin. smoke-v1, dev-v1
and dev-v2 stay e6, scored from a tree at cce1b7c; no e6 row is changed.
- `placement.check(input, placed, fixed)` = P0: the placed board equals the input except the free parts' positions
  and rotations; every free part's extent inside the board area and outside footprint keep-outs; no courtyard
  overlap that involves a free part. A part without a courtyard counts by the box of its pads, in its own frame
  (docs/decisions/ADR-0007).
- `uv run python -m eval.e2e INPUT.kicad_pcb FIXED.json PLACED.kicad_pcb WORKDIR`: one board. P0 fail = void
  (T2 = 0, a T0 failure, the router is not run); P0 pass = the pinned inner router, then `metrics.tiers` against
  the placed board.
- Pin (`e2e.INNER_ROUTER`): fr-keepout v21, router commit f5d8428, evaluator commit cce1b7c, 300 s, seed 0; run
  from a git-archive tree under runs/eval/_trees/, never from the main tree's router/.
- `uv run python -m eval.place_suite <run id> --source reference|grid|placer ...` (its docstring has the three
  command lines): the suite; rows in runs/eval/<run id>/place-v1/rows.jsonl, one line a board, a rerun resumes.
  The run's meta.json does not record the commit of the scoring tree: record it at launch (PROTOCOL.md §11, limits).
- Suite file: eval/suites/place-v1.json, 34 boards,
  sha256 90f48f358a24ecad2a85ca57a930c784f872306c770949bcb34755c32402b678.
  Frozen input conversion: eval/place_v1_make_input.py,
  sha256 4497a49f6f7ec71bcd00774f3496c9cf7b70516149d50dfcaa6b9148d6c0858a.
  Both are generated: `uv run python -m eval.make_place_v1 [--check]` (needs the reference run under runs/).
- Keep rule: reference placement passes P0 and the pin gives T0 ok, T1 = 0, T2 = 1 (one more run after a fail;
  dropped: anima_MotorDrive). Clean ceiling 23 of 34: 11 boards carry T3 items in their input, and every report
  gives clean over the 34 and over the 23.
- `eval/grid_pack.py`: the grid floor (first fit), with the pin the suite's first champion; a board whose rows do
  not fit has no placement, fails P0 and scores T2 = 0.
- `eval/tests/test_p1_release.py`: every eval/ file outside the placement set (listed there by name), PROTOCOL.md,
  README.md, RELEASES and VERSION is byte-equal to its content at cce1b7c.

## Known behaviour and limits (kicad-cli 9.0.8)
- DRC exclusions: 12 attempts to add a project `drc_exclusions` entry did not exclude anything (the marker
  position in the key is not in the JSON report). Either way, integrity rejects any change to
  `drc_exclusions`, and drc.py counts excluded items separately.
- `lib_footprint_issues` warnings depend on the machine's footprint library tables (15 on ecc83-pp here).
  They are warnings; metrics should not let them count toward T3.
- eval/sexpr.py is stricter than KiCad: the demo `royalblue54L_feather/RoyalBlue54L-Feather.kicad_pcb` has
  unbalanced parentheses, which KiCad loads but we reject, so integrity fails closed. Suites should only hold
  boards that eval.sexpr parses.
- Report caps: at most 199 violations per type and 499 unconnected items. T1/T3 are lower bounds when a type
  reaches 199 (`detail.capped_types`); T2 is exact (iterated pruning, partitioned counting).
- Net propagation: KiCad re-nets tracks/vias to the net of the pads they connect (unless the cluster joins two
  pad nets, which is a short). Hence `eval_net_mismatch`. Not detected: a mislabelled track joined only at a
  T-junction (mid-segment); in partitioned counting such a track counts as unconnected (conservative).
- Not checked: whether a zone fill matches what a refill would produce (only containment), copper on
  non-copper layers (left to DRC), copper inside the Edge.Cuts box but outside a non-rectangular outline
  (it is either floating, hence dangling, or crosses the edge, hence copper_edge_clearance).

## Tests (eval/tests/)
test_sexpr, test_drc, test_integrity, test_geom, test_metrics, test_own_checks_e4 (track width floor, via
span; in-memory boards, no DRC), test_canaries (runs the full gate; canaries may add `expect_types`, error
types that must appear in `detail.error_types`, and `rules`, board rules set in both input and routed project),
test_suites, test_compare, test_run_suite, test_baseline (runs Freerouting on the fixture; skipped without it),
test_holdout (verdict numbers from synthetic rows; end to end null vs null on a fake hidden-test folder).
Placement (scorer p1): test_placement, test_e2e_kinds, test_e2e, test_grid_pack, test_place_v1 (the suite file,
the frozen conversion, the hash check of the runner) and test_p1_release (the rest of eval/ equals e6's).
Fixture: `fixtures/ecc83-pp.kicad_pcb` + `.kicad_pro` (KiCad 9.0 demo, 2 layers, 15 footprints, routed, GND
zone on B.Cu). `conftest.py` builds mutated copies (add_short, strip_tracks, strip_zone_fills,
to_kicad10_nets, project edits).
