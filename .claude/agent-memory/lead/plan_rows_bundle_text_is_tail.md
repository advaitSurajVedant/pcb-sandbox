---
name: plan-rows-bundle-text-is-tail
description: Launcher rows' bundle_score field is the last 400 chars of autopsy text; a "131.9 vs 131.9" read was one bundle's designer mm, not a total (E453)
metadata:
  type: feedback
---
Never gate on the bundle numbers in a builder read or in rows.jsonl `bundle_score`: it is only the tail (last few bundles) of
`tools/autopsy.py bundles` text. E453's read said "side-by-side 131.9 vs 131.9" (= J5->U6 designer mm); the real totals were
kept 918.5 vs 869.1 mm, score 0.425 vs 0.402.
**Why:** the lesson and STATUS would have said "no bundle gain" when there was +49 mm.
**How to apply:** re-run `autopsy.py bundles <work>/input.kicad_pcb --routed <work>/routed.kicad_pcb --designer
runs/fixtures/<board>/raw.kicad_pcb --json ...` on both arms (no shell loop vars: the guard refuses them) and spec the
bundle JSON totals in the launcher's done-when. Related: [[plan-verify-read-md-against-rows]].
