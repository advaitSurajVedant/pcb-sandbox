# E067 step 3 of 3 (last in budget): make the push chain move the copper that still blocks Horticulture run 3

Context (`python3 tools/lab.py exp show E067`; your handoff comms/handoffs/builder/2026-10-24-pcb-wbz3.md):
`--bundle-finish-chain` is built (depth 2, off = v1 byte for byte). On the stored v40 end board of Horticulture run 3
it changes nothing: the round-2 shift moves ~0 wires; at 0.5 mm the path is free but clearance +2, shorts +3,
mask bridge +28, so the keep rule (no violation type rises) rejects it. Your guess: the blocking copper is vias and
short wires that shift_bundle skips (length < 3*shift, or not a track).

Inputs: router/bundle_finish (flag --bundle-finish-chain), scripts/e067_s1.py, scripts/e067_score.py,
runs/builder/e067/, the stored v40 end boards of Horticulture r1-r3 and each run's real time left (~306-334 s).

Do, in this order:
1. Measure first (5 min): on Horticulture r3 at 0.5 mm, list every copper item the free path still crosses after
   round 1 and every item behind the +2/+3/+28 rises: type (track, via, arc), net, length, skipped by
   shift_bundle and why. At most 10 rows in the handoff.
2. Fix what step 1 names, behind the same flag: in the chain rounds, move vias with their bundle (same offset,
   attached track ends follow) and let short wires of a chained bundle move too. Keep rule unchanged. If step 1
   shows the rises come from something no move can fix (e.g. pads), skip to 5.
3. Check (informational): Horticulture r3 with its real time left must score clean (e11 scorer, as in step 1);
   r1 and r2 stay clean; nunchuk, poncho, pwm-2420, P8000, Balthazar from the screen's run 1: never worse and
   back before the deadline (the BUNDLE_FINISH line is enough there). Keep total tries inside the time left
   (step 1's graded run took 286 s: try only the sizes that freed the path, one per side).
4. All of 3 holds: register bundle-finish-v2 = bundle-finish-v1's command (take it from its registration commit,
   `git show <commit>:router/candidates/<file>.json`) + `--bundle-finish-chain`, its own candidate file;
   `python3 tools/lab.py version add` (your brief says how) and note it on E067. The Referee task pcb-8enm
   then starts after its current job.
5. Not all of 3 holds: do not register. Handoff: which items still block, which violation rose and why.
   E067 ends there.

Done when: 4 or 5 is done and the handoff has the step-1 table and the r1/r2/r3 rows.
Budget: one builder step. Foreground only (no job: the finisher runs on stored boards, no Freerouting).
