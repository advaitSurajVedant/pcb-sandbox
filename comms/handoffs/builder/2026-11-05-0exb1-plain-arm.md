# Builder handoff (informational): pcb-0exb1 (E369 step 7) the best-of-K lay now reads the input board only

- Change: E369_INPUT=1 (set by plan_live.make and router/e369_plain_lay.py) makes the lay (e340_replay_lay._dpath, lane_ribbon_lay) skip the designer board: each wire is a straight pin-to-pin leg on its start pad's layer (through-hole: the majority layer of the group's pads), one via beside the end pad only where the ends differ (the E349 plain rule). The ribbon leader and the E360 reserved lanes then come from the pins alone. Guard: plan_live.make raises if E337_DES, E337_ORACLE, E338_REPLAY or PCB_E369_DES is set; lane_ribbon_lay raises under E369_INPUT if they are. Unset E369_INPUT: old behaviour.
- New launcher router/e369_plain_lay.py (`test` local; `launch` = 34 boards, V0 and K=8 as separate jobs, 6 procs; rows runs/builder/e369/plain/rows34.jsonl; ast-checked). The designer board is opened only afterwards, to score. No gpu-run job started.
- 3-board table (informational; own side-by-side mm, lay seconds; K=4 vs V0):
  - Teensy v1: V0 480.4 mm (163 s) -> BO4 778.1 mm (163 s, picked variant 2) = +62%; designer 863.1
  - kitspace d20 r0.2: V0 807.2 (29 s) -> BO4 807.2 (94 s; variants 807/481/769/590, pick 0); designer 4318.7
  - headstage: V0 21.4 (103 s) -> BO4 21.4 (100 s; own sbs 20/0/20/0); designer 1602.5. Only 6 wires / 2 groups laid: the plain arm lays almost nothing here (was 307 mm with designer layers).
- Gate (>=+5% on 2 of 3, never below): 1 of 3. The plain arm is much weaker than the designer-informed one (headstage 21 vs 307 mm). Per-variant seconds are in rows.jsonl.
- Not done: oskirby_logicbone 'list index out of range' (not looked at). pcb-9xyy8 can run `uv run python router/e369_plain_lay.py launch` through tools/gpu-run. Lead: decide if the plain arm's weakness on headstage-like boards needs a fix before the 34-board run.
