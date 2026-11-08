---
name: plan-via-label-was-mask-floor
description: Autopsy "via" opens on 120-channel were pin escapes blocked by the wrapper's mask floor 0.264 (E431); only 120-ch has a floor, so check per-board floor before generalising
metadata:
  type: project
---
E431 (11-07): FR laid 0 vias on 120-channel via-class nets because --mask-clearance lifts DSN clearance to 0.264 mm (net class 0.1778); a lone net couldn't leave its pin, routed at 0.23 with 0 vias. Of the 10 unclean boards only 120-channel has a floor (Aleste, PSLab, P8000, karabas, ExG 0.0: rows in runs/referee/pcb-yca1/.../results.jsonl, key "board" + candidate_info.mask_clearance_floor_mm).
**Why:** I nearly targeted all 136 via opens with a one-board cause (advisor caught it).
**How to apply:** before turning a one-board diagnosis into a target, pair board with the setting (`rg -o ... | paste - -`); the cap counted E413/E428/E429 (scoring ones too), so the follow-up went in as diagnose E432.
