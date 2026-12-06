---
name: v10-confirm
description: pcb-1sho4 confirm runs r2+r3 of joint-search-v10 launched; poll then publish
metadata:
  type: project
---

CLOSED 12-06 10:30: runs finished early, 21/21/21 same boards; runs/referee/pcb-1sho4/write_champion.py put joint-search@v10 into champions.json place-v2-rs2. test_pin_v40 release test fails (e14 newest), pre-existing. (old note follows)
pcb-1sho4 launched 12-06 08:14 (job pcb-1sho4-v10-r23-20261206-081424, ~6 h). NEXT: poll `tools/gpu-run --status <id>`, publish results, set_champion.py place-v2-rs2 -> joint-search@v10 if clean >=20 and no r1-clean board unclean in both runs; else name the board that fell. Then close pcb-1sho4.
