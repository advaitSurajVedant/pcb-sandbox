---
name: plan-finisher-grid-stricter-than-autopsy
description: Finisher "no path" where autopsy says path (E262 40/64) — finisher's effective_clearance = MAX of all class gaps + mask gap for every wire; test per-setting before blaming grid pitch
metadata:
  type: project
---
E262 (2026-10-31): 40 of 64 free+via opens left by own-finisher v1 had no path on the finisher's grid; 18 found alone were all rejected by the batch DRC filter. The finisher reuses the autopsy Grid but swaps the gap for effective_clearance (router/finish/grouped_vias.py ~258: max of autopsy gap, EVERY net class clearance in .kicad_pro, pad_to_mask_clearance) and via = max(rule, used). So the split is likely settings, not pitch.

**Why:** the builder's handoff said "finer grid / rip-up"; rip-up is wrong for via opens (blockers [] — see [[plan-via-opens-have-no-blockers-rip-nothing]]) and pitch is only one of 5 differences.
**How to apply:** E265 s1 changes one setting at a time (autopsy gap, per-pair class gap, rule via, any pad cell, half pitch), each path DRC'd alone. If none gives legal paths, the autopsy's "path existed" is optimistic → RFC, not more finisher work. Also: 16/128 autopsy opens are zone-joined per KiCad DRC (RFC 2026-10-31).
