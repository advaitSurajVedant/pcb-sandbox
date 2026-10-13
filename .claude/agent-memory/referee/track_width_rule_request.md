---
name: track-width-rule-request
description: the human's track-width rule of 2026-10-13 - the request (pcb-r4xs, four questions) and the limits table of all four suites (pcb-bwt0); key counts, tools, what a patch must know about old-form designer boards, and the count-step recipe
metadata:
  type: project
---

The human's rule of 2026-10-13 (no track narrower than the designer's; no neck) is FILED as a request, not
released: comms/rfc/2026-10-13-track-width-rule.md (lead task pcb-nba7). My set: 1B net by net, 2A illegal copper,
3C no neck except where the designer's own net has one, 4C the designer's widths written into each suite board's
rule file (every row routed again on new suites); 4B (a table beside the inputs, stored boards scored again) is the
named fallback. No eval/ edit before the human's pick; the patch is a later order.

**Why:** the scorer under e7 knows only max(input min_track_width, 0.1 mm) (eval/metrics.py width_floor,
own_checks); the designer's widths are read nowhere in eval/. Almost all of R1-NET (184 of 202 nets on place-v2,
287 of 301 on dev-v2) is the class width in the project file being BELOW what the designer drew, so no router can
obey the rule until the width reaches its input. The designers' own boards break both plain R2 readings (more than
one width a net: 17 of 35 | 32 of 56 boards; a neck: 13 | 20).

**Limits table (pcb-bwt0, closed 2026-10-13 11:57, TABLED):** scoreboard/tools/track_width_limits.py --cfg
runs/referee/pcb-bwt0/cfg.json --out runs/referee/pcb-bwt0 [--check], then controls.py and report.py [--check] in
that folder. 222 of 222 boards, 7455 nets, all join by pad. 4C with 1B changes the rule file of dev-v1 5 of 97
(only its 7 real boards; 0 of 90 planted), dev-v2 34 of 56, place-v1 21 of 34, place-v2 20 of 35; a raise-only patch
would change 5, 24, 17, 10. UNDER-MIN 0. Report scoreboard/reports/2026-10-13-track-width-limits.md. The tool is
frozen; a patch order after the human's letters starts from limits.tsv.

**How to apply:**
- Counter of routed boards: scoreboard/tools/track_width_readings.py --cfg <json> --out <dir> [--check]; cfg +
  results in runs/referee/pcb-r4xs/. Rerun it as the control of any released width rule (R1 must read 0 on the
  designers' boards). Whole counts take seconds: sexpr parsing is fast, no need for a job.
- Suite inputs without building anything: dev suites = eval.suites.build.OUT/<manifest suite>/<id>/input.kicad_pcb,
  accepted by build.file_hashes against input_sha256 (never call materialize for a read: it can rebuild); place
  suites = <boards_root>/<id>/input.kicad_pcb + the manifest's sha256. The hash check makes the tree irrelevant.
- Designer boards (runs/fixtures/<id>/raw.kicad_pcb; dev-v2 id = board name after "pcbench__") are often the old
  form: (module ...) footprints and unquoted net names. eval.geom.netmap and geom.pads read neither. The readings
  tool has its own netmap/net_of; a scorer patch needs the same or a frozen table.
- dev-v1's 7 real boards have NO fixture: their designer board is the suite's own reference.kicad_pcb (kind
  SUITE-REFERENCE in the table). dev-v2's "reference" is false (the resave is unrouted).
- Join nets by pad (reference + pad number): 100 % join on all four suites. By name they do not.
- A composed dev-v2 run's row names a routed path in a worktree that is gone (tiers.routed). Use
  <run>/<suite>/<board>/s0/routed.kicad_pcb and compare its sha256 with the row's routed_sha256 (place suites:
  <run>/place-v2/<board>/routed.kicad_pcb, row.sha256.routed).
- A count step: rules in the tool's docstring first, tests on made-up boards (reuse modern() and old() of
  test_track_width_readings.py by loading it with importlib), one cfg, a controls script, a report generator with
  --check. 33 calls. A count added after the first table goes into the summary only, so that the tables' sha256
  prove nothing else moved (keep the first summary as the witness).
- Expected numbers in a made-up-board test: count them by hand twice before the first run; when a test fails,
  recount the case by hand and say in the handoff which side was wrong (2 of my 7 were my own slips).
- Bash here: `$TMPDIR` or any `$var` in a command, `python -c`, and pytest with `-o addopts=""` are refused; put
  throwaway scripts under runs/referee/<task>/. Test counts: `tools/q uv run python -m pytest -rs <path> | head -4`
  (exit line first) and `rg -n passed` on the newest runs/logs file; with -q the count line is missing.
- Open at close: the builder says the riser's router got class width 0.3 on 28 nets, the project file says 0.5 on
  all 56 of my GIVEN-WIDER nets (DSN not read); the hidden boards' designer originals (only the human knows).
