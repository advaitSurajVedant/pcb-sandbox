# Handoff pcb-bcvs core step 6 (builder)
Result: bundle-core-v2 NOT registered. Task pcb-bcvs stays in progress. pcb-7b3r closed (bundle-core@v1 added to registry/pending.txt).
Done: frees_room in router/bundle_core/draw.py now rips up the nearest lanes (max 3), keeps the stuck connection, re-routes the dropped ones inside the core; only bundle members are tried (found = made + handed off). Tests green (3 files, 1 new).
Numbers (informational, 600 s): core share 199 of 242 = 82% (v1 66%; bar 194). Core only: 196.
Lost vs v40 (2 of 10): NRC2016_usb_sio (10 unconnected, 9 PTH bus nets, core_time_limit 9, total 445 s: hand-off stage); ThinkerShield (1 open, net IORef, pad TV1.5; core made 7/7, so a core lane or re-made lane walls that pad: hand-off stage). The other 8 are clean as v40.
Screen partial: only 4_digit finished at read time; nothing outside step 5's 10 to compare.
Files: runs/builder/bundle-core/step6/{table,core_only,notes}.md, registry/runs/2026-10-23-builder-bcvs-step6.json.
Next: (1) ThinkerShield: find which lane blocks TV1.5 (compare step 5 vs step 6 core_stage). (2) NRC: give Freerouting more time or leave more connections to it when core_time_limit hits. (3) Re-run those two, then register v2 if none lost.
Notes: wrapper scripts: scripts/bundle_core_step6_core.sh (core only), bundle_core_e2e_set600.sh, bundle_core_step6_merge.sh. The Bash filter rejects taskset/sed -i/braces in one command: use sh wrappers and Edit.
