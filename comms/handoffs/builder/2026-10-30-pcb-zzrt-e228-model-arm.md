# Handoff: pcb-zzrt (E228 step 4 of 6), closed
Built the model arm of the via-site route test. Nothing launched.

- Leak check clean: 547 data boards, no name or pad-set match for PSLab / 120-channel (runs/builder/e228/use/leak.json).
- Sites (viaspot.pt, copper channels zeroed, top spot per via-cause open of v40 e14-c2): PSLab 14/14, 120-channel 16/16, in runs/builder/e228/use/<board>-model.json (router/learn/viaspot/e228_sites.py).
- Arm "model" added to router/fr_keepout/e204_vias.py (default arms unchanged). Dry check (tag e228chk): offered 13 / 15 (1 illegal drop each), DSN type route, no new DRC types.
- Launch line in runs/builder/e228/use/launch.md: `tools/gpu-run e228use uv run python router/fr_keepout/e204_launch.py --arms model --pool 2 --tag e228use` (launcher has --pool, not --jobs; default budget = E204's).
- Note: info.json `designer_vias_on_nets` for the model arm is the designer's count; use `offered`.

Next: pcb-q6fd launches e228use after e229d frees the slot; then read results (pass: 120-channel via-cause opens <= 10, PSLab <= 7, total opens not above 27 / 25). Then pcb-nu92 (E230).
