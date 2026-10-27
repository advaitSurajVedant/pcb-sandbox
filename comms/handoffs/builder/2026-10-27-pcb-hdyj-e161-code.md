# pcb-hdyj closed (E161 step 1): code ready, not launched
Informational.
- Code: router/fr_keepout/e161.py + hook in router/fr_keepout/__main__.py (PCB_E161=1; total time PCB_E161_TOTAL_S). v40 runs as now; if opens remain and >=150 s left, the E155 plan path (E136 plan, K15 take-back, Freerouting) runs in the rest; the board with fewer (shorts, opens, DRC errors) under the board's own rules is kept (30 s reserved for the two DRC runs).
- Launcher router/e143_launch.py: arms `e161` (sets PCB_E161_TOTAL_S = 2x e13 budget) and `v40x2` (control, budget doubled; not the exact 6 s/conn clamp).
- Dry: ThinkerShield, tiny-8088, PCB_serie_led_strip all log "v40 finished with 0 opens, plan not run"; out untouched by construction. AmpOne ran >10 min today (not used). v40 output is not byte-stable run to run (uuids, track order), so no byte compare was possible.
- Jobs: runs/builder/e161/jobs.json (18: e161 on 14 boards = 11 left open by v40 e13 + Horticulture, 74Logic, hex_display; v40x2 on PSLab, 120-channel, Aleste, karabas). Built by scripts/e161_launch_jobs.py. 11 open boards found, brief said 10 (nunchuk_rf included).
- Step 2 (needs the code committed first): `tools/gpu-run e161 uv run python -m router.e143_launch --jobs runs/builder/e161/jobs.json 2`, poll bare `tools/gpu-run --status <id>`. Aleste at 6 s/conn is about 2.7 h.
- E161 step 1 counted (lab.py exp step).
