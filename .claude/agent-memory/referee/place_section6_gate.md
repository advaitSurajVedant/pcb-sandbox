---
name: place-section6-gate
description: How to read PROTOCOL section 6 (promote / reject / inconclusive) for a placement or search version from stored place-suite rows with the released decide(), and the 2026-10-11 result on place-v1 (placement-v4 REJECT, joint-search-v2 passes all five)
metadata:
  type: project
---

The section 6 gate for a placement or joint-search version is read with `scoreboard/tools/decide_place_v1_e7.py`
(pcb-c674, closed 2026-10-11): `rules` call first (writes the rules hash, reads no row), then the plain call (report
scoreboard/reports/2026-10-11-place-v1-e7-section6.{json,md}), then `runs/referee/place-v1-section6/verify.py`
(a recount that does not go through eval.compare). Copy both for place-v2 or a new version.

- **The path:** `eval.compare.decide()` reads place_suite rows as stored (`board` + `tiers`; a void row is a T0
  failure with T2 0). It can NOT read place_suite's meta.json: none of the six condition-5 names is there, so decide()
  on it alone passes condition 5 with nothing compared (None == None). The adapter builds them (evaluator from rows,
  suite + manifest_sha256 from meta.key, budget = pin + placer_cap_s, kicad_version from routed rows' detail, hardware
  = pinned CPU count + jobs only). No code names a placement suite's role: role "dev" = the conditions' word, "guard" =
  place-v1 since the place-v2 release (request part (iii), letter B).
- **Sides:** champion = its 3 A/A runs as 3 seeds a board (the bar's runs); candidate = every stored run as seeds,
  "first run alone" as a labelled second reading.
- **Result on place-v1 under e7, against grid packing:** placement-v4 REJECT (condition 4: kitspace_aquarius, clean for
  grid in all 3 runs, copper_edge_clearance 1 in each of v4's 3; conditions 1, 2, 3, 5 hold). joint-search-v2: all five
  hold (PROMOTE by the conditions; INCONCLUSIVE as a guard). Not a promote decision; champions.json untouched.

**Why:** a hidden-test run is scarce (4 a month), and a version that condition 4 already stops should not get one.
**How to apply:** run this reading before any promote-<id> hidden-test call of a placement or search version. Say
beside a pass how many seeds condition 4 rests on: joint-search-v2 had a second row on only 1 of the 8 always-clean
boards (one run for the other 7), placement-v4 three rows on each. What a release would add for a real promote path:
place_suite meta under decide()'s names (incl. hardware, tree commit), a role table for placement suites in eval/, a
summary the compare CLI reads, P0 as its own column. Related: [[place-v2-step1]], [[place-v1-p1-run]],
[[rule-a-null-champion]], [[gate-reading-stored-rows]].
