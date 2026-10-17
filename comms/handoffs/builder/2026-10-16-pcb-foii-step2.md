# Handoff pcb-foii step 2 (task CLOSED, no version)
Built opt-in `--fr-staged` (router/fr_keepout/staged.py; tests/test_fr_staged.py green with test_fr_bundle_first). Staged routing on mppt, one route (informational): stage 1 routed all 7 bundle nets, fixed in stage 2; final [shorts, opens, DRC] [0,3,9] vs OFF/order-ON [0,1,8]: worse.
Verdict: net order inert, staged not better, dropbot has no predicted bundle. PART 3 skipped by the task's rule; nothing registered. Tables: runs/builder/grouping-model/step4/part2.md.
Note: scripts/foii_patch.py was overwritten by this step's patch script (the older one was a one-off).
Next: grouping-model window step 6 of 6 is the lead's call; the large boards stay lost upstream of any bundle ordering.
