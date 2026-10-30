# pcb-mxcj (E216 step 2): NO-GO (informational)
- Result: karabas 122-127 opens (ALL 127/122, TRUNK 122/122) vs v40 22; P8000 ALL 32, TRUNK 34 vs 18. Shorts 0, no new DRC vs input in all 6 runs. Freerouting used the whole budget in all 6.
- Walling: every wires-class open on karabas has a bundle net in its way (ALL 104/104, TRUNK 76/79). About 48 of the opens are on bundle nets themselves.
- Not found: v40's own karabas route time; designer bundle-score comparison not run.
- Files: runs/builder/e216/read.md, read.json; scripts/e216_read.py, scripts/e216_indrc.py. Step logged on E216; task closed.
- Next (lead): E216 step 3. Suggest "bundle after route" (v40 routes, the core re-lays bundle nets only where opens do not rise) before per-net layer hints. Arm-R relaunch is not worth it (P8000 only).
