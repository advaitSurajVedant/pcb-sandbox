# Builder handoff (informational): pcb-gx8rx, E365 step 4, why the karabas variants were identical
Cause: the step-3 route jobs never used the variant plans. router/e369_e365_launch.py:52 sets PCB_E329=1 and E329_PLAN_DIR=data/trunks, so
router/fr_keepout/trunk_fix.py:108-113 (plan_for) loads the STORED plan file (karabas c82febb9497cd46e.json, 139 wires; Aleste 1efb10c525127ea8.json, 1968 wires)
and returns before any lay runs. E365_VAR is read only in router/fr_keepout/lane_ribbon_lay.py:595 (the lay), which that path never calls
(PCB_E369_K>=2 at trunk_fix.py:102 would have made a live plan; it was not set). The logs show the same plan file and wire count in all 6 runs.
Result (5 lines):
1. Step 3 is void: default/best/worst got the same plan on both boards; karabas matches to the digit (16 open, 329 vias, 1076.0 mm) because Freerouting was deterministic there.
2. Aleste 69/54/69 open and 22297/21715/21287 mm are therefore pure run-to-run spread of one plan (not "more lay side by side -> fewer opens"); 54 vs 69 says nothing about plan choice.
3. Karabas is a harness bug (variants dropped), not truly equal. Aleste's spread of 15 opens on one plan is larger than the claimed best-vs-default gap.
4. Headroom for a plan search is NOT answered by this step; the lay-level numbers (step 1, rows.jsonl, lay only) still stand. A valid test needs PCB_E369_K=8 (live plan) or E322_TRUNKS per variant.
5. The designer-informed (RESF) note is moot for step 3 for the same reason.
No code change, no job launched.
