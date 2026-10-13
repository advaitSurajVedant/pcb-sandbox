---
name: track-width-rule-request
description: pcb-r4xs closed 2026-10-13 - the human's track-width rule counted on stored boards and filed as a request (four questions); key counts, what a patch must know about old-form designer boards, and the count-tool recipe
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

**How to apply:**
- Counter: scoreboard/tools/track_width_readings.py --cfg <json> --out <dir> [--check]; cfg + results in
  runs/referee/pcb-r4xs/. Rerun it as the control of any released width rule (R1 must read 0 on the designers'
  boards). The whole count of 4 runs takes 2 seconds: sexpr parsing is fast, no need for a job.
- Designer boards (runs/fixtures/<id>/raw.kicad_pcb; dev-v2 id = board name after "pcbench__") are often the old
  form: (module ...) footprints and unquoted net names. eval.geom.netmap and geom.pads read neither. The tool has
  its own netmap/net_of; a scorer patch needs the same or a frozen table.
- Join nets by pad (reference + pad number): 100 % join on place-v2 and dev-v2. By name they do not.
- A composed dev-v2 run's row names a routed path in a worktree that is gone (tiers.routed). Use
  <run>/<suite>/<board>/s0/routed.kicad_pcb and compare its sha256 with the row's routed_sha256 (place suites:
  <run>/place-v2/<board>/routed.kicad_pcb, row.sha256.routed).
- `tools/q ... pytest -q` shows only dots: pipe `head -3` for the exit line and `rg -n passed runs/logs/<log>`.
- A count step for a request: rules in the tool's docstring first, tests on made-up boards in both file forms,
  one cfg, then small can-it-fail scripts for every number in the human's part (riser.py, patterns.py). 40 calls.
- Open at close: the builder says the riser's router got class width 0.3 on 28 nets, the project file says 0.5 on
  all 56 of my GIVEN-WIDER nets (DSN not read); the hidden boards' designer originals (only the human knows).
