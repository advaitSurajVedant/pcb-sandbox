---
name: plan-bundle-gap-one-board-aim-there
description: Bundle gap is 75% one board (Aleste 13920 of 18518 mm lost, v40 e14-c2) after 6 pre-laid losses → main bet moved to add-only ribbon finisher on Aleste (E254); per-board ranking = summary.json boards[].via_plan.bundle_report
metadata:
  type: project
---
2026-10-30: E253 stopped (P8000 V 18 / H 24 / S 28 opens). Ranking boards by designer mm minus kept mm: Aleste 13920, Control Board 2091 (clean), karabas 1249, srambo 603; P8000 not in the top 12. So every P8000/karabas core test (E209-E253) aimed at boards with little of the score.

**Why:** the bundle score (0.483) is dominated by Aleste (27060 of 35808 designer mm), which also has 170 of 280 opens; add-only after v40 cannot lose connections, unlike copper laid before the route.
**How to apply:** before a core exp, rank boards by bundle mm lost (runs/autopsy/<run>/<suite>/summary.json → boards[].via_plan.bundle_report: designer_mm, kept_mm; script runs/checklists/lead_rank.py). Shell filter blocks python -c with braces+quotes; write a script file. Related: [[plan-prelaid-lost-fifth-time-bundle-after-route]], [[plan-bundle-measure-plain-input]].
