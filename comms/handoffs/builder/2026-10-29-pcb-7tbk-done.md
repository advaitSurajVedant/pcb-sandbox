# pcb-7tbk (E223 step 1): pass built, smoke 0 of 3 accepted (informational)
- Code: router/bundle_after.py (default off). Per bundle, largest first: rip only the pin-to-pin copper of its nets, core trunk re-lay, optional Freerouting on its nets (--fr-s, kept only if no new DRC), accept if opens <= before and no new DRC, else restore. Core hook: router/core/guided.py E223_VIAS=1 (routed board's vias are obstacles). Run: scripts/e223_smoke.sh.
- Smoke on v40 e14 karabas (10 opens): bundle 0 laid 4/6, opens 14; bundles 1 and 2 laid 0/6 (opens 22, 18). None accepted; board unchanged (1008.1 mm, 88 grouped vias).
- Findings: ripping whole nets doubles opens (other pins), so pin-to-pin only. FR on the leftover nets gets opens back to 10 but adds 1 clearance + 4 shorts (/D5 vs /A5): FR with the rest locked is not clean. The core finds no ribbon path in routed copper for bundles 1, 2 (the cause of "laid" failing).
- Not done: P8000, full run, designer-based bundle score. Next (lead): step 2 should fix the lay-in-routed-copper part (why "no ribbon path" with the old route's vias/wires in place) before launching both boards.
- Files: runs/builder/e223/smoke.md, smoke/bundles.jsonl.
