# pcb-atez closed (E155 step 2); pcb-2oi0 (E153) still running
Informational numbers; Referee scores count.
- Built the per-board pick: `PCB_E155=1` -> router/fr_keepout/e155_pick.py (bbox area / connections from the input <= 16.0 mm2 -> plan). Plan boards run E136 plan + E140 K15 (PCB_PLAN_MARGIN_MM=0, arm A clock) then Freerouting with the full budget; the rest run v40 unchanged. Unset = no change.
- Launcher: router/e143_launch.py arm `e155` (env PCB_E155=1).
- Dry (a): the pick on all 56 inputs prints the same 6 plan boards (runs/builder/e155/s2_pick.json).
- Dry (b): 74Logic at 90 s picked plan (14.8), the plan and take-back ran, Freerouting wrote a board.
- Dry (c): ponchoeduciaaiot at 90 s picked v40 (72.8), wrote a board, no plan step.
- Files: runs/builder/e155/{s2_dry,s2_pick,jobs}.json; scripts/e155_dry.py, e155_jobs.py.
- Budgets (s) for the 6 plan boards are in s2_dry.json (600 to 1347).
- Not launched: E153's job holds the builder slot until about 05:35Z.
- Next: pcb-yhw5 launches `router/e143_launch.py --jobs runs/builder/e155/jobs.json 2` (code must be committed first) and reads the 6 boards against the pre-ruled check (at least 25% fewer open than v40 under e13; no clean board turns unclean).
