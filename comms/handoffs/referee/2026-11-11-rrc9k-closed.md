# Handoff: pcb-rrc9k (E450, block-one-layer-v1) CLOSED
- Verdict E450 no-gain: 45 clean of 56 vs v63 46/46/46; lost srambo_1, gained none.
- Opens 256 vs v63 99-109 (free 34 vs 5-10, via 113 vs 32-38, wires 95 vs 48-50).
- karabas-nano: 19 opens (wires 18, via 1) vs v63 12-14 (wires 12, via 0).
- Merged run: runs/eval/block-one-layer@v1-e14-c1 (51 from job e14-bol1 + 5 from job e14-bol1m-r1-20261111-070753; the 075049 relaunch was a duplicate that failed "exists").
- Autopsy: runs/autopsy/block-one-layer@v1-e14-c1/dev-v2-rs2. Scripts: runs/referee/pcb-rrc9k/cmp.py, aut.py, aut2.py.
- scoreboard/evaluated.txt line added: block-one-layer-v1 e14 no-gain.
- NEXT: pcb-dwv5u (v68, E501), claimed, NOT launched. Before launch confirm the pinned commit has router/finish/own_finisher.py, the PCB_FINISHER_ORDER code in router/fr_keepout/__main__.py and tests/test_own_finisher.py. Env: PCB_OWN_FINISHER=1 PCB_FINISHER_R4=1 PCB_FINISHER_ORDER=after. Record loadavg at start and end of each run. Verdict needs per-board opens after last_pass vs v63 final, plus the finisher's opens_before -> opens_after.
- Lesson: gpu-run must be bare; check `tools/gpu-run --status` (no id) for every job of a name before relaunching.
