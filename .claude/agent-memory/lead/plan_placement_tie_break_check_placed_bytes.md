---
name: plan-placement-tie-break-check-placed-bytes
description: Before reading a placement screen's layout tie-break (or a placement "cluster" from an older note), compare placed.kicad_pcb bytes per clean board and check the cluster's error type is still counted under the current release
metadata:
  type: project
---
A placement screen's layout tie-break can be pure router spread: on 2026-10-15 (PLAN c20261015-221552) placement-v6 and joint-search-v3 both "lost" the tie to placement-v4 on via spots, but all 13 clean boards had byte-identical placed boards; the gap was one board (shutter) routed with 1 vs 3 vias. Also the "via ring (annular_width) on 21 of 24 mixed boards" cluster from an earlier builder note was not a counted type in v4's e9 rows at all.

**Why:** two side-line versions were judged on a number the placer never touched, and a planned block nearly targeted an error the release doesn't count.

**How to apply:** for any placement screen tie, run a 10-line bytes compare of runs/eval/<run>/place-v2-rs/<board>/placed.kicad_pcb across sides before ruling; rule that the tie-break reads only boards whose placements differ. Before speccing a cluster from a note, read tiers.detail.counted_types in the newest Referee rows.jsonl (scripts: runs/lead/plan-221552/). Keep such checks to about 5 calls in PLAN (supervisor: a 30-call investigation in PLAN hit the turn cap).
