# eval/ (referee-owned)
Evaluation harness: drc.py, integrity.py, metrics.py, compare.py, canaries/, suites/, tests/.
PROTOCOL.md and VERSION appear when the first evaluator release is approved. Until then no result counts.

**Zone fills:** kicad-cli 9.0.8 DRC uses the zone fills stored in the file and does not refill them
(stripping the fills on ecc83-pp gives 6 unconnected items; `test_stored_zone_fills_are_used`).

Run everything: `tools/q uv run pytest eval/tests` (52 tests, about 6 s; needs tools/kicad-cli).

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
| shorts | non-excluded violations of type `shorting_items` (included in errors) |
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

## Known behaviour and limits (kicad-cli 9.0.8)
- DRC exclusions: 12 attempts to add a project `drc_exclusions` entry did not exclude anything (the marker
  position in the key is not in the JSON report). Either way, integrity rejects any change to
  `drc_exclusions`, and drc.py counts excluded items separately.
- `lib_footprint_issues` warnings depend on the machine's footprint library tables (15 on ecc83-pp here).
  They are warnings; metrics should not let them count toward T3.
- eval/sexpr.py is stricter than KiCad: the demo `royalblue54L_feather/RoyalBlue54L-Feather.kicad_pcb` has
  unbalanced parentheses, which KiCad loads but we reject, so integrity fails closed. Suites should only hold
  boards that eval.sexpr parses.
- Not yet checked: whether a zone fill matches what a refill would produce (only containment), and copper on
  non-copper layers is left to DRC. metrics.py / canaries (pcb-cjx) cover the rest.

## Tests (eval/tests/)
Fixture: `fixtures/ecc83-pp.kicad_pcb` + `.kicad_pro` (KiCad 9.0 demo, 2 layers, 15 footprints, routed, GND
zone on B.Cu). `conftest.py` builds mutated copies (add_short, strip_tracks, strip_zone_fills,
to_kicad10_nets, project edits).
