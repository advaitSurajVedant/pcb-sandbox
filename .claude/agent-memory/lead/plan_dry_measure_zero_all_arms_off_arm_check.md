---
name: plan-dry-measure-zero-all-arms-off-arm-check
description: Builder dry run reads 0 on the decisive measure for every arm incl. off (E143 ExG vias 0 vs autopsy 104) and was cut at the turn cap → resume scoped to the measure fix, Done when = off arm matches the autopsy
metadata:
  type: feedback
---
When a builder dry reads the same 0 on every arm including "off" (E143: vias 0, plane mm {} on 5 ExG arms; autopsy says 104 vias for v40),
the measure script is broken, not the settings. Also a setting that finds nothing to act on (planes_closed [] on ExG) makes its arm = off.

**Why:** step 1 burned ~9 calls unpacking the Freerouting jar for setting names plus blocked calls, hit 61/60 turns, and left an unreadable dry.

**How to apply:** resume the same task (no split on the first cut), scope = measure fix + the input-only rule that makes the setting act,
re-measure existing outputs instead of rerunning; Done when "off arm reads close to the autopsy count". Say "do not unpack the jar again,
names are in <file>". Extend the exp budget once (`lab.py exp budget E<n> --add N --why ...`, not a positional number).
Never let the router read the designer's copper for the setting (oracle) — designer only as a check. See [[plan-turn-cap-resume-cut-scope-rule-gap-band]].
