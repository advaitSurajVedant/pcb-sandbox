# pcb-dzgj closed (E161 step 2): 6 s job launched
Informational.
- Job: `tools/gpu-run e161 uv run python router/e143_launch.py --jobs runs/builder/e161/jobs.json 8` (gpu-run needs a script path, not `-m`). Id e161-20261027-001209, started 07:12 UTC, 8 at once.
- Out: runs/e143/e161/<board id>/ (routed.kicad_pcb, stages/, log.json, err.log). log.json and err.log stay empty until a board ends. The dirs for AmpOne, ThinkerShield, tiny-8088 and PCB_serie_led_strip are leftovers from the dry runs.
- Checked: running at a second poll; Freerouting started on all 8 first-wave boards (fr-work/freerouting.log).
- Next: pcb-pw40 (read vs v40 and the control) is deferred to about 10:40 UTC (Aleste about 2.7 h). Poll bare `tools/gpu-run --status e161-20261027-001209`.
- Known: hex_display, nunchuk_rf and ponchoeduciaaiot get 1200 s here vs 648/630/690 in the e14 record; the read must account for it.
- E161 step 2 counted.
