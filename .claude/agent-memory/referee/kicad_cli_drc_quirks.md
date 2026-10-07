---
name: kicad-cli-drc-quirks
description: Verified kicad-cli 9.0.8 DRC behaviours (stored zone fills, exclusions, ignored severities, env-dependent warnings) and demo-board caveats that shape metrics, canaries and suites
metadata:
  type: project
---
Verified 2026-10-07 on kicad-cli 9.0.8 (details in eval/README.md "Known behaviour"):
- DRC uses the zone fills stored in the file and never refills, so fills count as copper for connectivity.
  integrity.py checks that fills stay inside their zone outline.
- Project `drc_exclusions` had no effect in 12 key-format attempts. Don't rely on exclusions either way;
  integrity rejects any change to them.
- `rule_severities: ignore` removes a violation type from the JSON completely. Always score with
  `drc.run(routed, rules_from=input)`.
- `lib_footprint_issues` warnings depend on the machine's fp-lib-table, so keep them out of T3.
- Demo caveats: RoyalBlue54L-Feather.kicad_pcb is malformed (KiCad loads it, eval.sexpr rejects it). The
  multichannel_mixer unrouted/routed demos differ beyond routing, so they are not a valid input/output pair (pcb-vwi).

**Why:** each of these is a way a metric could silently count a hacked or broken board as clean.
**How to apply:** check this list when designing metrics.py, canaries (pcb-cjx) and suite manifests.
