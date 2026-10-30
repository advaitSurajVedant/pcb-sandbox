# pcb-19ec (E222): Aleste replay job launched, task still in progress
- Launched: tools/gpu-run job e222-aleste-old-20261029-191916 (replays the pour from the 09-retry snapshot; output runs/builder/e222/aleste-old/info.json with pour.TIMES). It was running at last check; no result yet.
- Next step: poll `tools/gpu-run --status e222-aleste-old-20261029-191916`, read TIMES in info.json.
- Fix plan (pour.py power_pour, loop at lines 90-119): today each open net, each layer = pcbnew load+save, refill, DRC, one after another. Change: add all candidate zones in one pcbnew call, refill and DRC once, then drop the failing nets (as stitch.py does). Env flag to turn it off, default on. Same pours required: zone count, filled area within 1%.
- Then replay on 2 other dev-v2 boards with pours (runs/**/stages/09-retry + 10-pour pairs). Write runs/builder/e222/step1.md with old and new times, and say whether the saved time reaches Freerouting under the e14 time plan. Then one step note.
